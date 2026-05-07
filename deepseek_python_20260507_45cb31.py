import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import random

# Page config
st.set_page_config(page_title="Call CRM Dashboard", layout="wide")

# Initialize session state
if 'employees' not in st.session_state:
    st.session_state.employees = pd.DataFrame({
        'ID': [1, 2, 3],
        'Name': ['Rahul Sharma', 'Priya Patel', 'Amit Kumar'],
        'Phone': ['9876543210', '9876543211', '9876543212'],
        'Join_Date': ['2024-01-15', '2024-02-01', '2024-01-20']
    })

if 'leads' not in st.session_state:
    st.session_state.leads = pd.DataFrame({
        'Lead_ID': [101, 102, 103, 104, 105],
        'Name': ['John Mathews', 'Sarah Joseph', 'Manoj Nair', 'Deepa Menon', 'Rajan Philip'],
        'Phone': ['9988776655', '9988776644', '9988776633', '9988776622', '9988776611'],
        'Status': ['New', 'Contacted', 'Interested', 'Not Connected', 'New'],
        'Assigned_To': ['Rahul Sharma', 'Priya Patel', 'Rahul Sharma', 'Amit Kumar', 'Priya Patel'],
        'Last_Contact': ['2025-05-06', '2025-05-05', '2025-05-04', '2025-05-03', '2025-05-01']
    })

if 'call_logs' not in st.session_state:
    # Generate sample call logs
    call_data = []
    employees = ['Rahul Sharma', 'Priya Patel', 'Amit Kumar']
    statuses = ['Connected', 'Missed', 'Rejected', 'No Answer', 'Connected']
    
    for i in range(50):
        date = (datetime.now() - timedelta(days=random.randint(0, 7))).strftime('%Y-%m-%d')
        call_data.append({
            'Date': date,
            'Employee': random.choice(employees),
            'Lead_Name': random.choice(['John Mathews', 'Sarah Joseph', 'Manoj Nair', 'Deepa Menon', 'Rajan Philip']),
            'Duration_Seconds': random.randint(30, 600),
            'Status': random.choice(statuses),
            'Call_Type': random.choice(['Incoming', 'Outgoing'])
        })
    st.session_state.call_logs = pd.DataFrame(call_data)

# Sidebar Navigation
st.sidebar.title("📞 Call CRM")
page = st.sidebar.selectbox("Navigate", ["Dashboard", "Lead Management", "Team Performance", "Call History", "Import Calls"])

# ==================== DASHBOARD ====================
if page == "Dashboard":
    st.title("📊 Call Center Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_calls = len(st.session_state.call_logs)
    connected_calls = len(st.session_state.call_logs[st.session_state.call_logs['Status'] == 'Connected'])
    missed_calls = len(st.session_state.call_logs[st.session_state.call_logs['Status'].isin(['Missed', 'No Answer'])])
    avg_duration = st.session_state.call_logs['Duration_Seconds'].mean()
    
    col1.metric("Total Calls", total_calls)
    col2.metric("Connected Calls", connected_calls, f"{(connected_calls/total_calls)*100:.0f}%")
    col3.metric("Missed/Unanswered", missed_calls)
    col4.metric("Avg Call Duration", f"{int(avg_duration//60)} min {int(avg_duration%60)} sec")
    
    st.subheader("📈 Recent Activity")
    recent_calls = st.session_state.call_logs.sort_values('Date', ascending=False).head(10)
    st.dataframe(recent_calls, use_container_width=True)
    
    st.subheader("📋 Lead Status Overview")
    lead_status = st.session_state.leads['Status'].value_counts()
    st.bar_chart(lead_status)

# ==================== LEAD MANAGEMENT ====================
elif page == "Lead Management":
    st.title("📋 Lead Management")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("All Leads")
        edited_leads = st.data_editor(st.session_state.leads, use_container_width=True, num_rows="dynamic")
        if st.button("Save Lead Changes"):
            st.session_state.leads = edited_leads
            st.success("Leads updated!")
    
    with col2:
        st.subheader("Add New Lead")
        with st.form("add_lead"):
            new_name = st.text_input("Lead Name")
            new_phone = st.text_input("Phone")
            assign_to = st.selectbox("Assign To", st.session_state.employees['Name'].tolist())
            status = st.selectbox("Status", ['New', 'Contacted', 'Interested', 'Not Connected', 'Closed'])
            
            if st.form_submit_button("Add Lead"):
                new_id = st.session_state.leads['Lead_ID'].max() + 1
                new_lead = pd.DataFrame({
                    'Lead_ID': [new_id],
                    'Name': [new_name],
                    'Phone': [new_phone],
                    'Status': [status],
                    'Assigned_To': [assign_to],
                    'Last_Contact': [datetime.now().strftime('%Y-%m-%d')]
                })
                st.session_state.leads = pd.concat([st.session_state.leads, new_lead], ignore_index=True)
                st.success(f"Lead {new_name} added!")

# ==================== TEAM PERFORMANCE ====================
elif page == "Team Performance":
    st.title("👥 Team Performance Analytics")
    
    # Filter by date
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("From Date", datetime.now() - timedelta(days=7))
    with col2:
        end_date = st.date_input("To Date", datetime.now())
    
    filtered_logs = st.session_state.call_logs[
        (pd.to_datetime(st.session_state.call_logs['Date']) >= pd.to_datetime(start_date)) &
        (pd.to_datetime(st.session_state.call_logs['Date']) <= pd.to_datetime(end_date))
    ]
    
    # Team summary
    team_summary = filtered_logs.groupby('Employee').agg({
        'Duration_Seconds': ['count', 'mean', 'sum'],
        'Status': lambda x: (x == 'Connected').sum()
    }).round(2)
    
    team_summary.columns = ['Total Calls', 'Avg Duration (sec)', 'Total Talk Time (sec)', 'Connected Calls']
    team_summary['Conversion %'] = (team_summary['Connected Calls'] / team_summary['Total Calls'] * 100).round(1)
    
    st.dataframe(team_summary, use_container_width=True)
    
    # Individual performance chart
    st.subheader("Daily Call Volume by Employee")
    daily_calls = filtered_logs.groupby(['Date', 'Employee']).size().unstack()
    st.line_chart(daily_calls)

# ==================== CALL HISTORY ====================
elif page == "Call History":
    st.title("📞 Call History & Recordings")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        emp_filter = st.selectbox("Filter by Employee", ["All"] + st.session_state.employees['Name'].tolist())
    with col2:
        status_filter = st.selectbox("Call Status", ["All", "Connected", "Missed", "Rejected", "No Answer"])
    with col3:
        date_filter = st.date_input("Filter by Date")
    
    filtered_history = st.session_state.call_logs.copy()
    if emp_filter != "All":
        filtered_history = filtered_history[filtered_history['Employee'] == emp_filter]
    if status_filter != "All":
        filtered_history = filtered_history[filtered_history['Status'] == status_filter]
    
    # Add playback simulation
    display_history = filtered_history.copy()
    display_history['Recording'] = display_history['Status'].apply(
        lambda x: "▶️ Play" if x == "Connected" else "No recording"
    )
    
    st.dataframe(display_history, use_container_width=True)
    
    # Export option
    csv = filtered_history.to_csv(index=False)
    st.download_button("📥 Export Call Logs to CSV", csv, "call_logs.csv", "text/csv")

# ==================== IMPORT CALLS ====================
elif page == "Import Calls":
    st.title("📂 Import Call Logs (SIM-based sync)")
    st.info("Upload a CSV file with columns: Date, Employee, Lead_Name, Duration_Seconds, Status, Call_Type")
    
    uploaded_file = st.file_uploader("Choose CSV file", type="csv")
    
    if uploaded_file:
        new_logs = pd.read_csv(uploaded_file)
        required_cols = ['Date', 'Employee', 'Lead_Name', 'Duration_Seconds', 'Status', 'Call_Type']
        
        if all(col in new_logs.columns for col in required_cols):
            st.session_state.call_logs = pd.concat([st.session_state.call_logs, new_logs], ignore_index=True)
            st.success(f"Imported {len(new_logs)} call records!")
            st.dataframe(new_logs.head())
        else:
            st.error(f"Missing columns. Required: {required_cols}")
    
    st.markdown("---")
    st.subheader("Sample CSV format")
    sample = pd.DataFrame({
        'Date': ['2025-05-07', '2025-05-07'],
        'Employee': ['Rahul Sharma', 'Priya Patel'],
        'Lead_Name': ['John Mathews', 'Sarah Joseph'],
        'Duration_Seconds': [125, 340],
        'Status': ['Connected', 'Missed'],
        'Call_Type': ['Outgoing', 'Incoming']
    })
    st.dataframe(sample)

# Footer
st.sidebar.markdown("---")
st.sidebar.caption("🚀 SIM-based call monitoring simulation\nAdd real call logs via CSV import")
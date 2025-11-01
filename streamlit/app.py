import streamlit as st
import pandas as pd
import requests
import os

API = os.getenv("API_URL", "http://localhost:8000/api")

st.set_page_config(
    page_title="StudyCoach Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 StudyCoach Analytics Dashboard")

# Sidebar controls
st.sidebar.header("Controls")
module = st.sidebar.text_input("Module ID", value="CS101")
week = st.sidebar.number_input("Week", min_value=1, max_value=60, value=6, step=1)

# Sample data for demo
if st.sidebar.button("Load Sample Data"):
    st.rerun()

# Main content
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Total Students",
        value="142",
        delta="+5 from last week"
    )

with col2:
    st.metric(
        label="Avg Engagement",
        value="72%",
        delta="+3%"
    )

with col3:
    st.metric(
        label="Completion Rate",
        value="68%",
        delta="-2%"
    )

# Charts section
st.subheader("Engagement Trends")
# Sample data
dates = pd.date_range("2024-01-01", periods=30, freq="D")
engagement_data = pd.DataFrame({
    "Date": dates,
    "Engagement": [60 + (i % 20) for i in range(30)],
    "Video Watch Time": [45 + (i % 15) for i in range(30)]
})

st.line_chart(engagement_data.set_index("Date"))

# Weekly breakdown
st.subheader(f"Week {week} Breakdown")

col1, col2 = st.columns(2)

with col1:
    st.write("**Top Modules by Engagement**")
    modules_data = pd.DataFrame({
        "Module": ["CS101", "MATH201", "ENG102", "PHYS150", "BIO101"],
        "Engagement": [85, 78, 72, 68, 65]
    })
    st.bar_chart(modules_data.set_index("Module"))

with col2:
    st.write("**Student Activity Distribution**")
    activity_data = pd.DataFrame({
        "Activity Level": ["High", "Medium", "Low"],
        "Count": [45, 67, 30]
    })
    st.bar_chart(activity_data.set_index("Activity Level"))

# API Integration section
st.subheader("API Integration")
if st.button("Fetch Weekly Engagement from API"):
    try:
        r = requests.get(f"{API}/engagement/weekly", params={"module_id": module, "week": week}, timeout=5)
        if r.status_code == 200:
            data = r.json()
            st.success("✅ Data fetched successfully!")
            st.json(data)
        else:
            st.warning(f"⚠️ API returned status {r.status_code}")
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Could not connect to API: {str(e)}")
        st.info("Make sure the backend is running on http://localhost:8000")

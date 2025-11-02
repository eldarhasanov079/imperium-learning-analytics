import streamlit as st
import pandas as pd
import requests
import os
import time

API = os.getenv("API_URL", "http://localhost:8000/api")

# Path to CSV files
CSV_BASE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

@st.cache_data
def load_lms_item_dim():
    """Load LMS item dimension CSV with caching."""
    csv_path = os.path.join(CSV_BASE_PATH, "la_dataset_lms_item_dim.csv")
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path, dtype={"LMS_ITEM_ID": str, "MODULE_INSTANCE_ID": str})
        return df
    return pd.DataFrame()

@st.cache_data
def load_avg_interactions():
    """Load average interactions CSV with caching."""
    csv_path = os.path.join(CSV_BASE_PATH, "avg_interactions_per_lms.csv")
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path, dtype={"LMS_ITEM_ID": str})
        return df
    return pd.DataFrame()

def get_module_lms_items(module_id: str, lms_dim_df: pd.DataFrame, avg_interactions_df: pd.DataFrame):
    """
    Get all LMS items for a module with their type, group, and average interactions.
    Returns a DataFrame with columns: Item ID, Type, Group, Avg Interactions
    """
    # Ensure string types for matching
    lms_dim_df["MODULE_INSTANCE_ID"] = lms_dim_df["MODULE_INSTANCE_ID"].astype(str)
    avg_interactions_df["LMS_ITEM_ID"] = avg_interactions_df["LMS_ITEM_ID"].astype(str)
    
    # Filter items for this module
    module_items = lms_dim_df[lms_dim_df["MODULE_INSTANCE_ID"] == str(module_id)].copy()
    
    if module_items.empty:
        return pd.DataFrame(columns=["Item ID", "Type", "Group", "Avg Interactions"])
    
    # Merge with average interactions
    module_items["LMS_ITEM_ID"] = module_items["LMS_ITEM_ID"].astype(str)
    result = module_items.merge(
        avg_interactions_df,
        left_on="LMS_ITEM_ID",
        right_on="LMS_ITEM_ID",
        how="left"
    )
    
    # Fill missing interactions with 0
    result["AVG_INTERACTION_COUNT"] = result["AVG_INTERACTION_COUNT"].fillna(0.0)
    
    # Select and rename columns for display
    result = result[["LMS_ITEM_ID", "TYPE_LABEL", "GROUP_LABEL", "AVG_INTERACTION_COUNT"]].copy()
    result = result.rename(columns={
        "LMS_ITEM_ID": "Item ID",
        "TYPE_LABEL": "Type",
        "GROUP_LABEL": "Group",
        "AVG_INTERACTION_COUNT": "Avg Interactions"
    })
    
    return result

def calculate_grade_estimator(analytics: dict):
    """
    Calculate grade estimator based on available activity data.
    Only counts stats if there's actual video or LMS activity.
    Returns the grade estimator (0-100) or None if no data available.
    """
    if not analytics:
        return None
    
    video_data = analytics.get("video_activity", {})
    lms_data = analytics.get("lms_activity", {})
    
    video_views = video_data.get("total_views", 0)
    lms_interactions = lms_data.get("total_interactions", 0)
    
    # If both are 0, return None (no data)
    if video_views == 0 and lms_interactions == 0:
        return None
    
    # Get the engagement score as base (it's already calculated)
    engagement_score = analytics.get("engagement_score", 0)
    
    # If we have activity but engagement_score is 0, we might need to calculate it
    # For now, just return the engagement_score if there's activity
    if engagement_score > 0:
        return engagement_score
    
    # If engagement_score is 0 but we have activity, calculate a basic estimator
    # Weight: 40% video activity, 60% LMS activity
    video_hours = video_data.get("total_minutes", 0) / 60
    videos_completed = video_data.get("videos_completed", 0)
    unique_videos = video_data.get("unique_videos", 1)  # Avoid division by zero
    lms_sessions = lms_data.get("total_sessions", 0)
    active_days = lms_data.get("active_days", 0)
    
    video_score = 0
    if video_views > 0:
        completion_rate = (videos_completed / unique_videos * 100) if unique_videos > 0 else 0
        video_score = min(100, (video_hours * 5) + (completion_rate * 0.4))
    
    lms_score = 0
    if lms_interactions > 0:
        avg_per_session = lms_interactions / lms_sessions if lms_sessions > 0 else 0
        lms_score = min(100, (lms_interactions * 0.5) + (active_days * 5) + (avg_per_session * 2))
    
    # Combine scores based on available data
    if video_score > 0 and lms_score > 0:
        grade_estimator = (video_score * 0.4) + (lms_score * 0.6)
    elif video_score > 0:
        grade_estimator = video_score
    elif lms_score > 0:
        grade_estimator = lms_score
    else:
        return None
    
    return min(100, max(0, grade_estimator))

def generate_email_summary(module_id: str, term: str, module_level: str, analytics: dict):
    """
    Generate an informal email summary of progress for a module.
    Returns formatted email text.
    """
    if not analytics:
        return f"""Subject: Progress Update - {module_id}

Hi there,

Just wanted to give you a quick update on {module_id}. 

At the moment, we're still gathering data on your engagement with this module. Once you start interacting with the course materials, we'll be able to provide you with personalized insights and recommendations.

Keep up the great work!

Best,
Your Learning Analytics Team

---
Student ID: P00013711
Module: {module_id}
Term: {term}
"""

    video_data = analytics.get("video_activity", {})
    lms_data = analytics.get("lms_activity", {})
    cohort_data = analytics.get("cohort_comparison", {})
    grade_estimator = calculate_grade_estimator(analytics)
    
    # Extract key metrics
    video_views = video_data.get("total_views", 0)
    video_minutes = video_data.get("total_minutes", 0)
    videos_completed = video_data.get("videos_completed", 0)
    unique_videos = video_data.get("unique_videos", 0)
    
    lms_sessions = lms_data.get("total_sessions", 0)
    lms_interactions = lms_data.get("total_interactions", 0)
    active_days = lms_data.get("active_days", 0)
    
    cohort_avg = cohort_data.get("overall", {}).get("cohort_avg_interactions", 0)
    user_total = cohort_data.get("overall", {}).get("user_total_interactions", 0)
    cohort_size = cohort_data.get("overall", {}).get("cohort_size", 0)
    
    # Calculate some insights
    video_hours = video_minutes / 60 if video_minutes > 0 else 0
    completion_rate = (videos_completed / unique_videos * 100) if unique_videos > 0 else 0
    avg_per_session = lms_interactions / lms_sessions if lms_sessions > 0 else 0
    
    # Generate summary
    email = f"""Subject: Progress Update - {module_id}

Hi there,

Here's a quick snapshot of how you're doing with {module_id} this {term}:"""
    
    if grade_estimator is not None:
        email += f"""

🤖 **AI Grade Estimator: {grade_estimator:.1f}/100**"""
    else:
        email += """

🤖 **AI Grade Estimator:** Not available yet (need more activity data)"""
    
    email += """

**Video Activity:**
• You've watched {video_views:,} video{'s' if video_views != 1 else ''} ({video_hours:.1f} hours total)
• Completed {videos_completed} out of {unique_videos} videos ({completion_rate:.1f}% completion rate)

**LMS Activity:**
• {lms_sessions:,} active session{'s' if lms_sessions != 1 else ''} across {active_days} day{'s' if active_days != 1 else ''}
• {lms_interactions:,} total interactions (avg {avg_per_session:.1f} per session)"""

    # Add cohort comparison if available
    if cohort_size > 0 and cohort_avg > 0:
        diff = user_total - (cohort_avg * 10)  # Rough estimate for weekly comparison
        email += f"""
• Compared to {cohort_size} other students: Your average is {'above' if diff > 0 else 'below'} the cohort average
"""
    
    # Add quick improvements
    email += "\n**💡 Quick Improvements:**\n\n"
    
    improvements = []
    if completion_rate < 50 and unique_videos > 0:
        improvements.append(f"• Try to complete more videos - you're at {completion_rate:.1f}% completion. Aim for at least 70%!")
    
    if lms_interactions < 50:
        improvements.append("• Increase your LMS engagement - more practice will help solidify concepts")
    
    if active_days < 5:
        improvements.append(f"• Consistency is key! Try to engage with the module more regularly - you've been active {active_days} day{'s' if active_days != 1 else ''} so far")
    
    if avg_per_session < 5 and lms_sessions > 0:
        improvements.append("• When you do engage with LMS materials, try to spend a bit more time per session")
    
    if grade_estimator is not None and grade_estimator < 60:
        improvements.append(f"• Your grade estimator is {grade_estimator:.1f}% - try mixing video watching with LMS activities for better results")
    
    if not improvements:
        improvements.append("• You're doing great! Keep up the consistent engagement")
        improvements.append("• Consider exploring additional module resources if you want to go deeper")
    
    email += "\n".join(improvements)
    
    email += f"""

**📈 Overall Assessment:**
"""
    if grade_estimator is not None:
        email += f"You're making {'excellent' if grade_estimator >= 80 else 'good' if grade_estimator >= 60 else 'steady'} progress! Keep up the momentum and remember to balance video learning with hands-on practice."
    else:
        email += "Start engaging with course materials to get your grade estimator! Video watching and LMS practice will help build your progress."
    
    email += """

Feel free to reach out if you have any questions or want to discuss your learning strategy.

Best,
Your Learning Analytics Team

---
Student ID: P00013711
Module: {module_id} ({module_level})
Term: {term}
"""
    
    return email

st.set_page_config(
    page_title="Imperium Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "modules" not in st.session_state:
    st.session_state.modules = []
if "p_id" not in st.session_state:
    st.session_state.p_id = None
if "firebase_uid" not in st.session_state:
    st.session_state.firebase_uid = None
if "loading" not in st.session_state:
    st.session_state.loading = False
if "error" not in st.session_state:
    st.session_state.error = None
if "modules_fetched" not in st.session_state:
    st.session_state.modules_fetched = False
if "selected_module_idx" not in st.session_state:
    st.session_state.selected_module_idx = None
if "module_analytics" not in st.session_state:
    st.session_state.module_analytics = {}
if "analytics_loading" not in st.session_state:
    st.session_state.analytics_loading = False

# Get Firebase UID from query params (passed from frontend iframe)
firebase_uid_from_url = st.query_params.get("firebase_uid", "")

# Sidebar - Your Profile section
st.sidebar.header("👤 Your Profile")

# If Firebase UID is in URL, use it automatically
if firebase_uid_from_url and (st.session_state.firebase_uid != firebase_uid_from_url or not st.session_state.modules_fetched):
    st.session_state.firebase_uid = firebase_uid_from_url
    st.session_state.loading = True
    st.session_state.error = None
    st.session_state.modules_fetched = False

# Manual input fallback
if not firebase_uid_from_url and not st.session_state.firebase_uid:
    st.session_state.firebase_uid = st.sidebar.text_input(
        "Firebase UID", 
        value="", 
        help="Enter your Firebase UID to view your modules",
        key="firebase_uid_input"
    )
    if st.sidebar.button("Fetch My Modules", key="fetch_btn"):
        if st.session_state.firebase_uid:
            st.session_state.loading = True
            st.session_state.error = None
            st.session_state.modules_fetched = False
        else:
            st.sidebar.warning("Please enter a Firebase UID")

# Fetch modules if we have a Firebase UID and loading is triggered
current_firebase_uid = firebase_uid_from_url or st.session_state.firebase_uid

if current_firebase_uid and st.session_state.loading and not st.session_state.modules_fetched:
    try:
        response = requests.get(
            f"{API}/engagement/modules",
            params={"firebase_uid": current_firebase_uid},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            st.session_state.modules = data.get("modules", [])
            st.session_state.terms = data.get("terms", [])  # New: term-grouped modules
            st.session_state.p_id = data.get("p_id")
            st.session_state.firebase_uid = current_firebase_uid
            st.session_state.loading = False
            st.session_state.error = None
            st.session_state.modules_fetched = True
            
            # Initialize term selection state
            if "selected_term_id" not in st.session_state:
                st.session_state.selected_term_id = None
            if "selected_module_idx" not in st.session_state:
                st.session_state.selected_module_idx = None
            
            # Auto-select first term and show overall first
            if st.session_state.terms and len(st.session_state.terms) > 0:
                if st.session_state.selected_term_id is None:
                    st.session_state.selected_term_id = st.session_state.terms[0]["term_id"]
                # When first loading, show overall for the selected term (not first module)
                if st.session_state.selected_module_idx is None:
                    st.session_state.selected_module_idx = -1
            
            if len(st.session_state.modules) > 0:
                terms_count = len(st.session_state.terms) if st.session_state.terms else 1
                st.sidebar.success(f"✅ Found {len(st.session_state.modules)} modules across {terms_count} term(s)")
            else:
                st.sidebar.info("ℹ️ No modules found for this user")
        elif response.status_code == 404:
            st.session_state.loading = False
            try:
                error_detail = response.json().get("detail", "User not found")
            except:
                error_detail = "User not found"
            st.session_state.error = f"User not found: {error_detail}"
            st.session_state.modules_fetched = True
            st.session_state.modules = []
        else:
            st.session_state.loading = False
            try:
                error_detail = response.json().get("detail", f"Status {response.status_code}")
            except:
                error_detail = f"Status {response.status_code}"
            st.session_state.error = error_detail
            st.session_state.modules_fetched = True
            st.session_state.modules = []
    except requests.exceptions.Timeout:
        st.session_state.loading = False
        st.session_state.error = "Request timed out"
        st.session_state.modules_fetched = True
        st.session_state.modules = []
    except requests.exceptions.RequestException as e:
        st.session_state.loading = False
        st.session_state.error = str(e)
        st.session_state.modules_fetched = True
        st.session_state.modules = []

# Sidebar - Terms and Modules List (after "Found X modules" message)
st.sidebar.markdown("---")

if st.session_state.terms and len(st.session_state.terms) > 0:
    st.sidebar.subheader("📅 Select Term")
    
    # Term selection buttons
    for term_data in st.session_state.terms:
        term_id = term_data["term_id"]
        term_name = term_data["term"] or "Unknown"
        academic_year = term_data["academic_year"] or "?"
        module_count = term_data["module_count"]
        
        is_term_selected = st.session_state.selected_term_id == term_id
        term_label = f"**{academic_year} - {term_name}**\n({module_count} modules)"
        
        if st.sidebar.button(
            term_label,
            key=f"term_btn_{term_id}",
            use_container_width=True,
            type="primary" if is_term_selected else "secondary"
        ):
            st.session_state.selected_term_id = term_id
            # When clicking a term, show overall first (not first module)
            st.session_state.selected_module_idx = -1
            st.rerun()
    
    # Show modules for selected term
    selected_term = next((t for t in st.session_state.terms if t["term_id"] == st.session_state.selected_term_id), None)
    if selected_term:
        st.sidebar.markdown("---")
        st.sidebar.subheader(f"📚 {selected_term['term'] or 'Unknown'} Modules")
        
        # Overall for this term
        is_overall_selected = st.session_state.selected_module_idx == -1 and st.session_state.selected_term_id == selected_term["term_id"]
        if st.sidebar.button(
            f"🌟 **Overall**\n*(Term: {selected_term['term']})*",
            key=f"overall_term_{selected_term['term_id']}",
            use_container_width=True,
            type="primary" if is_overall_selected else "secondary"
        ):
            st.session_state.selected_module_idx = -1
            st.session_state.selected_term_id = selected_term["term_id"]
            st.rerun()
        
        st.sidebar.markdown("---")
        
        # Modules for this term
        for module in selected_term["modules"]:
            module_id = module.get("module_instance_id", "Unknown")
            # Find index in flat modules list
            module_idx = next((i for i, m in enumerate(st.session_state.modules) if m["module_instance_id"] == module_id), None)
            
            if module_idx is not None:
                is_selected = st.session_state.selected_module_idx == module_idx
                module_label = f"**{module_id}**"
                
                if st.sidebar.button(
                    module_label,
                    key=f"module_btn_{module_idx}",
                    use_container_width=True,
                    type="primary" if is_selected else "secondary"
                ):
                    st.session_state.selected_module_idx = module_idx
                    st.session_state.selected_term_id = selected_term["term_id"]
                    st.rerun()
elif st.session_state.modules and len(st.session_state.modules) > 0:
    # Fallback: if terms not available, show old format
    st.sidebar.subheader("📚 Your Modules")
    
    is_overall_selected = st.session_state.selected_module_idx == -1
    if st.sidebar.button(
        "🌟 **Overall Analytics**\n*(All Modules Combined)*",
        key="module_btn_overall",
        use_container_width=True,
        type="primary" if is_overall_selected else "secondary"
    ):
        st.session_state.selected_module_idx = -1
        st.rerun()
    
    st.sidebar.markdown("---")
    
    for idx, module in enumerate(st.session_state.modules):
        module_id = module.get("module_instance_id", f"Unknown_{idx}")
        is_selected = st.session_state.selected_module_idx == idx
        
        if st.sidebar.button(
            f"**{module_id}**",
            key=f"module_btn_{idx}",
            use_container_width=True,
            type="primary" if is_selected else "secondary"
        ):
            st.session_state.selected_module_idx = idx
            st.rerun()
else:
    st.sidebar.info("No modules available")

# Main content
st.title("🧠 Imperium Analytics")
st.caption("First aid for consistency — Track your learning progress")

# Show loading state
if st.session_state.loading:
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 60px 20px;">
        <style>
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
            .spinner {
                border: 5px solid #e5e7eb;
                border-top: 5px solid #3b82f6;
                border-radius: 50%;
                width: 70px;
                height: 70px;
                animation: spin 1s linear infinite;
                margin: 0 auto 24px;
            }
            .pulse-text {
                animation: pulse 2s ease-in-out infinite;
            }
        </style>
        <div class="spinner"></div>
        <h3 style="color: #374151; margin-top: 24px; margin-bottom: 8px;">Loading your modules...</h3>
        <p class="pulse-text" style="color: #6b7280; font-size: 1rem;">Fetching personalized analytics from the database</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Show error state
if st.session_state.error:
    st.error(f"⚠️ Error: {st.session_state.error}")
    if "404" in str(st.session_state.error) or "not found" in str(st.session_state.error).lower():
        st.info("💡 Make sure you're logged in and your account is synced with the database. Try logging out and back in.")
    st.markdown("---")
    if st.button("🔄 Retry", key="retry_btn"):
        st.session_state.loading = True
        st.session_state.error = None
        st.session_state.modules_fetched = False
        st.rerun()
    st.stop()

# Show content when modules are loaded
if st.session_state.modules and len(st.session_state.modules) > 0:
    # Handle "Overall" selection
    if st.session_state.selected_module_idx == -1:
        # Determine if filtering by term
        selected_term = None
        if st.session_state.terms and st.session_state.selected_term_id:
            selected_term = next((t for t in st.session_state.terms if t["term_id"] == st.session_state.selected_term_id), None)
        
        # Build analytics key and API params
        if selected_term:
            analytics_key = f"overall_{selected_term['term_id']}_{st.session_state.firebase_uid}"
            api_params = {
                "firebase_uid": current_firebase_uid,
                "term": str(selected_term["term"]),  # Ensure it's a string
                "academic_year": int(selected_term["academic_year"]) if selected_term["academic_year"] else None  # Ensure it's an int
            }
            loading_msg = f"📊 Loading overall analytics for {selected_term['academic_year']} - {selected_term['term']}..."
        else:
            analytics_key = f"overall_all_{st.session_state.firebase_uid}"
            api_params = {"firebase_uid": current_firebase_uid}
            loading_msg = "📊 Loading overall analytics across all modules..."
        
        # Always fetch fresh data when term changes (don't use cache for term-specific)
        # Check if we need to refresh
        should_refresh = analytics_key not in st.session_state.module_analytics
        if "last_overall_term" not in st.session_state:
            st.session_state.last_overall_term = None
        
        # Refresh if term changed
        if selected_term and st.session_state.last_overall_term != selected_term['term_id']:
            should_refresh = True
            st.session_state.last_overall_term = selected_term['term_id']
        
        if should_refresh and current_firebase_uid:
            with st.spinner(loading_msg):
                try:
                    response = requests.get(
                        f"{API}/engagement/analytics/overall",
                        params=api_params,
                        timeout=15
                    )
                    if response.status_code == 200:
                        analytics_data = response.json()
                        st.session_state.module_analytics[analytics_key] = analytics_data
                    else:
                        st.error(f"⚠️ Could not load overall analytics: {response.status_code}")
                        st.session_state.module_analytics[analytics_key] = None
                except Exception as e:
                    st.error(f"⚠️ Error fetching overall analytics: {str(e)}")
                    st.session_state.module_analytics[analytics_key] = None
        
        analytics = st.session_state.module_analytics.get(analytics_key) if analytics_key in st.session_state.module_analytics else None
        
        # Display overall analytics
        if analytics:
            video_data = analytics.get("video_activity", {})
            lms_data = analytics.get("lms_activity", {})
            
            if selected_term:
                st.header(f"🌟 {selected_term['academic_year']} {selected_term['term']}")
                st.info(f"📊 Aggregated across {analytics.get('total_modules', 0)} modules • {analytics.get('modules_with_activity', 0)} with activity")
            else:
                st.header("🌟 All Modules Combined")
                st.info(f"📊 Aggregated across {analytics.get('total_modules', 0)} modules • {analytics.get('modules_with_activity', 0)} with activity")
            
            # Overall metrics
            metric_col1, metric_col2, metric_col3, metric_col4, metric_col5 = st.columns(5)
            
            with metric_col1:
                st.metric("Video Views", f"{video_data.get('total_views', 0):,}", 
                         delta=f"{video_data.get('unique_videos', 0)} unique")
            with metric_col2:
                total_hours = video_data.get("total_minutes", 0) / 60
                st.metric("Video Time", f"{total_hours:.1f} hours", 
                         delta=f"{video_data.get('videos_completed', 0)} completed")
            with metric_col3:
                st.metric("LMS Sessions", f"{lms_data.get('total_sessions', 0):,}", 
                         delta=f"{lms_data.get('active_days', 0)} active days")
            with metric_col4:
                st.metric("Interactions", f"{lms_data.get('total_interactions', 0):,}", 
                         delta=f"{lms_data.get('avg_interactions_per_session', 0):.1f}/session")
            with metric_col5:
                grade_estimator = calculate_grade_estimator(analytics)
                if grade_estimator is not None:
                    st.metric("🤖 Grade Estimator", f"{grade_estimator:.1f}%", help="AI-generated estimate")
                else:
                    st.metric("🤖 Grade Estimator", "N/A", help="Need activity data")
            
            st.markdown("---")
            
            # Weekly Breakdown with week-over-week comparisons
            st.subheader("📈 Weekly Progress")
            
            video_weekly = video_data.get("views_by_week", [])
            lms_weekly = lms_data.get("interactions_by_week", [])
            cohort_weekly_data = analytics.get("cohort_comparison", {}).get("by_week", [])
            
            if video_weekly or lms_weekly:
                # Create weekly breakdown table with WoW comparisons
                weekly_data = []
                for week_num in range(1, 17):  # Weeks 1-16
                    week_video = next((w for w in video_weekly if int(w.get("week", 0)) == week_num), None)
                    week_lms = next((w for w in lms_weekly if int(w.get("week", 0)) == week_num), None)
                    week_cohort = next((w for w in cohort_weekly_data if abs(w.get("week", 0) - week_num) < 0.5), None)
                    
                    # Get previous week data for comparison
                    prev_week_video = next((w for w in video_weekly if int(w.get("week", 0)) == week_num - 1), None)
                    prev_week_lms = next((w for w in lms_weekly if int(w.get("week", 0)) == week_num - 1), None)
                    
                    # Calculate week-over-week changes
                    video_views = week_video.get("views", 0) if week_video else 0
                    video_minutes = week_video.get("minutes", 0) if week_video else 0
                    prev_views = prev_week_video.get("views", 0) if prev_week_video else 0
                    prev_minutes = prev_week_video.get("minutes", 0) if prev_week_video else 0
                    
                    views_change = ((video_views - prev_views) / prev_views * 100) if prev_views > 0 else 0
                    minutes_change = ((video_minutes - prev_minutes) / prev_minutes * 100) if prev_minutes > 0 else 0
                    
                    lms_sessions = week_lms.get("sessions", 0) if week_lms else 0
                    lms_interactions = week_lms.get("interactions", 0) if week_lms else 0
                    prev_sessions = prev_week_lms.get("sessions", 0) if prev_week_lms else 0
                    prev_interactions = prev_week_lms.get("interactions", 0) if prev_week_lms else 0
                    
                    sessions_change = ((lms_sessions - prev_sessions) / prev_sessions * 100) if prev_sessions > 0 else 0
                    interactions_change = ((lms_interactions - prev_interactions) / prev_interactions * 100) if prev_interactions > 0 else 0
                    
                    cohort_avg = week_cohort.get("cohort_avg_interactions", 0) if week_cohort else None
                    cohort_size = week_cohort.get("cohort_size", 0) if week_cohort else None
                    
                    weekly_data.append({
                        "Week": week_num,
                        "Video Views": video_views,
                        "Views Change": f"{views_change:+.1f}%" if prev_views > 0 else "—",
                        "Video Minutes": f"{video_minutes:.1f}",
                        "Minutes Change": f"{minutes_change:+.1f}%" if prev_minutes > 0 else "—",
                        "LMS Sessions": lms_sessions,
                        "Sessions Change": f"{sessions_change:+.1f}%" if prev_sessions > 0 else "—",
                        "LMS Interactions": lms_interactions,
                        "Interactions Change": f"{interactions_change:+.1f}%" if prev_interactions > 0 else "—",
                        "Cohort Avg": f"{cohort_avg:.1f}" if cohort_avg is not None else "—",
                        "Cohort Size": cohort_size if cohort_size else "—"
                    })
                
                # Display as table
                weekly_df = pd.DataFrame(weekly_data)
                st.dataframe(weekly_df, use_container_width=True, hide_index=True)
                
                # Charts
                chart_col1, chart_col2 = st.columns(2)
                
                with chart_col1:
                    st.write("**📹 Video Activity Over Time**")
                    if video_weekly:
                        video_df = pd.DataFrame(video_weekly)
                        video_df["week"] = video_df["week"].astype(int)
                        st.line_chart(video_df.set_index("week"), height=400, use_container_width=True)
                    else:
                        st.info("No video activity data")
                
                with chart_col2:
                    st.write("**💻 LMS Activity Over Time**")
                    if lms_weekly:
                        # Show both sessions and interactions in one chart
                        lms_chart_data = []
                        for w in lms_weekly:
                            lms_chart_data.append({
                                "Week": int(w.get("week", 0)),
                                "Sessions": w.get("sessions", 0),
                                "Interactions": w.get("interactions", 0)
                            })
                        lms_chart_df = pd.DataFrame(lms_chart_data)
                        st.line_chart(lms_chart_df.set_index("Week"), height=400, use_container_width=True)
                        st.caption(f"{len(lms_weekly)} weeks of LMS activity | Total: {lms_data.get('total_sessions', 0):,} sessions, {lms_data.get('total_interactions', 0):,} interactions")
                    else:
                        st.info("No LMS activity data")
                
                # Cohort comparison chart
                if cohort_weekly_data:
                    st.write("**👥 You vs Cohort Average**")
                    cohort_chart_data = []
                    for w in cohort_weekly_data:
                        cohort_chart_data.append({
                            "Week": int(w.get("week", 0)),
                            "Your Interactions": w.get("user_interactions", 0),
                            "Cohort Average": w.get("cohort_avg_interactions", 0)
                        })
                    cohort_chart_df = pd.DataFrame(cohort_chart_data)
                    cohort_chart_df = cohort_chart_df.sort_values("Week")
                    st.line_chart(cohort_chart_df.set_index("Week"), height=350, use_container_width=True)
                    st.caption(f"Comparing your interactions with cohort average across {len(cohort_weekly_data)} weeks")
            else:
                st.info("No weekly data available for this period")
        
            st.stop()  # Don't continue to module-specific code
    
    # Ensure a module is selected (not overall)
    if st.session_state.selected_module_idx is None or st.session_state.selected_module_idx >= len(st.session_state.modules):
        st.session_state.selected_module_idx = 0
    
    selected_module = st.session_state.modules[st.session_state.selected_module_idx]
    module_id = selected_module.get("module_instance_id", "Unknown")
    module_level = selected_module.get("module_level", "N/A")
    term = selected_module.get("term", "N/A")
    academic_year = selected_module.get("academic_year_start", "N/A")
    department = selected_module.get("department_id", "N/A")
    status = selected_module.get("registration_status", "Unknown")
    
    # Fetch analytics for selected module if not already cached
    analytics_key = f"{module_id}_{st.session_state.firebase_uid}"
    if analytics_key not in st.session_state.module_analytics and current_firebase_uid:
        with st.spinner(f"📊 Loading analytics for {module_id}..."):
            try:
                response = requests.get(
                    f"{API}/engagement/analytics/{module_id}",
                    params={"firebase_uid": current_firebase_uid},
                    timeout=15
                )
                if response.status_code == 200:
                    st.session_state.module_analytics[analytics_key] = response.json()
                elif response.status_code == 403:
                    st.warning(f"⚠️ You are not enrolled in module {module_id}")
                    st.session_state.module_analytics[analytics_key] = None
                else:
                    st.error(f"⚠️ Could not load analytics: {response.status_code}")
                    st.session_state.module_analytics[analytics_key] = None
            except Exception as e:
                st.error(f"⚠️ Error fetching analytics: {str(e)}")
                st.session_state.module_analytics[analytics_key] = None
    
    analytics = st.session_state.module_analytics.get(analytics_key) if analytics_key in st.session_state.module_analytics else None
    
    # Display selected module info
    header_col1, header_col2 = st.columns([4, 1])
    with header_col1:
        st.header(f"📘 {module_id}")
    with header_col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button("📧 Email Summary", key=f"email_summary_{module_id}", use_container_width=True):
            st.session_state[f"show_email_{module_id}"] = not st.session_state.get(f"show_email_{module_id}", False)
    
    info_col1, info_col2, info_col3 = st.columns([2, 1, 1])
    with info_col1:
        st.caption(f"Term: {term} • Level: {module_level} • Department: {department}")
    with info_col2:
        status_emoji = "🟢" if status and "Registered" in str(status) else "🟡"
        st.metric("Status", f"{status_emoji} {status or 'Unknown'}")
    with info_col3:
        if analytics:
            grade_estimator = calculate_grade_estimator(analytics)
            if grade_estimator is not None:
                st.metric("🤖 Grade Estimator", f"{grade_estimator:.1f}%", help="AI-generated estimate based on your activity")
            else:
                st.metric("🤖 Grade Estimator", "N/A", help="Need activity data to calculate")
        else:
            st.caption("Loading...")
    
    # Email Summary Preview
    if st.session_state.get(f"show_email_{module_id}", False):
        with st.expander("📧 Email Summary Preview", expanded=True):
            email_text = generate_email_summary(module_id, term, module_level, analytics)
            st.text_area(
                "Email Preview",
                value=email_text,
                height=500,
                key=f"email_preview_{module_id}",
                label_visibility="collapsed"
            )
            st.caption("💡 This is a preview. Email functionality will be available soon!")
    
    st.markdown("---")
    
    # Main tab switcher: Engagement vs Tasks
    engagement_tab, tasks_tab = st.tabs(["📊 Engagement", "📋 Tasks"])
    
    # ========== ENGAGEMENT TAB ==========
    with engagement_tab:
        # Show overall module analytics (not week-specific for now)
        if analytics:
            video_data = analytics.get("video_activity", {})
            lms_data = analytics.get("lms_activity", {})
            cohort_data = analytics.get("cohort_comparison", {})
            
            # Check if there's any data at all
            has_video_data = video_data.get("total_views", 0) > 0
            has_lms_data = lms_data.get("total_sessions", 0) > 0
            has_any_data = has_video_data or has_lms_data
            
            if not has_any_data:
                # Show helpful message for no data
                st.info("""
                **📊 No Activity Data Yet**
                
                This module doesn't have any recorded activity yet. This could mean:
                - You haven't interacted with this module's videos or LMS resources yet
                - The module is newly enrolled and activity tracking hasn't started
                - This is a test account with no historical data
                
                Once you start viewing videos or interacting with LMS content, your analytics will appear here!
                """)
                st.markdown("---")
            
            # Key Metrics Row
            st.subheader("📊 Key Metrics")
            metric_col1, metric_col2, metric_col3, metric_col4, metric_col5 = st.columns(5)
            
            with metric_col1:
                st.metric("Video Views", f"{video_data.get('total_views', 0):,}", 
                         delta=f"{video_data.get('unique_videos', 0)} unique")
            with metric_col2:
                total_hours = video_data.get("total_minutes", 0) / 60
                st.metric("Video Time", f"{total_hours:.1f} hours", 
                         delta=f"{video_data.get('videos_completed', 0)} completed")
            with metric_col3:
                sessions = lms_data.get('total_sessions', 0)
                active_days = lms_data.get('active_days', 0)
                is_module_specific = lms_data.get('is_module_specific', True)
                delta_label = f"{active_days} active days"
                if not is_module_specific and sessions > 0:
                    delta_label += " (overall)"
                st.metric("LMS Sessions", f"{sessions:,}", delta=delta_label)
            with metric_col4:
                interactions = lms_data.get('total_interactions', 0)
                avg_per_session = lms_data.get('avg_interactions_per_session', 0)
                is_module_specific = lms_data.get('is_module_specific', True)
                delta_label = f"{avg_per_session:.1f}/session"
                if not is_module_specific and interactions > 0:
                    delta_label += " (overall)"
                st.metric("Interactions", f"{interactions:,}", delta=delta_label)
            with metric_col5:
                # Show cohort size instead of percentile
                cohort_size = cohort_data.get("overall", {}).get("cohort_size", 0)
                cohort_avg = cohort_data.get("overall", {}).get("cohort_avg_interactions", 0)
                if cohort_size > 0:
                    st.metric("Cohort", f"{cohort_size:,} students", 
                             delta=f"Avg: {cohort_avg:.1f} interactions/week")
                else:
                    st.metric("Cohort", "N/A", delta="No cohort data")
            
            st.markdown("---")
            
            # Charts Row - only show if there's data
            if has_any_data:
                chart_col1, chart_col2 = st.columns(2)
                
                with chart_col1:
                    st.write("**📹 Video Activity Over Time**")
                    video_weekly = video_data.get("views_by_week", [])
                    if video_weekly:
                        video_df = pd.DataFrame(video_weekly)
                        video_df["week"] = video_df["week"].astype(int)
                        video_chart_df = pd.DataFrame({
                            "Week": video_df["week"],
                            "Views": video_df["views"],
                            "Minutes": video_df["minutes"]
                        })
                        st.line_chart(video_chart_df.set_index("Week"), height=400, use_container_width=True)
                    else:
                        st.info("No video activity data available")
                    
                    st.write("**📚 Video Completion Rate**")
                    total_videos = video_data.get("unique_videos", 0)
                    completed_videos = video_data.get("videos_completed", 0)
                    if total_videos > 0:
                        completion_pct = (completed_videos / total_videos) * 100
                        completion_df = pd.DataFrame({
                            "Status": ["Completed (≥80%)", "In Progress", "Not Started"],
                            "Count": [
                                completed_videos,
                                video_data.get("total_views", 0) - completed_videos,
                                max(0, total_videos - video_data.get("total_views", 0))
                            ]
                        })
                        st.bar_chart(completion_df.set_index("Status"), height=200, use_container_width=True)
                        st.caption(f"{completion_pct:.1f}% completion rate")
                    else:
                        st.info("No videos in this module")
                
                with chart_col2:
                    st.write("**💻 LMS Interactions Over Time**")
                    lms_weekly = lms_data.get("interactions_by_week", [])
                    if lms_weekly:
                        lms_df = pd.DataFrame(lms_weekly)
                        lms_df["week"] = lms_df["week"].astype(int)
                        lms_chart_df = pd.DataFrame({
                            "Week": lms_df["week"],
                            "Sessions": lms_df["sessions"],
                            "Interactions": lms_df["interactions"]
                        })
                        st.line_chart(lms_chart_df.set_index("Week"), height=400, use_container_width=True)
                    else:
                        st.info("No LMS interaction data available")
                    
                    st.write("**📊 Cohort Comparison**")
                    cohort_weekly = cohort_data.get("by_week", [])
                    overall_cohort = cohort_data.get("overall", {})
                    
                    # Show overall cohort stats prominently
                    if overall_cohort.get("cohort_size", 0) > 0:
                        cohort_size = overall_cohort.get("cohort_size", 0)
                        cohort_avg = overall_cohort.get("cohort_avg_interactions", 0)
                        user_total = overall_cohort.get("user_total_interactions", 0)
                        
                        cohort_stats_col1, cohort_stats_col2, cohort_stats_col3 = st.columns(3)
                        with cohort_stats_col1:
                            st.metric("Cohort Size", f"{cohort_size:,}", help="Number of students in your cohort")
                        with cohort_stats_col2:
                            st.metric("Cohort Avg/Week", f"{cohort_avg:.1f}", help="Average interactions per week for cohort")
                        with cohort_stats_col3:
                            diff = user_total - (cohort_avg * len(cohort_weekly) if cohort_weekly else cohort_avg)
                            diff_pct = (diff / (cohort_avg * len(cohort_weekly)) * 100) if cohort_weekly and cohort_avg > 0 else 0
                            st.metric("Your Total", f"{user_total:,}", 
                                     delta=f"{'+' if diff >= 0 else ''}{diff:.0f} ({'+' if diff_pct >= 0 else ''}{diff_pct:.1f}%)")
                        st.markdown("---")
                    
                    if cohort_weekly and len(cohort_weekly) > 0:
                        # Build comparison DataFrame from cohort_weekly (which has user and cohort data together)
                        comparison_data = []
                        for week_data in cohort_weekly:
                            comparison_data.append({
                                "Week": int(week_data.get("week", 0)),
                                "Your Interactions": week_data.get("user_interactions", 0),
                                "Cohort Average": week_data.get("cohort_avg_interactions", 0)
                            })
                        
                        if comparison_data:
                            comparison_df = pd.DataFrame(comparison_data)
                            comparison_df = comparison_df.sort_values("Week")
                            st.line_chart(comparison_df.set_index("Week"), height=350, use_container_width=True)
                            st.caption(f"📊 Weekly comparison across {len(cohort_weekly)} weeks")
                        else:
                            st.info("No cohort comparison data available")
                    else:
                        if overall_cohort.get("cohort_size", 0) == 0:
                            st.info("Cohort comparison data not available for this module")
                        else:
                            st.info("No weekly cohort breakdown available (only overall stats shown above)")
            
            st.markdown("---")
            
            # Productivity Insights - only show if there's data
            if has_any_data:
                insight_col1, insight_col2 = st.columns(2)
                
                with insight_col1:
                    st.write("**💡 Productivity Insights**")
                    
                    # Video insights
                    if video_data.get("total_minutes", 0) > 0:
                        avg_per_view = video_data.get("avg_minutes_per_view", 0)
                        if avg_per_view > 20:
                            st.success(f"✅ Strong video engagement: averaging {avg_per_view:.1f} minutes per view")
                        elif avg_per_view > 10:
                            st.info(f"📹 Good video watching habits: {avg_per_view:.1f} minutes per view")
                        else:
                            st.warning(f"⚠️ Consider watching videos more thoroughly (currently {avg_per_view:.1f} min/view)")
                    else:
                        st.info("💡 Start watching module videos to see insights here")
                    
                    # LMS insights
                    if lms_data.get("active_days", 0) > 0:
                        sessions_per_day = lms_data.get("avg_sessions_per_day", 0)
                        if sessions_per_day > 2:
                            st.success(f"✅ Consistent LMS usage: {sessions_per_day:.1f} sessions per active day")
                        elif sessions_per_day > 1:
                            st.info(f"💻 Regular LMS activity: {sessions_per_day:.1f} sessions per active day")
                        else:
                            st.warning(f"⚠️ Could increase LMS engagement frequency")
                    else:
                        st.info("💡 Start using LMS resources to see insights here")
                
                with insight_col2:
                    st.write("**🤖 Grade Estimator**")
                    
                    grade_estimator = calculate_grade_estimator(analytics)
                    
                    # Grade estimator breakdown
                    if grade_estimator is not None:
                        st.metric("AI Grade Estimator", f"{grade_estimator:.1f}/100", help="Based on video and LMS activity")
                        if grade_estimator >= 80:
                            st.success("🎯 Excellent progress level!")
                        elif grade_estimator >= 60:
                            st.info("👍 Good progress, keep it up!")
                        else:
                            st.warning("💪 Room for improvement")
                    else:
                        st.metric("AI Grade Estimator", "N/A", help="Need activity data to calculate")
                        st.info("📊 Start engaging with course content to get your grade estimator")
            
            # Activity Timeline
            st.markdown("---")
            st.write("**📅 Activity Timeline**")
            timeline_col1, timeline_col2 = st.columns(2)
            
            with timeline_col1:
                if video_data.get("first_view_date"):
                    st.write(f"**First Video View:** {video_data.get('first_view_date')}")
                if video_data.get("last_view_date"):
                    st.write(f"**Latest Video View:** {video_data.get('last_view_date')}")
            
            with timeline_col2:
                if lms_data.get("first_active_date"):
                    st.write(f"**First LMS Activity:** {lms_data.get('first_active_date')}")
                if lms_data.get("last_active_date"):
                    st.write(f"**Latest LMS Activity:** {lms_data.get('last_active_date')}")
        else:
            # Fallback message if no analytics
            st.info("📊 Analytics are being loaded or not available for this module")
        
        st.markdown("---")
        
        # Week tabs within Engagement tab
        num_weeks = 16
        week_tabs = st.tabs([f"Week {i}" for i in range(1, num_weeks + 1)])
        
        # Prepare analytics data for week tabs (if available)
        if analytics:
            video_data_weekly = analytics.get("video_activity", {}).get("views_by_week", [])
            lms_weekly = analytics.get("lms_activity", {}).get("interactions_by_week", [])
            cohort_weekly = analytics.get("cohort_comparison", {}).get("by_week", [])
        else:
            video_data_weekly = []
            lms_weekly = []
            cohort_weekly = []
        
        # Display content for each week tab
        for week_idx, week_tab in enumerate(week_tabs, start=1):
            with week_tab:
                st.header(f"📅 Week {week_idx} Analytics")
                st.caption(f"Module: {module_id} | Term: {term}")
                
                if analytics:
                    # Find data for this specific week
                    week_video = next((w for w in video_data_weekly if int(w.get("week", 0)) == week_idx), None)
                    week_lms = next((w for w in lms_weekly if int(w.get("week", 0)) == week_idx), None)
                    week_cohort = next((w for w in cohort_weekly if abs(w.get("week", 0) - week_idx) < 0.5), None)
                    
                    # Week-specific metrics
                    metrics_row = st.columns(5)
                    with metrics_row[0]:
                        if week_video:
                            st.metric("Video Views", f"{week_video.get('views', 0)}")
                        else:
                            st.metric("Video Views", "0")
                    with metrics_row[1]:
                        if week_lms:
                            st.metric("LMS Sessions", f"{week_lms.get('sessions', 0)}")
                        else:
                            st.metric("LMS Sessions", "0")
                    with metrics_row[2]:
                        if week_lms:
                            st.metric("LMS Interactions", f"{week_lms.get('interactions', 0)}")
                        else:
                            st.metric("LMS Interactions", "0")
                    with metrics_row[3]:
                        if week_lms and week_cohort:
                            user_interactions = week_lms.get("interactions", 0)
                            cohort_avg = week_cohort.get("cohort_avg_interactions", 0)
                            diff = user_interactions - cohort_avg
                            st.metric("vs Cohort Avg", f"{user_interactions}", 
                                     delta=f"{'+' if diff >= 0 else ''}{diff:.1f}")
                        else:
                            st.metric("vs Cohort Avg", "N/A")
                    with metrics_row[4]:
                        if week_cohort:
                            cohort_size = week_cohort.get("cohort_size", 0)
                            st.metric("Cohort", f"{cohort_size} students")
                        else:
                            st.metric("Cohort", "N/A")
                else:
                    st.info("📊 Week-specific analytics will be available once module data is loaded")
    
    # ========== TASKS TAB ==========
    with tasks_tab:
        # Load LMS data
        try:
            lms_dim_df = load_lms_item_dim()
            avg_interactions_df = load_avg_interactions()
            data_loaded = not lms_dim_df.empty and not avg_interactions_df.empty
            if not data_loaded:
                st.warning("⚠️ LMS data files not found or empty. Some features may not be available.")
        except Exception as e:
            st.error(f"⚠️ Error loading LMS data: {str(e)}")
            lms_dim_df = pd.DataFrame()
            avg_interactions_df = pd.DataFrame()
            data_loaded = False
        
        st.header(f"📋 LMS Tasks - {module_id}")
        st.caption(f"Module: {module_id} | Term: {term}")
        
        if not data_loaded:
            st.error("❌ Cannot load LMS tasks data. Please ensure CSV files are available in the models/ directory.")
        else:
            # Get LMS items for this module
            module_items_df = get_module_lms_items(module_id, lms_dim_df, avg_interactions_df)
            
            if not module_items_df.empty:
                # Summary metrics
                total_items = len(module_items_df)
                total_interactions = module_items_df["Avg Interactions"].sum()
                avg_interactions = module_items_df["Avg Interactions"].mean()
                items_with_interactions = len(module_items_df[module_items_df["Avg Interactions"] > 0])
                
                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                with metric_col1:
                    st.metric("Total Tasks", f"{total_items:,}")
                with metric_col2:
                    st.metric("Tasks with Interactions", f"{items_with_interactions:,}")
                with metric_col3:
                    st.metric("Total Avg Interactions", f"{total_interactions:.1f}")
                with metric_col4:
                    st.metric("Avg per Task", f"{avg_interactions:.2f}")
                
                st.markdown("---")
                
                # Top 5 Most and Least Interacted Items
                chart_col1, chart_col2 = st.columns(2)
                
                with chart_col1:
                    st.subheader("🔥 Top 5 Most Interacted Tasks")
                    top_5_most = module_items_df.nlargest(5, "Avg Interactions")
                    if not top_5_most.empty and top_5_most["Avg Interactions"].sum() > 0:
                        # Create chart data
                        chart_data = top_5_most[["Item ID", "Avg Interactions"]].copy()
                        chart_data["Display Label"] = chart_data["Item ID"].astype(str).apply(
                            lambda x: f"ID: {x[:12]}..." if len(x) > 12 else f"ID: {x}"
                        )
                        chart_data_for_chart = chart_data.set_index("Display Label")[["Avg Interactions"]]
                        st.bar_chart(chart_data_for_chart, height=300, use_container_width=True)
                        
                        # Display detailed table
                        display_top_5 = top_5_most[["Item ID", "Type", "Group", "Avg Interactions"]].copy()
                        display_top_5["Avg Interactions"] = display_top_5["Avg Interactions"].apply(lambda x: f"{x:.2f}")
                        st.dataframe(display_top_5, use_container_width=True, hide_index=True)
                        st.caption(f"Total interactions across top 5: {top_5_most['Avg Interactions'].sum():.2f}")
                    else:
                        st.info("No interaction data available for top items")
                
                with chart_col2:
                    st.subheader("❄️ Top 5 Least Interacted Tasks")
                    # Filter items with some interaction (not zero) for "least"
                    items_with_data = module_items_df[module_items_df["Avg Interactions"] > 0]
                    if len(items_with_data) >= 5:
                        top_5_least = items_with_data.nsmallest(5, "Avg Interactions")
                    elif len(items_with_data) > 0:
                        top_5_least = items_with_data.nsmallest(len(items_with_data), "Avg Interactions")
                    else:
                        # If no items have interactions, show items with 0
                        top_5_least = module_items_df.nsmallest(min(5, len(module_items_df)), "Avg Interactions")
                    
                    if not top_5_least.empty:
                        # Create chart data
                        chart_data = top_5_least[["Item ID", "Avg Interactions"]].copy()
                        chart_data["Display Label"] = chart_data["Item ID"].astype(str).apply(
                            lambda x: f"ID: {x[:12]}..." if len(x) > 12 else f"ID: {x}"
                        )
                        chart_data_for_chart = chart_data.set_index("Display Label")[["Avg Interactions"]]
                        st.bar_chart(chart_data_for_chart, height=300, use_container_width=True)
                        
                        # Display detailed table
                        display_top_5 = top_5_least[["Item ID", "Type", "Group", "Avg Interactions"]].copy()
                        display_top_5["Avg Interactions"] = display_top_5["Avg Interactions"].apply(lambda x: f"{x:.2f}")
                        st.dataframe(display_top_5, use_container_width=True, hide_index=True)
                        total_least = top_5_least["Avg Interactions"].sum()
                        st.caption(f"Total interactions across bottom 5: {total_least:.2f}")
                    else:
                        st.info("No interaction data available for least interacted items")
                
                st.markdown("---")
                
                # Breakdown by Type
                st.subheader("📊 Breakdown by Type")
                type_col1, type_col2 = st.columns(2)
                
                with type_col1:
                    type_counts = module_items_df.groupby("Type").agg({
                        "Item ID": "count",
                        "Avg Interactions": ["sum", "mean"]
                    })
                    type_counts.columns = ["Count", "Total Interactions", "Avg per Item"]
                    type_counts = type_counts.sort_values("Count", ascending=False)
                    # Format the numbers
                    type_counts["Total Interactions"] = type_counts["Total Interactions"].apply(lambda x: f"{x:.2f}")
                    type_counts["Avg per Item"] = type_counts["Avg per Item"].apply(lambda x: f"{x:.2f}")
                    st.dataframe(type_counts, use_container_width=True)
                
                with type_col2:
                    type_chart = module_items_df.groupby("Type")["Avg Interactions"].sum().sort_values(ascending=False)
                    if not type_chart.empty:
                        st.bar_chart(type_chart, height=300, use_container_width=True)
                        st.caption(f"{len(type_chart)} different types of tasks")
                    else:
                        st.info("No type data available")
                
                st.markdown("---")
                
                # Breakdown by Group
                st.subheader("📊 Breakdown by Group")
                group_col1, group_col2 = st.columns(2)
                
                with group_col1:
                    group_counts = module_items_df.groupby("Group").agg({
                        "Item ID": "count",
                        "Avg Interactions": ["sum", "mean"]
                    })
                    group_counts.columns = ["Count", "Total Interactions", "Avg per Item"]
                    group_counts = group_counts.sort_values("Count", ascending=False)
                    # Format the numbers
                    group_counts["Total Interactions"] = group_counts["Total Interactions"].apply(lambda x: f"{x:.2f}")
                    group_counts["Avg per Item"] = group_counts["Avg per Item"].apply(lambda x: f"{x:.2f}")
                    st.dataframe(group_counts, use_container_width=True)
                
                with group_col2:
                    group_chart = module_items_df.groupby("Group")["Avg Interactions"].sum().sort_values(ascending=False)
                    if not group_chart.empty:
                        st.bar_chart(group_chart, height=300, use_container_width=True)
                        st.caption(f"{len(group_chart)} different groups of tasks")
                    else:
                        st.info("No group data available")
                
                st.markdown("---")
                
                # Full Tasks Table
                st.subheader("📋 All Tasks")
                st.caption(f"Complete list of {len(module_items_df)} LMS items for this module")
                
                # Add sorting options
                sort_by = st.selectbox(
                    "Sort by",
                    ["Avg Interactions (High to Low)", "Avg Interactions (Low to High)", "Type", "Group", "Item ID"],
                    key="tasks_sort"
                )
                
                display_df = module_items_df.copy()
                if sort_by == "Avg Interactions (High to Low)":
                    display_df = display_df.sort_values("Avg Interactions", ascending=False)
                elif sort_by == "Avg Interactions (Low to High)":
                    display_df = display_df.sort_values("Avg Interactions", ascending=True)
                elif sort_by == "Type":
                    display_df = display_df.sort_values(["Type", "Avg Interactions"], ascending=[True, False])
                elif sort_by == "Group":
                    display_df = display_df.sort_values(["Group", "Avg Interactions"], ascending=[True, False])
                else:
                    display_df = display_df.sort_values("Item ID")
                
                # Format the Avg Interactions column for display
                display_df_formatted = display_df.copy()
                display_df_formatted["Avg Interactions"] = display_df_formatted["Avg Interactions"].apply(lambda x: f"{x:.2f}")
                
                st.dataframe(
                    display_df_formatted,
                    use_container_width=True,
                    hide_index=True,
                    height=400
                )
            else:
                st.info("📭 No LMS tasks found for this module. Tasks will appear here once they are added to the module.")

elif not current_firebase_uid:
    st.info("👆 Enter your Firebase UID in the sidebar to view your module analytics")
    st.markdown("---")
    st.subheader("📚 Sample Module View")
    st.write("Once you fetch your modules, you'll see personalized analytics for each module below.")
else:
    st.info("ℹ️ No modules found for your account. If you just signed up, modules may be assigned shortly.")

# Footer with API status
st.sidebar.markdown("---")
st.sidebar.markdown("**API Status**")
try:
    health_response = requests.get(f"{API}/health", timeout=2)
    if health_response.status_code == 200:
        health_data = health_response.json()
        db_status = health_data.get("database", "unknown")
        if db_status == "connected":
            st.sidebar.success("🟢 API Connected")
        else:
            st.sidebar.warning(f"🟡 Database: {db_status}")
    else:
        st.sidebar.error("🔴 API Error")
except:
    st.sidebar.error("🔴 API Unavailable")

# Show current Firebase UID in sidebar if available
if st.session_state.firebase_uid:
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Current Session**")
    uid_display = st.session_state.firebase_uid[:30] + "..." if len(st.session_state.firebase_uid) > 30 else st.session_state.firebase_uid
    st.sidebar.caption(f"Firebase UID: `{uid_display}`")
    if st.session_state.p_id:
        st.sidebar.caption(f"p_id: `{st.session_state.p_id}`")

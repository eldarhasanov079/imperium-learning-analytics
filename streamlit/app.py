import streamlit as st
import pandas as pd
import requests
import os
import time

API = os.getenv("API_URL", "http://localhost:8000/api")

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
                engagement = analytics.get("engagement_score", 0)
                st.metric("Engagement Score", f"{engagement:.1f}%")
            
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
    
    # Display selected module info above week tabs
    st.header(f"📘 {module_id}")
    info_col1, info_col2, info_col3 = st.columns([2, 1, 1])
    with info_col1:
        st.caption(f"Term: {term} • Level: {module_level} • Department: {department}")
    with info_col2:
        status_emoji = "🟢" if status and "Registered" in str(status) else "🟡"
        st.metric("Status", f"{status_emoji} {status or 'Unknown'}")
    with info_col3:
        if analytics:
            st.metric("Engagement", f"{analytics.get('engagement_score', 0):.1f}%")
        else:
            st.caption("Loading...")
    
    st.markdown("---")
    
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
                st.write("**📈 Engagement Breakdown**")
                
                engagement_score = analytics.get("engagement_score", 0)
                
                # Engagement score breakdown
                st.metric("Overall Engagement", f"{engagement_score:.1f}/100")
                if engagement_score >= 80:
                    st.success("🎯 Excellent engagement level!")
                elif engagement_score >= 60:
                    st.info("👍 Good engagement, keep it up!")
                elif engagement_score > 0:
                    st.warning("💪 Room for improvement")
                else:
                    st.info("📊 Start engaging with course content to build your engagement score")
        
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
        # Fallback to week tabs if no analytics
        st.info("📊 Analytics are being loaded or not available for this module")
        st.markdown("---")
        
    # Create week tabs horizontally (Week 1, Week 2, ... Week 16)
    num_weeks = 16
    week_tabs = st.tabs([f"Week {i}" for i in range(1, num_weeks + 1)])
    
    # Prepare analytics data for week tabs (if available)
    if analytics:
        video_data = analytics.get("video_activity", {})
        lms_data = analytics.get("lms_activity", {})
        cohort_data = analytics.get("cohort_comparison", {})
        video_weekly = video_data.get("views_by_week", [])
        lms_weekly = lms_data.get("interactions_by_week", [])
        cohort_weekly = cohort_data.get("by_week", [])
    else:
        video_weekly = []
        lms_weekly = []
        cohort_weekly = []
    
    # Display content for each week tab (with real data if available)
    for week_idx, week_tab in enumerate(week_tabs, start=1):
        with week_tab:
            # Week header
            st.header(f"📅 Week {week_idx} Analytics")
            st.caption(f"Module: {module_id} | Term: {term}")
            
            if analytics:
                # Find data for this specific week (data already prepared above)
                week_video = next((w for w in video_weekly if int(w.get("week", 0)) == week_idx), None)
                week_lms = next((w for w in lms_weekly if int(w.get("week", 0)) == week_idx), None)
                week_cohort = next((w for w in cohort_weekly if abs(w.get("week", 0) - week_idx) < 0.5), None)  # Match term_week (may be float)
                
                # Get previous week data for week-over-week comparison
                prev_week_video = next((w for w in video_weekly if int(w.get("week", 0)) == week_idx - 1), None)
                prev_week_lms = next((w for w in lms_weekly if int(w.get("week", 0)) == week_idx - 1), None)
                
                # Calculate week-over-week changes
                video_views = week_video.get("views", 0) if week_video else 0
                video_minutes = week_video.get("minutes", 0) if week_video else 0
                prev_views = prev_week_video.get("views", 0) if prev_week_video else 0
                prev_minutes = prev_week_video.get("minutes", 0) if prev_week_video else 0
                
                views_change = ((video_views - prev_views) / prev_views * 100) if prev_views > 0 else None
                minutes_change = ((video_minutes - prev_minutes) / prev_minutes * 100) if prev_minutes > 0 else None
                
                lms_sessions = week_lms.get("sessions", 0) if week_lms else 0
                lms_interactions = week_lms.get("interactions", 0) if week_lms else 0
                prev_sessions = prev_week_lms.get("sessions", 0) if prev_week_lms else 0
                prev_interactions = prev_week_lms.get("interactions", 0) if prev_week_lms else 0
                
                sessions_change = ((lms_sessions - prev_sessions) / prev_sessions * 100) if prev_sessions > 0 else None
                interactions_change = ((lms_interactions - prev_interactions) / prev_interactions * 100) if prev_interactions > 0 else None
                
                # Week-specific metrics with WoW comparisons
                metrics_row = st.columns(5)
                
                with metrics_row[0]:
                    if week_video:
                        delta_text = f"{views_change:+.1f}%" if views_change is not None else None
                        st.metric("Video Views", f"{video_views}", 
                                 delta=delta_text,
                                 help=f"{video_minutes:.1f} minutes watched")
                    else:
                        st.metric("Video Views", "0", delta="No activity")
                
                with metrics_row[1]:
                    if week_lms:
                        delta_text = f"{sessions_change:+.1f}%" if sessions_change is not None else None
                        st.metric("LMS Sessions", f"{lms_sessions}", 
                                 delta=delta_text,
                                 help=f"Active engagement sessions")
                    else:
                        st.metric("LMS Sessions", "0", delta="No activity")
                
                with metrics_row[2]:
                    if week_lms:
                        delta_text = f"{interactions_change:+.1f}%" if interactions_change is not None else None
                        st.metric("LMS Interactions", f"{lms_interactions}", 
                                 delta=delta_text,
                                 help=f"Total interactions this week")
                    else:
                        st.metric("LMS Interactions", "0", delta="No activity")
                
                with metrics_row[3]:
                    if week_lms and week_cohort:
                        user_interactions = week_lms.get("interactions", 0)
                        cohort_avg = week_cohort.get("cohort_avg_interactions", 0)
                        diff = user_interactions - cohort_avg
                        diff_pct = (diff / cohort_avg * 100) if cohort_avg > 0 else 0
                        st.metric("vs Cohort Avg", f"{user_interactions}", 
                                 delta=f"{'+' if diff >= 0 else ''}{diff:.1f} ({'+' if diff_pct >= 0 else ''}{diff_pct:.1f}%)",
                                 help=f"Cohort average: {cohort_avg:.1f}")
                    else:
                        st.metric("vs Cohort Avg", "N/A", delta="No cohort data")
                
                with metrics_row[4]:
                    if week_cohort:
                        cohort_size = week_cohort.get("cohort_size", 0)
                        cohort_avg = week_cohort.get("cohort_avg_interactions", 0)
                        st.metric("Cohort", f"{cohort_size} students", 
                                 delta=f"Avg: {cohort_avg:.1f} interactions",
                                 help=f"Cohort size and average")
                    else:
                        st.metric("Cohort", "N/A", delta="No data")
                
                st.markdown("---")
                
                # Week-by-week visualizations
                if week_lms or week_video:
                    st.write("**📈 Week {week_idx} Activity Breakdown**".format(week_idx=week_idx))
                    week_chart_col1, week_chart_col2 = st.columns(2)
                    
                    with week_chart_col1:
                        if week_video:
                            video_week_data = pd.DataFrame({
                                "Metric": ["Views", "Minutes Watched"],
                                "Value": [
                                    week_video.get("views", 0),
                                    week_video.get("minutes", 0)
                                ]
                            })
                            st.bar_chart(video_week_data.set_index("Metric"), height=300, use_container_width=True)
                            # Show week-over-week comparison
                            if prev_week_video:
                                if views_change is not None:
                                    change_emoji = "📈" if views_change > 0 else "📉" if views_change < 0 else "➡️"
                                    st.caption(f"📹 Video Activity | {change_emoji} Views: {views_change:+.1f}% | Minutes: {minutes_change:+.1f}%" if minutes_change is not None else f"📹 Video Activity | {change_emoji} Views: {views_change:+.1f}%")
                                else:
                                    st.caption(f"📹 Video Activity")
                            else:
                                st.caption(f"📹 Video Activity")
                        else:
                            st.info("No video activity this week")
                    
                    with week_chart_col2:
                        if week_lms:
                            # Show Sessions and Interactions as separate metrics
                            lms_week_data = pd.DataFrame({
                                "Metric": ["Sessions", "Interactions"],
                                "Value": [
                                    week_lms.get("sessions", 0),
                                    week_lms.get("interactions", 0)
                                ]
                            })
                            st.bar_chart(lms_week_data.set_index("Metric"), height=300, use_container_width=True)
                            # Show week-over-week comparison
                            if prev_week_lms:
                                if sessions_change is not None or interactions_change is not None:
                                    session_change_emoji = "📈" if (sessions_change and sessions_change > 0) else "📉" if (sessions_change and sessions_change < 0) else "➡️"
                                    interaction_change_emoji = "📈" if (interactions_change and interactions_change > 0) else "📉" if (interactions_change and interactions_change < 0) else "➡️"
                                    change_text = f"{session_change_emoji} Sessions: {sessions_change:+.1f}%" if sessions_change is not None else ""
                                    change_text += f" | {interaction_change_emoji} Interactions: {interactions_change:+.1f}%" if interactions_change is not None else ""
                                    st.caption(f"💻 LMS Activity | {change_text}")
                                else:
                                    st.caption(f"💻 LMS Activity")
                            else:
                                st.caption(f"💻 LMS Activity")
                        else:
                            st.info("No LMS activity this week")
                    
                    # Cohort comparison chart for this week
                    if week_lms and week_cohort:
                        st.markdown("---")
                        st.write("**👥 Week {week_idx} vs Cohort**".format(week_idx=week_idx))
                        comparison_week_data = pd.DataFrame({
                            "Metric": ["Your Interactions", "Cohort Average"],
                            "Value": [
                                week_lms.get("interactions", 0),
                                week_cohort.get("cohort_avg_interactions", 0)
                            ]
                        })
                        st.bar_chart(comparison_week_data.set_index("Metric"), height=300, use_container_width=True)
                        
                        user_val = week_lms.get("interactions", 0)
                        cohort_val = week_cohort.get("cohort_avg_interactions", 0)
                        cohort_size = week_cohort.get("cohort_size", 0)
                        if cohort_val > 0:
                            ratio_pct = (user_val / cohort_val) * 100
                            diff = user_val - cohort_val
                            st.caption(f"Your {user_val} interactions vs cohort average of {cohort_val:.1f} ({cohort_size} students) | {ratio_pct:.0f}% of average ({diff:+.0f})")
                        else:
                            st.caption(f"Your {user_val} interactions | Cohort size: {cohort_size} students")
                
                st.markdown("---")
                
                # Week insights
                insight_col1, insight_col2 = st.columns(2)
                
                with insight_col1:
                    st.write("**💡 Week Insights**")
                    if week_video or week_lms:
                        if week_video and week_video.get("views", 0) > 5:
                            st.success(f"✅ Active week: {week_video.get('views', 0)} video views")
                        elif week_lms and week_lms.get("sessions", 0) > 3:
                            st.success(f"✅ Active week: {week_lms.get('sessions', 0)} LMS sessions")
                        else:
                            st.info(f"📅 Week {week_idx}: Some activity recorded")
                    else:
                        st.warning(f"⚠️ Week {week_idx}: No recorded activity")
                
                with insight_col2:
                    st.write("**📊 Week {week_idx} Comparison**".format(week_idx=week_idx))
                    if week_lms and week_cohort:
                        user_val = week_lms.get("interactions", 0)
                        cohort_val = week_cohort.get("cohort_avg_interactions", 0)
                        cohort_size = week_cohort.get("cohort_size", 0)
                        
                        if cohort_val > 0 and cohort_size > 0:
                            ratio = (user_val / cohort_val) * 100
                            diff = user_val - cohort_val
                            if ratio >= 120:
                                st.success(f"🔥 {ratio:.0f}% of average ({diff:+.1f} interactions)")
                                st.caption(f"Above {cohort_size} student average")
                            elif ratio >= 80:
                                st.info(f"👍 {ratio:.0f}% of average ({diff:+.1f} interactions)")
                                st.caption(f"Near {cohort_size} student average")
                            else:
                                st.warning(f"💪 {ratio:.0f}% of average ({diff:+.1f} interactions)")
                                st.caption(f"Below {cohort_size} student average")
                        else:
                            st.info(f"Your activity: {user_val} interactions")
                    else:
                        if week_lms:
                            st.info(f"Your activity: {week_lms.get('interactions', 0)} interactions")
                        else:
                            st.info("No activity data for this week")
            else:
                st.info("📊 Week-specific analytics will be available once module data is loaded")
                st.markdown("---")
                # Placeholder insights
                st.write("**💡 Week Insights**")
                if week_idx <= 4:
                    st.info(f"**Early Term (Week {week_idx})**: Focus on establishing consistent study habits.")
                elif week_idx <= 8:
                    st.success(f"**Mid-Term (Week {week_idx})**: Good engagement levels maintained.")
                elif week_idx <= 12:
                    st.warning(f"**Assessment Period (Week {week_idx})**: Approaching assessments.")
                else:
                    st.error(f"**Late Term (Week {week_idx})**: Final push before exams!")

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

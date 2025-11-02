"""Engagement routes."""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel
import logging
from datetime import datetime, date

from app.deps import get_db
from app.models.user_db import User as UserDB

router = APIRouter(prefix="/engagement", tags=["engagement"])
logger = logging.getLogger(__name__)


def get_term_start_date(db: Session, p_id: str, term: str, academic_year: int) -> Optional[date]:
    """
    Find the first activity date (video or LMS) across ALL modules in a term.
    This becomes Week 1 Day 1 for that term.
    Returns None if no activity found.
    """
    query = text("""
        SELECT MIN(first_date) as term_start_date FROM (
            SELECT MIN(v.date) as first_date
            FROM la_dataset_video_activity_by_view_fact v
            JOIN la_dataset_video_dim vd ON v.video_id = vd.video_id
            JOIN la_dataset_module_instance_dim mi ON vd.module_instance_id = mi.module_instance_id
            WHERE v.p_id = :p_id AND mi.term = :term AND mi.academic_year_start = :academic_year
            UNION ALL
            SELECT MIN(l.date) as first_date
            FROM la_dataset_lms_item_activity_by_session_fact l
            JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
            JOIN la_dataset_module_instance_dim mi ON li.module_instance_id = mi.module_instance_id
            WHERE l.p_id = :p_id AND mi.term = :term AND mi.academic_year_start = :academic_year
        ) combined
    """)
    result = db.execute(query, {"p_id": p_id, "term": term, "academic_year": academic_year}).fetchone()
    return result[0] if result and result[0] else None


def calculate_term_week(activity_date: date, term_start_date: date) -> int:
    """
    Calculate term-relative week (1-14) based on days since term start.
    Week 1 = days 0-6, Week 2 = days 7-13, etc.
    Returns 0 if activity_date is before term_start, or >14 if beyond 14 weeks.
    """
    if activity_date < term_start_date:
        return 0
    days_diff = (activity_date - term_start_date).days
    term_week = (days_diff // 7) + 1
    # Cap at 14 weeks
    return min(term_week, 14) if term_week <= 14 else 0


class WeeklyEngagement(BaseModel):
    week: int
    engagement_score: Optional[float] = None
    percentile: float


class ModuleInfo(BaseModel):
    module_instance_id: str
    module_level: Optional[str] = None
    academic_year_start: Optional[int] = None
    term: Optional[str] = None
    department_id: Optional[str] = None
    registration_status: Optional[str] = None


class VideoActivity(BaseModel):
    total_views: int
    total_minutes: float
    avg_minutes_per_view: float
    unique_videos: int
    videos_completed: int  # videos watched >= 80% of length
    first_view_date: Optional[str] = None
    last_view_date: Optional[str] = None
    views_by_week: List[Dict[str, Any]] = []


class LMSActivity(BaseModel):
    total_interactions: int
    total_sessions: int
    active_days: int
    avg_interactions_per_session: float
    avg_sessions_per_day: float
    first_active_date: Optional[str] = None
    last_active_date: Optional[str] = None
    interactions_by_week: List[Dict[str, Any]] = []
    is_module_specific: bool = True  # False if using overall stats as fallback


class OverallAnalytics(BaseModel):
    """Overall analytics across all modules."""
    p_id: str
    video_activity: VideoActivity
    lms_activity: LMSActivity
    engagement_score: float
    total_modules: int
    modules_with_activity: int


class EngagementMetrics(BaseModel):
    p_id: str
    module_instance_id: str
    video_activity: VideoActivity
    lms_activity: LMSActivity
    engagement_score: float  # Composite score 0-100
    cohort_comparison: Dict[str, Any] = {}


@router.get("/modules")
async def get_user_modules(
    firebase_uid: str = Query(..., description="Firebase UID of the user"),
    db: Session = Depends(get_db)
):
    """
    Get all modules for a user based on their p_id (student_id), grouped by term.
    Returns modules organized by term for easier navigation.
    """
    logger.info(f"🔍 Fetching modules for Firebase UID: {firebase_uid[:20]}... (length: {len(firebase_uid)})")
    
    # Get user's p_id from their student_id
    # Try exact match first
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    
    # If not found, try to find by prefix (in case UID is truncated in URL)
    if not user and len(firebase_uid) >= 10:
        logger.warning(f"   ⚠️ Exact match failed, trying prefix match for: {firebase_uid[:20]}...")
        user = db.query(UserDB).filter(UserDB.firebase_uid.like(f"{firebase_uid}%")).first()
        if user:
            logger.info(f"   ✅ Found user by prefix match: {user.email} (full UID: {user.firebase_uid[:20]}...)")
            # Update the firebase_uid to use the full one
            firebase_uid = user.firebase_uid
    
    if not user:
        logger.error(f"   ❌ User not found for Firebase UID: {firebase_uid[:20]}...")
        # Try to help debug - show similar UIDs
        similar_users = db.query(UserDB).filter(
            UserDB.firebase_uid.like(f"{firebase_uid[:10]}%")
        ).limit(3).all()
        if similar_users:
            logger.info(f"   💡 Found {len(similar_users)} similar users:")
            for u in similar_users:
                logger.info(f"      - {u.email}: {u.firebase_uid}")
        raise HTTPException(status_code=404, detail=f"User not found for Firebase UID: {firebase_uid[:20]}...")
    
    logger.info(f"   ✅ User found: {user.email}")
    
    if not user.student_id:
        logger.warning(f"   ⚠️ User {user.email} does not have a student_id (p_id) assigned yet")
        # Return empty list if user doesn't have a p_id assigned yet
        return {
            "p_id": None,
            "modules": []
        }
    
    p_id = str(user.student_id).strip()  # Ensure it's a string and properly formatted
    logger.info(f"   📚 Fetching modules for p_id: {p_id}")
    
    try:
        # Query to get modules for this person
        # Join person_module_instance_fact with module_instance_dim to get module details
        # FIX: When using DISTINCT, all ORDER BY columns must be in SELECT list
        query = text("""
            SELECT DISTINCT
                pmi.module_instance_id,
                mi.module_level,
                mi.academic_year_start,
                mi.term,
                mi.department_id,
                pmi.module_registration_status
            FROM la_dataset_person_module_instance_fact pmi
            JOIN la_dataset_module_instance_dim mi 
                ON pmi.module_instance_id = mi.module_instance_id
            WHERE pmi.p_id = :p_id
            ORDER BY mi.academic_year_start DESC NULLS LAST, mi.term NULLS LAST, pmi.module_instance_id
        """)
        
        result = db.execute(query, {"p_id": p_id}).fetchall()
        
        modules = []
        terms_dict = {}
        enrolled_module_ids = set()
        
        for row in result:
            module_data = {
                "module_instance_id": row[0],
                "module_level": row[1],
                "academic_year_start": row[2],
                "term": row[3],
                "department_id": row[4],
                "registration_status": row[5],
                "is_enrolled": True
            }
            modules.append(module_data)
            enrolled_module_ids.add(row[0])
            
            # Group by term
            term_key = f"{row[2]}-{row[3]}" if row[2] and row[3] else "Unknown"
            if term_key not in terms_dict:
                terms_dict[term_key] = {
                    "term": row[3],
                    "academic_year": row[2],
                    "modules": []
                }
            terms_dict[term_key]["modules"].append(module_data)
        
        # Also include modules where user has LMS activity (even if not enrolled)
        # This ensures users can see their LMS data split by module
        # Get all modules with activity first, then filter in Python
        all_activity_query = text("""
            SELECT DISTINCT
                li.module_instance_id,
                mi.module_level,
                mi.academic_year_start,
                mi.term,
                mi.department_id,
                COUNT(*) as lms_sessions,
                SUM(l.interaction_count) as lms_interactions
            FROM la_dataset_lms_item_activity_by_session_fact l
            JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
            LEFT JOIN la_dataset_module_instance_dim mi ON li.module_instance_id = mi.module_instance_id
            WHERE l.p_id = :p_id
            GROUP BY li.module_instance_id, mi.module_level, mi.academic_year_start, mi.term, mi.department_id
            ORDER BY lms_interactions DESC
        """)
        all_activity_result = db.execute(all_activity_query, {"p_id": p_id}).fetchall()
        
        # Filter out enrolled modules
        activity_result = [row for row in all_activity_result if row[0] not in enrolled_module_ids]
        
        # Add activity modules to lists (modules with LMS/video activity but not enrolled)
        for row in activity_result:
            module_id = row[0]
            if module_id and module_id not in enrolled_module_ids:
                module_data = {
                    "module_instance_id": module_id,
                    "module_level": row[1],
                    "academic_year_start": row[2],
                    "term": row[3],
                    "department_id": row[4],
                    "registration_status": "Activity Only",
                    "is_enrolled": False
                }
                modules.append(module_data)
                
                # Group by term
                term_key = f"{row[2]}-{row[3]}" if row[2] and row[3] else "Unknown"
                if term_key not in terms_dict:
                    terms_dict[term_key] = {
                        "term": row[3],
                        "academic_year": row[2],
                        "modules": []
                    }
                terms_dict[term_key]["modules"].append(module_data)
        
        logger.info(f"   ✅ Found {len(modules)} modules ({len(enrolled_module_ids)} enrolled, {len(modules)-len(enrolled_module_ids)} with activity) across {len(terms_dict)} terms for p_id {p_id}")
        
        # Convert to list sorted by academic year and term
        terms_list = []
        for term_key in sorted(terms_dict.keys(), reverse=True):
            terms_list.append({
                "term_id": term_key,
                "term": terms_dict[term_key]["term"],
                "academic_year": terms_dict[term_key]["academic_year"],
                "modules": terms_dict[term_key]["modules"],
                "module_count": len(terms_dict[term_key]["modules"])
            })
        
        return {
            "p_id": p_id,
            "modules": modules,  # Keep flat list for backward compatibility
            "terms": terms_list  # New: grouped by term
        }
    except Exception as e:
        logger.error(f"   ❌ Error fetching modules: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch modules: {str(e)}")


@router.get("/analytics/overall")
async def get_overall_analytics(
    firebase_uid: str = Query(..., description="Firebase UID of the user"),
    term: Optional[str] = Query(None, description="Filter by term (e.g., '202310'). If not provided, aggregates across all terms."),
    academic_year: Optional[int] = Query(None, description="Filter by academic year (e.g., 2023). If not provided, aggregates across all years."),
    db: Session = Depends(get_db)
):
    """
    Get overall analytics aggregated across modules for the user.
    If term and academic_year are provided, aggregates only for that term.
    Otherwise, aggregates across all modules.
    Returns combined video and LMS activity, engagement scores, with weekly breakdowns.
    """
    logger.info(f"📊 Fetching overall analytics for user {firebase_uid[:20]}... (term={term}, year={academic_year})")
    
    # Get user's p_id
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    if not user and len(firebase_uid) >= 10:
        user = db.query(UserDB).filter(UserDB.firebase_uid.like(f"{firebase_uid}%")).first()
        if user:
            firebase_uid = user.firebase_uid
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.student_id:
        raise HTTPException(status_code=400, detail="User does not have a p_id assigned yet")
    
    p_id = str(user.student_id).strip()
    
    try:
        # Build term filter for queries if provided
        # CRITICAL: Filter by module's term directly, not by enrollment status
        # This ensures we count ALL activity in modules for that term (enrolled OR activity-only)
        term_filter = ""
        term_params = {}
        if term and academic_year:
            # Filter by modules in this term directly from module_instance_dim
            # This includes both enrolled modules AND activity-only modules
            term_filter = """
                AND vd.module_instance_id IN (
                    SELECT module_instance_id 
                    FROM la_dataset_module_instance_dim
                    WHERE term = :term AND academic_year_start = :academic_year
                )
            """
            term_params = {"term": term, "academic_year": academic_year}
        
        # Get overall video activity (filtered by term if provided)
        overall_video_query = text(f"""
            SELECT 
                COUNT(DISTINCT v.video_id) as unique_videos,
                COUNT(*) as total_views,
                COALESCE(SUM(v.total_minutes_delivered), 0) as total_minutes,
                COALESCE(AVG(v.total_minutes_delivered), 0) as avg_minutes_per_view,
                MIN(v.date) as first_view_date,
                MAX(v.date) as last_view_date,
                COUNT(CASE WHEN v.total_minutes_delivered >= vd.video_length_minutes * 0.8 THEN 1 END) as videos_completed
            FROM la_dataset_video_activity_by_view_fact v
            JOIN la_dataset_video_dim vd ON v.video_id = vd.video_id
            WHERE v.p_id = :p_id
            {term_filter}
        """)
        video_params = {"p_id": p_id, **term_params}
        video_result = db.execute(overall_video_query, video_params).fetchone()
        
        # Get overall video views by week (with term filter if provided)
        overall_video_weekly = text(f"""
            SELECT 
                c.week_number,
                COUNT(*) as views_count,
                SUM(v.total_minutes_delivered) as minutes_watched
            FROM la_dataset_video_activity_by_view_fact v
            JOIN la_dataset_video_dim vd ON v.video_id = vd.video_id
            JOIN la_dataset_calendar_dim c ON v.date = c.date
            WHERE v.p_id = :p_id
            {term_filter}
            GROUP BY c.week_number
            ORDER BY c.week_number
        """)
        video_weekly = db.execute(overall_video_weekly, video_params).fetchall()
        
        video_activity = VideoActivity(
            total_views=video_result[1] or 0,
            total_minutes=float(video_result[2] or 0),
            avg_minutes_per_view=float(video_result[3] or 0),
            unique_videos=video_result[0] or 0,
            videos_completed=video_result[6] or 0,
            first_view_date=str(video_result[4]) if video_result[4] else None,
            last_view_date=str(video_result[5]) if video_result[5] else None,
            views_by_week=[
                {"week": int(row[0]), "views": row[1], "minutes": float(row[2] or 0)}
                for row in video_weekly
            ]
        )
        
        # Build LMS term filter
        # CRITICAL: Filter by module's term directly, not by enrollment status
        # This ensures we count ALL LMS activity in modules for that term (enrolled OR activity-only)
        lms_term_filter = ""
        lms_term_params = {}
        if term and academic_year:
            lms_term_filter = """
                AND li.module_instance_id IN (
                    SELECT module_instance_id 
                    FROM la_dataset_module_instance_dim
                    WHERE term = :term AND academic_year_start = :academic_year
                )
            """
            lms_term_params = {"term": term, "academic_year": academic_year}
        
        # Get overall LMS activity (with term filter if provided)
        overall_lms_query = text(f"""
            SELECT 
                COUNT(DISTINCT l.date) as active_days,
                COUNT(*) as total_sessions,
                COALESCE(SUM(l.interaction_count), 0) as total_interactions,
                COALESCE(AVG(l.interaction_count), 0) as avg_interactions_per_session,
                MIN(l.date) as first_active_date,
                MAX(l.date) as last_active_date
            FROM la_dataset_lms_item_activity_by_session_fact l
            JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
            WHERE l.p_id = :p_id
            {lms_term_filter}
        """)
        lms_params = {"p_id": p_id, **lms_term_params}
        lms_result = db.execute(overall_lms_query, lms_params).fetchone()
        
        # Get overall LMS weekly breakdown (with term filter if provided)
        overall_lms_weekly = text(f"""
            SELECT 
                c.week_number,
                COUNT(*) as sessions_count,
                SUM(l.interaction_count) as interactions_count
            FROM la_dataset_lms_item_activity_by_session_fact l
            JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
            JOIN la_dataset_calendar_dim c ON l.date = c.date
            WHERE l.p_id = :p_id
            {lms_term_filter}
            GROUP BY c.week_number
            ORDER BY c.week_number
        """)
        lms_weekly = db.execute(overall_lms_weekly, lms_params).fetchall()
        
        active_days = lms_result[0] or 0
        total_sessions = lms_result[1] or 0
        avg_sessions_per_day = total_sessions / max(1, active_days) if active_days > 0 else 0
        
        lms_activity = LMSActivity(
            total_interactions=int(lms_result[2] or 0),
            total_sessions=total_sessions,
            active_days=active_days,
            avg_interactions_per_session=float(lms_result[3] or 0),
            avg_sessions_per_day=avg_sessions_per_day,
            first_active_date=str(lms_result[4]) if lms_result[4] else None,
            last_active_date=str(lms_result[5]) if lms_result[5] else None,
                interactions_by_week=[
                    {"week": int(row[0]), "sessions": row[1], "interactions": int(row[2] or 0)}
                    for row in lms_weekly
                ],
            is_module_specific=False
        )
        
        # Calculate overall engagement score
        total_videos_all_modules = db.execute(
            text("SELECT COUNT(DISTINCT video_id) FROM la_dataset_video_activity_by_view_fact WHERE p_id = :p_id"),
            {"p_id": p_id}
        ).fetchone()[0] or 1
        
        video_completion_pct = (video_activity.videos_completed / max(1, total_videos_all_modules)) * 100 if total_videos_all_modules > 0 else 0
        video_score = min(video_completion_pct, 100) * 0.3
        
        # LMS activity score
        if lms_activity.total_interactions > 0:
            if lms_activity.total_interactions >= 200:
                lms_base_score = 100 * 0.4
            elif lms_activity.total_interactions >= 100:
                lms_base_score = (70 + (lms_activity.total_interactions - 100) / 100 * 30) * 0.4
            else:
                lms_base_score = (lms_activity.total_interactions / 50 * 50) * 0.4
        else:
            lms_base_score = 0
        
        # Engagement score
        engagement_score = video_score + lms_base_score
        
        # Get module counts
        total_modules = db.execute(
            text("SELECT COUNT(DISTINCT module_instance_id) FROM la_dataset_person_module_instance_fact WHERE p_id = :p_id"),
            {"p_id": p_id}
        ).fetchone()[0] or 0
        
        modules_with_video = db.execute(
            text("""
                SELECT COUNT(DISTINCT vd.module_instance_id)
                FROM la_dataset_video_activity_by_view_fact v
                JOIN la_dataset_video_dim vd ON v.video_id = vd.video_id
                WHERE v.p_id = :p_id
            """),
            {"p_id": p_id}
        ).fetchone()[0] or 0
        
        modules_with_lms = db.execute(
            text("""
                SELECT COUNT(DISTINCT li.module_instance_id)
                FROM la_dataset_lms_item_activity_by_session_fact l
                JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
                WHERE l.p_id = :p_id
            """),
            {"p_id": p_id}
        ).fetchone()[0] or 0
        
        # Calculate modules_with_activity - if filtering by term, calculate for that term only
        if term and academic_year:
            # Count modules with activity in this specific term
            modules_with_video_term = db.execute(
                text("""
                    SELECT COUNT(DISTINCT vd.module_instance_id)
                    FROM la_dataset_video_activity_by_view_fact v
                    JOIN la_dataset_video_dim vd ON v.video_id = vd.video_id
                    JOIN la_dataset_module_instance_dim mi ON vd.module_instance_id = mi.module_instance_id
                    WHERE v.p_id = :p_id AND mi.term = :term AND mi.academic_year_start = :academic_year
                """),
                {"p_id": p_id, "term": term, "academic_year": academic_year}
            ).fetchone()[0] or 0
            
            modules_with_lms_term = db.execute(
                text("""
                    SELECT COUNT(DISTINCT li.module_instance_id)
                    FROM la_dataset_lms_item_activity_by_session_fact l
                    JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
                    JOIN la_dataset_module_instance_dim mi ON li.module_instance_id = mi.module_instance_id
                    WHERE l.p_id = :p_id AND mi.term = :term AND mi.academic_year_start = :academic_year
                """),
                {"p_id": p_id, "term": term, "academic_year": academic_year}
            ).fetchone()[0] or 0
            
            modules_with_activity = max(modules_with_video_term, modules_with_lms_term)
        else:
            modules_with_activity = max(modules_with_video, modules_with_lms)
        
        # Get term info if filtering
        term_module_count = total_modules
        if term and academic_year:
            # Count ALL modules in this term (enrolled OR activity)
            term_module_count = db.execute(
                text("""
                    SELECT COUNT(DISTINCT module_id) FROM (
                        SELECT DISTINCT mi.module_instance_id as module_id
                        FROM la_dataset_module_instance_dim mi
                        JOIN la_dataset_person_module_instance_fact pmi ON mi.module_instance_id = pmi.module_instance_id
                        WHERE pmi.p_id = :p_id AND mi.term = :term AND mi.academic_year_start = :academic_year
                        UNION
                        SELECT DISTINCT mi.module_instance_id as module_id
                        FROM la_dataset_module_instance_dim mi
                        JOIN la_dataset_lms_item_dim li ON mi.module_instance_id = li.module_instance_id
                        JOIN la_dataset_lms_item_activity_by_session_fact l ON li.lms_item_id = l.lms_item_id
                        WHERE l.p_id = :p_id AND mi.term = :term AND mi.academic_year_start = :academic_year
                    ) combined
                """),
                {"p_id": p_id, "term": term, "academic_year": academic_year}
            ).fetchone()[0] or 0
        
        logger.info(f"   ✅ Overall analytics computed: engagement={engagement_score:.1f}, sessions={total_sessions}, interactions={lms_activity.total_interactions}")
        
        result = OverallAnalytics(
            p_id=p_id,
            video_activity=video_activity,
            lms_activity=lms_activity,
            engagement_score=round(engagement_score, 1),
            total_modules=term_module_count if (term and academic_year) else total_modules,
            modules_with_activity=modules_with_activity
        )
        
        # Add term info to response if filtering by term
        if term and academic_year:
            result_dict = result.model_dump()
            result_dict["term_info"] = {
                "term": term,
                "academic_year": academic_year,
                "module_count": term_module_count
            }
            return result_dict
        
        return result
        
    except Exception as e:
        logger.error(f"   ❌ Error computing overall analytics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to compute overall analytics: {str(e)}")


@router.get("/analytics/{module_instance_id}")
async def get_module_analytics(
    module_instance_id: str,
    firebase_uid: str = Query(..., description="Firebase UID of the user"),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive analytics for a specific module for the logged-in user.
    Returns video activity, LMS interactions, engagement scores, and cohort comparisons.
    """
    logger.info(f"📊 Fetching analytics for module {module_instance_id}, user {firebase_uid[:20]}...")
    
    # Get user's p_id
    user = db.query(UserDB).filter(UserDB.firebase_uid == firebase_uid).first()
    if not user and len(firebase_uid) >= 10:
        user = db.query(UserDB).filter(UserDB.firebase_uid.like(f"{firebase_uid}%")).first()
        if user:
            firebase_uid = user.firebase_uid
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.student_id:
        raise HTTPException(status_code=400, detail="User does not have a p_id assigned yet")
    
    p_id = str(user.student_id).strip()
    
    try:
        # Check if user is enrolled OR has activity in this module
        enrollment_check = text("""
            SELECT COUNT(*) 
            FROM la_dataset_person_module_instance_fact 
            WHERE p_id = :p_id AND module_instance_id = :module_id
        """)
        enrolled = db.execute(enrollment_check, {"p_id": p_id, "module_id": module_instance_id}).fetchone()
        
        # Also check if user has any activity in this module (even if not enrolled)
        activity_check = text("""
            SELECT COUNT(*)
            FROM la_dataset_lms_item_activity_by_session_fact l
            JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
            WHERE l.p_id = :p_id AND li.module_instance_id = :module_id
        """)
        has_activity = db.execute(activity_check, {"p_id": p_id, "module_id": module_instance_id}).fetchone()
        
        # Check video activity too
        video_activity_check = text("""
            SELECT COUNT(*)
            FROM la_dataset_video_activity_by_view_fact v
            JOIN la_dataset_video_dim vd ON v.video_id = vd.video_id
            WHERE v.p_id = :p_id AND vd.module_instance_id = :module_id
        """)
        has_video_activity = db.execute(video_activity_check, {"p_id": p_id, "module_id": module_instance_id}).fetchone()
        
        # Allow access if enrolled OR has activity
        if (not enrolled or enrolled[0] == 0) and (not has_activity or has_activity[0] == 0) and (not has_video_activity or has_video_activity[0] == 0):
            logger.warning(f"   ⚠️ User {p_id} has no enrollment or activity in module {module_instance_id}")
            raise HTTPException(status_code=403, detail="User is not enrolled in this module and has no recorded activity")
        
        # Get video activity
        video_query = text("""
            SELECT 
                COUNT(DISTINCT v.video_id) as unique_videos,
                COUNT(*) as total_views,
                COALESCE(SUM(v.total_minutes_delivered), 0) as total_minutes,
                COALESCE(AVG(v.total_minutes_delivered), 0) as avg_minutes_per_view,
                MIN(v.date) as first_view_date,
                MAX(v.date) as last_view_date,
                COUNT(CASE WHEN v.total_minutes_delivered >= vd.video_length_minutes * 0.8 THEN 1 END) as videos_completed
            FROM la_dataset_video_activity_by_view_fact v
            JOIN la_dataset_video_dim vd ON v.video_id = vd.video_id
            WHERE v.p_id = :p_id AND vd.module_instance_id = :module_id
        """)
        video_result = db.execute(video_query, {"p_id": p_id, "module_id": module_instance_id}).fetchone()
        
        # Get video views by week (using week_number from calendar)
        # Calculate term week by grouping by week_number within the module's term
        video_weekly_query = text("""
            SELECT 
                c.week_number,
                COUNT(*) as views_count,
                SUM(v.total_minutes_delivered) as minutes_watched
            FROM la_dataset_video_activity_by_view_fact v
            JOIN la_dataset_video_dim vd ON v.video_id = vd.video_id
            JOIN la_dataset_calendar_dim c ON v.date = c.date
            WHERE v.p_id = :p_id AND vd.module_instance_id = :module_id
            GROUP BY c.week_number
            ORDER BY c.week_number
        """)
        video_weekly = db.execute(video_weekly_query, {"p_id": p_id, "module_id": module_instance_id}).fetchall()
        
        video_activity = VideoActivity(
            total_views=video_result[1] or 0,
            total_minutes=float(video_result[2] or 0),
            avg_minutes_per_view=float(video_result[3] or 0),
            unique_videos=video_result[0] or 0,
            videos_completed=video_result[6] or 0,
            first_view_date=str(video_result[4]) if video_result[4] else None,
            last_view_date=str(video_result[5]) if video_result[5] else None,
            views_by_week=[
                {"week": int(row[0]), "views": row[1], "minutes": float(row[2] or 0)}
                for row in video_weekly
            ]
        )
        
        # Get LMS activity for this specific module
        lms_query = text("""
            SELECT 
                COUNT(DISTINCT l.date) as active_days,
                COUNT(*) as total_sessions,
                COALESCE(SUM(l.interaction_count), 0) as total_interactions,
                COALESCE(AVG(l.interaction_count), 0) as avg_interactions_per_session,
                MIN(l.date) as first_active_date,
                MAX(l.date) as last_active_date
            FROM la_dataset_lms_item_activity_by_session_fact l
            JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
            WHERE l.p_id = :p_id AND li.module_instance_id = :module_id
        """)
        lms_result = db.execute(lms_query, {"p_id": p_id, "module_id": module_instance_id}).fetchone()
        
        # Get LMS interactions by week for this module
        lms_weekly_query = text("""
            SELECT 
                c.week_number,
                COUNT(*) as sessions_count,
                SUM(l.interaction_count) as interactions_count
            FROM la_dataset_lms_item_activity_by_session_fact l
            JOIN la_dataset_lms_item_dim li ON l.lms_item_id = li.lms_item_id
            JOIN la_dataset_calendar_dim c ON l.date = c.date
            WHERE l.p_id = :p_id AND li.module_instance_id = :module_id
            GROUP BY c.week_number
            ORDER BY c.week_number
        """)
        lms_weekly = db.execute(lms_weekly_query, {"p_id": p_id, "module_id": module_instance_id}).fetchall()
        
        active_days = lms_result[0] or 0
        total_sessions = lms_result[1] or 0
        avg_sessions_per_day = total_sessions / max(1, active_days) if active_days > 0 else 0
        
        lms_activity = LMSActivity(
            total_interactions=int(lms_result[2] or 0),
            total_sessions=total_sessions,
            active_days=active_days,
            avg_interactions_per_session=float(lms_result[3] or 0),
            avg_sessions_per_day=avg_sessions_per_day,
            first_active_date=str(lms_result[4]) if lms_result[4] else None,
            last_active_date=str(lms_result[5]) if lms_result[5] else None,
                interactions_by_week=[
                    {"week": int(row[0]), "sessions": row[1], "interactions": int(row[2] or 0)}
                    for row in lms_weekly
                ],
            is_module_specific=True  # Always module-specific for module analytics
        )
        
        # Calculate engagement score (0-100)
        # Composite of: video completion (30%), LMS activity (40%), consistency (30%)
        total_videos_in_module = db.execute(
            text("SELECT COUNT(*) FROM la_dataset_video_dim WHERE module_instance_id = :module_id"),
            {"module_id": module_instance_id}
        ).fetchone()[0] or 1
        
        video_completion_pct = (video_activity.videos_completed / max(1, total_videos_in_module)) * 100 if total_videos_in_module > 0 else 0
        video_score = min(video_completion_pct, 100) * 0.3
        
        # LMS activity score based on interactions and sessions
        # More robust scaling: 50 interactions = 50%, 100 = 70%, 200+ = 100%
        if lms_activity.total_interactions > 0:
            if lms_activity.total_interactions >= 200:
                lms_base_score = 100 * 0.4
            elif lms_activity.total_interactions >= 100:
                lms_base_score = (70 + (lms_activity.total_interactions - 100) / 100 * 30) * 0.4
            else:
                lms_base_score = (lms_activity.total_interactions / 50 * 50) * 0.4
        else:
            lms_base_score = 0
        
        # Engagement score (no consistency component)
        engagement_score = video_score + lms_base_score
        
        # Get cohort averages for comparison - match by module and term week
        # Need to match user's weeks with cohort weeks for same module
        cohort_comparison = {
            "by_week": [],
            "overall": {
                "user_total_interactions": lms_activity.total_interactions,
                "user_total_sessions": lms_activity.total_sessions,
                "cohort_avg_interactions": 0,
                "cohort_avg_sessions": 0,
                "cohort_size": 0
            }
        }
        
        # Try to get cohort data for this specific module
        try:
            # Get module term and academic year to match cohort data
            module_info = db.execute(
                text("SELECT term, academic_year_start FROM la_dataset_module_instance_dim WHERE module_instance_id = :module_id"),
                {"module_id": module_instance_id}
            ).fetchone()
            
            if module_info:
                module_term = module_info[0]
                module_year = module_info[1]
                
                # Get cohort averages for this module/term combination from la_dataset_avg_interactions_per_module_term_week
                # This table has: module_instance_id, term, academic_year, term_week, avg_interaction_count, unique_students
                cohort_query = text("""
                    SELECT 
                        term_week,
                        avg_interaction_count,
                        unique_students
                    FROM la_dataset_avg_interactions_per_module_term_week
                    WHERE module_instance_id = :module_id
                      AND term = :term
                      AND academic_year = :year
                    ORDER BY term_week
                """)
                cohort_data = db.execute(cohort_query, {
                    "module_id": module_instance_id,
                    "term": module_term,
                    "year": module_year
                }).fetchall()
                
                if cohort_data:
                    # Calculate overall cohort averages
                    # avg_interaction_count is already the average per student for that week
                    # So we can just average across weeks to get overall average
                    avg_interactions_list = [float(row[1] or 0) for row in cohort_data if row[1] is not None]
                    cohort_sizes = [int(row[2] or 0) for row in cohort_data if row[2] is not None]
                    
                    if avg_interactions_list:
                        # Overall average is the mean of weekly averages
                        cohort_comparison["overall"]["cohort_avg_interactions"] = round(sum(avg_interactions_list) / len(avg_interactions_list), 1)
                    if cohort_sizes:
                        # Cohort size is the maximum unique_students across weeks
                        cohort_comparison["overall"]["cohort_size"] = max(cohort_sizes)
                    
                    # Map user weeks (from week_number) to cohort weeks (term_week) for comparison
                    user_weekly_dict = {w["week"]: w for w in lms_activity.interactions_by_week}
                    for row in cohort_data:
                        term_week = float(row[0] or 0)
                        # Try to match term_week to user's week_number (may need fuzzy matching)
                        user_week_data = None
                        # Try exact match first
                        if int(term_week) in user_weekly_dict:
                            user_week_data = user_weekly_dict[int(term_week)]
                        else:
                            # Try closest match (within 0.5 weeks)
                            for week_num, week_data in user_weekly_dict.items():
                                if abs(week_num - term_week) < 0.5:
                                    user_week_data = week_data
                                    break
                        
                        cohort_comparison["by_week"].append({
                            "week": term_week,
                            "user_interactions": user_week_data["interactions"] if user_week_data else 0,
                            "user_sessions": user_week_data["sessions"] if user_week_data else 0,
                            "cohort_avg_interactions": round(float(row[1] or 0), 1),
                            "cohort_size": int(row[2] or 0)
                        })
                    
                    logger.info(f"   ✅ Found cohort data: {len(cohort_data)} weeks, avg={cohort_comparison['overall']['cohort_avg_interactions']}, size={cohort_comparison['overall']['cohort_size']}")
                else:
                    logger.info(f"   ⚠️ No cohort data found for module {module_instance_id}, term {module_term}, year {module_year}")
                    # Try without year filter as fallback
                    fallback_query = text("""
                        SELECT 
                            term_week,
                            avg_interaction_count,
                            unique_students
                        FROM la_dataset_avg_interactions_per_module_term_week
                        WHERE module_instance_id = :module_id
                          AND term = :term
                        ORDER BY term_week
                        LIMIT 10
                    """)
                    fallback_data = db.execute(fallback_query, {
                        "module_id": module_instance_id,
                        "term": module_term
                    }).fetchall()
                    if fallback_data:
                        logger.info(f"   ✅ Found cohort data (without year filter): {len(fallback_data)} weeks")
                        # Process fallback data similarly
                        avg_interactions_list = [float(row[1] or 0) for row in fallback_data if row[1] is not None]
                        cohort_sizes = [int(row[2] or 0) for row in fallback_data if row[2] is not None]
                        if avg_interactions_list:
                            cohort_comparison["overall"]["cohort_avg_interactions"] = round(sum(avg_interactions_list) / len(avg_interactions_list), 1)
                        if cohort_sizes:
                            cohort_comparison["overall"]["cohort_size"] = max(cohort_sizes)
                        
                        user_weekly_dict = {w["week"]: w for w in lms_activity.interactions_by_week}
                        for row in fallback_data:
                            term_week = float(row[0] or 0)
                            user_week_data = None
                            if int(term_week) in user_weekly_dict:
                                user_week_data = user_weekly_dict[int(term_week)]
                            else:
                                for week_num, week_data in user_weekly_dict.items():
                                    if abs(week_num - term_week) < 0.5:
                                        user_week_data = week_data
                                        break
                            
                            cohort_comparison["by_week"].append({
                                "week": term_week,
                                "user_interactions": user_week_data["interactions"] if user_week_data else 0,
                                "user_sessions": user_week_data["sessions"] if user_week_data else 0,
                                "cohort_avg_interactions": round(float(row[1] or 0), 1),
                                "cohort_size": int(row[2] or 0)
                            })
        except Exception as e:
            logger.warning(f"   ⚠️ Could not fetch cohort data: {e}")
        
        metrics = EngagementMetrics(
            p_id=p_id,
            module_instance_id=module_instance_id,
            video_activity=video_activity,
            lms_activity=lms_activity,
            engagement_score=round(engagement_score, 1),
            cohort_comparison=cohort_comparison
        )
        
        logger.info(f"   ✅ Analytics computed: engagement={engagement_score:.1f}")
        return metrics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"   ❌ Error computing analytics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to compute analytics: {str(e)}")


@router.get("/weekly")
def get_weekly(module_id: Optional[str] = None, week: Optional[int] = None):
    """
    Get weekly engagement data.
    TODO: replace with real aggregation
    """
    # Placeholder response
    demo = WeeklyEngagement(
        week=week or 6,
        engagement_score=72.5,
        percentile=65.0
    )
    return [demo]

# User Database Schema

## Overview

This document describes the user table schema for StudyCoach, designed to integrate with Firebase Authentication and support learning analytics features.

## Table: `users`

### Core Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | INTEGER/SERIAL | PRIMARY KEY | Auto-incrementing unique identifier |
| `firebase_uid` | VARCHAR(128) | UNIQUE, NOT NULL | Firebase Authentication UID (primary link) |
| `email` | VARCHAR(255) | UNIQUE, NOT NULL | User's email address |
| `full_name` | VARCHAR(255) | NULLABLE | User's full name |
| `role` | VARCHAR(20) | NOT NULL, DEFAULT 'student' | User role: `student`, `educator`, `admin` |

### Learning Analytics Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `student_id` | VARCHAR(100) | NULLABLE, INDEXED | External student ID from learning management system |
| `module_ids` | TEXT[] / JSON | NULLABLE | Array of module IDs student is enrolled in |
| `cohort` | VARCHAR(100) | NULLABLE, INDEXED | Cohort/class identifier for grouping |

### Preferences & Settings

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `preferences` | JSONB / JSON | DEFAULT '{}' | User preferences (theme, notifications, etc.) |

### Metadata Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `is_active` | BOOLEAN | DEFAULT TRUE | Whether the account is active |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Account creation timestamp |
| `updated_at` | TIMESTAMP | DEFAULT NOW() | Last update timestamp |
| `last_login_at` | TIMESTAMP | NULLABLE | Last login timestamp |

## Relationships

### One-to-Many
- `users.id` → `engagement_metrics.student_id`
- `users.id` → `attendance.student_id`
- `users.id` → `nudges.student_id`

### Foreign Key Examples
```sql
-- Engagement metrics
ALTER TABLE engagement_metrics 
ADD CONSTRAINT fk_student 
FOREIGN KEY (student_id) REFERENCES users(student_id);

-- Attendance
ALTER TABLE attendance 
ADD CONSTRAINT fk_attendance_student 
FOREIGN KEY (student_id) REFERENCES users(student_id);
```

## Indexes

```sql
CREATE INDEX idx_users_firebase_uid ON users(firebase_uid);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_student_id ON users(student_id) WHERE student_id IS NOT NULL;
CREATE INDEX idx_users_cohort ON users(cohort) WHERE cohort IS NOT NULL;
CREATE INDEX idx_users_role ON users(role);
```

## Example Queries

### Get user by Firebase UID
```sql
SELECT * FROM users WHERE firebase_uid = ?;
```

### Get all students in a cohort
```sql
SELECT * FROM users 
WHERE role = 'student' AND cohort = ?;
```

### Get user with engagement stats
```sql
SELECT u.*, 
       COUNT(e.id) as total_engagements,
       AVG(e.engagement_score) as avg_engagement
FROM users u
LEFT JOIN engagement_metrics e ON u.student_id = e.student_id
WHERE u.firebase_uid = ?
GROUP BY u.id;
```

## Preferences JSON Schema

The `preferences` field stores user settings as JSON:

```json
{
  "theme": "light" | "dark",
  "notifications": {
    "email": true,
    "push": false,
    "nudges": true
  },
  "dashboard": {
    "default_view": "weekly",
    "show_trends": true
  },
  "coach_tone": "friendly" | "professional" | "supportive"
}
```

## Migration Strategy

### Initial Setup
1. Create `users` table with schema above
2. When user signs up via Firebase:
   - Create record in `users` table with `firebase_uid`
   - Set `email` from Firebase
   - Default `role` to `student`
3. Link existing engagement data to users via `student_id`

### Adding Fields Later
Common fields you might want to add:
- `profile_picture_url` - Profile image URL
- `timezone` - User's timezone
- `language` - Preferred language
- `onboarding_completed` - Boolean for onboarding flow
- `subscription_tier` - If you add paid features

## Recommended Additional Tables

Consider creating these related tables:

```sql
-- User sessions (optional, for tracking)
CREATE TABLE user_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    session_start TIMESTAMP DEFAULT NOW(),
    session_end TIMESTAMP,
    ip_address VARCHAR(45)
);

-- User preferences history (optional, for analytics)
CREATE TABLE preference_changes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    changed_field TEXT,
    old_value TEXT,
    new_value TEXT,
    changed_at TIMESTAMP DEFAULT NOW()
);
```

## Notes

1. **Firebase UID as Primary Link**: The `firebase_uid` is the bridge between Firebase Auth and your database
2. **Student ID**: Can be used to link with external learning management systems
3. **Cohort**: Useful for cohort-based analytics and comparisons
4. **Preferences**: Flexible JSON field allows easy extension without schema changes
5. **Soft Delete**: Use `is_active = false` instead of deleting records to preserve data


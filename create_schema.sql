-- Drop existing tables if they exist
DROP TABLE IF EXISTS la_dataset_lms_item_activity_by_session_fact CASCADE;
DROP TABLE IF EXISTS la_dataset_video_activity_by_view_fact CASCADE;
DROP TABLE IF EXISTS la_dataset_person_module_instance_outcome_fact CASCADE;
DROP TABLE IF EXISTS la_dataset_person_module_instance_fact CASCADE;
DROP TABLE IF EXISTS la_dataset_lms_item_dim CASCADE;
DROP TABLE IF EXISTS la_dataset_video_dim CASCADE;
DROP TABLE IF EXISTS la_dataset_module_instance_dim CASCADE;
DROP TABLE IF EXISTS la_dataset_person_dim CASCADE;
DROP TABLE IF EXISTS la_dataset_calendar_dim CASCADE;

-- Table: la_dataset_calendar_dim
CREATE TABLE la_dataset_calendar_dim (
    date DATE PRIMARY KEY,
    year INTEGER,
    month INTEGER,
    day INTEGER,
    week_number INTEGER,
    academic_year VARCHAR(20),
    term VARCHAR(50),
    term_code VARCHAR(50)
);

-- Table: la_dataset_person_dim
CREATE TABLE la_dataset_person_dim (
    p_id VARCHAR(50) PRIMARY KEY
);

-- Table: la_dataset_module_instance_dim
CREATE TABLE la_dataset_module_instance_dim (
    module_instance_id VARCHAR(50) PRIMARY KEY,
    module_level VARCHAR(50),
    academic_year_start INTEGER,
    term VARCHAR(50),
    department_id VARCHAR(50)
);

-- Table: la_dataset_person_module_instance_fact
-- No foreign keys to avoid constraint violations
CREATE TABLE la_dataset_person_module_instance_fact (
    pmi_id VARCHAR(100) PRIMARY KEY,
    p_id VARCHAR(50),
    module_instance_id VARCHAR(50),
    module_registration_status VARCHAR(100)
);

-- Table: la_dataset_person_module_instance_outcome_fact
-- No foreign keys to avoid constraint violations
CREATE TABLE la_dataset_person_module_instance_outcome_fact (
    outcome_id VARCHAR(100) PRIMARY KEY,
    p_id VARCHAR(50),
    module_instance_id VARCHAR(50),
    mark VARCHAR(50),
    grade_mode VARCHAR(100)
);

-- Table: la_dataset_video_dim
-- No foreign keys to avoid constraint violations
CREATE TABLE la_dataset_video_dim (
    video_id VARCHAR(50) PRIMARY KEY,
    video_length_minutes DECIMAL(10, 2),
    module_instance_id VARCHAR(50)
);

-- Table: la_dataset_video_activity_by_view_fact
-- No foreign keys to avoid constraint violations
CREATE TABLE la_dataset_video_activity_by_view_fact (
    pvt_id VARCHAR(100) PRIMARY KEY,
    p_id VARCHAR(50),
    video_id VARCHAR(50),
    date DATE,
    timestamp TIMESTAMP,
    total_minutes_delivered DECIMAL(10, 2),
    viewing_type VARCHAR(200)
);

-- Table: la_dataset_lms_item_dim
-- No foreign keys to avoid constraint violations
CREATE TABLE la_dataset_lms_item_dim (
    lms_item_id VARCHAR(100) PRIMARY KEY,
    module_instance_id VARCHAR(50),
    type_label VARCHAR(200),
    group_label VARCHAR(200)
);

-- Table: la_dataset_lms_item_activity_by_session_fact
-- No foreign keys to avoid constraint violations
CREATE TABLE la_dataset_lms_item_activity_by_session_fact (
    pit_id VARCHAR(100) PRIMARY KEY,
    date DATE,
    p_id VARCHAR(50),
    lms_item_id VARCHAR(100),
    timestamp TIMESTAMP,
    login_id VARCHAR(100),
    interaction_count INTEGER,
    total_seconds_before_next_interaction DECIMAL(10, 2)
);

-- Create indexes for better query performance (optional but recommended)
CREATE INDEX idx_video_activity_date ON la_dataset_video_activity_by_view_fact(date);
CREATE INDEX idx_video_activity_p_id ON la_dataset_video_activity_by_view_fact(p_id);
CREATE INDEX idx_video_activity_video_id ON la_dataset_video_activity_by_view_fact(video_id);
CREATE INDEX idx_lms_activity_date ON la_dataset_lms_item_activity_by_session_fact(date);
CREATE INDEX idx_lms_activity_p_id ON la_dataset_lms_item_activity_by_session_fact(p_id);
CREATE INDEX idx_lms_activity_item_id ON la_dataset_lms_item_activity_by_session_fact(lms_item_id);
CREATE INDEX idx_pmi_fact_p_id ON la_dataset_person_module_instance_fact(p_id);
CREATE INDEX idx_pmi_fact_module_id ON la_dataset_person_module_instance_fact(module_instance_id);
CREATE INDEX idx_outcome_p_id ON la_dataset_person_module_instance_outcome_fact(p_id);
CREATE INDEX idx_outcome_module_id ON la_dataset_person_module_instance_outcome_fact(module_instance_id);

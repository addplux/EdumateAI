-- Learning App Database Schema for Supabase
-- Run this SQL in your Supabase SQL Editor to create all necessary tables

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR UNIQUE NOT NULL,
    username VARCHAR UNIQUE,
    full_name VARCHAR,
    avatar_url VARCHAR,
    is_active BOOLEAN DEFAULT true,
    is_premium BOOLEAN DEFAULT false,
    learning_goals TEXT, -- JSON string
    preferred_language VARCHAR DEFAULT 'en',
    timezone VARCHAR DEFAULT 'UTC',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    last_login TIMESTAMPTZ,
    -- Learning preferences
    difficulty_level VARCHAR DEFAULT 'beginner', -- beginner, intermediate, advanced
    learning_style VARCHAR DEFAULT 'visual', -- visual, auditory, kinesthetic, reading
    daily_goal_minutes INTEGER DEFAULT 30,
    streak_days INTEGER DEFAULT 0,
    total_study_time INTEGER DEFAULT 0 -- in minutes
);

-- Courses table
CREATE TABLE IF NOT EXISTS courses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR NOT NULL,
    description TEXT,
    instructor_id UUID REFERENCES users(id),
    category VARCHAR NOT NULL, -- math, science, language, etc.
    difficulty_level VARCHAR DEFAULT 'beginner',
    estimated_duration INTEGER DEFAULT 0, -- in minutes
    price DECIMAL DEFAULT 0.0,
    is_free BOOLEAN DEFAULT true,
    is_published BOOLEAN DEFAULT false,
    thumbnail_url VARCHAR,
    tags JSONB, -- Array of tags
    prerequisites JSONB, -- Array of course IDs
    learning_objectives JSONB, -- Array of objectives
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Lessons table
CREATE TABLE IF NOT EXISTS lessons (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    course_id UUID REFERENCES courses(id) ON DELETE CASCADE,
    title VARCHAR NOT NULL,
    description TEXT,
    content TEXT, -- Main lesson content
    video_url VARCHAR,
    audio_url VARCHAR,
    duration INTEGER DEFAULT 0, -- in minutes
    order_index INTEGER DEFAULT 0,
    lesson_type VARCHAR DEFAULT 'video', -- video, text, quiz, exercise
    is_published BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Quiz questions table
CREATE TABLE IF NOT EXISTS quiz_questions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    lesson_id UUID REFERENCES lessons(id) ON DELETE CASCADE,
    question_text TEXT NOT NULL,
    question_type VARCHAR DEFAULT 'multiple_choice', -- multiple_choice, true_false, fill_blank
    options JSONB, -- For multiple choice options
    correct_answer JSONB NOT NULL, -- Can be string or array
    explanation TEXT,
    points INTEGER DEFAULT 1,
    order_index INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enrollments table
CREATE TABLE IF NOT EXISTS enrollments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    course_id UUID REFERENCES courses(id) ON DELETE CASCADE,
    enrolled_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    is_completed BOOLEAN DEFAULT false,
    progress_percentage DECIMAL DEFAULT 0.0,
    last_accessed_at TIMESTAMPTZ,
    UNIQUE(user_id, course_id)
);

-- Lesson progress table
CREATE TABLE IF NOT EXISTS lesson_progress (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    lesson_id UUID REFERENCES lessons(id) ON DELETE CASCADE,
    enrollment_id UUID REFERENCES enrollments(id) ON DELETE CASCADE,
    started_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    is_completed BOOLEAN DEFAULT false,
    time_spent INTEGER DEFAULT 0, -- in seconds
    progress_percentage DECIMAL DEFAULT 0.0,
    last_position INTEGER DEFAULT 0, -- For video/audio content
    UNIQUE(user_id, lesson_id)
);

-- User answers table
CREATE TABLE IF NOT EXISTS user_answers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    question_id UUID REFERENCES quiz_questions(id) ON DELETE CASCADE,
    answer JSONB NOT NULL, -- User's answer
    is_correct BOOLEAN DEFAULT false,
    points_earned INTEGER DEFAULT 0,
    answered_at TIMESTAMPTZ DEFAULT NOW()
);

-- Study sessions table
CREATE TABLE IF NOT EXISTS study_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    course_id UUID REFERENCES courses(id) ON DELETE SET NULL,
    lesson_id UUID REFERENCES lessons(id) ON DELETE SET NULL,
    started_at TIMESTAMPTZ DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    duration_minutes INTEGER DEFAULT 0,
    session_type VARCHAR DEFAULT 'study', -- study, quiz, exercise, review
    notes JSONB -- User's session notes
);

-- Achievements table
CREATE TABLE IF NOT EXISTS achievements (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    achievement_type VARCHAR NOT NULL, -- streak, completion, score, etc.
    title VARCHAR NOT NULL,
    description VARCHAR,
    icon_url VARCHAR,
    points INTEGER DEFAULT 0,
    earned_at TIMESTAMPTZ DEFAULT NOW()
);

-- Chat sessions table
CREATE TABLE IF NOT EXISTS chat_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    course_id UUID REFERENCES courses(id) ON DELETE SET NULL,
    lesson_id UUID REFERENCES lessons(id) ON DELETE SET NULL,
    title VARCHAR,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Chat messages table
CREATE TABLE IF NOT EXISTS chat_messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES chat_sessions(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    message_type VARCHAR DEFAULT 'text', -- text, image, audio, file
    content TEXT NOT NULL,
    is_from_user BOOLEAN NOT NULL, -- True if from user, False if from AI
    message_metadata JSONB, -- Additional message metadata
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- AI responses table
CREATE TABLE IF NOT EXISTS ai_responses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_id UUID REFERENCES chat_sessions(id) ON DELETE SET NULL,
    prompt TEXT NOT NULL,
    response TEXT NOT NULL,
    model_used VARCHAR DEFAULT 'gpt-3.5-turbo',
    tokens_used JSONB, -- {prompt_tokens, completion_tokens, total_tokens}
    response_time_ms INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tutoring sessions table
CREATE TABLE IF NOT EXISTS tutoring_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    subject VARCHAR NOT NULL,
    topic VARCHAR,
    difficulty_level VARCHAR DEFAULT 'beginner',
    session_type VARCHAR DEFAULT 'general', -- general, homework_help, exam_prep, concept_explanation
    status VARCHAR DEFAULT 'active', -- active, completed, paused
    started_at TIMESTAMPTZ DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    duration_minutes INTEGER DEFAULT 0,
    notes TEXT,
    satisfaction_rating INTEGER -- 1-5 scale
);

-- Video progress table
CREATE TABLE IF NOT EXISTS video_progress (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    video_id VARCHAR NOT NULL, -- Video identifier (YouTube ID, URL, etc.)
    course_id UUID REFERENCES courses(id) ON DELETE SET NULL,
    lesson_id UUID REFERENCES lessons(id) ON DELETE SET NULL,
    watched_percentage DECIMAL DEFAULT 0.0,
    total_duration DECIMAL DEFAULT 0.0, -- Total video duration in seconds
    current_time DECIMAL DEFAULT 0.0, -- Current playback position in seconds
    is_completed BOOLEAN DEFAULT false,
    last_watched_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    watch_count INTEGER DEFAULT 1, -- Number of times video was watched
    UNIQUE(user_id, video_id, course_id)
);

-- User activities table (comprehensive activity tracking)
CREATE TABLE IF NOT EXISTS user_activities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    activity_type VARCHAR NOT NULL, -- video_watch, quiz_take, lesson_complete, course_enroll, tutor_chat, etc.
    activity_data JSONB, -- Additional activity metadata
    course_id UUID REFERENCES courses(id) ON DELETE SET NULL,
    lesson_id UUID REFERENCES lessons(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_courses_category ON courses(category);
CREATE INDEX IF NOT EXISTS idx_courses_difficulty ON courses(difficulty_level);
CREATE INDEX IF NOT EXISTS idx_lessons_course_id ON lessons(course_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_user_id ON enrollments(user_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_course_id ON enrollments(course_id);
CREATE INDEX IF NOT EXISTS idx_lesson_progress_user_id ON lesson_progress(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_user_id ON chat_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_messages_session_id ON chat_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_video_progress_user_id ON video_progress(user_id);
CREATE INDEX IF NOT EXISTS idx_video_progress_video_id ON video_progress(video_id);
CREATE INDEX IF NOT EXISTS idx_video_progress_course_id ON video_progress(course_id);
CREATE INDEX IF NOT EXISTS idx_user_activities_user_id ON user_activities(user_id);
CREATE INDEX IF NOT EXISTS idx_user_activities_type ON user_activities(activity_type);
CREATE INDEX IF NOT EXISTS idx_user_activities_created_at ON user_activities(created_at);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at triggers
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_courses_updated_at BEFORE UPDATE ON courses FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_lessons_updated_at BEFORE UPDATE ON lessons FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_chat_sessions_updated_at BEFORE UPDATE ON chat_sessions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data for testing
INSERT INTO courses (id, title, description, category, difficulty_level, is_published, estimated_duration) VALUES
('550e8400-e29b-41d4-a716-446655440001', 'Algebra Fundamentals', 'Master basic algebraic concepts, equations, and problem-solving', 'math', 'beginner', true, 180),
('550e8400-e29b-41d4-a716-446655440002', 'Chemistry Basics', 'Explore atoms, molecules, and chemical reactions', 'science', 'beginner', true, 240),
('550e8400-e29b-41d4-a716-446655440003', 'Geometry Essentials', 'Learn shapes, angles, and spatial relationships', 'math', 'intermediate', true, 210),
('550e8400-e29b-41d4-a716-446655440004', 'World Geography', 'Discover countries, capitals, and cultural diversity', 'social_studies', 'beginner', true, 300),
('550e8400-e29b-41d4-a716-446655440005', 'Advanced Calculus', 'Master derivatives, integrals, and advanced mathematical concepts', 'math', 'advanced', false, 480)
ON CONFLICT (id) DO NOTHING;

-- Insert sample lessons
INSERT INTO lessons (id, course_id, title, description, order_index, lesson_type, is_published, duration) VALUES
('660e8400-e29b-41d4-a716-446655440001', '550e8400-e29b-41d4-a716-446655440001', 'Introduction to Variables', 'Learn what variables are and how to use them', 1, 'video', true, 15),
('660e8400-e29b-41d4-a716-446655440002', '550e8400-e29b-41d4-a716-446655440001', 'Solving Linear Equations', 'Step-by-step guide to solving linear equations', 2, 'video', true, 20),
('660e8400-e29b-41d4-a716-446655440003', '550e8400-e29b-41d4-a716-446655440002', 'Atomic Structure', 'Understanding protons, neutrons, and electrons', 1, 'video', true, 18),
('660e8400-e29b-41d4-a716-446655440004', '550e8400-e29b-41d4-a716-446655440002', 'Chemical Bonding', 'How atoms bond to form molecules', 2, 'video', true, 22)
ON CONFLICT (id) DO NOTHING;

-- Success message
SELECT 'Learning App database schema created successfully! 🎉' as status;







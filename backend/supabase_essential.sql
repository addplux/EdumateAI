-- Essential Tables for Learning App - Quick Setup
-- Run this first to get the basic functionality working

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table (Essential for authentication and profile)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR UNIQUE NOT NULL,
    username VARCHAR UNIQUE,
    full_name VARCHAR,
    avatar_url VARCHAR,
    is_active BOOLEAN DEFAULT true,
    learning_goals TEXT,
    preferred_language VARCHAR DEFAULT 'en',
    difficulty_level VARCHAR DEFAULT 'beginner',
    learning_style VARCHAR DEFAULT 'visual',
    daily_goal_minutes INTEGER DEFAULT 30,
    streak_days INTEGER DEFAULT 0,
    total_study_time INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    last_login TIMESTAMPTZ
);

-- Courses table (Essential for the Learn tab)
CREATE TABLE IF NOT EXISTS courses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR NOT NULL,
    description TEXT,
    category VARCHAR NOT NULL,
    difficulty_level VARCHAR DEFAULT 'beginner',
    estimated_duration INTEGER DEFAULT 0,
    is_published BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Insert sample courses for immediate testing
INSERT INTO courses (id, title, description, category, difficulty_level, estimated_duration) VALUES
('550e8400-e29b-41d4-a716-446655440001', 'Algebra Fundamentals', 'Master basic algebraic concepts, equations, and problem-solving 🧮', 'math', 'beginner', 180),
('550e8400-e29b-41d4-a716-446655440002', 'Chemistry Basics', 'Explore atoms, molecules, and chemical reactions 🔬', 'science', 'beginner', 240),
('550e8400-e29b-41d4-a716-446655440003', 'Geometry Essentials', 'Learn shapes, angles, and spatial relationships 📏', 'math', 'intermediate', 210),
('550e8400-e29b-41d4-a716-446655440004', 'World Geography', 'Discover countries, capitals, and cultural diversity 🗺️', 'language', 'beginner', 300),
('550e8400-e29b-41d4-a716-446655440005', 'Physics Fundamentals', 'Understanding motion, forces, and energy ⚡', 'science', 'intermediate', 360)
ON CONFLICT (id) DO NOTHING;

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_courses_category ON courses(category);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at trigger to users table
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Success message
SELECT 'Essential tables created! You can now test user authentication and course listing. ✅' as message;







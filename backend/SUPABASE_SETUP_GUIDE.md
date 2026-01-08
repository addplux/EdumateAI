# Supabase Setup Guide

## 📝 Overview
This guide will help you connect your backend to Supabase for authentication and database functionality.

## 🚀 Step 1: Get Your Supabase Credentials

1. **Go to Supabase Dashboard**: https://supabase.com/dashboard
2. **Select your project** or create a new one
3. **Go to Project Settings** (gear icon in the sidebar)
4. **Click on "API"** in the settings menu

You'll find these credentials:
- **Project URL** (looks like: `https://xxxxxxxxxxxxx.supabase.co`)
- **Anon (public) key** (starts with `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`)
- **Service Role key** (starts with `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`) - **Keep this secret!**

## 🔐 Step 2: Update Your .env File

Open `backend/.env` and update these values:

```env
# Supabase Configuration
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_ANON_KEY=your_actual_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_actual_service_role_key_here
```

## 🗄️ Step 3: Set Up Database Tables

Your backend expects these tables in Supabase:

### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE,
    full_name TEXT,
    avatar_url TEXT,
    hashed_password TEXT,
    is_active BOOLEAN DEFAULT true,
    learning_goals TEXT[],
    preferred_language TEXT DEFAULT 'en',
    timezone TEXT DEFAULT 'UTC',
    difficulty_level TEXT DEFAULT 'beginner',
    learning_style TEXT DEFAULT 'visual',
    daily_goal_minutes INTEGER DEFAULT 30,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE
);
```

### Learning Sessions Table
```sql
CREATE TABLE learning_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    topic TEXT NOT NULL,
    duration_minutes INTEGER,
    completed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    score FLOAT,
    notes TEXT
);
```

### Progress Tracking Table
```sql
CREATE TABLE user_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    skill_area TEXT NOT NULL,
    level INTEGER DEFAULT 1,
    experience_points INTEGER DEFAULT 0,
    last_practiced TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, skill_area)
);
```

## 🔒 Step 4: Set Up Row Level Security (RLS)

Enable RLS on your tables for security:

```sql
-- Enable RLS
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE learning_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_progress ENABLE ROW LEVEL SECURITY;

-- Users can read their own data
CREATE POLICY "Users can read own data" ON users
    FOR SELECT USING (auth.uid() = id);

-- Users can update their own data
CREATE POLICY "Users can update own data" ON users
    FOR UPDATE USING (auth.uid() = id);

-- Users can read their own sessions
CREATE POLICY "Users can read own sessions" ON learning_sessions
    FOR SELECT USING (auth.uid() = user_id);

-- Users can insert their own sessions
CREATE POLICY "Users can insert own sessions" ON learning_sessions
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Users can read their own progress
CREATE POLICY "Users can read own progress" ON user_progress
    FOR SELECT USING (auth.uid() = user_id);

-- Users can update their own progress
CREATE POLICY "Users can update own progress" ON user_progress
    FOR ALL USING (auth.uid() = user_id);
```

## 🧪 Step 5: Test Your Connection

After updating your `.env` file, test the connection:

```bash
cd backend
.\venv\Scripts\Activate.ps1
python main.py
```

You should see:
```
✅ Supabase client initialized successfully
```

## 🔧 Troubleshooting

### Issue: "Invalid API key"
- **Solution**: Double-check your keys in the Supabase dashboard
- Make sure you copied the complete key (they're very long!)
- Ensure there are no extra spaces or line breaks

### Issue: "Connection refused"
- **Solution**: Check your SUPABASE_URL is correct
- Make sure your internet connection is working
- Verify your Supabase project is active

### Issue: "Table doesn't exist"
- **Solution**: Run the SQL commands in Step 3 in your Supabase SQL Editor
- Go to: Supabase Dashboard → SQL Editor → New Query

## 🚀 Quick Start (No Supabase Yet)

If you want to test the Programming Q&A feature WITHOUT setting up Supabase first:

The backend is designed to work without Supabase for basic functionality. The Programming Q&A with Gemini will work even without database connection!

Just make sure your `GEMINI_API_KEY` is set in `.env`:
```env
GEMINI_API_KEY=AIzaSyBXlGVJrDGz_0n2ab9z96-FdXCsbR8aaPA
```

## 📚 Next Steps

1. Set up your Supabase credentials
2. Run the database migrations (SQL commands above)
3. Test authentication endpoints
4. Start building your app!

For more help, visit: https://supabase.com/docs


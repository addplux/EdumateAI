# 🚀 Complete Backend Setup Instructions

## Current Status

Your backend has been configured with:
- ✅ Google Gemini API for Programming Q&A (already working!)
- ⚠️ Supabase connection (needs your credentials)
- ✅ FastAPI backend with all endpoints ready

## 📋 What You Need to Do

### Option 1: Quick Test (Programming Q&A Only) - **5 minutes**

If you just want to test the Programming Q&A feature with Gemini:

1. **The backend should already work!** Just run:
   ```bash
   cd backend
   .\venv\Scripts\Activate.ps1
   python main.py
   ```

2. **Test the Programming Q&A endpoints:**
   ```bash
   # In a new terminal:
   cd backend
   .\venv\Scripts\Activate.ps1
   python test_api_endpoints.py
   ```

The Programming Q&A will work even without Supabase!

---

### Option 2: Full Setup with Supabase - **15 minutes**

For complete functionality including user authentication and progress tracking:

#### Step 1: Get Supabase Credentials (5 min)

1. Go to https://supabase.com/dashboard
2. Sign in or create an account
3. Create a new project or select existing one
4. Wait for project to finish setting up (2-3 minutes)
5. Go to **Settings** (gear icon) → **API**
6. Copy these three values:
   - **Project URL** (e.g., `https://abc123xyz.supabase.co`)
   - **anon public** key (very long string starting with `eyJ...`)
   - **service_role** key (very long string starting with `eyJ...`)

#### Step 2: Update Your .env File (2 min)

1. Open `backend/.env` in a text editor
2. Find these lines:
   ```env
   SUPABASE_URL=https://jkkmperbdkpaqecdtgrk.supabase.co
   SUPABASE_ANON_KEY=...
   SUPABASE_SERVICE_ROLE_KEY=...
   ```
3. Replace with YOUR actual values from Step 1
4. Save the file

#### Step 3: Set Up Database Tables (5 min)

1. In Supabase Dashboard, click **SQL Editor** in the sidebar
2. Click **New Query**
3. Copy and paste this SQL:

```sql
-- Create users table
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

-- Create learning sessions table
CREATE TABLE learning_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    topic TEXT NOT NULL,
    duration_minutes INTEGER,
    completed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    score FLOAT,
    notes TEXT
);

-- Create progress tracking table
CREATE TABLE user_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    skill_area TEXT NOT NULL,
    level INTEGER DEFAULT 1,
    experience_points INTEGER DEFAULT 0,
    last_practiced TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, skill_area)
);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE learning_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_progress ENABLE ROW LEVEL SECURITY;

-- Add security policies
CREATE POLICY "Users can read own data" ON users
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own data" ON users
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can read own sessions" ON learning_sessions
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own sessions" ON learning_sessions
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can read own progress" ON user_progress
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can update own progress" ON user_progress
    FOR ALL USING (auth.uid() = user_id);
```

4. Click **Run** button
5. You should see "Success. No rows returned"

#### Step 4: Verify Connection (3 min)

1. Run the connection checker:
   ```bash
   cd backend
   .\venv\Scripts\Activate.ps1
   python check_supabase.py
   ```

2. You should see:
   ```
   ✅ SUPABASE_URL is set
   ✅ SUPABASE_ANON_KEY is set
   ✅ SUPABASE_SERVICE_ROLE_KEY is set
   ✅ Connection successful!
   ```

#### Step 5: Start Your Backend (1 min)

```bash
cd backend
.\venv\Scripts\Activate.ps1
python main.py
```

You should see:
```
✅ Supabase client initialized successfully
✅ Gemini model initialized successfully
INFO: Application startup complete
```

## 🎉 You're Done!

Your backend is now fully functional with:
- ✅ User authentication via Supabase
- ✅ AI-powered Programming Q&A with Gemini
- ✅ Progress tracking and learning sessions
- ✅ All API endpoints ready

## 📡 Available Endpoints

Once running, visit: http://localhost:8000/docs

Key endpoints:
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/programming-qa/ask` - Ask programming questions
- `POST /api/v1/programming-qa/review-code` - Get code reviews
- `POST /api/v1/programming-qa/explain-concept` - Explain concepts
- `GET /api/v1/progress/overview` - Get user progress

## 🐛 Troubleshooting

### "Invalid API key" error
- Double-check you copied the COMPLETE key (they're very long!)
- Make sure no extra spaces or line breaks in .env file
- Verify keys in Supabase Dashboard → Settings → API

### "Connection refused" error
- Check your internet connection
- Verify SUPABASE_URL is correct
- Make sure your Supabase project is active (not paused)

### "Table doesn't exist" error
- Run the SQL commands from Step 3
- Check in Supabase Dashboard → Table Editor that tables were created

### Backend won't start
- Make sure virtual environment is activated
- Check all dependencies are installed: `pip install -r requirements.txt`
- Look for error messages in the console

## 📚 Need Help?

- Check the full guide: `SUPABASE_SETUP_GUIDE.md`
- Test connection: `python check_supabase.py`
- View API docs: http://localhost:8000/docs (when server running)
- Supabase docs: https://supabase.com/docs

## 🔐 Security Notes

- ⚠️ NEVER commit your `.env` file to git
- ⚠️ Keep your `SERVICE_ROLE_KEY` secret (it has admin privileges)
- ✅ The `ANON_KEY` is safe to use in frontend
- ✅ Row Level Security (RLS) protects your data


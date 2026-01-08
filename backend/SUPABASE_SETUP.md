# Supabase Database Setup Guide 🚀

Follow these steps to set up your Supabase database for the Learning App.

## Step 1: Access Supabase SQL Editor

1. Go to your Supabase project dashboard: https://app.supabase.com/
2. Navigate to your project: `jkkmperbdkpaqecdtgrk`
3. Click on **SQL Editor** in the left sidebar
4. Click **New Query** to create a new SQL script

## Step 2: Quick Setup (Recommended)

For immediate testing, run the **essential tables** first:

1. Copy the contents of `supabase_essential.sql`
2. Paste it into the SQL Editor
3. Click **Run** to execute

This will create:
- ✅ `users` table (for authentication and profiles)
- ✅ `courses` table (for the Learn tab)
- ✅ Sample course data
- ✅ Basic indexes and triggers

## Step 3: Full Setup (Optional)

For complete functionality, run the full schema:

1. Copy the contents of `supabase_tables.sql`
2. Paste it into the SQL Editor  
3. Click **Run** to execute

This creates all tables for:
- 👥 User management
- 📚 Courses and lessons
- 📊 Progress tracking
- 🤖 AI chat sessions
- 🏆 Achievements
- 📝 Quiz system

## Step 4: Enable Row Level Security (RLS)

Run this additional SQL to secure your tables:

```sql
-- Enable RLS on users table
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- Policy: Users can only see/edit their own data
CREATE POLICY "Users can view own profile" ON users
  FOR SELECT USING (auth.uid()::text = id::text);

CREATE POLICY "Users can update own profile" ON users
  FOR UPDATE USING (auth.uid()::text = id::text);

-- Enable RLS on courses (public read)
ALTER TABLE courses ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Anyone can view published courses" ON courses
  FOR SELECT USING (is_published = true);
```

## Step 5: Update Backend Configuration

Your backend is already configured to use this Supabase instance:
- URL: `https://jkkmperbdkpaqecdtgrk.supabase.co`
- The database connection is working (as shown in logs)

## Step 6: Test the Setup

1. Restart your backend server if it's running
2. Try registering a new account in the app
3. Check the Profile tab - your email should now appear
4. Browse the Learn tab - courses should load from the database

## Troubleshooting

### If you get "table does not exist" errors:
- Make sure you ran the SQL scripts successfully
- Check the Supabase logs for any execution errors
- Verify the table names match what the backend expects

### If authentication isn't working:
- Check that the `users` table was created
- Verify RLS policies are set up correctly
- Make sure your Supabase keys are correct in the backend config

### If CORS errors persist:
- The backend CORS has been updated to include `*` for development
- Make sure the backend server restarted after the config change

## Database Schema Overview

### Core Tables:
- **users**: User profiles and preferences
- **courses**: Learning courses and metadata
- **lessons**: Individual lessons within courses
- **enrollments**: User course enrollments
- **lesson_progress**: Progress tracking per lesson

### AI & Chat:
- **chat_sessions**: AI tutor conversations
- **chat_messages**: Individual chat messages
- **ai_responses**: AI response tracking

### Gamification:
- **achievements**: User achievements and badges
- **study_sessions**: Study time tracking
- **user_answers**: Quiz responses

## Next Steps

Once the database is set up:
1. ✅ User authentication will work properly
2. ✅ Profile will show real user data
3. ✅ Learn tab will load courses from database
4. ✅ AI Tutor can store chat history
5. ✅ Progress tracking will be persistent

Happy learning! 🎓✨







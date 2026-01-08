# 🔧 Database Schema Fix - Missing `is_premium` Column

## ❌ **Problem**

The registration is failing with this error:
```
Could not find the 'is_premium' column of 'users' in the schema cache
```

This means your Supabase `users` table doesn't have the `is_premium` column.

## ✅ **Solution**

You have **two options**:

### **Option 1: Run Migration Script (Recommended)**

1. Go to your **Supabase Dashboard**
2. Navigate to **SQL Editor**
3. Copy and paste the contents of `backend/supabase_migration_add_is_premium.sql`
4. Click **Run**

This will add the missing `is_premium` column to your `users` table.

### **Option 2: Update Code (Already Done)**

The code has been updated to handle missing `is_premium` column gracefully. It will:
- Try to insert with `is_premium` first
- If that fails, automatically retry without `is_premium`
- User will still be created successfully

## 📋 **What the Migration Does**

The migration script (`backend/supabase_migration_add_is_premium.sql`) will:
- ✅ Add `is_premium BOOLEAN DEFAULT false` column if it doesn't exist
- ✅ Add `timezone VARCHAR DEFAULT 'UTC'` column if it doesn't exist
- ✅ Show you all columns in your `users` table

## 🎯 **Recommended Action**

**Run the migration script** to ensure your database schema matches the expected structure. This will prevent future issues and ensure all features work correctly.

## ✅ **After Running Migration**

Once you run the migration:
1. Try registering a new user again
2. The registration should work successfully
3. User will be saved to both Supabase Auth and the database

---

**Note:** The code will work even without the migration (it will skip `is_premium`), but running the migration ensures your schema is complete and matches the expected structure.


-- Migration: Add missing columns to users table
-- Run this in your Supabase SQL Editor if you get "Could not find the 'is_premium' column" error

-- Add is_premium column if it doesn't exist
DO $$ 
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' AND column_name = 'is_premium'
    ) THEN
        ALTER TABLE users ADD COLUMN is_premium BOOLEAN DEFAULT false;
        RAISE NOTICE 'Added is_premium column to users table';
    ELSE
        RAISE NOTICE 'is_premium column already exists';
    END IF;
END $$;

-- Add timezone column if it doesn't exist
DO $$ 
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' AND column_name = 'timezone'
    ) THEN
        ALTER TABLE users ADD COLUMN timezone VARCHAR DEFAULT 'UTC';
        RAISE NOTICE 'Added timezone column to users table';
    ELSE
        RAISE NOTICE 'timezone column already exists';
    END IF;
END $$;

-- Verify all required columns exist
SELECT 
    column_name, 
    data_type, 
    column_default
FROM information_schema.columns 
WHERE table_name = 'users' 
ORDER BY ordinal_position;


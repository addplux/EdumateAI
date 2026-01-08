"""
Supabase client service for database operations
"""
from supabase import create_client, Client
from app.core.config import settings
from typing import Optional, Dict, Any, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class SupabaseService:
    def __init__(self):
        self.supabase: Optional[Client] = None
        self._init_client()
    
    def _init_client(self):
        """Initialize Supabase client with error handling"""
        try:
            if settings.SUPABASE_URL and settings.SUPABASE_ANON_KEY:
                # Create client - Supabase uses httpx internally with default timeouts
                # Default: 5s connect, 60s read timeout
                self.supabase = create_client(
                    settings.SUPABASE_URL,
                    settings.SUPABASE_ANON_KEY
                )
                logger.info("✅ Supabase client initialized successfully")
            else:
                logger.warning("⚠️ Supabase credentials not configured")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Supabase client: {e}")
            logger.info("📝 Continuing without Supabase - using mock responses")
            self.supabase = None
    
    async def test_connection(self) -> bool:
        """Test Supabase connection"""
        if not self.supabase:
            return False
        
        try:
            # Try to fetch from a simple table (users might not exist yet)
            result = self.supabase.table('users').select('id').limit(1).execute()
            return True
        except Exception as e:
            # If table doesn't exist, that's okay - we'll create it later
            if "Could not find the table" in str(e):
                logger.info("📝 Users table doesn't exist yet - will be created when needed")
                return True
            else:
                logger.error(f"❌ Supabase connection test failed: {e}")
                return False
    
    async def create_user(self, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new user"""
        if not self.supabase:
            logger.warning("⚠️ Supabase client not available - returning mock data")
            # Return mock data for development
            return {"id": "mock_user_id", "email": user_data.get("email"), "username": user_data.get("username")}
        
        try:
            # Convert datetime objects to ISO strings for Supabase
            # Only include fields that are likely to exist in the database
            # This makes the code more resilient to schema differences
            db_data = {}
            
            # Truly essential fields - must exist in database
            essential_fields = [
                'id', 'email', 'username', 'full_name'
            ]
            
            # Optional fields that might not exist in all schemas
            # These will be tried but removed if missing
            optional_fields = [
                'avatar_url', 'learning_goals', 'preferred_language', 
                'timezone', 'difficulty_level', 'learning_style', 
                'daily_goal_minutes', 'is_active', 'is_premium',
                'streak_days', 'total_study_time',
                'created_at', 'updated_at', 'last_login'
            ]
            
            # Build the data dictionary, starting with essential fields
            for key in essential_fields:
                if key in user_data and user_data[key] is not None:
                    value = user_data[key]
                    if isinstance(value, datetime):
                        db_data[key] = value.isoformat()
                    else:
                        db_data[key] = value
            
            # Add optional fields if they exist
            for key in optional_fields:
                if key in user_data and user_data[key] is not None:
                    value = user_data[key]
                    if isinstance(value, datetime):
                        db_data[key] = value.isoformat()
                    else:
                        db_data[key] = value
            
            logger.info(f"📝 Creating user in database: {db_data.get('email')}")
            logger.debug(f"   Data being inserted: {list(db_data.keys())}")
            
            # Try to insert, handling missing columns recursively
            max_retries = 5
            retry_count = 0
            result = None
            excluded_fields = set()
            
            while retry_count < max_retries:
                try:
                    # Create data without excluded fields
                    db_data_clean = {k: v for k, v in db_data.items() if k not in excluded_fields}
                    logger.debug(f"   Attempt {retry_count + 1}: Inserting with fields: {list(db_data_clean.keys())}")
                    result = self.supabase.table('users').insert(db_data_clean).execute()
                    break  # Success!
                except Exception as insert_error:
                    error_msg = str(insert_error)
                    error_dict = {}
                    
                    # Try to parse the error as a dictionary (APIError format)
                    try:
                        if hasattr(insert_error, 'message'):
                            error_dict = {'message': insert_error.message}
                        elif hasattr(insert_error, 'args') and insert_error.args:
                            # APIError from postgrest stores error dict in args[0]
                            if isinstance(insert_error.args[0], dict):
                                error_dict = insert_error.args[0]
                    except:
                        pass
                    
                    # Extract the actual column name from the error message
                    missing_col = None
                    import re
                    
                    # Check error message string
                    if "Could not find" in error_msg and "column" in error_msg:
                        # Format: "Could not find the 'column_name' column of 'table' in the schema cache"
                        match = re.search(r"'(\w+)' column", error_msg)
                        if match:
                            missing_col = match.group(1)
                    
                    # Also check error_dict for message (APIError format)
                    if not missing_col and error_dict.get('message'):
                        msg = error_dict['message']
                        if "Could not find" in msg and "column" in msg:
                            match = re.search(r"'(\w+)' column", msg)
                            if match:
                                missing_col = match.group(1)
                    
                    # If it's a missing column error
                    if missing_col:
                        if missing_col in essential_fields:
                            # Essential field is missing - this is a real error
                            logger.error(f"❌ Essential column '{missing_col}' is missing from database schema!")
                            raise
                        elif missing_col in optional_fields:
                            # Optional field is missing - exclude it and retry
                            excluded_fields.add(missing_col)
                            logger.warning(f"⚠️ Optional column '{missing_col}' not found in database, excluding it")
                            retry_count += 1
                            continue
                        else:
                            # Unknown field - exclude it and retry
                            excluded_fields.add(missing_col)
                            logger.warning(f"⚠️ Unknown column '{missing_col}' not found in database, excluding it")
                            retry_count += 1
                            continue
                    else:
                        # Unknown error, re-raise it
                        raise
            
            if result is None:
                logger.error(f"❌ Failed to insert user after {max_retries} retries")
                return None
            
            if result.data and len(result.data) > 0:
                logger.info(f"✅ User created successfully in database: {result.data[0].get('email')}")
                return result.data[0]
            else:
                logger.error("❌ No data returned from Supabase insert")
                return None
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ Failed to create user in database: {error_msg}")
            
            # Check if it's a missing column error
            missing_column = None
            if "Could not find" in error_msg and "column" in error_msg:
                import re
                match = re.search(r"'(\w+)' column", error_msg)
                if match:
                    missing_column = match.group(1)
                elif "'" in error_msg:
                    parts = error_msg.split("'")
                    if len(parts) >= 2:
                        missing_column = parts[1]
            
            if missing_column:
                if missing_column in ['is_premium']:
                    logger.error(f"   ⚠️ Missing optional column in database: {missing_column}")
                    logger.error(f"   💡 Add this column to your users table:")
                    logger.error(f"      ALTER TABLE users ADD COLUMN is_premium BOOLEAN DEFAULT false;")
                else:
                    logger.error(f"   ⚠️ Missing column in database: {missing_column}")
                    logger.error(f"   💡 Add this column to your users table in Supabase")
            
            logger.error(f"   User data keys: {list(user_data.keys())}")
            import traceback
            logger.error(f"   Traceback: {traceback.format_exc()}")
            return None
    
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        if not self.supabase:
            return None
        
        try:
            result = self.supabase.table('users').select('*').eq('email', email).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"❌ Failed to get user by email: {e}")
            return None
    
    async def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        if not self.supabase:
            return None
        
        try:
            result = self.supabase.table('users').select('*').eq('id', user_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"❌ Failed to get user by ID: {e}")
            return None
    
    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update user data"""
        if not self.supabase:
            return None
        
        try:
            result = self.supabase.table('users').update(update_data).eq('id', user_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"❌ Failed to update user: {e}")
            return None
    
    async def create_course(self, course_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new course"""
        if not self.supabase:
            return None
        
        try:
            result = self.supabase.table('courses').insert(course_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"❌ Failed to create course: {e}")
            return None
    
    async def get_courses(self, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        """Get courses with pagination"""
        if not self.supabase:
            return []
        
        try:
            result = self.supabase.table('courses').select('*').range(offset, offset + limit - 1).execute()
            return result.data or []
        except Exception as e:
            logger.error(f"❌ Failed to get courses: {e}")
            return []
    
    async def create_lesson(self, lesson_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new lesson"""
        if not self.supabase:
            return None
        
        try:
            result = self.supabase.table('lessons').insert(lesson_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"❌ Failed to create lesson: {e}")
            return None
    
    async def get_lessons_by_course(self, course_id: str) -> List[Dict[str, Any]]:
        """Get lessons for a specific course"""
        if not self.supabase:
            return []
        
        try:
            result = self.supabase.table('lessons').select('*').eq('course_id', course_id).execute()
            return result.data or []
        except Exception as e:
            logger.error(f"❌ Failed to get lessons: {e}")
            return []
    
    async def create_quiz_question(self, question_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a quiz question"""
        if not self.supabase:
            return None
        
        try:
            result = self.supabase.table('quiz_questions').insert(question_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"❌ Failed to create quiz question: {e}")
            return None
    
    async def get_quiz_questions(self, lesson_id: str) -> List[Dict[str, Any]]:
        """Get quiz questions for a lesson"""
        if not self.supabase:
            return []
        
        try:
            result = self.supabase.table('quiz_questions').select('*').eq('lesson_id', lesson_id).execute()
            return result.data or []
        except Exception as e:
            logger.error(f"❌ Failed to get quiz questions: {e}")
            return []
    
    async def create_study_session(self, session_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a study session"""
        if not self.supabase:
            return None
        
        try:
            result = self.supabase.table('study_sessions').insert(session_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"❌ Failed to create study session: {e}")
            return None
    
    async def get_user_progress(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user progress"""
        if not self.supabase:
            return []
        
        try:
            result = self.supabase.table('study_sessions').select('*').eq('user_id', user_id).execute()
            return result.data or []
        except Exception as e:
            logger.error(f"❌ Failed to get user progress: {e}")
            return []

# Global instance
supabase_service = SupabaseService()

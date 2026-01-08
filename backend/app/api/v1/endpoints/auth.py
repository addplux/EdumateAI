from fastapi import APIRouter, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from app.core.supabase_client import get_supabase_client, get_supabase_admin
from app.services.supabase_service import SupabaseService
import logging
from datetime import datetime, timedelta
import uuid

logger = logging.getLogger(__name__)
from app.core.security import create_access_token, verify_password, get_password_hash, verify_token
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token, UserUpdate
from app.core.config import settings

router = APIRouter()
security = HTTPBearer()
supabase_service = SupabaseService()

# Helper function for getting current user
async def get_current_user(credentials: HTTPBearer = Depends(security)):
    """Get current user from JWT token and verify in database"""
    try:
        token = credentials.credentials
    except AttributeError:
        logger.error("❌ No token provided in request")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No authentication token provided",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not token:
        logger.error("❌ Empty token provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No authentication token provided",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = verify_token(token)
    
    if payload is None:
        logger.error("❌ Token verification failed - invalid or expired token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials - invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id: str = payload.get("sub")
    email: str = payload.get("email")
    
    logger.info(f"🔑 Token verified - User ID: {user_id}, Email: {email}")
    
    if user_id is None:
        logger.error("❌ Token payload missing user_id")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials - missing user ID",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify user exists in database using Supabase service
    # In bypass mode, we're less strict about database checks
    if settings.BYPASS_SUPABASE_AUTH:
        logger.info(f"⚠️ Bypass mode enabled - skipping strict database verification for user: {user_id}")
        return {"user_id": user_id, "email": email}
    
    try:
        user_data = await supabase_service.get_user_by_id(user_id)
        if not user_data:
            logger.warning(f"⚠️ User not found in database (but token is valid): {user_id}")
            # Return user anyway if token is valid - database might be out of sync
            # But log a warning
            return {"user_id": user_id, "email": email}
        if not user_data.get("is_active", True):
            logger.error(f"❌ User account is inactive: {user_id}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )
        logger.info(f"✅ User verified in database: {user_id}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verifying user in database: {e}")
        # If database check fails, still allow if token is valid (for backwards compatibility)
        # But log the error
        logger.warning(f"⚠️ Database check failed but token is valid - allowing request: {user_id}")
    
    return {"user_id": user_id, "email": email}

async def get_optional_user(credentials: HTTPBearer = Depends(security)):
    """Get current user if authenticated, otherwise return anonymous user."""
    try:
        # Try to get authenticated user
        return await get_current_user(credentials)
    except:
        # If authentication fails, return anonymous user
        return {"user_id": "anonymous", "email": "anonymous@example.com"}

async def get_current_user_optional(
    request: Request,
    credentials: HTTPBearer = Depends(HTTPBearer(auto_error=False))
):
    """Get current user if token is provided, otherwise return anonymous with IP-based ID."""
    try:
        if credentials and credentials.credentials:
            return await get_current_user(credentials)
    except:
        pass
    
    # Get client IP for anonymous users
    from app.utils.ip_utils import get_client_ip, create_anonymous_user_id
    
    client_ip = get_client_ip(request)
    user_id = create_anonymous_user_id(client_ip)
    
    return {
        "user_id": user_id,
        "email": f"{user_id}@anonymous.local",
        "ip_address": client_ip,
        "is_anonymous": True
    }

class SyncAuthRequest(BaseModel):
    email: str
    password: str

@router.post("/sync-auth")
async def sync_user_to_auth(request: SyncAuthRequest):
    """Sync a user from database to Supabase Auth (for users who exist in DB but not in Auth)"""
    try:
        # Check if user exists in database
        db_user = await supabase_service.get_user_by_email(request.email)
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found in database"
            )
        
        # Try to create user in Supabase Auth
        supabase = get_supabase_client()
        try:
            auth_response = supabase.auth.sign_up({
                "email": request.email,
                "password": request.password,
                "options": {
                    "data": {
                        "username": db_user.get("username", ""),
                        "full_name": db_user.get("full_name", "")
                    }
                }
            })
            
            if auth_response.user:
                # Cannot update primary key (ID) directly, so we need to:
                # 1. Copy all user data
                # 2. Delete old record
                # 3. Create new record with Supabase Auth ID
                new_user_id = auth_response.user.id
                old_user_id = db_user["id"]
                
                # Prepare new user data with Supabase Auth ID
                new_user_data = dict(db_user)
                new_user_data["id"] = new_user_id
                # Remove old timestamps, will be set fresh
                new_user_data.pop("created_at", None)
                new_user_data.pop("updated_at", None)
                
                # Delete old user record (using admin client for delete operations)
                try:
                    try:
                        supabase_admin = get_supabase_admin()
                        if supabase_admin:
                            # Use admin client to delete (has proper permissions)
                            supabase_admin.table('users').delete().eq('id', old_user_id).execute()
                            logger.info(f"✅ Deleted old user record: {old_user_id}")
                        else:
                            # Fallback: try with regular client (may not have delete permissions)
                            supabase.table('users').delete().eq('id', old_user_id).execute()
                            logger.info(f"✅ Deleted old user record using regular client: {old_user_id}")
                    except Exception as admin_error:
                        logger.warning(f"⚠️ Admin delete failed, trying regular client: {admin_error}")
                        # Try with regular client as fallback
                        supabase.table('users').delete().eq('id', old_user_id).execute()
                        logger.info(f"✅ Deleted old user record: {old_user_id}")
                except Exception as delete_error:
                    logger.warning(f"⚠️ Could not delete old user record: {delete_error}")
                    logger.warning(f"   This is okay - the new record will be created with the correct ID")
                    # Continue anyway - the new record will be created
                
                # Create new user record with Supabase Auth ID
                created_user = await supabase_service.create_user(new_user_data)
                
                if created_user:
                    logger.info(f"✅ User synced successfully: {request.email} (Old ID: {old_user_id}, New ID: {new_user_id})")
                    return {
                        "success": True,
                        "message": "User successfully synced to Supabase Auth. You can now login.",
                        "user_id": new_user_id,
                        "old_user_id": old_user_id
                    }
                else:
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail="Failed to create new user record with Supabase Auth ID"
                    )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to create user in Supabase Auth"
                )
        except Exception as e:
            error_msg = str(e)
            if "already registered" in error_msg.lower() or "already exists" in error_msg.lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User already exists in Supabase Auth. Please try logging in instead."
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to sync user to Supabase Auth: {error_msg}"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error syncing user to auth: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error syncing user: {str(e)}"
        )

@router.post("/register", response_model=Token)
async def register(user_data: UserCreate):
    """Register a new user - saves to Supabase database"""
    try:
        # Check if user already exists in Supabase Auth first
        supabase = get_supabase_client()
        try:
            # Try to sign in to see if user exists in Auth
            test_auth = supabase.auth.sign_in_with_password({
                "email": user_data.email,
                "password": user_data.password
            })
            # If sign in works, user exists in Auth - they should login instead
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists. Please login instead."
            )
        except Exception as auth_check_error:
            # User doesn't exist in Auth (or wrong password) - check database
            error_msg = str(auth_check_error).lower()
            if "invalid login credentials" in error_msg or "invalid" in error_msg:
                # User might exist in Auth but wrong password - check database
                existing_user_data = await supabase_service.get_user_by_email(user_data.email)
                if existing_user_data:
                    # User exists in DB but might also exist in Auth with different password
                    # Suggest they try login or use sync endpoint
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="User with this email already exists. Please try logging in, or use the sync endpoint if you need to reset your authentication."
                    )
                # User doesn't exist in Auth or DB - allow registration
                pass
            else:
                # Other error - allow registration to proceed
                pass
        
        # Check if user exists in database (but not in Auth - from above check)
        existing_user_data = await supabase_service.get_user_by_email(user_data.email)
        if existing_user_data:
            # User exists in DB but not in Auth - suggest syncing instead of re-registering
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User exists in database but not in authentication system. Please use POST /api/v1/auth/sync-auth with your email and password to sync your account."
            )
        
        # Create user in Supabase Auth
        supabase = get_supabase_client()
        try:
            auth_response = supabase.auth.sign_up({
                "email": user_data.email,
                "password": user_data.password,
                "options": {
                    "data": {
                        "username": user_data.username,
                        "full_name": user_data.full_name
                    }
                }
            })
            
            if not auth_response.user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to create user in Supabase Auth"
                )
            
            user_id = auth_response.user.id
            email = auth_response.user.email
            
        except Exception as e:
            logger.error(f"Supabase Auth signup error: {e}")
            # If Supabase Auth fails, still create user in database with generated ID
            user_id = str(uuid.uuid4())
            email = user_data.email
        
        # Create user record in database
        now = datetime.utcnow()
        user_db_data = {
            "id": user_id,
            "email": email,
            "username": user_data.username,
            "full_name": user_data.full_name,
            "avatar_url": user_data.avatar_url,
            "learning_goals": user_data.learning_goals,
            "preferred_language": user_data.preferred_language or "en",
            "timezone": user_data.timezone or "UTC",
            "difficulty_level": user_data.difficulty_level or "beginner",
            "learning_style": user_data.learning_style or "visual",
            "daily_goal_minutes": user_data.daily_goal_minutes or 30,
            "is_active": True,
            "is_premium": False,
            "streak_days": 0,
            "total_study_time": 0,
            "created_at": now.isoformat(),  # Convert to ISO string for Supabase
            "updated_at": now.isoformat(),
            "last_login": now.isoformat()
        }
        
        # Save to database using Supabase service (primary method)
        try:
            created_user_data = await supabase_service.create_user(user_db_data)
            if not created_user_data:
                logger.error(f"❌ create_user returned None for email: {email}")
                logger.error(f"   User data keys: {list(user_db_data.keys())}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to save user to database. Please check server logs for details."
                )
            created_user = created_user_data
        except HTTPException:
            raise
        except Exception as db_error:
            logger.error(f"❌ Database error during user creation: {db_error}")
            logger.error(f"   User email: {email}, User ID: {user_id}")
            import traceback
            logger.error(f"   Traceback: {traceback.format_exc()}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Database error: {str(db_error)}. Please check your database connection and schema."
            )
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user_id, "email": email}
        )
        
        # Convert to UserResponse format from Supabase data
        user_response = UserResponse(
            id=created_user.get("id"),
            email=created_user.get("email"),
            username=created_user.get("username"),
            full_name=created_user.get("full_name"),
            avatar_url=created_user.get("avatar_url"),
            learning_goals=created_user.get("learning_goals"),
            preferred_language=created_user.get("preferred_language", "en"),
            timezone=created_user.get("timezone", "UTC"),
            difficulty_level=created_user.get("difficulty_level", "beginner"),
            learning_style=created_user.get("learning_style", "visual"),
            daily_goal_minutes=created_user.get("daily_goal_minutes", 30),
            is_active=created_user.get("is_active", True),
            is_premium=created_user.get("is_premium", False),
            streak_days=created_user.get("streak_days", 0),
            total_study_time=created_user.get("total_study_time", 0),
            created_at=datetime.fromisoformat(created_user.get("created_at")) if isinstance(created_user.get("created_at"), str) else created_user.get("created_at") or datetime.utcnow(),
            last_login=datetime.fromisoformat(created_user.get("last_login")) if isinstance(created_user.get("last_login"), str) else created_user.get("last_login") or datetime.utcnow()
        )
        
        logger.info(f"✅ User registered successfully: {email} (ID: {user_id})")
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user_response
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration failed: {str(e)}"
        )

@router.get("/check-email/{email}")
async def check_email_exists(email: str):
    """Check if a user with the given email exists (for admin/testing)"""
    try:
        user_data = await supabase_service.get_user_by_email(email)
        if user_data:
            return {
                "exists": True,
                "email": user_data.get("email"),
                "username": user_data.get("username"),
                "full_name": user_data.get("full_name"),
                "id": user_data.get("id"),
                "is_active": user_data.get("is_active", True),
                "created_at": user_data.get("created_at"),
            }
        else:
            return {
                "exists": False,
                "email": email,
                "message": f"No user found with email: {email}"
            }
    except Exception as e:
        logger.error(f"Error checking email: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error checking email: {str(e)}"
        )

@router.post("/login", response_model=Token)
async def login(user_credentials: UserLogin):
    """Login user - authenticates with Supabase and updates database"""
    try:
        # Bypass Supabase Auth if enabled (for faster development)
        if settings.BYPASS_SUPABASE_AUTH:
            logger.info("⚠️ Bypassing Supabase Auth - using direct database authentication")
            
            # Get user directly from database
            user_data = await supabase_service.get_user_by_email(user_credentials.email)
            if not user_data:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            # In bypass mode, we skip password verification for speed
            # In production, you should verify password hash here
            user_id = user_data.get("id")
            email = user_data.get("email")
            
            if not user_id or not email:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid user data"
                )
            
            logger.info(f"✅ Bypass login successful: {email} (ID: {user_id})")
        else:
            # Normal flow: Authenticate with Supabase Auth
            supabase = get_supabase_client()
            error_msg = ""  # Initialize error_msg
            try:
                auth_response = supabase.auth.sign_in_with_password({
                    "email": user_credentials.email,
                    "password": user_credentials.password
                })
                
                if not auth_response.user:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid email or password"
                    )
                
                user_id = auth_response.user.id
                email = auth_response.user.email
                
            except HTTPException:
                # Re-raise HTTP exceptions (like invalid credentials)
                raise
            except Exception as e:
                error_msg = str(e)
                logger.error(f"Supabase Auth login error: {error_msg}")
                logger.error(f"   Error type: {type(e).__name__}")
                
                # Fast path: Check error message first before making database call
                if "Invalid login credentials" in error_msg or "invalid" in error_msg.lower():
                    # Only check database if it's an invalid credentials error (might be user in DB but not Auth)
                    try:
                        db_user = await supabase_service.get_user_by_email(user_credentials.email)
                        if db_user:
                            logger.warning(f"⚠️ User exists in database but not in Supabase Auth: {user_credentials.email}")
                            raise HTTPException(
                                status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="User exists in database but not in authentication system. Please use POST /api/v1/auth/sync-auth with your email and password to sync your account."
                            )
                    except HTTPException:
                        raise
                    except:
                        pass  # If DB check fails, just return generic error
                    
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid email or password. Please check your credentials and try again."
                    )
                elif "Email not confirmed" in error_msg or ("email" in error_msg.lower() and "confirm" in error_msg.lower()):
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Please confirm your email address before logging in."
                    )
                else:
                    # For other errors, don't check database - just return error quickly
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid email or password. Please check your credentials and try again."
                    )
        
        # Get user from database using Supabase service (not SQLAlchemy)
        # Always use Supabase service to avoid localhost connection issues
        try:
            # If we bypassed Auth, we already have user_data from the email lookup above
            if not settings.BYPASS_SUPABASE_AUTH:
                # Normal flow: try fetching by ID first, then by email as fallback
                user_data = await supabase_service.get_user_by_id(user_id)
                
                # If not found by ID, try by email (in case user was created with different ID)
                if not user_data:
                    user_data = await supabase_service.get_user_by_email(email)
            
            if not user_data:
                # User authenticated with Supabase Auth but not in our database
                # Create user record in database
                now = datetime.utcnow()
                new_user_data = {
                    "id": user_id,
                    "email": email,
                    "username": email.split("@")[0] if email else "user",
                    "is_active": True,
                    "is_premium": False,
                    "streak_days": 0,
                    "total_study_time": 0,
                    "preferred_language": "en",
                    "timezone": "UTC",
                    "difficulty_level": "beginner",
                    "learning_style": "visual",
                    "daily_goal_minutes": 30,
                    "created_at": now.isoformat(),
                    "last_login": now.isoformat()
                }
                try:
                    created_user = await supabase_service.create_user(new_user_data)
                    if created_user:
                        user_data = created_user
                    else:
                        raise HTTPException(
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Failed to create user record"
                        )
                except Exception as create_error:
                    # If user creation fails due to duplicate (race condition or email already exists)
                    error_msg = str(create_error).lower()
                    if "duplicate" in error_msg or "already exists" in error_msg or "23505" in error_msg:
                        # User exists - fetch it instead
                        logger.warning(f"⚠️ User creation failed (already exists), fetching existing user: {email}")
                        user_data = await supabase_service.get_user_by_email(email)
                        if not user_data:
                            # Try by ID as well
                            user_data = await supabase_service.get_user_by_id(user_id)
                        if not user_data:
                            raise HTTPException(
                                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="User exists but could not be retrieved from database"
                            )
                    else:
                        # Other error - re-raise
                        logger.error(f"❌ Failed to create user: {create_error}")
                        raise HTTPException(
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to create user record: {str(create_error)}"
                        )
            else:
                # Update last_login timestamp
                now_iso = datetime.utcnow().isoformat()
                user_data["last_login"] = now_iso
                # Update in database (this is important for tracking user activity)
                await supabase_service.update_user(user_id, {"last_login": now_iso})
            
            if not user_data.get("is_active", True):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="User account is inactive"
                )
            
            user_response = UserResponse(
                id=user_data.get("id"),
                email=user_data.get("email"),
                username=user_data.get("username"),
                full_name=user_data.get("full_name"),
                avatar_url=user_data.get("avatar_url"),
                learning_goals=user_data.get("learning_goals"),
                preferred_language=user_data.get("preferred_language", "en"),
                timezone=user_data.get("timezone", "UTC"),
                difficulty_level=user_data.get("difficulty_level", "beginner"),
                learning_style=user_data.get("learning_style", "visual"),
                daily_goal_minutes=user_data.get("daily_goal_minutes", 30),
                is_active=user_data.get("is_active", True),
                is_premium=user_data.get("is_premium", False),
                streak_days=user_data.get("streak_days", 0),
                total_study_time=user_data.get("total_study_time", 0),
                created_at=datetime.fromisoformat(user_data.get("created_at")) if isinstance(user_data.get("created_at"), str) else user_data.get("created_at"),
                last_login=datetime.fromisoformat(user_data.get("last_login")) if isinstance(user_data.get("last_login"), str) else user_data.get("last_login")
            )
        except HTTPException:
            raise
        except Exception as db_error:
            logger.error(f"Database error: {db_error}")
            # If database fails, still allow login but with limited info
            user_response = UserResponse(
                id=user_id,
                email=email,
                username=email.split("@")[0] if email else "user",
                full_name=None,
                avatar_url=None,
                learning_goals=None,
                preferred_language="en",
                timezone="UTC",
                difficulty_level="beginner",
                learning_style="visual",
                daily_goal_minutes=30,
                is_active=True,
                is_premium=False,
                streak_days=0,
                total_study_time=0,
                created_at=datetime.utcnow(),
                last_login=datetime.utcnow()
            )
        
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user_id, "email": email}
        )
        
        logger.info(f"✅ User logged in successfully: {email} (ID: {user_id})")
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user_response
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Login failed: {str(e)}"
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information from database"""
    user_id = current_user["user_id"]
    
    # Get user from database using Supabase service
    user_data = await supabase_service.get_user_by_id(user_id)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_response = UserResponse(
        id=user_data.get("id"),
        email=user_data.get("email"),
        username=user_data.get("username"),
        full_name=user_data.get("full_name"),
        avatar_url=user_data.get("avatar_url"),
        learning_goals=user_data.get("learning_goals"),
        preferred_language=user_data.get("preferred_language", "en"),
        timezone=user_data.get("timezone", "UTC"),
        difficulty_level=user_data.get("difficulty_level", "beginner"),
        learning_style=user_data.get("learning_style", "visual"),
        daily_goal_minutes=user_data.get("daily_goal_minutes", 30),
        is_active=user_data.get("is_active", True),
        is_premium=user_data.get("is_premium", False),
        streak_days=user_data.get("streak_days", 0),
        total_study_time=user_data.get("total_study_time", 0),
        created_at=datetime.fromisoformat(user_data.get("created_at")) if isinstance(user_data.get("created_at"), str) else user_data.get("created_at") or datetime.utcnow(),
        last_login=datetime.fromisoformat(user_data.get("last_login")) if isinstance(user_data.get("last_login"), str) else user_data.get("last_login")
    )
    
    return user_response

@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update current user information"""
    user_id = current_user["user_id"]
    
    # Get user from database
    user_data = await supabase_service.get_user_by_id(user_id)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields that are provided
    update_data = user_update.dict(exclude_unset=True)
    
    # Convert datetime objects to ISO strings if any
    db_update_data = {}
    for key, value in update_data.items():
        if isinstance(value, datetime):
            db_update_data[key] = value.isoformat()
        else:
            db_update_data[key] = value
    
    # Update user in database
    updated_user = await supabase_service.update_user(user_id, db_update_data)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user"
        )
    
    # Refresh user data
    updated_user = await supabase_service.get_user_by_id(user_id)
    
    # Convert to UserResponse
    user_response = UserResponse(
        id=updated_user.get("id"),
        email=updated_user.get("email"),
        username=updated_user.get("username"),
        full_name=updated_user.get("full_name"),
        avatar_url=updated_user.get("avatar_url"),
        learning_goals=updated_user.get("learning_goals"),
        preferred_language=updated_user.get("preferred_language", "en"),
        timezone=updated_user.get("timezone", "UTC"),
        difficulty_level=updated_user.get("difficulty_level", "beginner"),
        learning_style=updated_user.get("learning_style", "visual"),
        daily_goal_minutes=updated_user.get("daily_goal_minutes", 30),
        is_active=updated_user.get("is_active", True),
        is_premium=updated_user.get("is_premium", False),
        streak_days=updated_user.get("streak_days", 0),
        total_study_time=updated_user.get("total_study_time", 0),
        created_at=datetime.fromisoformat(updated_user.get("created_at")) if isinstance(updated_user.get("created_at"), str) else updated_user.get("created_at") or datetime.utcnow(),
        last_login=datetime.fromisoformat(updated_user.get("last_login")) if isinstance(updated_user.get("last_login"), str) else updated_user.get("last_login")
    )
    
    return user_response

@router.get("/test-auth")
async def test_auth(current_user: dict = Depends(get_current_user)):
    """Test if authentication is working"""
    logger.info(f"✅ Test auth successful for user: {current_user}")
    return {
        "success": True,
        "message": "Authentication is working!",
        "user_id": current_user.get("user_id"),
        "email": current_user.get("email"),
        "bypass_mode": settings.BYPASS_SUPABASE_AUTH
    }

@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """Logout user (client should discard token)"""
    return {"message": "Successfully logged out"}

@router.post("/refresh", response_model=Token)
async def refresh_token(current_user: dict = Depends(get_current_user)):
    """Refresh access token"""
    access_token = create_access_token(
        data={"sub": current_user["user_id"], "email": current_user["email"]}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": current_user
    }







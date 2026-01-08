from supabase import create_client, Client
from app.core.config import settings
import os
import logging

logger = logging.getLogger(__name__)

# Initialize Supabase clients with error handling
# Note: Supabase client uses httpx internally which has default timeouts
# If you need custom timeouts, you may need to configure httpx client directly
supabase: Client = None
supabase_admin: Client = None

try:
    # Check if we have valid Supabase configuration
    if (settings.SUPABASE_URL and 
        settings.SUPABASE_ANON_KEY and 
        settings.SUPABASE_ANON_KEY != "your_supabase_anon_key_here" and
        not settings.SUPABASE_ANON_KEY.endswith("placeholder")):
        
        # Create client - Supabase client handles timeouts internally via httpx
        # The default httpx timeout is 5 seconds for connect, 60 seconds for read
        supabase = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_ANON_KEY
        )
        logger.info("✅ Supabase client initialized successfully")
        logger.info("   Note: If experiencing slow responses, check:")
        logger.info("   - Network latency to Supabase servers")
        logger.info("   - Database query performance (add indexes if needed)")
        logger.info("   - Supabase service status")
    else:
        logger.warning("⚠️ Supabase not configured - using mock responses")
        
except Exception as e:
    logger.error(f"❌ Failed to initialize Supabase client: {e}")
    logger.info("📝 Continuing without Supabase - using mock responses")

try:
    # Check if we have valid admin configuration
    if (settings.SUPABASE_URL and 
        settings.SUPABASE_SERVICE_ROLE_KEY and 
        settings.SUPABASE_SERVICE_ROLE_KEY != "your_supabase_service_role_key_here" and
        not settings.SUPABASE_SERVICE_ROLE_KEY.endswith("placeholder")):
        
        supabase_admin = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY
        )
        logger.info("✅ Supabase admin client initialized successfully")
    else:
        logger.warning("⚠️ Supabase admin not configured")
        
except Exception as e:
    logger.error(f"❌ Failed to initialize Supabase admin client: {e}")

def get_supabase_client() -> Client:
    """Get the regular Supabase client for user operations"""
    if supabase is None:
        raise Exception("Supabase client not initialized. Please check your configuration.")
    return supabase

def get_supabase_admin() -> Client:
    """Get the admin Supabase client for privileged operations"""
    if supabase_admin is None:
        raise Exception("Supabase admin client not initialized. Please check your configuration.")
    return supabase_admin


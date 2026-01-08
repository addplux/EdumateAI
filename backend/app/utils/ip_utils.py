"""
IP Address Utility Functions
Extracts client IP address from FastAPI requests
"""
from fastapi import Request
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def get_client_ip(request: Request) -> str:
    """
    Extract client IP address from request headers.
    
    Checks multiple headers in order of preference:
    1. X-Forwarded-For (for proxies/load balancers)
    2. X-Real-IP (nginx)
    3. Direct client connection
    
    Args:
        request: FastAPI Request object
        
    Returns:
        Client IP address as string
    """
    # Check X-Forwarded-For header (for proxies/load balancers)
    # Format: "client, proxy1, proxy2"
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        # Take the first IP (original client)
        client_ip = forwarded.split(",")[0].strip()
        logger.debug(f"IP from X-Forwarded-For: {client_ip}")
        return client_ip
    
    # Check X-Real-IP header (nginx)
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        logger.debug(f"IP from X-Real-IP: {real_ip}")
        return real_ip
    
    # Fallback to direct client connection
    if request.client and request.client.host:
        client_ip = request.client.host
        logger.debug(f"IP from direct connection: {client_ip}")
        return client_ip
    
    # Ultimate fallback
    logger.warning("Could not determine client IP, using 'unknown'")
    return "unknown"


def sanitize_ip_for_user_id(ip: str) -> str:
    """
    Convert IP address to a safe user ID format.
    
    Replaces dots and colons with underscores for database compatibility.
    
    Args:
        ip: IP address (IPv4 or IPv6)
        
    Returns:
        Sanitized string safe for use as user ID
        
    Examples:
        "192.168.1.100" -> "192_168_1_100"
        "2001:db8::1" -> "2001_db8__1"
    """
    return ip.replace(".", "_").replace(":", "_")


def create_anonymous_user_id(ip: str) -> str:
    """
    Create anonymous user ID from IP address.
    
    Args:
        ip: Client IP address
        
    Returns:
        User ID in format "anon_<sanitized_ip>"
        
    Example:
        "192.168.1.100" -> "anon_192_168_1_100"
    """
    sanitized = sanitize_ip_for_user_id(ip)
    return f"anon_{sanitized}"

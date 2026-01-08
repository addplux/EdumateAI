#!/usr/bin/env python3
"""
Simple test for user registration
"""
import asyncio
import httpx
import json

async def test_simple_register():
    """Test simple user registration"""
    print("🧪 Testing Simple User Registration...")
    print("=" * 50)
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:8000/api/v1/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "password123",
                    "username": "testuser"
                }
            )
            print(f"✅ Registration Status: {response.status_code}")
            print(f"   Response: {response.text}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"   Token: {data.get('access_token', 'No token')[:20]}...")
                print(f"   User: {data.get('user', {}).get('email', 'No user')}")
            else:
                print(f"   Error details: {response.text}")
                
    except Exception as e:
        print(f"❌ Registration failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_simple_register())















from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    username: Optional[str] = None
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    learning_goals: Optional[str] = None
    preferred_language: str = "en"
    timezone: str = "UTC"
    difficulty_level: str = "beginner"
    learning_style: str = "visual"
    daily_goal_minutes: int = 30

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    learning_goals: Optional[str] = None
    preferred_language: Optional[str] = None
    timezone: Optional[str] = None
    difficulty_level: Optional[str] = None
    learning_style: Optional[str] = None
    daily_goal_minutes: Optional[int] = None

class UserResponse(UserBase):
    id: str
    is_active: bool
    is_premium: bool
    streak_days: int
    total_study_time: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None




















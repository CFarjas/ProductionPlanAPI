"""
Pydantic model for user creation.
"""
from pydantic import BaseModel, field_validator


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    username: str
    password: str
    
    @field_validator("username")
    def validate_username(cls, v):
        """Validate username is not empty."""
        if not v or not v.strip():
            raise ValueError("username cannot be empty")
        if len(v) < 3:
            raise ValueError("username must be at least 3 characters long")
        if len(v) > 50:
            raise ValueError("username must be at most 50 characters long")
        return v.strip()
    
    @field_validator("password")
    def validate_password(cls, v):
        """Validate password meets requirements."""
        if not v or len(v) < 8:
            raise ValueError("password must be at least 8 characters long")
        if len(v) > 100:
            raise ValueError("password must be at most 100 characters long")
        return v


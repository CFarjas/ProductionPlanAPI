"""
Pydantic model for user response.
"""
from pydantic import BaseModel


class UserResponse(BaseModel):
    """Schema for user response (without password)."""
    username: str
    message: str


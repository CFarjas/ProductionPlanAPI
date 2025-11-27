"""
User service for managing users.
"""
from typing import Dict
from src.models.user_create import UserCreate
from src.models.user_response import UserResponse
from src.services.security_service import SecurityService


class UserService:
    """Service for user management."""
    
    def __init__(self):
        """Initialize user service with in-memory storage."""
        self._users: Dict[str, str] = {}
    
    async def create_user(self, user_data: UserCreate) -> UserResponse:
        """
        Create a new user.
        
        Args:
            user_data: UserCreate model with username and password
            
        Returns:
            UserResponse with success message
            
        Raises:
            ValueError: If username already exists
        """
        if user_data.username in self._users:
            raise ValueError(f"Username '{user_data.username}' already exists")
        
        hashed_password = SecurityService.hash_password(user_data.password)
        self._users[user_data.username] = hashed_password
        
        return UserResponse(
            username=user_data.username,
            message=f"User '{user_data.username}' created successfully"
        )
    
    async def verify_user(self, username: str, password: str) -> bool:
        """
        Verify user credentials.
        
        Args:
            username: Username to verify
            password: Password to verify
            
        Returns:
            True if credentials are valid, False otherwise
        """
        if username not in self._users:
            return False
        
        hashed_password = self._users[username]
        return SecurityService.verify_password(password, hashed_password)
    
    def user_exists(self, username: str) -> bool:
        """
        Check if a user exists.
        
        Args:
            username: Username to check
            
        Returns:
            True if user exists, False otherwise
        """
        return username in self._users



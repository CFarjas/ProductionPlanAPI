"""
Security service for password hashing and verification.
"""
import bcrypt
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from fastapi.security import APIKeyHeader
from fastapi import Security, HTTPException, status
from src.core.app_config import _default_config


class SecurityService:
    """Service for handling password security."""
    SECRET_KEY = _default_config.secret_key
    INTERNAL_SECRET_KEY = _default_config.internal_secret_key
    ALGORITHM = _default_config.algorithm
    ACCESS_TOKEN_EXPIRE_MINUTES = _default_config.access_token_expire_minutes
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a password using bcrypt.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password as string
        """
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """
        Verify a password against a hash.
        
        Args:
            password: Plain text password to verify
            hashed_password: Hashed password to compare against
            
        Returns:
            True if password matches, False otherwise
        """
        return bcrypt.checkpw(
            password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT access token.
        
        Args:
            data: Data to encode in the token
            expires_delta: Optional expiration time delta
            
        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=self.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[str]:
        """
        Verify and decode a JWT token.
        
        Args:
            token: JWT token to verify
            
        Returns:
            Username if token is valid, None otherwise
        """
        try:
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=[self.ALGORITHM])
            username: str = payload.get("sub")
            if username is None:
                return None
            return username
        except JWTError:
            return None

    async def get_internal_user(self, api_key: Optional[str] = Security(APIKeyHeader(name="X-API-Key", auto_error=False))):
        """
        Verify internal API key for user creation.
        
        Args:
            api_key: API key from X-API-Key header
            
        Returns:
            True if API key is valid
            
        Raises:
            HTTPException: If API key is missing or invalid
        """
        if api_key is None or api_key != self.INTERNAL_SECRET_KEY:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid or missing API key. Only authorized internal users can create accounts."
            )
        return True


"""
Security router for user management endpoints.
"""
from datetime import timedelta
from fastapi import APIRouter, HTTPException, status, Depends
from src.models.user_create import UserCreate
from src.models.user_response import UserResponse
from src.models.user_login import UserLogin
from src.models.token import Token
from src.services.user_service import UserService
from src.services.security_service import SecurityService

router = APIRouter(tags=["security"])
user_service = UserService()
security_service = SecurityService()


@router.post(
    "/users", 
    response_model=UserResponse, 
    status_code=201,
    summary="Create a new user",
    description="Create a new user account. Requires internal API key in X-API-Key header."
)
async def create_user(
    user_data: UserCreate, 
    is_admin: bool = Depends(security_service.get_internal_user)
):
    """
    Create a new user with username and password.
    
    Requires internal API key authentication via X-API-Key header.
    Only authorized internal users can create new accounts.
    
    Args:
        user_data: UserCreate model with username and password
        is_admin: Internal authentication flag (from dependency)
        
    Returns:
        UserResponse with success message
        
    Raises:
        HTTPException: 
            - 403: If API key is missing or invalid
            - 400: If username already exists or validation fails
    """
    try:
        result = await user_service.create_user(user_data)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.post("/login", response_model=Token)
async def login(user_data: UserLogin):
    """
    Authenticate user and return access token.
    
    Args:
        user_data: UserLogin model with username and password
        
    Returns:
        Token with access_token and token_type
        
    Raises:
        HTTPException: If credentials are invalid
    """
    is_valid = await user_service.verify_user(user_data.username, user_data.password)
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=security_service.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security_service.create_access_token(
        data={"sub": user_data.username},
        expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer")


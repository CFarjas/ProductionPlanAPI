"""
Main router for root endpoints.
"""
from fastapi import APIRouter, Depends
from src.models.post_data import PostData
from src.models.post_response import PostResponse
from src.services.post_service import PostService
from src.core.auth import get_current_user

router = APIRouter(tags=["main"])
post_service = PostService()


@router.post("/", response_model=PostResponse)
async def post_endpoint(
    data: PostData,
    current_user: str = Depends(get_current_user)
):
    """
    Main POST endpoint that accepts POST requests only.
    Requires authentication via Bearer token.
    
    Args:
        data: PostData model containing request data
        current_user: Authenticated username (from JWT token)
        
    Returns:
        List of PowerPlantResult with power allocation
    """
    result = await post_service.process_post_data(data)
    return result


"""
Unit tests for PostService.
"""
import pytest
from pydantic import ValidationError
from src.services.post_service import PostService
from src.models.post_data import PostData
from src.models.fuels import Fuels
from src.models.post_response import PostResponse


class TestPostService:
    """Test PostService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.service = PostService()
    
    @pytest.mark.asyncio
    async def test_process_post_data(self, sample_post_data):
        """Test process_post_data method."""
        result = await self.service.process_post_data(sample_post_data)
        
        assert isinstance(result, PostResponse), "test_process_post_data: result should be PostResponse instance"
        assert len(result.root) == len(sample_post_data.powerplants), "test_process_post_data: result should contain same number of plants as input"
        
        total = sum(r.p for r in result.root)
        assert abs(total - sample_post_data.load) < 0.1, "test_process_post_data: allocated power total should match load"
       
    @pytest.mark.asyncio
    async def test_process_post_data_empty_powerplants(self, sample_fuels):
        """Test with empty powerplants list - should raise ValidationError at PostData creation."""
        with pytest.raises(ValidationError) as exc_info:
            PostData(load=100.0, fuels=sample_fuels, powerplants=[])
        assert "powerplants list cannot be empty" in str(exc_info.value).lower(), "test_process_post_data_empty_powerplants: should raise ValidationError for empty powerplants list"


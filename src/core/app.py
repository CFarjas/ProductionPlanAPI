"""
Core FastAPI application setup.
"""
from fastapi import FastAPI, Request, HTTPException
from src.routers import api_router
from src.core.app_config import AppConfig


class App(AppConfig):
    """Application settings."""
    def __init__(self, app_version: str = "1.0.0", debug: bool = True):
        super().__init__(app_version, debug)
    
    def create_app(self) -> FastAPI:
        """
        Create and configure the FastAPI application.
        
        Returns:
            FastAPI: Configured application instance
        """
        app = FastAPI(
            title=self.app_name,
            description=self.app_description,
            version=self.app_version,
            debug=self.debug
        )
              
        app.include_router(api_router)
        
        @app.api_route("/{path:path}", methods=["GET", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"])
        async def reject_non_post(path: str, request: Request):
            """
            Reject all non-POST requests with a 405 Method Not Allowed error.
            """
            raise HTTPException(
                status_code=405,
                detail=f"Method {request.method} not allowed. This API only accepts POST requests."
            )
        
        return app



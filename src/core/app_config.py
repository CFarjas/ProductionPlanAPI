"""
Application configuration settings.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class AppConfig:
    """Application configuration settings."""
    
    def __init__(self, app_version: str, debug: bool):
        self._app_version: str = app_version
        self._debug: bool = debug
        self._app_name: str = "ProductionPlanAPI"
        self._app_description: str = (
            "Calculates the optimal production plan (merit order) "
            "for a set of power plants based on the given electrical load demand, "
            "plant efficiencies, and the current costs of underlying energy "
            "sources (gas, kerosine, CO2, etc.)"
        )
        self._secret_key: str = os.getenv("SECRET_KEY", "secret-key")
        self._internal_secret_key: str = os.getenv("INTERNAL_SECRET_KEY", "internal-secret-key")
        self._algorithm: str = os.getenv("ALGORITHM", "HS256")
        self._access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    
    @property
    def app_version(self) -> str:
        """Get the application version."""
        return self._app_version
    
    @property
    def debug(self) -> bool:
        """Get the debug flag."""
        return self._debug
    
    @property
    def app_name(self) -> str:
        """Get the application name."""
        return self._app_name
    
    @property
    def app_description(self) -> str:
        """Get the application description."""
        return self._app_description
    
    @property
    def secret_key(self) -> str:
        """Get the JWT secret key."""
        return self._secret_key
    
    @property
    def internal_secret_key(self) -> str:
        """Get the internal API secret key."""
        return self._internal_secret_key
    
    @property
    def algorithm(self) -> str:
        """Get the JWT algorithm."""
        return self._algorithm
    
    @property
    def access_token_expire_minutes(self) -> int:
        """Get the access token expiration time in minutes."""
        return self._access_token_expire_minutes


_default_config = AppConfig(app_version="1.0.0", debug=False)


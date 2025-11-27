"""
Pytest configuration and shared fixtures.
"""
import pytest
from fastapi.testclient import TestClient
from src.core.app import App
from src.models.post_data import PostData
from src.models.fuels import Fuels
from src.models.powerplant import PowerPlant


@pytest.fixture
def app():
    """Create FastAPI application instance."""
    return App(app_version="1.0.0", debug=True).create_app()


@pytest.fixture
def client(app):
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def sample_fuels():
    """Sample fuels data."""
    return Fuels(
        gas_euro_mwh=13.4,
        kerosine_euro_mwh=50.8,
        co2_euro_ton=20.0,
        wind_percent=60.0
    )


@pytest.fixture
def sample_powerplants():
    """Sample powerplants data."""
    return [
        PowerPlant(
            name="gasfiredbig1",
            type="gasfired",
            efficiency=0.53,
            pmin=100,
            pmax=460
        ),
        PowerPlant(
            name="gasfiredbig2",
            type="gasfired",
            efficiency=0.53,
            pmin=100,
            pmax=460
        ),
        PowerPlant(
            name="gasfiredsomewhatsmaller",
            type="gasfired",
            efficiency=0.37,
            pmin=40,
            pmax=210
        ),
        PowerPlant(
            name="tj1",
            type="turbojet",
            efficiency=0.3,
            pmin=0,
            pmax=16
        ),
        PowerPlant(
            name="windpark1",
            type="windturbine",
            efficiency=1,
            pmin=0,
            pmax=150
        ),
        PowerPlant(
            name="windpark2",
            type="windturbine",
            efficiency=1,
            pmin=0,
            pmax=36
        )
    ]


@pytest.fixture
def sample_post_data(sample_fuels, sample_powerplants):
    """Sample PostData for testing."""
    return PostData(
        load=910.0,
        fuels=sample_fuels,
        powerplants=sample_powerplants
    )


@pytest.fixture
def expected_response():
    """Expected response for sample data."""
    return [
        {"name": "windpark1", "p": 90.0},
        {"name": "windpark2", "p": 21.6},
        {"name": "gasfiredbig1", "p": 460.0},
        {"name": "gasfiredbig2", "p": 338.4},
        {"name": "gasfiredsomewhatsmaller", "p": 0.0},
        {"name": "tj1", "p": 0.0}
    ]


@pytest.fixture
def internal_api_key():
    """Return the internal API key for user creation."""
    from src.services.security_service import SecurityService
    return SecurityService.INTERNAL_SECRET_KEY


@pytest.fixture
def internal_api_key_headers(internal_api_key):
    """Return headers with internal API key for user creation."""
    return {"X-API-Key": internal_api_key}


@pytest.fixture
def auth_token(client, internal_api_key_headers):
    """Create a test user and return authentication token."""
    user_data = {
        "username": "testuser",
        "password": "testpassword123"
    }
    create_response = client.post(
        "/security/users", 
        json=user_data,
        headers=internal_api_key_headers
    )

    login_response = client.post("/security/login", json=user_data)
    assert login_response.status_code == 200, "test user login should succeed"
    token_data = login_response.json()
    return token_data["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """Return headers with authentication token."""
    return {"Authorization": f"Bearer {auth_token}"}


# ENGIE

## Production Plan API

Calculates the optimal production plan (merit order) for a set of power plants based on the given electrical load demand, plant efficiencies, and the current costs of underlying energy sources (gas, kerosine, CO2, etc.)

### Project Structure

```
ENGIE/
├── src/
│   ├── core/           # Core application configuration
│   │   ├── app.py      # FastAPI app factory
│   │   └── configs/    # Configuration files
│   ├── models/         # Pydantic models/schemas
│   │   └── configs/    # Model configuration files
│   ├── routers/        # API route handlers
│   │   ├── main.py     # Root endpoint router
│   │   └── api.py      # API endpoints router
│   ├── services/       # Business logic layer
│   │   └── post_service.py  # POST request processing
│   └── main.py         # Application entry point
├── tests/              # Test files
└── requirements.txt    # Python dependencies
```

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the API

Start the server with:
```bash
uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`

### Docker

Build and run the application using Docker:

```powershell
.\docker-build-run.ps1
```

Optional: Build without cache:
```powershell
.\docker-build-run.ps1 -NoCache
```

The script builds the Docker image, loads environment variables from `.env`, and runs the container on port 8000.

### ECR Deployment

Push the Docker image to AWS ECR:

```powershell
.\push-to-ecr.ps1
```

Optional: Specify a custom image tag:
```powershell
.\push-to-ecr.ps1 -ImageTag v1.0.0
```

**Requirements:**
- AWS CLI installed and configured
- Docker Desktop running
- `aws-secrets.ps1` file with AWS credentials and ECR repository URI

### Authentication

The API uses JWT (JSON Web Token) authentication. You must create a user account and obtain an access token before accessing protected endpoints.

#### 1. Create a User

**Note:** User creation requires an internal API key. Only authorized internal users can create new accounts.

```bash
curl -X POST "http://localhost:8000/security/users" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: internal-secret-key-change-in-production" \
  -d '{
    "username": "myuser",
    "password": "mypassword123"
  }'
```

**Requirements:**
- Username: 3-50 characters, non-empty
- Password: 8-100 characters
- **X-API-Key header**: Must match the configured internal secret key

**Response (201):**
```json
{
  "username": "myuser",
  "message": "User 'myuser' created successfully"
}
```

**Error Response (403):**
If the API key is missing or invalid:
```json
{
  "detail": "Invalid or missing API key. Only authorized internal users can create accounts."
}
```

#### 2. Login to Get Access Token

```bash
curl -X POST "http://localhost:8000/security/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "myuser",
    "password": "mypassword123"
  }'
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### 3. Use Token to Access Protected Endpoints

Include the token in the `Authorization` header:

```bash
curl -X POST "http://localhost:8000/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_access_token>" \
  -d '{...your payload...}'
```

**Note:** Tokens expire after 30 minutes. You'll need to login again to get a new token.

### API Endpoints

#### Security Endpoints
- `POST /security/users` - Create a new user account (requires internal API key in `X-API-Key` header)
- `POST /security/login` - Authenticate and get access token (no authentication required)

#### Protected Endpoints (Authentication required)
- `POST /` - Main endpoint for power allocation calculation

All other HTTP methods (GET, PUT, DELETE, etc.) will return a 405 Method Not Allowed error, except for documentation endpoints.

### Example Usage

#### Complete Workflow

```bash
# Step 1: Create a user (requires internal API key)
curl -X POST "http://localhost:8000/security/users" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: internal-secret-key-change-in-production" \
  -d '{
    "username": "myuser",
    "password": "mypassword123"
  }'

# Step 2: Login to get token
TOKEN=$(curl -X POST "http://localhost:8000/security/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "myuser",
    "password": "mypassword123"
  }' | jq -r '.access_token')

# Step 3: Use the main endpoint with authentication
curl -X POST "http://localhost:8000/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "load": 910,
    "fuels": {
      "gas(euro/MWh)": 13.4,
      "kerosine(euro/MWh)": 50.8,
      "co2(euro/ton)": 20,
      "wind(%)": 60
    },
    "powerplants": [
      {
        "name": "gasfiredbig1",
        "type": "gasfired",
        "efficiency": 0.53,
        "pmin": 100,
        "pmax": 460
      },
      {
        "name": "windpark1",
        "type": "windturbine",
        "efficiency": 1,
        "pmin": 0,
        "pmax": 150
      }
    ]
  }'
```

### API Documentation

Once the server is running, you can access:
- **Swagger UI (Interactive)**: `http://localhost:8000/docs`
- **ReDoc (Alternative)**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

**Using Swagger UI:**
1. Navigate to `http://localhost:8000/docs`
2. Click the "Authorize" button (lock icon) at the top
3. Enter your JWT token (obtained from `/security/login`)
4. Click "Authorize" to authenticate
5. You can now test all protected endpoints directly from the browser

The Swagger UI provides:
- Complete API documentation
- Interactive endpoint testing
- Request/response schema validation
- Authentication support

### Running Tests

Run all tests:
```bash
pytest
```

Run only unit tests:
```bash
pytest tests/unit
```

Run only integration tests:
```bash
pytest tests/integration
```

Run with verbose output:
```bash
pytest -v
```

Run with coverage:
```bash
pytest --cov=src --cov-report=html
```

### Test Structure

- `tests/unit/` - Unit tests for individual components
  - `test_models.py` - Tests for Pydantic models
  - `test_power_allocation.py` - Tests for power allocation service
  - `test_post_service.py` - Tests for post service
- `tests/integration/` - Integration tests
  - `test_api_endpoints.py` - Tests for API endpoints
- `tests/conftest.py` - Shared pytest fixtures
- `tests/test_files/` - Test data files
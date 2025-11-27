"""
Integration tests for security endpoints.
"""


class TestSecurityEndpoint:
    """Test security endpoints."""

    def test_create_user_without_api_key_fails(self, client):
        """Test that creating a user without API key returns 403."""
        user_data = {
            "username": "newuser",
            "password": "newpassword123"
        }
        response = client.post("/security/users", json=user_data)
        assert response.status_code == 403, "test_create_user_without_api_key_fails: missing API key should return 403"
        assert "API key" in response.json()["detail"], "test_create_user_without_api_key_fails: error message should mention API key"

    def test_create_user_with_invalid_api_key_fails(self, client):
        """Test that creating a user with invalid API key returns 403."""
        user_data = {
            "username": "newuser",
            "password": "newpassword123"
        }
        headers = {"X-API-Key": "invalid-key"}
        response = client.post("/security/users", json=user_data, headers=headers)
        assert response.status_code == 403, "test_create_user_with_invalid_api_key_fails: invalid API key should return 403"
        assert "API key" in response.json()["detail"], "test_create_user_with_invalid_api_key_fails: error message should mention API key"

    def test_create_user_with_valid_api_key_succeeds(self, client, internal_api_key_headers):
        """Test that creating a user with valid API key succeeds."""
        user_data = {
            "username": "validuser",
            "password": "validpassword123"
        }
        response = client.post("/security/users", json=user_data, headers=internal_api_key_headers)
        assert response.status_code == 201, "test_create_user_with_valid_api_key_succeeds: valid API key should return 201"
        assert response.json()["username"] == "validuser", "test_create_user_with_valid_api_key_succeeds: response should contain username"

    def test_create_user_duplicate_username_fails(self, client, internal_api_key_headers):
        """Test that creating a user with duplicate username returns 400."""
        user_data = {
            "username": "duplicateuser",
            "password": "password123"
        }
        response1 = client.post("/security/users", json=user_data, headers=internal_api_key_headers)
        assert response1.status_code == 201, "test_create_user_duplicate_username_fails: first creation should succeed"
        
        response2 = client.post("/security/users", json=user_data, headers=internal_api_key_headers)
        assert response2.status_code == 400, "test_create_user_duplicate_username_fails: duplicate username should return 400"
        assert "already exists" in response2.json()["detail"], "test_create_user_duplicate_username_fails: error message should mention username exists"


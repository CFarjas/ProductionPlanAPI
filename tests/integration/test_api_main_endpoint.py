"""
Integration tests for main API endpoint.
"""
import json
from pathlib import Path


class TestAPIMainEndpoint:
    """Test main API endpoint."""
    
    def test_post_root_endpoint(self, client, auth_headers):
        """Test POST request to root endpoint."""
        payload = {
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
                    "name": "gasfiredbig2",
                    "type": "gasfired",
                    "efficiency": 0.51,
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
        }
        
        response = client.post("/", json=payload, headers=auth_headers)
        
        assert response.status_code == 200, "test_post_root_endpoint: POST request should return status 200"
        data = response.json()
        gasfiredbig2 = next(d for d in data if d['name'] == "gasfiredbig2")
        assert gasfiredbig2["p"] == 360, "test_post_root_endpoint: gasfiredbig2 should allocate less power than gasfiredbig1"
        assert isinstance(data, list), "test_post_root_endpoint: response should be a list"
        assert len(data) == 3, "test_post_root_endpoint: response should contain 3 powerplant results"
        
        total = sum(d["p"] for d in data)
        assert abs(total - payload["load"]) < 0.1, "test_post_root_endpoint: allocated power total should match load"
    
    def test_post_root_endpoint_with_test_file(self, client, auth_headers):
        """Test POST request using test file data."""
        test_file = Path(__file__).parent.parent / "test_files" / "inputs" / "payload3.json"
        expected_file = Path(__file__).parent.parent / "test_files" / "outputs" / "response3.json"
        
        with open(test_file) as f:
            payload = json.load(f)
        
        with open(expected_file) as f:
            expected_data = json.load(f)
        
        response = client.post("/", json=payload, headers=auth_headers)
        
        assert response.status_code == 200, "test_post_root_endpoint_with_test_file: POST request should return status 200"
        data = response.json()
        expected_dict = {item["name"]: round(item["p"], 1) for item in expected_data}
        actual_dict = {item["name"]: round(item["p"], 1) for item in data}
        
        assert expected_dict == actual_dict, (
            f"test_post_root_endpoint_with_test_file: results don't match expected response3.json. "
            f"Expected: {expected_dict}, Got: {actual_dict}"
        )

    def test_get_request_rejected(self, client):
        """Test that GET requests are rejected."""
        response = client.get("/")
        assert response.status_code == 405, "test_get_request_rejected: GET request should return status 405"
        assert "not allowed" in response.json()["detail"].lower(), "test_get_request_rejected: error message should indicate method not allowed"
    
    def test_put_request_rejected(self, client):
        """Test that PUT requests are rejected."""
        response = client.put("/", json={})
        assert response.status_code == 405, "test_put_request_rejected: PUT request should return status 405"
    
    def test_delete_request_rejected(self, client):
        """Test that DELETE requests are rejected."""
        response = client.delete("/")
        assert response.status_code == 405, "test_delete_request_rejected: DELETE request should return status 405"
    
    def test_invalid_payload(self, client, auth_headers):
        """Test with invalid payload."""
        response = client.post("/", json={"invalid": "data"}, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_payload: invalid payload should return status 422 (Validation error)"


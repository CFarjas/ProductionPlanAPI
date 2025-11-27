"""
Integration tests for API validation.
"""


class TestAPIValidation:
    """Test API validation."""
    
    def test_missing_required_fields(self, client, auth_headers):
        """Test with missing required fields."""
        response = client.post("/", json={"load": 100}, headers=auth_headers)
        assert response.status_code == 422, "test_missing_required_fields: missing required fields should return status 422"
    
    def test_invalid_plant_type(self, client, auth_headers):
        """Test with invalid plant type."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "invalid_type",
                    "efficiency": 0.5,
                    "pmin": 0,
                    "pmax": 100
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_plant_type: invalid plant type should return status 422"
        data = response.json()
        assert "gasfired" in data['detail'][0]['ctx']['expected'].lower(), "test_invalid_plant_type: error message should include gasfired"
        assert "turbojet" in data['detail'][0]['ctx']['expected'].lower(), "test_invalid_plant_type: error message should include turbojet"
        assert "windturbine" in data['detail'][0]['ctx']['expected'].lower(), "test_invalid_plant_type: error message should include windturbine"

    def test_invalid_plant_type_empty_string(self, client, auth_headers):
        """Test with empty string as plant type."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "",
                    "efficiency": 0.5,
                    "pmin": 0,
                    "pmax": 100
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_plant_type_empty_string: empty string plant type should return status 422"
    
    def test_valid_plant_types(self, client, auth_headers):
        """Test that all valid plant types are accepted."""
        valid_types = ["gasfired", "turbojet", "windturbine"]
        
        for plant_type in valid_types:
            payload = {
                "load": 100,
                "fuels": {
                    "gas(euro/MWh)": 10.0,
                    "kerosine(euro/MWh)": 50.0,
                    "co2(euro/ton)": 0.0,
                    "wind(%)": 0.0
                },
                "powerplants": [
                    {
                        "name": f"test_{plant_type}",
                        "type": plant_type,
                        "efficiency": 0.5,
                        "pmin": 0,
                        "pmax": 100
                    }
                ]
            }
            response = client.post("/", json=payload, headers=auth_headers)
            assert response.status_code == 200, f"Valid type '{plant_type}' should return 200"
    
    def test_invalid_plant_type_case_sensitive(self, client, auth_headers):
        """Test that plant type is case sensitive."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "GasFired",  
                    "efficiency": 0.5,
                    "pmin": 0,
                    "pmax": 100
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_plant_type_case_sensitive: case-sensitive plant type should return status 422"
        data = response.json()
        assert "gasfired', 'turbojet' or 'windturbine'" in data['detail'][0]['msg'].lower(), "test_invalid_plant_type_case_sensitive: error message should mention available types"

    def test_negative_load(self, client, auth_headers):
        """Test with negative load."""
        payload = {
            "load": -100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [                {
                    "name": "test",
                    "type": "windturbine",
                    "efficiency": 1,
                    "pmin": 0,
                    "pmax": 100
                }]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_negative_load: negative load should return status 422"
        data = response.json()
        assert "load must be >= 0" in data["detail"][0]['msg'].lower(), "test_negative_load: error message should indicate load must be >= 0"
    
    def test_invalid_efficiency_negative(self, client, auth_headers):
        """Test with negative efficiency."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "gasfired",
                    "efficiency": -0.1,
                    "pmin": 0,
                    "pmax": 100
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_efficiency_negative: negative efficiency should return status 422"
        data = response.json()
        assert "efficiency must be between 0 and 1" in data["detail"][0]['msg'].lower(), "test_invalid_efficiency_negative: error message should indicate efficiency must be between 0 and 1"
    
    def test_invalid_efficiency_greater_than_one(self, client, auth_headers):
        """Test with efficiency greater than 1."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "gasfired",
                    "efficiency": 1.5,
                    "pmin": 0,
                    "pmax": 100
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_efficiency_greater_than_one: efficiency > 1 should return status 422"
        data = response.json()
        assert "efficiency must be between 0 and 1" in data["detail"][0]['msg'].lower(), "test_invalid_efficiency_greater_than_one: error message should indicate efficiency must be between 0 and 1"
    
    def test_invalid_pmin_negative(self, client, auth_headers):
        """Test with negative pmin."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "gasfired",
                    "efficiency": 0.5,
                    "pmin": -10,
                    "pmax": 100
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_pmin_negative: negative pmin should return status 422"
        data = response.json()
        assert "pmin must be >= 0" in data["detail"][0]['msg'].lower(), "test_invalid_pmin_negative: error message should indicate pmin must be >= 0"
    
    def test_invalid_pmin_greater_than_pmax(self, client, auth_headers):
        """Test with pmin >= pmax."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "gasfired",
                    "efficiency": 0.5,
                    "pmin": 100,
                    "pmax": 50
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_pmin_greater_than_pmax: pmin >= pmax should return status 422"
        data = response.json()
        assert "pmin must be < pmax" in data["detail"][0]['msg'].lower(), "test_invalid_pmin_greater_than_pmax: error message should indicate pmin must be < pmax"
    
    def test_invalid_pmin_equal_pmax(self, client, auth_headers):
        """Test with pmin == pmax."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 13.4,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "wind(%)": 60
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "gasfired",
                    "efficiency": 0.5,
                    "pmin": 100,
                    "pmax": 100
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_pmin_equal_pmax: pmin == pmax should return status 422"
        data = response.json()
        assert "pmin must be < pmax" in data["detail"][0]['msg'].lower(), "test_invalid_pmin_equal_pmax: error message should indicate pmin must be < pmax"
    
    def test_invalid_fuel_field(self, client, auth_headers):
        """Test with invalid fuel field name."""
        payload = {
            "load": 100,
            "fuels": {
                "gas(euro/MWh)": 10.0,
                "kerosine(euro/MWh)": 50.8,
                "co2(euro/ton)": 20,
                "invalid_field": 20.0
            },
            "powerplants": [
                {
                    "name": "test",
                    "type": "gasfired",
                    "efficiency": 0.5,
                    "pmin": 0,
                    "pmax": 100
                }
            ]
        }
        response = client.post("/", json=payload, headers=auth_headers)
        assert response.status_code == 422, "test_invalid_fuel_field: invalid fuel field should return status 422"
        data = response.json()
        assert "field required" in data["detail"][0]['msg'].lower(), "test_invalid_fuel_field: error message should mention invalid fuel field"
        assert "missing" in data["detail"][0]['type'].lower(), "test_invalid_fuel_field: error message should include gas(euro/MWh)"
        assert "wind(%)" in data["detail"][0]['loc'], "test_invalid_fuel_field: error message should include wind(%)"


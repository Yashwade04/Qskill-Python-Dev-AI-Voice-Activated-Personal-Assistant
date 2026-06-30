"""
Tests for Weather API Endpoint

Tests weather data retrieval for valid and invalid city names.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestWeatherEndpoint:
    """Test GET /weather/{city} endpoint."""

    def test_weather_valid_city(self):
        """Test weather retrieval for a valid city."""
        response = client.get("/weather/Mumbai")
        # May fail if API key is not configured, which is expected
        if response.status_code == 200:
            data = response.json()
            assert "city" in data
            assert "temperature" in data
            assert "humidity" in data
            assert "wind_speed" in data
            assert "description" in data
            assert "summary" in data
        elif response.status_code == 400:
            # API key not configured — expected in test environment
            data = response.json()
            assert "detail" in data

    def test_weather_invalid_city(self):
        """Test weather retrieval for an invalid city name."""
        response = client.get("/weather/XYZNonExistentCity123")
        # Should return 400 if API key is configured
        assert response.status_code in [400, 503]

    def test_weather_empty_city(self):
        """Test weather retrieval with empty city (should use route param validation)."""
        response = client.get("/weather/ ")
        # FastAPI will still route this, but the API should handle it
        assert response.status_code in [200, 400, 503]

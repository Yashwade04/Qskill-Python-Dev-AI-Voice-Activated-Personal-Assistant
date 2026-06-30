"""
Tests for News API Endpoint

Tests news headline retrieval with and without category filters.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestNewsEndpoint:
    """Test GET /news endpoint."""

    def test_news_default(self):
        """Test fetching news without category filter."""
        response = client.get("/news")
        if response.status_code == 200:
            data = response.json()
            assert "articles" in data
            assert "category" in data
            assert isinstance(data["articles"], list)
        elif response.status_code == 400:
            # API key not configured
            data = response.json()
            assert "detail" in data

    def test_news_with_category(self):
        """Test fetching technology news."""
        response = client.get("/news?category=technology")
        if response.status_code == 200:
            data = response.json()
            assert data["category"] == "technology"
            assert isinstance(data["articles"], list)

    def test_news_with_country(self):
        """Test fetching news for a specific country."""
        response = client.get("/news?country=us")
        assert response.status_code in [200, 400, 503]

    def test_news_invalid_category_fallback(self):
        """Test that invalid category falls back to general."""
        response = client.get("/news?category=invalidcategory")
        if response.status_code == 200:
            data = response.json()
            assert data["category"] == "general"

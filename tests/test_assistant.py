"""
Tests for Assistant and Intent Detection

Tests the intent detection service and the voice command processing endpoint.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.intent_service import detect_intent

client = TestClient(app)


class TestIntentDetection:
    """Test the intent detection service directly."""

    def test_weather_intent_with_city(self):
        """Test weather intent detection with a city name."""
        result = detect_intent("What's the weather in Mumbai?")
        assert result["intent"] == "weather"
        assert result["params"].get("city") is not None

    def test_weather_intent_temperature(self):
        """Test weather intent from temperature keyword."""
        result = detect_intent("temperature in Delhi")
        assert result["intent"] == "weather"

    def test_news_intent(self):
        """Test news intent detection."""
        result = detect_intent("Read the latest news")
        assert result["intent"] == "news"

    def test_news_intent_with_category(self):
        """Test news intent with category."""
        result = detect_intent("technology news")
        assert result["intent"] == "news"
        assert result["params"].get("category") == "technology"

    def test_reminder_create_intent(self):
        """Test reminder creation intent."""
        result = detect_intent("Set a reminder to buy groceries")
        assert result["intent"] == "reminder_create"
        assert "title" in result["params"]

    def test_reminder_list_intent(self):
        """Test reminder list intent."""
        result = detect_intent("Show my reminders")
        assert result["intent"] == "reminder_list"

    def test_reminder_delete_intent(self):
        """Test reminder deletion intent."""
        result = detect_intent("Delete reminder about meeting")
        assert result["intent"] == "reminder_delete"

    def test_time_intent(self):
        """Test time query intent."""
        result = detect_intent("What time is it?")
        assert result["intent"] == "time"

    def test_greeting_intent(self):
        """Test greeting intent."""
        result = detect_intent("Hello!")
        assert result["intent"] == "greeting"

    def test_help_intent(self):
        """Test help intent."""
        result = detect_intent("What can you do?")
        assert result["intent"] == "help"

    def test_unknown_intent(self):
        """Test unknown input returns unknown intent."""
        result = detect_intent("asdfghjkl qwerty")
        assert result["intent"] == "unknown"


class TestVoiceCommandEndpoint:
    """Test POST /voice-command endpoint."""

    def test_voice_command_greeting(self):
        """Test processing a greeting command."""
        response = client.post("/voice-command", json={
            "command": "Hello!"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["intent"] == "greeting"
        assert len(data["response_text"]) > 0

    def test_voice_command_time(self):
        """Test processing a time query."""
        response = client.post("/voice-command", json={
            "command": "What time is it?"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["intent"] == "time"

    def test_voice_command_help(self):
        """Test processing a help query."""
        response = client.post("/voice-command", json={
            "command": "help"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["intent"] == "help"

    def test_voice_command_empty(self):
        """Test empty command returns validation error."""
        response = client.post("/voice-command", json={
            "command": ""
        })
        assert response.status_code == 422

    def test_voice_command_missing_body(self):
        """Test missing request body returns error."""
        response = client.post("/voice-command")
        assert response.status_code == 422


class TestHistoryEndpoint:
    """Test GET /history endpoint."""

    def test_get_history(self):
        """Test retrieving conversation history."""
        response = client.get("/history")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "conversations" in data
        assert isinstance(data["conversations"], list)

    def test_get_history_with_limit(self):
        """Test history with custom limit."""
        response = client.get("/history?limit=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["conversations"]) <= 5


class TestHealthEndpoint:
    """Test system endpoints."""

    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

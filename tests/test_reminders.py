"""
Tests for Reminder API Endpoints

Tests CRUD operations: create, list, get by ID, and delete reminders.
Uses FastAPI TestClient for integration testing.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Store created reminder IDs for cleanup
created_ids = []


class TestReminderCreate:
    """Test POST /reminders endpoint."""

    def test_create_reminder_success(self):
        """Test creating a valid reminder."""
        response = client.post("/reminders", json={
            "title": "Test Reminder",
            "date": "2026-12-25",
            "time": "10:00",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Reminder"
        assert data["date"] == "2026-12-25"
        assert data["time"] == "10:00"
        assert data["status"] == "active"
        assert "id" in data
        created_ids.append(data["id"])

    def test_create_reminder_missing_title(self):
        """Test creating a reminder without a title fails validation."""
        response = client.post("/reminders", json={
            "date": "2026-12-25",
            "time": "10:00",
        })
        assert response.status_code == 422  # Validation error

    def test_create_reminder_invalid_date_format(self):
        """Test creating a reminder with invalid date format."""
        response = client.post("/reminders", json={
            "title": "Bad Date Reminder",
            "date": "25-12-2026",  # Wrong format
            "time": "10:00",
        })
        assert response.status_code == 422

    def test_create_reminder_invalid_time_format(self):
        """Test creating a reminder with invalid time format."""
        response = client.post("/reminders", json={
            "title": "Bad Time Reminder",
            "date": "2026-12-25",
            "time": "10:00:00",  # Wrong format
        })
        assert response.status_code == 422


class TestReminderList:
    """Test GET /reminders endpoint."""

    def test_list_reminders(self):
        """Test listing all reminders returns a list."""
        response = client.get("/reminders")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_list_reminders_with_status_filter(self):
        """Test filtering reminders by status."""
        response = client.get("/reminders?status=active")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        for reminder in data:
            assert reminder["status"] == "active"


class TestReminderDelete:
    """Test DELETE /reminders/{id} endpoint."""

    def test_delete_reminder_success(self):
        """Test deleting an existing reminder."""
        # First create one
        create_response = client.post("/reminders", json={
            "title": "To Delete",
            "date": "2026-12-25",
            "time": "12:00",
        })
        reminder_id = create_response.json()["id"]

        # Then delete it
        response = client.delete(f"/reminders/{reminder_id}")
        assert response.status_code == 200

    def test_delete_reminder_not_found(self):
        """Test deleting a non-existent reminder returns 404."""
        response = client.delete("/reminders/000000000000000000000000")
        assert response.status_code == 404

    def test_delete_reminder_invalid_id(self):
        """Test deleting with invalid ID format returns 404."""
        response = client.delete("/reminders/invalid-id")
        assert response.status_code == 404


class TestCleanup:
    """Clean up test data."""

    def test_cleanup(self):
        """Delete all test reminders created during tests."""
        for rid in created_ids:
            client.delete(f"/reminders/{rid}")

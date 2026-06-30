"""
Pydantic Models

Defines request/response schemas for all API endpoints.
These models provide automatic validation, serialization, and documentation.
"""

from datetime import datetime, date, time
from typing import Optional, Any
from pydantic import BaseModel, Field


# ─── Reminder Models ────────────────────────────────────────────────────────────

class ReminderCreate(BaseModel):
    """Schema for creating a new reminder."""
    title: str = Field(..., min_length=1, max_length=500, description="Reminder title/description")
    date: str = Field(..., description="Reminder date in YYYY-MM-DD format", pattern=r"^\d{4}-\d{2}-\d{2}$")
    time: str = Field(..., description="Reminder time in HH:MM format", pattern=r"^\d{2}:\d{2}$")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Submit internship project",
                    "date": "2026-07-01",
                    "time": "10:00",
                }
            ]
        }
    }


class ReminderResponse(BaseModel):
    """Schema for returning a reminder."""
    id: str = Field(..., description="Unique reminder ID")
    title: str = Field(..., description="Reminder title/description")
    date: str = Field(..., description="Reminder date (YYYY-MM-DD)")
    time: str = Field(..., description="Reminder time (HH:MM)")
    status: str = Field(default="active", description="Reminder status (active/completed)")
    created_at: str = Field(..., description="Creation timestamp")


# ─── Weather Models ─────────────────────────────────────────────────────────────

class WeatherResponse(BaseModel):
    """Schema for weather API response."""
    city: str = Field(..., description="City name")
    temperature: float = Field(..., description="Temperature in Celsius")
    feels_like: float = Field(..., description="Feels-like temperature in Celsius")
    humidity: int = Field(..., description="Humidity percentage")
    wind_speed: float = Field(..., description="Wind speed in m/s")
    description: str = Field(..., description="Weather description")
    icon: str = Field(default="", description="Weather icon code")
    summary: str = Field(..., description="Human-readable weather summary")


# ─── News Models ────────────────────────────────────────────────────────────────

class NewsArticle(BaseModel):
    """Schema for a single news article."""
    title: str = Field(..., description="Article headline")
    source: str = Field(..., description="News source name")
    description: Optional[str] = Field(None, description="Article description")
    url: str = Field(..., description="Article URL")
    published_at: str = Field(..., description="Publication timestamp")


class NewsResponse(BaseModel):
    """Schema for news API response."""
    category: str = Field(default="general", description="News category")
    articles: list[NewsArticle] = Field(..., description="List of news articles")
    summary: str = Field(..., description="Human-readable news summary")


# ─── Assistant Models ───────────────────────────────────────────────────────────

class VoiceCommandRequest(BaseModel):
    """Schema for submitting a text command to the assistant."""
    command: str = Field(..., min_length=1, max_length=1000, description="Text command to process")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"command": "What's the weather in Mumbai?"},
                {"command": "Set a reminder for meeting at 3 PM tomorrow"},
                {"command": "Read the latest news"},
            ]
        }
    }


class AssistantResponse(BaseModel):
    """Schema for assistant response after processing a command."""
    intent: str = Field(..., description="Detected intent (weather, news, reminder, etc.)")
    response_text: str = Field(..., description="Human-readable response")
    data: Optional[Any] = Field(None, description="Structured response data (if applicable)")
    spoken: bool = Field(default=False, description="Whether the response was spoken aloud via TTS")


# ─── Conversation Models ────────────────────────────────────────────────────────

class ConversationRecord(BaseModel):
    """Schema for a conversation history entry."""
    id: str = Field(..., description="Conversation record ID")
    user_command: str = Field(..., description="User's command text")
    response: str = Field(..., description="Assistant's response text")
    intent: str = Field(default="unknown", description="Detected intent")
    timestamp: str = Field(..., description="Interaction timestamp")


class ConversationHistoryResponse(BaseModel):
    """Schema for conversation history list response."""
    total: int = Field(..., description="Total number of conversations returned")
    conversations: list[ConversationRecord] = Field(..., description="List of conversation records")

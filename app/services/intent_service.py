"""
Intent Detection Service

Analyzes user text commands to determine the requested action (intent)
and extracts relevant parameters using keyword matching and regex patterns.
No ML model required — uses deterministic pattern matching.
"""

import re
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# ─── Intent Definitions ─────────────────────────────────────────────────────────

INTENTS = {
    "weather": {
        "keywords": ["weather", "temperature", "forecast", "temp", "climate", "hot", "cold", "rain"],
        "patterns": [
            r"weather\s+(?:in|for|at|of)\s+(.+)",
            r"temperature\s+(?:in|for|at|of)\s+(.+)",
            r"forecast\s+(?:in|for|at|of)\s+(.+)",
            r"(?:how(?:'s| is) the weather)\s+(?:in|at)\s+(.+)",
            r"(?:what(?:'s| is) the (?:weather|temperature))\s+(?:in|at|of)\s+(.+)",
        ],
    },
    "news": {
        "keywords": ["news", "headlines", "headline", "latest news", "read news", "top stories"],
        "patterns": [
            r"(technology|tech|business|sports|science|health|entertainment)\s+news",
            r"news\s+(?:about|on|in)\s+(\w+)",
            r"read\s+(?:the\s+)?(?:latest\s+)?(technology|tech|business|sports|science|health|entertainment)?\s*news",
        ],
    },
    "reminder_create": {
        "keywords": ["set reminder", "remind me", "add reminder", "create reminder", "set a reminder", "add a reminder"],
        "patterns": [
            r"(?:set|add|create)\s+(?:a\s+)?reminder\s+(?:to|for)\s+(.+?)(?:\s+(?:at|on|by)\s+(.+))?$",
            r"remind\s+me\s+(?:to|about)\s+(.+?)(?:\s+(?:at|on|by)\s+(.+))?$",
        ],
    },
    "reminder_list": {
        "keywords": ["show reminders", "my reminders", "list reminders", "view reminders", "get reminders", "show my reminders"],
        "patterns": [],
    },
    "reminder_delete": {
        "keywords": ["delete reminder", "remove reminder", "cancel reminder", "clear reminder"],
        "patterns": [
            r"(?:delete|remove|cancel|clear)\s+(?:the\s+)?reminder\s+(.+)",
        ],
    },
    "time": {
        "keywords": ["what time", "current time", "time now", "tell me the time", "what's the time"],
        "patterns": [],
    },
    "date": {
        "keywords": ["what date", "today's date", "current date", "what day"],
        "patterns": [],
    },
    "greeting": {
        "keywords": ["hello", "hi", "hey", "good morning", "good afternoon", "good evening", "howdy"],
        "patterns": [],
    },
    "help": {
        "keywords": ["help", "what can you do", "commands", "features", "capabilities"],
        "patterns": [],
    },
}


def detect_intent(text: str) -> dict:
    """
    Analyze a text command and detect the user's intent.

    Args:
        text: The user's text command.

    Returns:
        Dictionary with:
            - intent (str): Detected intent name
            - confidence (str): "high" or "medium"
            - params (dict): Extracted parameters (e.g., city, reminder text)
    """
    text_lower = text.lower().strip()
    logger.info("🔍 Detecting intent for: '%s'", text)

    # Check each intent's keywords and patterns
    for intent_name, intent_config in INTENTS.items():
        # First, try pattern matching (higher confidence)
        for pattern in intent_config.get("patterns", []):
            match = re.search(pattern, text_lower)
            if match:
                params = _extract_params(intent_name, match, text_lower)
                logger.info("✅ Intent detected: %s (pattern match)", intent_name)
                return {
                    "intent": intent_name,
                    "confidence": "high",
                    "params": params,
                }

        # Fall back to keyword matching
        for keyword in intent_config.get("keywords", []):
            if keyword in text_lower:
                params = _extract_params_from_keywords(intent_name, text_lower)
                logger.info("✅ Intent detected: %s (keyword match)", intent_name)
                return {
                    "intent": intent_name,
                    "confidence": "medium",
                    "params": params,
                }

    # No intent matched
    logger.info("❓ No intent matched for: '%s'", text)
    return {
        "intent": "unknown",
        "confidence": "low",
        "params": {},
    }


def _extract_params(intent_name: str, match: re.Match, text: str) -> dict:
    """Extract parameters from a regex match based on the intent type."""
    params = {}
    groups = match.groups()

    if intent_name == "weather" and groups:
        # Clean up city name
        city = groups[0].strip().rstrip("?.!")
        params["city"] = city

    elif intent_name == "news" and groups:
        category = groups[0]
        if category:
            # Normalize "tech" to "technology"
            category = category.strip().lower()
            if category == "tech":
                category = "technology"
            params["category"] = category

    elif intent_name == "reminder_create":
        if groups and groups[0]:
            params["title"] = groups[0].strip()
        if len(groups) > 1 and groups[1]:
            params["datetime_text"] = groups[1].strip()
            parsed = _parse_datetime_text(groups[1].strip())
            params.update(parsed)

    elif intent_name == "reminder_delete" and groups:
        params["search_text"] = groups[0].strip()

    return params


def _extract_params_from_keywords(intent_name: str, text: str) -> dict:
    """Extract parameters using keyword-based heuristics."""
    params = {}

    if intent_name == "weather":
        # Try to find a city name after common prepositions
        city_match = re.search(r"(?:in|for|at|of)\s+([a-zA-Z\s]+)", text)
        if city_match:
            params["city"] = city_match.group(1).strip().rstrip("?.!")
        else:
            params["city"] = "Mumbai"  # Default city

    elif intent_name == "news":
        # Check for category keywords
        categories = ["technology", "tech", "business", "sports", "science", "health", "entertainment"]
        for cat in categories:
            if cat in text:
                params["category"] = "technology" if cat == "tech" else cat
                break

    elif intent_name == "reminder_create":
        # Try to extract reminder text after common phrases
        reminder_match = re.search(
            r"(?:set|add|create)\s+(?:a\s+)?reminder\s+(?:to|for|about)\s+(.+)", text
        )
        if not reminder_match:
            reminder_match = re.search(r"remind\s+me\s+(?:to|about)\s+(.+)", text)
        if reminder_match:
            params["title"] = reminder_match.group(1).strip()

    return params


def _parse_datetime_text(text: str) -> dict:
    """
    Parse natural language date/time references into structured date/time strings.
    
    Handles common patterns like:
        - "tomorrow at 10 AM"
        - "5 PM"
        - "3:30 PM"
        - "tomorrow"
    """
    result = {}
    now = datetime.now()
    text_lower = text.lower().strip()

    # Parse date references
    if "tomorrow" in text_lower:
        tomorrow = now + timedelta(days=1)
        result["date"] = tomorrow.strftime("%Y-%m-%d")
    elif "today" in text_lower:
        result["date"] = now.strftime("%Y-%m-%d")
    else:
        # Default to today if no date specified
        result["date"] = now.strftime("%Y-%m-%d")

    # Parse time references
    time_match = re.search(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|AM|PM)", text_lower)
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2)) if time_match.group(2) else 0
        period = time_match.group(3).lower()

        if period == "pm" and hour != 12:
            hour += 12
        elif period == "am" and hour == 12:
            hour = 0

        result["time"] = f"{hour:02d}:{minute:02d}"
    else:
        # Check for 24-hour format
        time_24_match = re.search(r"(\d{1,2}):(\d{2})", text_lower)
        if time_24_match:
            result["time"] = f"{int(time_24_match.group(1)):02d}:{time_24_match.group(2)}"
        else:
            # Default to current time + 1 hour
            default_time = now + timedelta(hours=1)
            result["time"] = default_time.strftime("%H:%M")

    return result

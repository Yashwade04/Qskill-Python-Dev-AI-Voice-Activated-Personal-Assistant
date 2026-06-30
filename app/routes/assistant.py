"""
Assistant Routes

Core voice assistant endpoints:
  - Process text commands (for Postman/API testing)
  - Activate microphone listening (requires audio hardware)
  - Retrieve conversation history
"""

import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from app.models import (
    VoiceCommandRequest,
    AssistantResponse,
    ConversationHistoryResponse,
    ConversationRecord,
)
from app.services import (
    intent_service,
    reminder_service,
    weather_service,
    news_service,
    conversation_service,
    tts_service,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Assistant"])


@router.post(
    "/voice-command",
    response_model=AssistantResponse,
    summary="Process a text command",
    description="Submit a text command to the assistant. The system detects intent, "
                "executes the requested action, stores the conversation, and returns the response. "
                "Optionally speaks the response through TTS.",
)
async def process_voice_command(request: VoiceCommandRequest):
    """Process a text command and return the assistant's response."""
    command = request.command.strip()
    logger.info("📝 Processing command: '%s'", command)

    try:
        # Step 1: Detect intent
        intent_result = intent_service.detect_intent(command)
        intent = intent_result["intent"]
        params = intent_result["params"]

        # Step 2: Execute the action based on intent
        response_text, data = await _execute_intent(intent, params, command)

        # Step 3: Save conversation to history
        conversation_service.save_conversation(
            user_command=command,
            response=response_text,
            intent=intent,
        )

        # Step 4: Speak the response (non-blocking)
        spoken = False
        try:
            spoken = tts_service.speak(response_text, blocking=False)
        except Exception:
            pass  # TTS failure should not break the API response

        return AssistantResponse(
            intent=intent,
            response_text=response_text,
            data=data,
            spoken=spoken,
        )

    except Exception as e:
        logger.error("❌ Error processing command: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Failed to process command: {str(e)}")


@router.post(
    "/voice-listen",
    response_model=AssistantResponse,
    summary="Listen via microphone and process",
    description="Activate the microphone, listen for a voice command, transcribe it, "
                "detect intent, execute the action, and return the response. "
                "Requires microphone hardware.",
)
async def voice_listen():
    """Activate microphone, listen for command, and process it."""
    try:
        from app.services import speech_service

        # Step 1: Listen from microphone
        transcription = speech_service.listen_from_microphone()

        if not transcription["success"]:
            return AssistantResponse(
                intent="error",
                response_text=transcription["text"],
                data={"engine": transcription["engine"]},
                spoken=False,
            )

        command = transcription["text"]
        logger.info("🎤 Transcribed: '%s' (engine: %s)", command, transcription["engine"])

        # Step 2: Detect intent
        intent_result = intent_service.detect_intent(command)
        intent = intent_result["intent"]
        params = intent_result["params"]

        # Step 3: Execute the action
        response_text, data = await _execute_intent(intent, params, command)

        # Step 4: Save conversation
        conversation_service.save_conversation(
            user_command=command,
            response=response_text,
            intent=intent,
        )

        # Step 5: Speak response
        spoken = False
        try:
            spoken = tts_service.speak(response_text, blocking=False)
        except Exception:
            pass

        return AssistantResponse(
            intent=intent,
            response_text=response_text,
            data={
                **(data or {}),
                "transcription_engine": transcription["engine"],
            },
            spoken=spoken,
        )

    except ImportError:
        raise HTTPException(
            status_code=503,
            detail="Speech recognition not available. Install SpeechRecognition and PyAudio.",
        )
    except Exception as e:
        logger.error("❌ Voice listen error: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Voice listening failed: {str(e)}")


@router.get(
    "/history",
    response_model=ConversationHistoryResponse,
    summary="Get conversation history",
    description="Retrieve the conversation history between the user and the assistant. "
                "Returns the most recent interactions, sorted by timestamp (newest first).",
)
async def get_history(
    limit: int = Query(50, ge=1, le=200, description="Maximum number of records to return"),
):
    """Retrieve conversation history."""
    try:
        conversations = conversation_service.get_history(limit=limit)
        records = [ConversationRecord(**c) for c in conversations]

        return ConversationHistoryResponse(
            total=len(records),
            conversations=records,
        )

    except Exception as e:
        logger.error("❌ Error retrieving history: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {str(e)}")


# ─── Intent Execution Engine ────────────────────────────────────────────────────

async def _execute_intent(intent: str, params: dict, original_command: str) -> tuple[str, dict | None]:
    """
    Execute an action based on the detected intent.

    Args:
        intent: The detected intent name.
        params: Extracted parameters from the command.
        original_command: The original user command text.

    Returns:
        Tuple of (response_text, structured_data).
    """

    if intent == "weather":
        city = params.get("city", "Mumbai")
        try:
            weather_data = weather_service.get_weather(city)
            return weather_data["summary"], weather_data
        except ValueError as e:
            return str(e), None
        except ConnectionError as e:
            return str(e), None

    elif intent == "news":
        category = params.get("category")
        try:
            news_data = news_service.get_top_headlines(category=category)
            return news_data["summary"], news_data
        except ValueError as e:
            return str(e), None
        except ConnectionError as e:
            return str(e), None

    elif intent == "reminder_create":
        title = params.get("title", original_command)
        date = params.get("date", datetime.now().strftime("%Y-%m-%d"))
        time = params.get("time", datetime.now().strftime("%H:%M"))

        reminder = reminder_service.create_reminder(title=title, date=date, time=time)
        response = f"Reminder set: '{reminder['title']}' on {reminder['date']} at {reminder['time']}."
        return response, reminder

    elif intent == "reminder_list":
        reminders = reminder_service.get_reminders(status="active")
        if reminders:
            lines = [f"You have {len(reminders)} active reminder(s):"]
            for i, r in enumerate(reminders, 1):
                lines.append(f"  {i}. {r['title']} — {r['date']} at {r['time']}")
            response = "\n".join(lines)
        else:
            response = "You have no active reminders."
        return response, {"reminders": reminders}

    elif intent == "reminder_delete":
        search_text = params.get("search_text", "")
        if search_text:
            # Search for matching reminders
            matches = reminder_service.search_reminders(search_text)
            if matches:
                # Delete the first match
                deleted = reminder_service.delete_reminder(matches[0]["id"])
                if deleted:
                    return f"Deleted reminder: '{matches[0]['title']}'.", matches[0]
            return f"No reminder found matching '{search_text}'.", None
        return "Please specify which reminder to delete.", None

    elif intent == "time":
        now = datetime.now()
        time_str = now.strftime("%I:%M %p")
        return f"The current time is {time_str}.", {"time": time_str}

    elif intent == "date":
        now = datetime.now()
        date_str = now.strftime("%A, %B %d, %Y")
        return f"Today is {date_str}.", {"date": date_str}

    elif intent == "greeting":
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good morning"
        elif hour < 17:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"
        return (
            f"{greeting}! I'm your voice assistant. "
            f"I can help you with weather updates, news headlines, reminders, and more. "
            f"Try saying 'What's the weather in Mumbai?' or 'Read the latest news'."
        ), None

    elif intent == "help":
        return (
            "Here's what I can do:\n"
            "  🌤️ Weather — 'What's the weather in Mumbai?'\n"
            "  📰 News — 'Read the latest technology news'\n"
            "  📌 Reminders — 'Set a reminder to submit project tomorrow at 10 AM'\n"
            "  📋 List Reminders — 'Show my reminders'\n"
            "  🗑️ Delete Reminders — 'Delete reminder about meeting'\n"
            "  🕐 Time — 'What time is it?'\n"
            "  📅 Date — 'What's today's date?'"
        ), None

    else:
        return (
            f"I'm not sure how to help with that. "
            f"Try asking about the weather, news, or reminders. "
            f"Say 'help' to see all available commands."
        ), None

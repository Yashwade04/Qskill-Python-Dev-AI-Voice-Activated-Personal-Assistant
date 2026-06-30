"""
Conversation Service

Manages conversation history storage and retrieval in MongoDB.
Every interaction with the assistant is logged for review and audit.
"""

import logging
from datetime import datetime
from app.database import get_database

logger = logging.getLogger(__name__)


def save_conversation(user_command: str, response: str, intent: str = "unknown") -> dict:
    """
    Save a conversation interaction to MongoDB.

    Args:
        user_command: The user's original command text.
        response: The assistant's response text.
        intent: The detected intent category.

    Returns:
        The saved conversation document with string ID.
    """
    db = get_database()

    conversation_doc = {
        "user_command": user_command,
        "response": response,
        "intent": intent,
        "timestamp": datetime.utcnow().isoformat(),
    }

    result = db.conversations.insert_one(conversation_doc)
    conversation_doc["id"] = str(result.inserted_id)
    conversation_doc.pop("_id", None)

    logger.info("💬 Conversation saved: intent=%s", intent)
    return conversation_doc


def get_history(limit: int = 50) -> list[dict]:
    """
    Retrieve recent conversation history from MongoDB.

    Args:
        limit: Maximum number of conversations to retrieve (default: 50).

    Returns:
        List of conversation documents, most recent first.
    """
    db = get_database()

    conversations = []
    cursor = db.conversations.find().sort("timestamp", -1).limit(limit)

    for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        conversations.append(doc)

    logger.info("📜 Retrieved %d conversations", len(conversations))
    return conversations


def clear_history() -> int:
    """
    Clear all conversation history from MongoDB.

    Returns:
        Number of deleted conversation records.
    """
    db = get_database()
    result = db.conversations.delete_many({})
    count = result.deleted_count

    logger.info("🧹 Cleared %d conversation records", count)
    return count

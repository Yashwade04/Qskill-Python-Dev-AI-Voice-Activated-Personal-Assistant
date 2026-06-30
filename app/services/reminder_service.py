"""
Reminder Service

Handles all CRUD operations for reminders in MongoDB.
Includes natural language parsing for creating reminders from voice commands.
"""

import logging
from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId
from app.database import get_database

logger = logging.getLogger(__name__)


def create_reminder(title: str, date: str, time: str) -> dict:
    """
    Create a new reminder and store it in MongoDB.

    Args:
        title: Reminder description text.
        date: Date string in YYYY-MM-DD format.
        time: Time string in HH:MM format.

    Returns:
        The created reminder document with string ID.
    """
    db = get_database()

    reminder_doc = {
        "title": title,
        "date": date,
        "time": time,
        "status": "active",
        "created_at": datetime.utcnow().isoformat(),
    }

    result = db.reminders.insert_one(reminder_doc)
    reminder_doc["id"] = str(result.inserted_id)
    reminder_doc.pop("_id", None)

    logger.info("📌 Reminder created: '%s' on %s at %s", title, date, time)
    return reminder_doc


def get_reminders(status: str | None = None) -> list[dict]:
    """
    Retrieve reminders from MongoDB.

    Args:
        status: Optional filter by status ("active", "completed").

    Returns:
        List of reminder documents.
    """
    db = get_database()

    query = {}
    if status:
        query["status"] = status

    reminders = []
    cursor = db.reminders.find(query).sort("date", 1)  # Sort by date ascending

    for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        reminders.append(doc)

    logger.info("📋 Retrieved %d reminders", len(reminders))
    return reminders


def get_reminder_by_id(reminder_id: str) -> dict | None:
    """
    Retrieve a single reminder by ID.

    Args:
        reminder_id: The MongoDB ObjectId as string.

    Returns:
        Reminder document or None if not found.
    """
    db = get_database()

    try:
        doc = db.reminders.find_one({"_id": ObjectId(reminder_id)})
    except InvalidId:
        logger.warning("⚠️ Invalid reminder ID format: %s", reminder_id)
        return None

    if doc:
        doc["id"] = str(doc.pop("_id"))
        return doc
    return None


def delete_reminder(reminder_id: str) -> bool:
    """
    Delete a reminder by ID.

    Args:
        reminder_id: The MongoDB ObjectId as string.

    Returns:
        True if the reminder was deleted, False if not found.
    """
    db = get_database()

    try:
        result = db.reminders.delete_one({"_id": ObjectId(reminder_id)})
    except InvalidId:
        logger.warning("⚠️ Invalid reminder ID format: %s", reminder_id)
        return False

    if result.deleted_count > 0:
        logger.info("🗑️ Reminder deleted: %s", reminder_id)
        return True

    logger.warning("⚠️ Reminder not found for deletion: %s", reminder_id)
    return False


def search_reminders(search_text: str) -> list[dict]:
    """
    Search reminders by title (case-insensitive partial match).

    Args:
        search_text: Text to search for in reminder titles.

    Returns:
        List of matching reminder documents.
    """
    db = get_database()

    query = {"title": {"$regex": search_text, "$options": "i"}}
    reminders = []

    for doc in db.reminders.find(query):
        doc["id"] = str(doc.pop("_id"))
        reminders.append(doc)

    return reminders

"""
Database Module

Manages MongoDB connection lifecycle, provides database access,
and creates indexes for optimal query performance.
"""

import logging
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.database import Database
from pymongo.errors import ConnectionFailure
from app.config import settings

logger = logging.getLogger(__name__)

# Module-level client and database references
_client: MongoClient | None = None
_database: Database | None = None


def connect_to_database() -> None:
    """
    Establish connection to MongoDB and create necessary indexes.
    Called during application startup.
    """
    global _client, _database

    try:
        _client = MongoClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=5000,  # 5 second timeout
            maxPoolSize=50,
        )

        # Verify connection is alive
        _client.admin.command("ping")
        logger.info("✅ Successfully connected to MongoDB at %s", settings.MONGODB_URI)

        _database = _client[settings.DB_NAME]

        # Create indexes for optimal performance
        _create_indexes()

    except (ConnectionFailure, Exception) as e:
        logger.warning(
            "⚠️ MongoDB is not available at %s — %s. "
            "The app will start but database features (reminders, history) won't work. "
            "Please start MongoDB and restart the app.",
            settings.MONGODB_URI, str(e)
        )
        # Don't raise — let the app start without DB
        _client = None
        _database = None


def _create_indexes() -> None:
    """Create database indexes for frequently queried fields."""
    if _database is None:
        return

    # Reminders: index on status and date for efficient filtering
    _database.reminders.create_index([("status", ASCENDING)])
    _database.reminders.create_index([("date", ASCENDING), ("time", ASCENDING)])

    # Conversations: index on timestamp for chronological retrieval
    _database.conversations.create_index([("timestamp", DESCENDING)])

    logger.info("📇 Database indexes created successfully")


def get_database() -> Database:
    """
    Get the active database instance.
    
    Returns:
        Database: The MongoDB database instance.
    
    Raises:
        RuntimeError: If the database connection has not been established.
    """
    if _database is None:
        raise RuntimeError(
            "Database not initialized. Call connect_to_database() first."
        )
    return _database


def close_database_connection() -> None:
    """
    Close the MongoDB connection gracefully.
    Called during application shutdown.
    """
    global _client, _database

    if _client is not None:
        _client.close()
        _client = None
        _database = None
        logger.info("🔌 MongoDB connection closed")

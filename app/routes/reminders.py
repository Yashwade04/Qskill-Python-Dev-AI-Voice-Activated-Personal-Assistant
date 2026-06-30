"""
Reminder Routes

REST API endpoints for managing reminders.
Supports create, read, and delete operations with MongoDB storage.
"""

import logging
from fastapi import APIRouter, HTTPException, Query
from app.models import ReminderCreate, ReminderResponse
from app.services import reminder_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reminders", tags=["Reminders"])


@router.post(
    "",
    response_model=ReminderResponse,
    status_code=201,
    summary="Create a new reminder",
    description="Create a new reminder with a title, date (YYYY-MM-DD), and time (HH:MM). "
                "The reminder is stored in MongoDB with an 'active' status.",
)
async def create_reminder(reminder: ReminderCreate):
    """Create a new reminder and store it in the database."""
    try:
        result = reminder_service.create_reminder(
            title=reminder.title,
            date=reminder.date,
            time=reminder.time,
        )
        return ReminderResponse(**result)

    except Exception as e:
        logger.error("❌ Error creating reminder: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Failed to create reminder: {str(e)}")


@router.get(
    "",
    response_model=list[ReminderResponse],
    summary="List all reminders",
    description="Retrieve all reminders from the database. "
                "Optionally filter by status ('active' or 'completed').",
)
async def list_reminders(
    status: str | None = Query(None, description="Filter by status: 'active' or 'completed'"),
):
    """Retrieve all reminders with optional status filtering."""
    try:
        reminders = reminder_service.get_reminders(status=status)
        return [ReminderResponse(**r) for r in reminders]

    except Exception as e:
        logger.error("❌ Error listing reminders: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Failed to retrieve reminders: {str(e)}")


@router.get(
    "/{reminder_id}",
    response_model=ReminderResponse,
    summary="Get a specific reminder",
    description="Retrieve a single reminder by its MongoDB ObjectId.",
)
async def get_reminder(reminder_id: str):
    """Get a specific reminder by ID."""
    reminder = reminder_service.get_reminder_by_id(reminder_id)

    if reminder is None:
        raise HTTPException(status_code=404, detail=f"Reminder with ID '{reminder_id}' not found.")

    return ReminderResponse(**reminder)


@router.delete(
    "/{reminder_id}",
    summary="Delete a reminder",
    description="Delete a reminder by its MongoDB ObjectId.",
)
async def delete_reminder(reminder_id: str):
    """Delete a reminder by ID."""
    deleted = reminder_service.delete_reminder(reminder_id)

    if not deleted:
        raise HTTPException(status_code=404, detail=f"Reminder with ID '{reminder_id}' not found.")

    return {"message": f"Reminder '{reminder_id}' deleted successfully."}

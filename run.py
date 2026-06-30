"""
Voice Assistant — Application Entry Point

Launches the FastAPI server using Uvicorn with hot-reload enabled.
Usage: python run.py
"""

import uvicorn
from app.config import settings


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level="info",
    )

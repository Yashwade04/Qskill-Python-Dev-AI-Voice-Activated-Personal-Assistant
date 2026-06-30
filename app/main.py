"""
Voice Assistant — FastAPI Application

Main application module that:
  - Configures the FastAPI app with metadata
  - Sets up CORS middleware
  - Manages database lifecycle (startup/shutdown)
  - Registers all API routers
  - Serves the static HTML dashboard
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.database import connect_to_database, close_database_connection
from app.routes import reminders, weather, news, assistant

# ─── Logging Configuration ──────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-8s │ %(name)-30s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


# ─── Application Lifespan ───────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown events."""
    # Startup
    logger.info("🚀 Starting Voice Assistant API...")
    connect_to_database()
    logger.info("✅ Application started successfully")

    yield

    # Shutdown
    logger.info("🛑 Shutting down Voice Assistant API...")
    close_database_connection()
    logger.info("👋 Application shut down gracefully")


# ─── FastAPI Application ────────────────────────────────────────────────────────

app = FastAPI(
    title="Voice Assistant API",
    description=(
        "🎙️ An AI-powered Voice-Activated Personal Assistant that can understand "
        "voice commands, set reminders, check weather, read news, and maintain "
        "conversation history.\n\n"
        "**Features:**\n"
        "- 🌤️ Weather information via OpenWeatherMap\n"
        "- 📰 News headlines via NewsAPI\n"
        "- 📌 Reminder management with MongoDB\n"
        "- 🎤 Speech recognition (Google / Whisper)\n"
        "- 🔊 Text-to-speech responses\n"
        "- 💬 Conversation history tracking\n\n"
        "Built with FastAPI, MongoDB, and Python."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ─── CORS Middleware ─────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Register Routers ───────────────────────────────────────────────────────────

app.include_router(assistant.router)
app.include_router(reminders.router)
app.include_router(weather.router)
app.include_router(news.router)


# ─── Static Files (Dashboard) ───────────────────────────────────────────────────

# Serve static files for the HTML dashboard
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# ─── Root Endpoint ──────────────────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
async def root():
    """Serve the HTML dashboard or return API info."""
    index_path = static_dir / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {
        "name": "Voice Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "dashboard": "Dashboard not found. Ensure static/index.html exists.",
    }


@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "service": "Voice Assistant API",
        "version": "1.0.0",
    }

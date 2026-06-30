"""
Weather Routes

REST API endpoint for fetching current weather data.
Uses OpenWeatherMap API integration.
"""

import logging
from fastapi import APIRouter, HTTPException
from app.models import WeatherResponse
from app.services import weather_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get(
    "/{city}",
    response_model=WeatherResponse,
    summary="Get current weather for a city",
    description="Fetch current weather conditions for a specified city using OpenWeatherMap API. "
                "Returns temperature (Celsius), humidity, wind speed, and weather description.",
)
async def get_weather(city: str):
    """Get current weather information for the specified city."""
    try:
        weather_data = weather_service.get_weather(city)
        return WeatherResponse(**weather_data)

    except ValueError as e:
        logger.warning("⚠️ Weather API error: %s", str(e))
        raise HTTPException(status_code=400, detail=str(e))

    except ConnectionError as e:
        logger.error("❌ Weather service connection error: %s", str(e))
        raise HTTPException(status_code=503, detail=str(e))

    except Exception as e:
        logger.error("❌ Unexpected weather error: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather data: {str(e)}")

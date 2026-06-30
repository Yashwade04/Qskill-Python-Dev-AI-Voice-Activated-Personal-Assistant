"""
Weather Service

Integrates with OpenWeatherMap API to fetch current weather data.
Returns structured weather information with human-readable summaries.
"""

import logging
import requests
from app.config import settings

logger = logging.getLogger(__name__)

# OpenWeatherMap API endpoint
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather(city: str) -> dict:
    """
    Fetch current weather data for a given city.

    Args:
        city: Name of the city to get weather for.

    Returns:
        Dictionary with weather data including temperature, humidity,
        wind speed, description, and a human-readable summary.

    Raises:
        ValueError: If the API key is not configured.
        ConnectionError: If the API request fails.
    """
    if not settings.OPENWEATHER_API_KEY:
        raise ValueError(
            "OpenWeatherMap API key is not configured. "
            "Please set OPENWEATHER_API_KEY in your .env file."
        )

    params = {
        "q": city,
        "appid": settings.OPENWEATHER_API_KEY,
        "units": "metric",  # Celsius
    }

    logger.info("🌤️ Fetching weather for: %s", city)

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)

        if response.status_code == 404:
            raise ValueError(f"City '{city}' not found. Please check the city name.")

        if response.status_code == 401:
            raise ValueError("Invalid OpenWeatherMap API key. Please check your configuration.")

        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        raise ConnectionError("Weather API request timed out. Please try again.")
    except requests.exceptions.ConnectionError:
        raise ConnectionError("Unable to connect to weather service. Check your internet connection.")

    # Parse the response
    weather_info = {
        "city": data.get("name", city),
        "temperature": round(data["main"]["temp"], 1),
        "feels_like": round(data["main"]["feels_like"], 1),
        "humidity": data["main"]["humidity"],
        "wind_speed": round(data["wind"]["speed"], 1),
        "description": data["weather"][0]["description"].title(),
        "icon": data["weather"][0].get("icon", ""),
    }

    # Generate human-readable summary
    weather_info["summary"] = (
        f"The current temperature in {weather_info['city']} is {weather_info['temperature']}°C "
        f"with {weather_info['description'].lower()}. "
        f"It feels like {weather_info['feels_like']}°C. "
        f"Humidity is at {weather_info['humidity']}% "
        f"and wind speed is {weather_info['wind_speed']} m/s."
    )

    logger.info("✅ Weather data retrieved for %s: %s°C", weather_info["city"], weather_info["temperature"])
    return weather_info

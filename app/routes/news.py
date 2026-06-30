"""
News Routes

REST API endpoint for fetching top news headlines.
Uses NewsAPI integration with optional category filtering.
"""

import logging
from fastapi import APIRouter, HTTPException, Query
from app.models import NewsResponse
from app.services import news_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/news", tags=["News"])


@router.get(
    "",
    response_model=NewsResponse,
    summary="Get top news headlines",
    description="Fetch top 5 news headlines from NewsAPI. "
                "Optionally filter by category: general, business, entertainment, "
                "health, science, sports, technology.",
)
async def get_news(
    category: str | None = Query(
        None,
        description="News category: general, business, entertainment, health, science, sports, technology",
    ),
    country: str = Query(
        "in",
        description="Country code for regional news (default: 'in' for India)",
    ),
):
    """Get top news headlines with optional category filtering."""
    try:
        news_data = news_service.get_top_headlines(category=category, country=country)
        return NewsResponse(**news_data)

    except ValueError as e:
        logger.warning("⚠️ News API error: %s", str(e))
        raise HTTPException(status_code=400, detail=str(e))

    except ConnectionError as e:
        logger.error("❌ News service connection error: %s", str(e))
        raise HTTPException(status_code=503, detail=str(e))

    except Exception as e:
        logger.error("❌ Unexpected news error: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Failed to fetch news: {str(e)}")

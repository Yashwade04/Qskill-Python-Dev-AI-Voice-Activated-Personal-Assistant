"""
News Service

Integrates with NewsAPI to fetch top headlines.
Supports category filtering and returns structured article data.
"""

import logging
import requests
from app.config import settings

logger = logging.getLogger(__name__)

# NewsAPI endpoint
BASE_URL = "https://newsapi.org/v2/top-headlines"

# Valid categories supported by NewsAPI
VALID_CATEGORIES = [
    "general", "business", "entertainment", "health",
    "science", "sports", "technology",
]


def get_top_headlines(category: str | None = None, country: str = "in") -> dict:
    """
    Fetch top news headlines from NewsAPI.

    Args:
        category: News category to filter by (e.g., technology, business, sports).
                  If None, returns general top headlines.
        country: Country code for regional news (default: "in" for India).

    Returns:
        Dictionary with articles list, category, and a human-readable summary.

    Raises:
        ValueError: If the API key is not configured or category is invalid.
        ConnectionError: If the API request fails.
    """
    if not settings.NEWS_API_KEY:
        raise ValueError(
            "NewsAPI key is not configured. "
            "Please set NEWS_API_KEY in your .env file."
        )

    # Validate category
    if category and category.lower() not in VALID_CATEGORIES:
        category = "general"

    params = {
        "apiKey": settings.NEWS_API_KEY,
        "country": country,
        "pageSize": 5,  # Return top 5 headlines
    }

    if category:
        params["category"] = category.lower()

    logger.info("📰 Fetching news: category=%s, country=%s", category or "general", country)

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)

        if response.status_code == 401:
            raise ValueError("Invalid NewsAPI key. Please check your configuration.")

        if response.status_code == 429:
            raise ValueError("NewsAPI rate limit exceeded. Please try again later.")

        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        raise ConnectionError("News API request timed out. Please try again.")
    except requests.exceptions.ConnectionError:
        raise ConnectionError("Unable to connect to news service. Check your internet connection.")

    # Parse articles
    articles = []
    for article in data.get("articles", [])[:5]:
        articles.append({
            "title": article.get("title", "No title"),
            "source": article.get("source", {}).get("name", "Unknown"),
            "description": article.get("description"),
            "url": article.get("url", ""),
            "published_at": article.get("publishedAt", ""),
        })

    # Generate human-readable summary
    effective_category = category or "general"
    if articles:
        headlines = "\n".join(
            f"  {i+1}. {a['title']} — {a['source']}"
            for i, a in enumerate(articles)
        )
        summary = f"Here are the top {len(articles)} {effective_category} headlines:\n{headlines}"
    else:
        summary = f"No {effective_category} news articles found at the moment."

    result = {
        "category": effective_category,
        "articles": articles,
        "summary": summary,
    }

    logger.info("✅ Retrieved %d news articles", len(articles))
    return result

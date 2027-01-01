import os

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

from .base import BaseCollector, CollectorError


load_dotenv()


class NewsCollector(BaseCollector):

    BASE_URL = "https://newsapi.org/v2/everything"

    def __init__(self):

        super().__init__()

        self.api_key = os.getenv(
            "NEWS_API_KEY"
        )

        if not self.api_key:
            raise CollectorError(
                "NEWS_API_KEY is missing"
            )

    def fetch_news(
        self,
        query: str = "cryptocurrency",
        days: int = 7,
        page_size: int = 20
    ):

        if not query or not query.strip():
            raise ValueError("query cannot be empty")

        if not 1 <= days <= 30:
            raise ValueError(
                "days must be between 1 and 30"
            )

        if not 1 <= page_size <= 100:
            raise ValueError(
                "page_size must be between 1 and 100"
            )

        from_date = (
            datetime.now(timezone.utc)
            - timedelta(days=days)
        ).date().isoformat()

        params = {
            "q": query,
            "from": from_date,
            "sortBy": "publishedAt",
            "pageSize": page_size,
            "language": "en",
            "apiKey": self.api_key
        }

        result = self.get(
            self.BASE_URL,
            params=params
        )

        if result.get("status") != "ok":
            raise CollectorError(
                result.get(
                    "message",
                    "NewsAPI request failed"
                )
            )

        articles = []

        for article in result.get(
            "articles", []
        ):

            source = article.get("source") or {}

            articles.append({

                "title": article.get("title"),

                "description": article.get(
                    "description"
                ),

                "content": article.get(
                    "content"
                ),

                "url": article.get("url"),

                "publisher": source.get(
                    "name"
                ),

                "published_at": article.get(
                    "publishedAt"
                ),

                "author": article.get(
                    "author"
                ),

                "image_url": article.get(
                    "urlToImage"
                )
            })

        return self.success(
            source="newsapi",
            asset=query,
            data={
                "articles": articles,
                "total_results": result.get(
                    "totalResults", 0
                )
            },
            metadata={
                "type": "financial_news",
                "query": query,
                "days": days,
                "language": "en"
            }
        )
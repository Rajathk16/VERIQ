import os

from dotenv import load_dotenv

from .base import BaseCollector, CollectorError


load_dotenv()


class CryptoCollector(BaseCollector):

    BASE_URL = "https://api.coingecko.com/api/v3"

    def __init__(self):

        super().__init__()

        self.api_key = os.getenv(
            "COINGECKO_API_KEY"
        )

        if not self.api_key:
            raise CollectorError(
                "COINGECKO_API_KEY is missing"
            )

        self.headers = {
            "x-cg-demo-api-key": self.api_key
        }

    def fetch_market(
        self,
        coin_id: str = "bitcoin",
        currency: str = "usd"
    ):

        url = f"{self.BASE_URL}/coins/markets"

        params = {
            "vs_currency": currency.lower(),
            "ids": coin_id.lower(),
            "sparkline": "false"
        }

        result = self.get(
            url,
            params=params,
            headers=self.headers
        )

        if not result:
            raise CollectorError(
                f"No market data found for {coin_id}"
            )

        coin = result[0]

        data = {
            "id": coin.get("id"),
            "name": coin.get("name"),
            "symbol": coin.get("symbol"),
            "currency": currency.upper(),

            "current_price": coin.get(
                "current_price"
            ),

            "market_cap": coin.get(
                "market_cap"
            ),

            "total_volume": coin.get(
                "total_volume"
            ),

            "price_change_24h": coin.get(
                "price_change_24h"
            ),

            "price_change_percentage_24h": coin.get(
                "price_change_percentage_24h"
            ),

            "high_24h": coin.get("high_24h"),
            "low_24h": coin.get("low_24h"),

            "circulating_supply": coin.get(
                "circulating_supply"
            ),

            "total_supply": coin.get(
                "total_supply"
            ),

            "last_updated": coin.get(
                "last_updated"
            )
        }

        return self.success(
            source="coingecko",
            asset=coin_id,
            data=data,
            metadata={
                "type": "crypto_market",
                "currency": currency.upper()
            }
        )

    def fetch_history(
        self,
        coin_id: str = "bitcoin",
        currency: str = "usd",
        days: int = 7
    ):

        if not 1 <= days <= 365:
            raise ValueError(
                "days must be between 1 and 365"
            )

        url = (
            f"{self.BASE_URL}/coins/"
            f"{coin_id}/market_chart"
        )

        params = {
            "vs_currency": currency.lower(),
            "days": days
        }

        result = self.get(
            url,
            params=params,
            headers=self.headers
        )

        data = {
            "prices": [
                {
                    "timestamp_ms": item[0],
                    "value": item[1]
                }
                for item in result.get("prices", [])
            ],

            "market_caps": [
                {
                    "timestamp_ms": item[0],
                    "value": item[1]
                }
                for item in result.get("market_caps", [])
            ],

            "total_volumes": [
                {
                    "timestamp_ms": item[0],
                    "value": item[1]
                }
                for item in result.get("total_volumes", [])
            ]
        }

        return self.success(
            source="coingecko",
            asset=coin_id,
            data=data,
            metadata={
                "type": "crypto_history",
                "days": days,
                "currency": currency.upper()
            }
        )
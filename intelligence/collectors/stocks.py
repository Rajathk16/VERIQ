import os

from dotenv import load_dotenv

from .base import BaseCollector, CollectorError


load_dotenv()


class StockCollector(BaseCollector):

    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self):

        super().__init__()

        self.api_key = os.getenv(
            "ALPHA_VANTAGE_API_KEY"
        )

        if not self.api_key:
            raise CollectorError(
                "ALPHA_VANTAGE_API_KEY is missing"
            )

    def fetch_daily(
        self,
        symbol: str,
        outputsize: str = "compact"
    ):

        if outputsize not in ("compact", "full"):
            raise ValueError(
                "outputsize must be compact or full"
            )

        params = {
            "function": "TIME_SERIES_DAILY",
            "symbol": symbol.upper(),
            "outputsize": outputsize,
            "apikey": self.api_key
        }

        result = self.get(
            self.BASE_URL,
            params=params
        )

        if "Error Message" in result:
            raise CollectorError(
                result["Error Message"]
            )

        if "Note" in result:
            raise CollectorError(
                "Alpha Vantage rate limit reached: "
                + result["Note"]
            )

        if "Information" in result:
            raise CollectorError(
                "Alpha Vantage information: "
                + result["Information"]
            )

        time_series = result.get(
            "Time Series (Daily)"
        )

        if not time_series:
            raise CollectorError(
                "No daily stock data returned. "
                "Check the symbol and API access."
            )

        records = []

        for date, values in sorted(
            time_series.items()
        ):

            records.append({
                "date": date,

                "open": float(
                    values["1. open"]
                ),

                "high": float(
                    values["2. high"]
                ),

                "low": float(
                    values["3. low"]
                ),

                "close": float(
                    values["4. close"]
                ),

                "volume": int(
                    values["5. volume"]
                )
            })

        return self.success(
            source="alpha_vantage",
            asset=symbol.upper(),
            data={
                "candles": records
            },
            metadata={
                "type": "stock_daily",
                "interval": "1day",
                "outputsize": outputsize,
                "timezone": "provider_date"
            }
        )
import os 
import requests

from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

from datetime import datetime, timezone
from typing import Any, Dict


class CollectorError(Exception):
    """Raised when a data collector fails."""


class BaseCollector:

    def __init__(self, timeout: int = 20):
        self.timeout = timeout

        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "VERIQ-Intelligence/1.0"
        })

    def get(
        self,
        url: str,
        params: dict = None,
        headers: dict = None
    ) -> Any:

        try:
            response = self.session.get(
                url,
                params=params,
                headers=headers,
                timeout=self.timeout
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, (dict, list)):
                raise CollectorError(
                    "Unexpected API response format"
                )

            return data

        except requests.Timeout as exc:
            raise CollectorError(
                f"API request timed out: {url}"
            ) from exc

        except requests.RequestException as exc:
            raise CollectorError(
                f"API request failed: {exc}"
            ) from exc

        except ValueError as exc:
            raise CollectorError(
                "API returned invalid JSON"
            ) from exc

    @staticmethod
    def timestamp():

        return datetime.now(
            timezone.utc
        ).isoformat()

    @staticmethod
    def success(
        source: str,
        asset: str,
        data: Any,
        metadata: Dict = None
    ) -> Dict:

        return {
            "source": source,
            "asset": asset,
            "fetched_at": BaseCollector.timestamp(),
            "data": data,
            "metadata": metadata or {}
        }
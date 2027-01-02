import math
from typing import List, Dict, Any, Optional


class AnomalyDetector:
    """
    VERIQ Statistical Anomaly Detection Engine.

    Identifies unusual price and volume observations.
    Does not predict future market movements.
    """

    @staticmethod
    def z_score(
        values: List[float],
        threshold: float = 2.0
    ) -> Dict[str, Any]:

        if not values:
            raise ValueError("Values cannot be empty")

        if threshold <= 0:
            raise ValueError("Threshold must be positive")

        if any(
            not isinstance(v, (int, float))
            or isinstance(v, bool)
            or not math.isfinite(v)
            for v in values
        ):
            raise ValueError("Values must be finite numbers")

        mean = sum(values) / len(values)

        if len(values) < 2:
            return {
                "value": values[-1],
                "z_score": None,
                "is_anomaly": False
            }

        variance = sum(
            (v - mean) ** 2
            for v in values
        ) / (len(values) - 1)

        std_dev = math.sqrt(variance)

        if std_dev == 0:

            return {
                "value": values[-1],
                "z_score": None,
                "is_anomaly": False
            }

        score = (
            values[-1] - mean
        ) / std_dev

        return {
            "value": values[-1],
            "z_score": score,
            "is_anomaly": abs(score) >= threshold
        }

    @staticmethod
    def robust_z_score(
        values: List[float],
        threshold: float = 3.5
    ) -> Dict[str, Any]:

        if not values:
            raise ValueError("Values cannot be empty")

        if threshold <= 0:
            raise ValueError("Threshold must be positive")

        if any(
            not isinstance(v, (int, float))
            or isinstance(v, bool)
            or not math.isfinite(v)
            for v in values
        ):
            raise ValueError("Values must be finite numbers")

        sorted_values = sorted(values)

        n = len(sorted_values)

        def median(items):

            middle = len(items) // 2

            if len(items) % 2:
                return items[middle]

            return (
                items[middle - 1]
                + items[middle]
            ) / 2

        center = median(sorted_values)

        deviations = [
            abs(value - center)
            for value in values
        ]

        mad = median(sorted(deviations))

        if mad == 0:

            return {
                "value": values[-1],
                "median": center,
                "robust_z_score": None,
                "is_anomaly": False
            }

        score = (
            0.6745 * (values[-1] - center) / mad
        )

        return {
            "value": values[-1],
            "median": center,
            "robust_z_score": score,
            "is_anomaly": abs(score) >= threshold
        }

    @staticmethod
    def _baseline_z_score(
        baseline: List[float],
        latest: float,
        threshold: float = 2.0
    ) -> Dict[str, Any]:

        if threshold <= 0:
            raise ValueError("Threshold must be positive")

        if len(baseline) < 2:
            return {
                "value": latest,
                "z_score": None,
                "is_anomaly": False
            }

        mean = sum(baseline) / len(baseline)

        variance = sum(
            (v - mean) ** 2
            for v in baseline
        ) / (len(baseline) - 1)

        std_dev = math.sqrt(variance)

        if std_dev == 0:
            return {
                "value": latest,
                "z_score": None,
                "is_anomaly": False
            }

        score = (latest - mean) / std_dev

        return {
            "value": latest,
            "z_score": score,
            "is_anomaly": abs(score) >= threshold
        }

    @staticmethod
    def detect_price_anomaly(
        prices: List[float],
        window: int = 20,
        threshold: float = 2.0
    ) -> Dict[str, Any]:

        if window < 2:
            raise ValueError("Window must be at least 2")

        if any(
            not isinstance(p, (int, float))
            or isinstance(p, bool)
            or not math.isfinite(p)
            or p <= 0
            for p in prices
        ):
            raise ValueError(
                "Prices must be finite positive numbers"
            )

        if len(prices) < window + 2:

            return {
                "is_anomaly": False,
                "reason": "Insufficient historical data",
                "z_score": None
            }

        returns = []

        for i in range(1, len(prices)):

            change = (
                (prices[i] - prices[i - 1])
                / prices[i - 1]
            ) * 100

            returns.append(change)

        # Compare the latest return against baseline returns only.
        baseline = returns[-(window + 1):-1]

        latest_return = returns[-1]

        result = AnomalyDetector._baseline_z_score(
            baseline,
            latest_return,
            threshold
        )

        return {
            "is_anomaly": result["is_anomaly"],
            "latest_return_percentage": latest_return,
            "z_score": result["z_score"],
            "threshold": threshold,
            "window": window
        }

    @staticmethod
    def detect_volume_anomaly(
        volumes: List[float],
        window: int = 20,
        threshold: float = 2.0
    ) -> Dict[str, Any]:

        if window < 2:
            raise ValueError("Window must be at least 2")

        if any(
            not isinstance(v, (int, float))
            or isinstance(v, bool)
            or not math.isfinite(v)
            or v < 0
            for v in volumes
        ):
            raise ValueError(
                "Volumes must be finite non-negative numbers"
            )

        if len(volumes) < window + 1:

            return {
                "is_anomaly": False,
                "reason": "Insufficient historical data",
                "z_score": None
            }

        baseline = volumes[-(window + 1):-1]

        latest_volume = volumes[-1]

        result = AnomalyDetector._baseline_z_score(
            baseline,
            latest_volume,
            threshold
        )

        return {
            "is_anomaly": result["is_anomaly"],
            "latest_volume": latest_volume,
            "z_score": result["z_score"],
            "threshold": threshold,
            "window": window
        }

    @staticmethod
    def analyze(
        prices: List[float],
        volumes: Optional[List[float]] = None,
        window: int = 20
    ) -> Dict[str, Any]:

        if len(prices) < 2:
            raise ValueError(
                "At least two prices are required"
            )

        price_result = (
            AnomalyDetector.detect_price_anomaly(
                prices,
                window=window
            )
        )

        result = {
            "price_anomaly": price_result
        }

        if volumes is not None:

            if len(volumes) != len(prices):
                raise ValueError(
                    "Prices and volumes must have matching lengths"
                )

            volume_result = (
                AnomalyDetector.detect_volume_anomaly(
                    volumes,
                    window=window
                )
            )

            result["volume_anomaly"] = volume_result

        anomalies = []

        if price_result["is_anomaly"]:

            anomalies.append({
                "type": "price",
                "severity": "statistical_outlier",
                "details": price_result
            })

        if (
            volumes is not None
            and result["volume_anomaly"]["is_anomaly"]
        ):

            anomalies.append({
                "type": "volume",
                "severity": "statistical_outlier",
                "details": result["volume_anomaly"]
            })

        result["anomalies"] = anomalies

        result["has_anomaly"] = bool(anomalies)

        return result

    @staticmethod
    def analyze_collected_data(
        history_result: Dict[str, Any]
    ) -> Dict[str, Any]:

        if not isinstance(history_result, dict):
            raise ValueError("Expected a collector response")

        data = history_result.get("data", {})

        if "prices" in data:

            prices = [
                item["value"]
                for item in data["prices"]
            ]

            volume_items = data.get(
                "total_volumes", []
            )

            volumes = (
                [item["value"] for item in volume_items]
                if volume_items
                else None
            )

        elif "candles" in data:

            prices = [
                item["close"]
                for item in data["candles"]
            ]

            volumes = [
                item["volume"]
                for item in data["candles"]
            ]

        else:

            raise ValueError(
                "Unsupported collector data format"
            )

        return {
            "source": history_result.get("source"),
            "asset": history_result.get("asset"),
            "anomaly_analysis": AnomalyDetector.analyze(
                prices,
                volumes
            )
        }
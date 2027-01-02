import math
from typing import List, Optional, Dict, Any


class QuantAnalyzer:
    """
    VERIQ Quantitative Analysis Engine.

    Accepts numerical price and volume data.
    Does not fetch data or make investment predictions.
    """

    @staticmethod
    def _validate_prices(prices: List[float]):

        if not prices:
            raise ValueError("Price data cannot be empty")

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

    @staticmethod
    def _calculate_ema(
        values: List[float],
        period: int
    ) -> Optional[float]:

        if period <= 0:
            raise ValueError("Period must be positive")

        if len(values) < period:
            return None

        multiplier = 2 / (period + 1)

        ema_value = sum(
            values[:period]
        ) / period

        for value in values[period:]:

            ema_value = (
                value * multiplier
                + ema_value * (1 - multiplier)
            )

        return ema_value

    @staticmethod
    def sma(
        prices: List[float],
        period: int = 14
    ) -> Optional[float]:

        QuantAnalyzer._validate_prices(prices)

        if period <= 0:
            raise ValueError("Period must be positive")

        if len(prices) < period:
            return None

        values = prices[-period:]

        return sum(values) / period

    @staticmethod
    def ema(
        prices: List[float],
        period: int = 14
    ) -> Optional[float]:

        QuantAnalyzer._validate_prices(prices)

        return QuantAnalyzer._calculate_ema(
            prices,
            period
        )

    @staticmethod
    def calculate_returns(
        prices: List[float]
    ) -> List[float]:

        QuantAnalyzer._validate_prices(prices)

        returns = []

        for i in range(1, len(prices)):

            previous = prices[i - 1]
            current = prices[i]

            change = (
                (current - previous) / previous
            ) * 100

            returns.append(change)

        return returns

    @staticmethod
    def volatility(
        prices: List[float],
        annualize: bool = False,
        periods_per_year: int = 365
    ) -> Optional[float]:

        returns = QuantAnalyzer.calculate_returns(
            prices
        )

        if len(returns) < 2:
            return None

        mean_return = sum(returns) / len(returns)

        variance = sum(
            (r - mean_return) ** 2
            for r in returns
        ) / (len(returns) - 1)

        result = math.sqrt(variance)

        if annualize:

            if periods_per_year <= 0:
                raise ValueError(
                    "periods_per_year must be positive"
                )

            result *= math.sqrt(periods_per_year)

        return result

    @staticmethod
    def rsi(
        prices: List[float],
        period: int = 14
    ) -> Optional[float]:

        QuantAnalyzer._validate_prices(prices)

        if period <= 0:
            raise ValueError("Period must be positive")

        if len(prices) <= period:
            return None

        gains = []
        losses = []

        for i in range(1, len(prices)):

            difference = prices[i] - prices[i - 1]

            gains.append(max(difference, 0))
            losses.append(max(-difference, 0))

        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period

        for i in range(period, len(gains)):

            avg_gain = (
                avg_gain * (period - 1)
                + gains[i]
            ) / period

            avg_loss = (
                avg_loss * (period - 1)
                + losses[i]
            ) / period

        if avg_loss == 0:

            if avg_gain == 0:
                return 50.0

            return 100.0

        relative_strength = avg_gain / avg_loss

        return 100 - (
            100 / (1 + relative_strength)
        )

    @staticmethod
    def macd(
        prices: List[float],
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ) -> Dict[str, Optional[float]]:

        if not (
            0 < fast_period < slow_period
            and signal_period > 0
        ):
            raise ValueError("Invalid MACD periods")

        QuantAnalyzer._validate_prices(prices)

        if len(prices) < slow_period + signal_period - 1:

            return {
                "macd": None,
                "signal": None,
                "histogram": None
            }

        multiplier_fast = 2 / (fast_period + 1)
        multiplier_slow = 2 / (slow_period + 1)

        fast_ema = (
            sum(prices[:fast_period]) / fast_period
        )

        slow_ema = (
            sum(prices[:slow_period]) / slow_period
        )

        macd_values = []

        # First MACD value occurs at slow_period - 1.
        macd_values.append(fast_ema - slow_ema)

        for i in range(slow_period, len(prices)):

            fast_ema = (
                prices[i] * multiplier_fast
                + fast_ema * (1 - multiplier_fast)
            )

            slow_ema = (
                prices[i] * multiplier_slow
                + slow_ema * (1 - multiplier_slow)
            )

            macd_values.append(
                fast_ema - slow_ema
            )

        signal = QuantAnalyzer._calculate_ema(
            macd_values,
            signal_period
        )

        current_macd = macd_values[-1]

        return {
            "macd": current_macd,
            "signal": signal,
            "histogram": (
                current_macd - signal
                if signal is not None
                else None
            )
        }

    @staticmethod
    def volume_change(
        volumes: List[float],
        period: int = 20
    ) -> Optional[float]:

        if period <= 0:
            raise ValueError("Period must be positive")

        if len(volumes) < period + 1:
            return None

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

        previous_volumes = volumes[-(period + 1):-1]

        average = sum(
            previous_volumes
        ) / period

        if average == 0:
            return None

        return (
            (volumes[-1] - average) / average
        ) * 100

    @staticmethod
    def analyze(
        prices: List[float],
        volumes: Optional[List[float]] = None,
        annualize_volatility: bool = False,
        periods_per_year: int = 365
    ) -> Dict[str, Any]:

        QuantAnalyzer._validate_prices(prices)

        returns = QuantAnalyzer.calculate_returns(
            prices
        )

        latest_price = prices[-1]

        previous_price = (
            prices[-2]
            if len(prices) >= 2
            else None
        )

        price_change = (
            (
                (latest_price - previous_price)
                / previous_price
            ) * 100
            if previous_price is not None
            else None
        )

        result = {

            "latest_price": latest_price,

            "price_change_percentage": price_change,

            "sma_14": QuantAnalyzer.sma(
                prices, 14
            ),

            "sma_20": QuantAnalyzer.sma(
                prices, 20
            ),

            "ema_12": QuantAnalyzer.ema(
                prices, 12
            ),

            "ema_26": QuantAnalyzer.ema(
                prices, 26
            ),

            "rsi_14": QuantAnalyzer.rsi(
                prices, 14
            ),

            "volatility": QuantAnalyzer.volatility(
                prices,
                annualize=annualize_volatility,
                periods_per_year=periods_per_year
            ),

            "macd": QuantAnalyzer.macd(prices),

            "returns": returns
        }

        if volumes is not None:

            if len(volumes) != len(prices):
                raise ValueError(
                    "Prices and volumes must have matching lengths"
                )

            result["volume_change_percentage"] = (
                QuantAnalyzer.volume_change(volumes)
            )

        return result

    @staticmethod
    def analyze_collected_data(
        history_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Accepts output from CryptoCollector.fetch_history()
        or StockCollector.fetch_daily().
        """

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
            "metrics": QuantAnalyzer.analyze(
                prices,
                volumes
            )
        }
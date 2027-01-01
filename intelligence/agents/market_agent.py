from .base_agent import BaseAgent


class MarketAgent(BaseAgent):

    def __init__(self):

        super().__init__("market_agent")

    def run(self, quant_result: dict) -> dict:

        if not isinstance(quant_result, dict):
            raise ValueError(
                "Invalid quantitative analysis input"
            )

        metrics = quant_result.get("metrics")

        if not isinstance(metrics, dict):
            raise ValueError(
                "Quantitative metrics are missing"
            )

        system_prompt = """
        You are the VERIQ Market Intelligence Agent.

        Your responsibility is to interpret quantitative
        financial market indicators.

        Analyse the supplied information:

        1. Current price and recent price change.
        2. SMA and EMA trend information.
        3. RSI momentum.
        4. MACD momentum.
        5. Historical volatility.
        6. Trading volume changes.

        Requirements:

        - Use only supplied numerical evidence.
        - Do not invent missing indicator values.
        - Distinguish observed facts from interpretations.
        - Explain conflicting indicators.
        - Do not provide guaranteed predictions.
        - Do not issue automatic buy or sell instructions.
        - If evidence is insufficient, state that clearly.

        Return JSON with these fields:

        {
            "market_summary": "string",
            "trend": "bullish, bearish, neutral, or insufficient_data",
            "momentum": "strong, weak, neutral, or insufficient_data",
            "volatility_assessment": "string",
            "volume_assessment": "string",
            "key_observations": [],
            "evidence": [],
            "limitations": []
        }
        """

        return self.analyze(
            system_prompt,
            {
                "asset": quant_result.get("asset"),
                "source": quant_result.get("source"),
                "metrics": metrics
            }
        )
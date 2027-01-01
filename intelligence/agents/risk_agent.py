from .base_agent import BaseAgent


class RiskAgent(BaseAgent):

    def __init__(self):

        super().__init__("risk_agent")

    def run(
        self,
        market_result: dict,
        news_result: dict,
        onchain_result: dict,
        anomaly_result: dict = None
    ) -> dict:

        inputs = {
            "market": market_result,
            "news": news_result,
            "onchain": onchain_result,
            "anomalies": anomaly_result
        }

        for name, value in inputs.items():

            if value is not None and not isinstance(
                value, dict
            ):
                raise ValueError(
                    f"Invalid {name} agent result"
                )

        system_prompt = """
        You are the VERIQ Risk Intelligence Agent.

        You combine findings from three specialised agents:

        1. Market Intelligence Agent.
        2. Financial News Intelligence Agent.
        3. On-chain Intelligence Agent.

        You may also receive statistical anomaly findings.

        Your responsibilities:

        - Identify potential financial risks.
        - Compare evidence across agents.
        - Identify contradictory findings.
        - Explain market and operational uncertainties.
        - Highlight areas requiring further investigation.
        - Assess the quality and completeness of evidence.

        Risk assessment categories:

        low
        moderate
        high
        critical
        insufficient_data

        Requirements:

        - Never invent supporting evidence.
        - Do not treat a statistical outlier as proof of fraud.
        - Do not treat negative news as proof of financial loss.
        - Do not assume blockchain activity proves malicious intent.
        - Do not create guaranteed market predictions.
        - Explain why each risk category was assigned.
        - If the agents disagree, mention the disagreement.
        - Missing evidence must reduce confidence.
        - Do not give personalised investment advice.

        Return JSON with:

        {
            "overall_risk_level": "low, moderate, high, critical, or insufficient_data",
            "risk_summary": "string",
            "market_risks": [],
            "news_risks": [],
            "onchain_risks": [],
            "cross_domain_risks": [],
            "contradictions": [],
            "supporting_evidence": [],
            "missing_information": [],
            "confidence": "low, medium, or high",
            "confidence_explanation": "string",
            "limitations": []
        }
        """

        return self.analyze(
            system_prompt,
            inputs
        )
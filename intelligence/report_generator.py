import json

from datetime import datetime, timezone
from uuid import uuid4
from typing import Dict, Any


class ReportGenerator:
    """
    VERIQ Intelligence Report Generator.

    Combines agent outputs into a standard report
    suitable for backend integration.
    """

    @staticmethod
    def generate(
        asset: str,
        agent_results: Dict[str, Any]
    ) -> Dict[str, Any]:

        if not isinstance(asset, str) or not asset.strip():
            raise ValueError("Asset name is required")

        if not isinstance(agent_results, dict):
            raise ValueError(
                "Agent results must be a dictionary"
            )

        required_agents = [
            "market",
            "news",
            "onchain",
            "risk"
        ]

        for agent in required_agents:

            if not isinstance(
                agent_results.get(agent),
                dict
            ):
                raise ValueError(
                    f"Missing or invalid {agent} result"
                )

            if agent_results[agent].get("status") != "success":
                raise ValueError(
                    f"{agent} agent did not complete successfully"
                )

        market = agent_results["market"]["analysis"]

        news = agent_results["news"]["analysis"]

        onchain = agent_results["onchain"]["analysis"]

        risk = agent_results["risk"]["analysis"]

        report = {

            "report_id": str(uuid4()),

            "project": "VERIQ",

            "asset": asset.strip(),

            "generated_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "report_version": "1.0",

            "market_intelligence": {

                "summary": market.get(
                    "market_summary"
                ),

                "trend": market.get("trend"),

                "momentum": market.get("momentum"),

                "volatility": market.get(
                    "volatility_assessment"
                ),

                "volume": market.get(
                    "volume_assessment"
                ),

                "observations": market.get(
                    "key_observations", []
                ),

                "evidence": market.get(
                    "evidence", []
                ),

                "limitations": market.get(
                    "limitations", []
                )
            },

            "news_intelligence": {

                "summary": news.get(
                    "news_summary"
                ),

                "sentiment": news.get(
                    "overall_sentiment"
                ),

                "important_events": news.get(
                    "important_events", []
                ),

                "positive_developments": news.get(
                    "positive_developments", []
                ),

                "negative_developments": news.get(
                    "negative_developments", []
                ),

                "market_implications": news.get(
                    "market_implications", []
                ),

                "evidence": news.get(
                    "evidence", []
                ),

                "limitations": news.get(
                    "limitations", []
                )
            },

            "onchain_intelligence": {

                "summary": onchain.get(
                    "onchain_summary"
                ),

                "activity_assessment": onchain.get(
                    "activity_assessment"
                ),

                "transaction_observations": onchain.get(
                    "transaction_observations", []
                ),

                "token_transfer_observations": onchain.get(
                    "token_transfer_observations", []
                ),

                "unusual_patterns": onchain.get(
                    "unusual_patterns", []
                ),

                "risk_indicators": onchain.get(
                    "risk_indicators", []
                ),

                "evidence": onchain.get(
                    "evidence", []
                ),

                "limitations": onchain.get(
                    "limitations", []
                )
            },

            "risk_assessment": {

                "level": risk.get(
                    "overall_risk_level"
                ),

                "summary": risk.get(
                    "risk_summary"
                ),

                "market_risks": risk.get(
                    "market_risks", []
                ),

                "news_risks": risk.get(
                    "news_risks", []
                ),

                "onchain_risks": risk.get(
                    "onchain_risks", []
                ),

                "cross_domain_risks": risk.get(
                    "cross_domain_risks", []
                ),

                "contradictions": risk.get(
                    "contradictions", []
                ),

                "supporting_evidence": risk.get(
                    "supporting_evidence", []
                ),

                "missing_information": risk.get(
                    "missing_information", []
                ),

                "confidence": risk.get(
                    "confidence"
                ),

                "confidence_explanation": risk.get(
                    "confidence_explanation"
                ),

                "limitations": risk.get(
                    "limitations", []
                )
            },

            "agent_status": {
                "market_agent": "completed",
                "news_agent": "completed",
                "onchain_agent": "completed",
                "risk_agent": "completed"
            },

            "disclaimer": (
                "This report is generated from available "
                "market, news and blockchain evidence. "
                "It is for informational and research purposes "
                "only and is not personalised investment advice."
            )
        }

        return report

    @staticmethod
    def to_json(
        report: Dict[str, Any],
        indent: int = 4
    ) -> str:

        return json.dumps(
            report,
            indent=indent,
            ensure_ascii=False,
            default=str
        )

    @staticmethod
    def save(
        report: Dict[str, Any],
        filename: str = "veriq_report.json"
    ) -> str:

        if not filename.endswith(".json"):
            raise ValueError(
                "Report filename must end with .json"
            )

        with open(
            filename,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False,
                default=str
            )

        return filename
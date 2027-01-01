from typing import TypedDict, Optional, Any

from langgraph.graph import StateGraph, START, END

from agents.market_agent import MarketAgent
from agents.news_agent import NewsAgent
from agents.onchain_agent import OnChainAgent
from agents.risk_agent import RiskAgent


class VERIQState(TypedDict, total=False):

    # Input data
    quant_result: dict
    news_data: dict
    transaction_data: dict
    transfer_data: Optional[dict]
    anomaly_data: Optional[dict]

    # Agent outputs
    market_result: dict
    news_result: dict
    onchain_result: dict
    risk_result: dict


class VERIQGraph:

    def __init__(self):

        self.market_agent = MarketAgent()

        self.news_agent = NewsAgent()

        self.onchain_agent = OnChainAgent()

        self.risk_agent = RiskAgent()

        self.graph = self._build_graph()

    def market_node(
        self,
        state: VERIQState
    ) -> dict:

        result = self.market_agent.run(
            state["quant_result"]
        )

        return {
            "market_result": result
        }

    def news_node(
        self,
        state: VERIQState
    ) -> dict:

        result = self.news_agent.run(
            state["news_data"]
        )

        return {
            "news_result": result
        }

    def onchain_node(
        self,
        state: VERIQState
    ) -> dict:

        result = self.onchain_agent.run(
            transaction_result=state["transaction_data"],
            transfer_result=state.get("transfer_data")
        )

        return {
            "onchain_result": result
        }

    def risk_node(
        self,
        state: VERIQState
    ) -> dict:

        result = self.risk_agent.run(

            market_result=state["market_result"],

            news_result=state["news_result"],

            onchain_result=state["onchain_result"],

            anomaly_result=state.get("anomaly_data")
        )

        return {
            "risk_result": result
        }

    def _build_graph(self):

        builder = StateGraph(VERIQState)

        # Register nodes
        builder.add_node(
            "market_agent",
            self.market_node
        )

        builder.add_node(
            "news_agent",
            self.news_node
        )

        builder.add_node(
            "onchain_agent",
            self.onchain_node
        )

        builder.add_node(
            "risk_agent",
            self.risk_node
        )

        # Start three independent agents
        builder.add_edge(
            START,
            "market_agent"
        )

        builder.add_edge(
            START,
            "news_agent"
        )

        builder.add_edge(
            START,
            "onchain_agent"
        )

        # All specialist agents finish before risk analysis
        builder.add_edge(
            "market_agent",
            "risk_agent"
        )

        builder.add_edge(
            "news_agent",
            "risk_agent"
        )

        builder.add_edge(
            "onchain_agent",
            "risk_agent"
        )

        builder.add_edge(
            "risk_agent",
            END
        )

        return builder.compile()

    def run(
        self,
        quant_result: dict,
        news_data: dict,
        transaction_data: dict,
        transfer_data: dict = None,
        anomaly_data: dict = None
    ) -> dict:

        required_inputs = {
            "quant_result": quant_result,
            "news_data": news_data,
            "transaction_data": transaction_data
        }

        for name, value in required_inputs.items():

            if not isinstance(value, dict):
                raise ValueError(
                    f"{name} must be a dictionary"
                )

        initial_state: VERIQState = {

            "quant_result": quant_result,

            "news_data": news_data,

            "transaction_data": transaction_data,

            "transfer_data": transfer_data,

            "anomaly_data": anomaly_data
        }

        result = self.graph.invoke(
            initial_state
        )

        return {
            "market": result["market_result"],
            "news": result["news_result"],
            "onchain": result["onchain_result"],
            "risk": result["risk_result"]
        }


def run_veriq_intelligence(
    quant_result: dict,
    news_data: dict,
    transaction_data: dict,
    transfer_data: dict = None,
    anomaly_data: dict = None
) -> dict:

    workflow = VERIQGraph()

    return workflow.run(
        quant_result=quant_result,
        news_data=news_data,
        transaction_data=transaction_data,
        transfer_data=transfer_data,
        anomaly_data=anomaly_data
    )
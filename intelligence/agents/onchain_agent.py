from .base_agent import BaseAgent


class OnChainAgent(BaseAgent):

    def __init__(self):

        super().__init__("onchain_agent")

    def run(
        self,
        transaction_result: dict,
        transfer_result: dict = None
    ) -> dict:

        if not isinstance(transaction_result, dict):
            raise ValueError(
                "Invalid transaction input"
            )

        tx_data = transaction_result.get(
            "data", {}
        )

        transactions = tx_data.get(
            "transactions", []
        )

        transfers = []

        if transfer_result is not None:

            if not isinstance(transfer_result, dict):
                raise ValueError(
                    "Invalid token transfer input"
                )

            transfers = transfer_result.get(
                "data", {}
            ).get(
                "token_transfers", []
            )

        if not isinstance(transactions, list):
            raise ValueError(
                "Transactions must be a list"
            )

        if not isinstance(transfers, list):
            raise ValueError(
                "Transfers must be a list"
            )

        system_prompt = """
        You are the VERIQ On-chain Intelligence Agent.

        Analyse supplied EVM blockchain transaction records
        and ERC-20 token transfer records.

        Examine:

        1. Transaction activity.
        2. Incoming and outgoing interactions.
        3. Repeated counterparties.
        4. Successful and failed transaction indicators.
        5. Token transfer patterns.
        6. Unusual activity that warrants further inspection.

        Requirements:

        - Use only the supplied blockchain records.
        - Never invent wallet identities or ownership.
        - Do not assume an address belongs to an exchange,
          institution or individual without evidence.
        - Do not interpret raw Wei or token integer values
          as human-readable token amounts.
        - Do not assume that a large raw integer is a
          financially large transfer without decimals.
        - Distinguish observations from risk hypotheses.
        - Do not label an address malicious without
          independent supporting evidence.
        - Explain data limitations, including pagination.

        Return JSON with:

        {
            "onchain_summary": "string",
            "activity_assessment": "string",
            "transaction_observations": [],
            "token_transfer_observations": [],
            "unusual_patterns": [],
            "risk_indicators": [],
            "evidence": [],
            "limitations": []
        }
        """

        return self.analyze(
            system_prompt,
            {
                "wallet_address": transaction_result.get(
                    "asset"
                ),

                "chain_id": transaction_result.get(
                    "metadata", {}
                ).get("chain_id"),

                "transactions": transactions[:100],

                "token_transfers": transfers[:100],

                "transaction_metadata": (
                    transaction_result.get("metadata", {})
                ),

                "transfer_metadata": (
                    transfer_result.get("metadata", {})
                    if transfer_result
                    else None
                )
            }
        )
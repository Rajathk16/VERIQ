import os
import re

from dotenv import load_dotenv

from .base import BaseCollector, CollectorError


load_dotenv()


class OnChainCollector(BaseCollector):

    BASE_URL = "https://api.etherscan.io/v2/api"

    def __init__(self):

        super().__init__()

        self.api_key = os.getenv(
            "ETHERSCAN_API_KEY"
        )

        if not self.api_key:
            raise CollectorError(
                "ETHERSCAN_API_KEY is missing"
            )

    @staticmethod
    def validate_address(address):

        if not isinstance(address, str):
            raise ValueError(
                "Wallet address must be a string"
            )

        if not re.fullmatch(
            r"0x[a-fA-F0-9]{40}",
            address
        ):
            raise ValueError(
                "Invalid EVM wallet address"
            )

    def _fetch_account_data(
        self,
        action: str,
        address: str,
        chain_id: int = 1,
        page: int = 1,
        offset: int = 100
    ):

        self.validate_address(address)

        if not 1 <= page:
            raise ValueError("page must be positive")

        if not 1 <= offset <= 10000:
            raise ValueError(
                "offset must be between 1 and 10000"
            )

        params = {

            "chainid": chain_id,

            "module": "account",

            "action": action,

            "address": address,

            "page": page,

            "offset": offset,

            "sort": "desc",

            "apikey": self.api_key
        }

        result = self.get(
            self.BASE_URL,
            params=params
        )

        if result.get("status") != "1":

            message = result.get(
                "result",
                result.get("message", "Unknown error")
            )

            if isinstance(message, str) and (
                "no transactions found" in message.lower()
                or "no records found" in message.lower()
            ):
                return []

            raise CollectorError(
                f"Etherscan API error: {message}"
            )

        records = result.get("result")

        if not isinstance(records, list):
            raise CollectorError(
                "Unexpected Etherscan transaction response"
            )

        return records

    def fetch_transactions(
        self,
        address: str,
        chain_id: int = 1,
        page: int = 1,
        offset: int = 100
    ):

        transactions = self._fetch_account_data(
            action="txlist",
            address=address,
            chain_id=chain_id,
            page=page,
            offset=offset
        )

        normalized = []

        for tx in transactions:

            normalized.append({

                "hash": tx.get("hash"),

                "block_number": tx.get(
                    "blockNumber"
                ),

                "timestamp": tx.get(
                    "timeStamp"
                ),

                "from_address": tx.get(
                    "from"
                ),

                "to_address": tx.get(
                    "to"
                ),

                "value_wei": tx.get(
                    "value"
                ),

                "gas": tx.get("gas"),

                "gas_price_wei": tx.get(
                    "gasPrice"
                ),

                "gas_used": tx.get(
                    "gasUsed"
                ),

                "is_error": tx.get(
                    "isError"
                ),

                "transaction_status": tx.get(
                    "txreceipt_status"
                ),

                "method_id": tx.get(
                    "methodId"
                )
            })

        return self.success(
            source="etherscan",
            asset=address,
            data={
                "transactions": normalized
            },
            metadata={
                "type": "onchain_transactions",
                "chain_id": chain_id,
                "page": page,
                "offset": offset
            }
        )

    def fetch_token_transfers(
        self,
        address: str,
        chain_id: int = 1,
        page: int = 1,
        offset: int = 100
    ):

        transfers = self._fetch_account_data(
            action="tokentx",
            address=address,
            chain_id=chain_id,
            page=page,
            offset=offset
        )

        normalized = []

        for tx in transfers:

            normalized.append({

                "hash": tx.get("hash"),

                "block_number": tx.get(
                    "blockNumber"
                ),

                "timestamp": tx.get(
                    "timeStamp"
                ),

                "from_address": tx.get(
                    "from"
                ),

                "to_address": tx.get(
                    "to"
                ),

                "contract_address": tx.get(
                    "contractAddress"
                ),

                "token_name": tx.get(
                    "tokenName"
                ),

                "token_symbol": tx.get(
                    "tokenSymbol"
                ),

                "token_decimal": tx.get(
                    "tokenDecimal"
                ),

                "token_value_raw": tx.get(
                    "value"
                )
            })

        return self.success(
            source="etherscan",
            asset=address,
            data={
                "token_transfers": normalized
            },
            metadata={
                "type": "erc20_transfers",
                "chain_id": chain_id,
                "page": page,
                "offset": offset
            }
        )
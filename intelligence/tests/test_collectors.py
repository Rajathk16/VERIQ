import json

from collectors import (
    CryptoCollector,
    StockCollector,
    NewsCollector,
    OnChainCollector
)


def print_result(name, result):

    print(f"\n========== {name} ==========")

    print(
        json.dumps(
            result,
            indent=4
        )
    )


def main():

    # 1. Crypto
    try:
        crypto = CryptoCollector()

        result = crypto.fetch_market("bitcoin")

        print_result("CRYPTO", result)

    except Exception as error:
        print("Crypto error:", error)

    # 2. Stocks
    try:
        stocks = StockCollector()

        result = stocks.fetch_daily("IBM")

        print_result("STOCKS", result)

    except Exception as error:
        print("Stock error:", error)

    # 3. News
    try:
        news = NewsCollector()

        result = news.fetch_news(
            query="Bitcoin",
            days=7
        )

        print_result("NEWS", result)

    except Exception as error:
        print("News error:", error)

    # 4. On-chain
    try:
        onchain = OnChainCollector()

        result = onchain.fetch_transactions(
            address="0x0000000000000000000000000000000000000000",
            chain_id=1
        )

        print_result("ONCHAIN", result)

    except Exception as error:
        print("On-chain error:", error)


if __name__ == "__main__":
    main()
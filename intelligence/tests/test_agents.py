from collectors.crypto import CryptoCollector
from collectors.news import NewsCollector
from collectors.onchain import OnChainCollector

from quant import QuantAnalyzer, AnomalyDetector

from graph import run_veriq_intelligence

from report_generator import ReportGenerator


def main():

    print("Starting VERIQ intelligence pipeline...")

    # STEP 1: Collect data

    crypto = CryptoCollector()

    news_collector = NewsCollector()

    onchain = OnChainCollector()

    crypto_history = crypto.fetch_history(
        coin_id="bitcoin",
        currency="usd",
        days=30
    )

    news_data = news_collector.fetch_news(
        query="Bitcoin",
        days=7,
        page_size=20
    )

    wallet = "0x0000000000000000000000000000000000000000"

    transaction_data = onchain.fetch_transactions(
        address=wallet,
        chain_id=1
    )

    transfer_data = onchain.fetch_token_transfers(
        address=wallet,
        chain_id=1
    )

    # STEP 2: Quantitative analysis

    quant_result = QuantAnalyzer.analyze_collected_data(
        crypto_history
    )

    anomaly_result = AnomalyDetector.analyze_collected_data(
        crypto_history
    )

    # STEP 3: Run AI agents

    agent_results = run_veriq_intelligence(

        quant_result=quant_result,

        news_data=news_data,

        transaction_data=transaction_data,

        transfer_data=transfer_data,

        anomaly_data=anomaly_result
    )

    # STEP 4: Generate report

    report = ReportGenerator.generate(

        asset="Bitcoin",

        agent_results=agent_results
    )

    # STEP 5: Display and save report

    print("\n===== VERIQ FINAL REPORT =====")

    print(
        ReportGenerator.to_json(report)
    )

    ReportGenerator.save(
        report,
        "veriq_report.json"
    )

    print("\nReport generated successfully.")


if __name__ == "__main__":
    main()
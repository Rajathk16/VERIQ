from collectors.crypto import CryptoCollector

from quant import (
    QuantAnalyzer,
    AnomalyDetector
)


def main():

    # Step 1: Fetch historical cryptocurrency data
    crypto = CryptoCollector()

    history = crypto.fetch_history(
        coin_id="bitcoin",
        currency="usd",
        days=30
    )

    # Step 2: Calculate quantitative indicators
    analysis = QuantAnalyzer.analyze_collected_data(
        history
    )

    print("\n===== QUANT ANALYSIS =====")

    print(analysis)

    # Step 3: Detect anomalies
    anomalies = AnomalyDetector.analyze_collected_data(
        history
    )

    print("\n===== ANOMALY DETECTION =====")

    print(anomalies)


if __name__ == "__main__":
    main()
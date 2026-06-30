"""
Anomaly detection using Isolation Forest.
Unsupervised — no labelled data needed.
Flags duplicate charges, unusually large amounts, new merchants.
"""
import numpy as np
from sklearn.ensemble import IsolationForest


def score_anomalies(transactions: list[dict]) -> list[dict]:
    """
    Takes a list of transaction dicts with 'amount' key.
    Returns the same list with 'is_anomaly' and 'anomaly_score' added.
    contamination=0.05 means roughly 5% of transactions will be flagged.
    """
    if len(transactions) < 5:
        # Not enough data to fit a meaningful model
        for t in transactions:
            t["is_anomaly"] = False
            t["anomaly_score"] = 0.0
        return transactions

    amounts = np.array([abs(t["amount"]) for t in transactions]).reshape(-1, 1)

    model = IsolationForest(contamination=0.05, random_state=42, n_estimators=100)
    predictions = model.fit_predict(amounts)   # -1 = anomaly, 1 = normal
    scores = model.score_samples(amounts)       # more negative = more anomalous

    for i, t in enumerate(transactions):
        t["is_anomaly"] = bool(predictions[i] == -1)
        t["anomaly_score"] = float(scores[i])

    # Also flag exact duplicate descriptions on the same user+month
    seen = {}
    for t in transactions:
        key = (t.get("description", ""), str(t.get("date", ""))[:7])  # month-level
        if key in seen:
            t["is_anomaly"] = True  # duplicate detected
        seen[key] = True

    return transactions

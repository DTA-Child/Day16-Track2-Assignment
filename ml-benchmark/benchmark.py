#!/usr/bin/env python3
"""LightGBM benchmark on Credit Card Fraud Detection dataset."""

import json
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
import lightgbm as lgb

warnings.filterwarnings("ignore")


def main():
    total_start = time.time()

    # 1. Load data
    t0 = time.time()
    df = pd.read_csv("creditcard.csv")
    load_time = time.time() - t0
    print(f"Loaded {len(df):,} rows x {len(df.columns)} cols in {load_time:.2f}s")

    X = df.drop(columns=["Class"])
    y = df["Class"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # 2. Train LightGBM
    print("Training LightGBM classifier (default weights, no early stopping)")

    t0 = time.time()
    n_estimators = 1000
    model = lgb.LGBMClassifier(
        n_estimators=n_estimators,
        learning_rate=0.05,
        num_leaves=31,
        objective="binary",
        eval_metric="auc",
        boosting_type="gbdt",
        random_state=42,
        n_jobs=-1,
        verbose=-1,
    )
    model.fit(X_train, y_train)
    train_time = time.time() - t0
    print(f"Training completed in {train_time:.2f}s")

    # 3. Evaluate
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    metrics = {
        "load_time_sec": round(load_time, 3),
        "train_time_sec": round(train_time, 3),
        "best_iteration": int(getattr(model.booster_, "best_iteration", n_estimators)),
        "auc_roc": round(float(roc_auc_score(y_test, y_proba)), 6),
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 6),
        "f1_score": round(float(f1_score(y_test, y_pred)), 6),
        "precision": round(float(precision_score(y_test, y_pred)), 6),
        "recall": round(float(recall_score(y_test, y_pred)), 6),
    }

    # 4. Inference latency (single row, averaged over 100 calls)
    single = X_test.iloc[[0]]
    latencies = []
    _ = model.predict(single)  # warm-up
    for _ in range(100):
        t0 = time.time()
        model.predict(single)
        latencies.append((time.time() - t0) * 1000)
    metrics["inference_latency_1_row_ms"] = round(float(np.mean(latencies)), 4)
    metrics["inference_latency_1_row_std_ms"] = round(float(np.std(latencies)), 4)

    # 5. Inference throughput (1000 rows)
    sample_1k = X_test.head(1000)
    t0 = time.time()
    model.predict(sample_1k)
    throughput_time = time.time() - t0
    metrics["inference_throughput_1000_rows_ms"] = round(throughput_time * 1000, 3)
    metrics["inference_throughput_rows_per_sec"] = round(
        1000.0 / max(throughput_time, 1e-9), 2
    )

    metrics["total_script_time_sec"] = round(time.time() - total_start, 3)

    # 6. Output
    print("\nBenchmark results:")
    print(json.dumps(metrics, indent=2))

    with open("benchmark_result.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print("\nResults saved to benchmark_result.json")


if __name__ == "__main__":
    main()

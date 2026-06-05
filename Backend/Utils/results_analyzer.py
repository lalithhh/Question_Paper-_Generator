# backend/utils/results_analyzer.py

import matplotlib
matplotlib.use("Agg")

import os
import json
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

def generate_full_results(
    original_bls,
    predicted_bls,
    generated_bls,
    output_dir,
    prefix="results"
):
    """
    Generates:
    1. Confusion Matrix (Original BL vs Predicted BL)
    2. Metrics JSON
    3. Bar Graph: Bloom's Level Distribution in Generated Question Paper
    """

    os.makedirs(output_dir, exist_ok=True)

    # -------------------------
    # Normalize BLs
    # -------------------------
    original_bls = [b if b else "BL1" for b in original_bls]
    predicted_bls = [b if b else "BL1" for b in predicted_bls]
    generated_bls = [b if b else "BL1" for b in generated_bls]

    labels = sorted(set(original_bls + predicted_bls))

    # =========================
    # 1. Confusion Matrix
    # =========================
    cm = confusion_matrix(original_bls, predicted_bls, labels=labels)

    fig, ax = plt.subplots(figsize=(7, 6))
    ax.imshow(cm, cmap="Blues")

    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_yticklabels(labels)

    for i in range(len(labels)):
        for j in range(len(labels)):
            ax.text(j, i, cm[i, j], ha="center", va="center")

    ax.set_xlabel("Predicted Bloom’s Level")
    ax.set_ylabel("Original Bloom’s Level")
    ax.set_title("Bloom’s Taxonomy Confusion Matrix")

    cm_path = os.path.join(output_dir, f"{prefix}_confusion_matrix.png")
    plt.tight_layout()
    plt.savefig(cm_path)
    plt.close()

    # =========================
    # 2. Metrics
    # =========================
    metrics = {
        "accuracy": round(float(accuracy_score(original_bls, predicted_bls)), 4),
        "precision_macro": round(float(precision_score(original_bls, predicted_bls, average="macro", zero_division=0)), 4),
        "recall_macro": round(float(recall_score(original_bls, predicted_bls, average="macro", zero_division=0)), 4),
        "f1_macro": round(float(f1_score(original_bls, predicted_bls, average="macro", zero_division=0)), 4),
        "labels": labels,
        "confusion_matrix": cm.tolist()
    }

    metrics_path = os.path.join(output_dir, f"{prefix}_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)

    # =========================
    # 3. BL Distribution Bar Graph
    # =========================
    bl_levels = ["BL1", "BL2", "BL3", "BL4", "BL5", "BL6"]
    counts = [generated_bls.count(bl) for bl in bl_levels]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(bl_levels, counts)

    ax.set_xlabel("Bloom’s Taxonomy Level")
    ax.set_ylabel("Number of Questions")
    ax.set_title("Bloom’s Level Distribution in Generated Question Paper")

    # Force integer y-axis ticks
    max_count = max(counts) if counts else 0
    ax.set_yticks(range(0, max_count + 1))


    bar_path = os.path.join(output_dir, f"{prefix}_bl_distribution.png")
    plt.tight_layout()
    plt.savefig(bar_path)
    plt.close()

    return {
        "confusion_matrix": cm_path,
        "metrics_json": metrics_path,
        "bl_distribution": bar_path
    }

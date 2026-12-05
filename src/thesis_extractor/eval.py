from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass
class Metrics:
    precision: float
    recall: float
    f1: float


def compute_prf1(gold: list[str], pred: list[str]) -> Metrics:
    """Score each nonblank answer by exact match after trimming whitespace."""
    if len(gold) != len(pred):
        raise ValueError("Expected one prediction per reference answer")
    gold = [answer.strip() for answer in gold]
    pred = [answer.strip() for answer in pred]
    correct = sum(bool(g) and g == p for g, p in zip(gold, pred))
    predicted = sum(bool(answer) for answer in pred)
    expected = sum(bool(answer) for answer in gold)
    precision = correct / predicted if predicted else 0.0
    recall = correct / expected if expected else 0.0
    f1 = 2 * correct / (predicted + expected) if predicted + expected else 0.0
    return Metrics(precision, recall, f1)


def evaluate_csv(pred_csv: str, gold_csv: str, out_csv: str) -> pd.DataFrame:
    """Align predictions and references by unique ID, including unanswered rows."""
    pred_df = pd.read_csv(pred_csv, dtype=str, keep_default_na=False).set_index(
        "id", verify_integrity=True
    )
    gold_df = pd.read_csv(gold_csv, dtype=str, keep_default_na=False).set_index(
        "id", verify_integrity=True
    )
    if "" in pred_df.index or "" in gold_df.index:
        raise ValueError("Answer IDs must not be empty")
    gold_column = "gold_answer" if "gold_answer" in gold_df else "answer"
    refs, predictions = gold_df[gold_column].align(pred_df["answer"], fill_value="")
    metrics = compute_prf1(refs.tolist(), predictions.tolist())
    out = pd.DataFrame(
        [{"precision": metrics.precision, "recall": metrics.recall, "f1": metrics.f1}]
    )
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_csv, index=False)
    return out

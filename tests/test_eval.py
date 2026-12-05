import pytest

from thesis_extractor.eval import evaluate_csv


@pytest.mark.parametrize("column", ["answer", "gold_answer"])
def test_eval_counts_wrong_missing_and_extra_answers(tmp_path, column):
    gold = tmp_path / "gold.csv"
    pred = tmp_path / "pred.csv"
    out = tmp_path / "results" / "metrics.csv"
    gold.write_text(f"id,{column}\n01,NA\n1,two\n2,three\n3,\n")
    pred.write_text("id,answer\n1,wrong\n01,NA\n3,\n4,extra\n")
    metrics = evaluate_csv(pred, gold, out).iloc[0]
    assert out.exists()
    assert metrics.to_dict() == pytest.approx(dict.fromkeys(["precision", "recall", "f1"], 1 / 3))

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pedago_ml.evaluation import ColdStartEvaluator
from pedago_ml.pedagogical_eval import (
    EvaluationBand,
    PedagogicalEvaluator,
    band_metrics,
)
from pedago_ml.utils.config import HistoryBasedPipelineConfig

CONFIG_PATH = (
    Path(__file__).resolve().parents[1] / "pedago_ml_configs" / "history_based.yaml"
)
BAND = EvaluationBand(lower=0.55, target=0.65, upper=0.75)


def test_band_metrics_counts_easy_hard_and_in_band():
    metrics = band_metrics(
        realized=np.array([1.0, 1.0, 0.0, 1.0]),
        oracle_p=np.array([0.9, 0.6, 0.3, 0.7]),
        band=BAND,
    )
    assert metrics["realized_accuracy"] == pytest.approx(0.75)
    assert metrics["realized_gap"] == pytest.approx(0.10)
    assert metrics["oracle_in_band_rate"] == pytest.approx(0.5)
    assert metrics["oracle_too_easy_rate"] == pytest.approx(0.25)
    assert metrics["oracle_too_hard_rate"] == pytest.approx(0.25)


def test_band_rejects_unordered_bounds():
    with pytest.raises(ValueError):
        EvaluationBand(lower=0.7, target=0.6, upper=0.8)


def _full_responses() -> pd.DataFrame:
    rng = np.random.default_rng(3)
    theta = np.linspace(-1.5, 1.5, 60)
    beta = np.linspace(-2.0, 2.0, 8)
    prob = 1.0 / (1.0 + np.exp(-(theta[:, None] - beta[None, :])))
    return pd.DataFrame(
        {
            "StudentID": np.repeat(np.arange(len(theta)), len(beta)),
            "QuestionID": np.tile(np.arange(1, len(beta) + 1), len(theta)),
            "Result": (rng.random(prob.shape) < prob).astype(int).ravel(),
        }
    )


def test_evaluator_uses_rank_and_random_is_candidate_average():
    config = HistoryBasedPipelineConfig.load_config(CONFIG_PATH)
    full = _full_responses()
    evaluator = PedagogicalEvaluator(config, band=BAND, top_k=1).fit_oracle(full)

    candidates = full.copy()
    oracle_p = evaluator.oracle_proba(candidates)
    # "easy" ranks the highest oracle probability first per student.
    candidates["easy_rank"] = (
        pd.Series(oracle_p, index=candidates.index)
        .groupby(candidates["StudentID"])
        .rank(ascending=False, method="first")
    )
    metrics = evaluator.evaluate_all(candidates, {"easy": "easy_rank"})

    assert (
        metrics["ped_easy_oracle_too_easy_rate"]
        > metrics["ped_random_oracle_too_easy_rate"]
    )
    assert metrics["ped_random_realized_accuracy"] == pytest.approx(
        candidates["Result"].mean()
    )
    top = candidates[candidates["easy_rank"] <= 1]
    assert metrics["ped_easy_realized_accuracy"] == pytest.approx(top["Result"].mean())


def test_cold_start_oracle_alignment_uses_theta_oracle_and_difficulty():
    trace = pd.DataFrame(
        {"StudentID": [1, 1, 2], "QuestionID": [10, 11, 10], "response": [1, 0, 1]}
    )
    summary = pd.DataFrame({"StudentID": [1, 2], "theta_oracle": [0.62, 3.0]})
    difficulty = pd.DataFrame({"QuestionID": [10, 11], "item_difficulty": [0.0, 3.0]})

    metrics = ColdStartEvaluator().evaluate_oracle_alignment(
        trace,
        summary,
        difficulty,
        user_col="StudentID",
        item_col="QuestionID",
        difficulty_col="item_difficulty",
        band=BAND,
    )

    # p = sigmoid(0.62) ~ 0.65 (in band), sigmoid(-2.38) ~ 0.08 (too hard),
    # sigmoid(3.0) ~ 0.95 (too easy).
    assert metrics["oracle_in_band_rate"] == pytest.approx(1 / 3)
    assert metrics["oracle_too_hard_rate"] == pytest.approx(1 / 3)
    assert metrics["oracle_too_easy_rate"] == pytest.approx(1 / 3)
    assert metrics["realized_accuracy"] == pytest.approx(2 / 3)

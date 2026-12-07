from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pedago_ml.base.ml_model import BaseMLModel
from pedago_ml.calibration import (
    CalibratedModel,
    ProbabilityCalibrator,
    calibration_metrics,
    reliability_table,
)
from pedago_ml.utils.config import CalibrationConfig, HistoryBasedPipelineConfig

CONFIG_PATH = (
    Path(__file__).resolve().parents[1] / "pedago_ml_configs" / "history_based.yaml"
)


def _overconfident(n: int = 20_000, seed: int = 0):
    """True probabilities q, labels y ~ Bernoulli(q), and overconfident p."""
    rng = np.random.default_rng(seed)
    q = rng.uniform(0.05, 0.95, n)
    y = (rng.random(n) < q).astype(int)
    logit_q = np.log(q / (1 - q))
    p = 1.0 / (1.0 + np.exp(-3.0 * logit_q))
    return q, y, p


@pytest.mark.parametrize("method", ["platt", "isotonic"])
def test_calibrator_reduces_ece_of_overconfident_probabilities(method):
    _, y, p = _overconfident()
    half = len(y) // 2
    calibrator = ProbabilityCalibrator(method).fit(y[:half], p[:half])
    p_cal = calibrator.transform(p[half:])

    before = calibration_metrics(y[half:], p[half:])
    after = calibration_metrics(y[half:], p_cal)
    assert after["ece"] < before["ece"] / 3
    assert after["brier"] < before["brier"]
    assert np.all((p_cal > 0.0) & (p_cal < 1.0))


def test_calibrators_are_monotone_and_none_is_identity():
    _, y, p = _overconfident()
    grid = np.linspace(0.01, 0.99, 50)
    for method in ("platt", "isotonic"):
        out = ProbabilityCalibrator(method).fit(y, p).transform(grid)
        assert np.all(np.diff(out) >= -1e-9)
    np.testing.assert_allclose(
        ProbabilityCalibrator("none").transform(grid), grid, rtol=1e-6
    )


def test_reliability_table_and_ece_on_perfect_calibration():
    q, y, _ = _overconfident(n=200_000)
    table = reliability_table(y, q, n_bins=10)
    assert int(table["count"].sum()) == len(y)
    assert list(table["bin"]) == list(range(10))
    assert calibration_metrics(y, q)["ece"] < 0.01


class _ColumnModel(BaseMLModel):
    """Returns the 'raw_p' column as its probability."""

    def fit(self, train_df, *args, **kwargs):
        return self

    def predict_proba(self, df):
        return df["raw_p"].to_numpy(dtype=np.float32)

    def evaluate(self, df):
        return {}


def test_calibrated_model_wraps_any_model_and_ranks():
    config = HistoryBasedPipelineConfig.load_config(CONFIG_PATH)
    _, y, p = _overconfident(n=4_000)
    df = pd.DataFrame(
        {
            "StudentID": np.repeat(np.arange(400), 10),
            "QuestionID": np.tile(np.arange(10), 400),
            "Result": y,
            "raw_p": p,
        }
    )
    base = _ColumnModel(config=config, model_config=config.rasch_config)
    model = CalibratedModel(base, "platt").fit(df)

    calibrated = model.predict_proba(df)
    assert not np.allclose(calibrated, p)
    metrics = model.evaluate(df)
    assert {"log_loss", "accuracy", "f1", "auc"} <= set(metrics)

    ranked = model.rank_candidates(df)
    score_col = config.rasch_config.output.score_col
    top = ranked[ranked[config.rasch_config.output.rank_col] == 1]
    best = df.loc[df.groupby("StudentID")["raw_p"].idxmax()]
    # Platt is strictly monotone, so the per-student argmax is unchanged.
    assert set(zip(top["StudentID"], top["QuestionID"])) == set(
        zip(best["StudentID"], best["QuestionID"])
    )
    assert score_col in ranked.columns


def test_calibration_config_defaults_and_validation():
    config = HistoryBasedPipelineConfig.load_config(CONFIG_PATH)
    assert config.calibration.method == "none"
    with pytest.raises(ValueError):
        CalibrationConfig(n_bins=1)

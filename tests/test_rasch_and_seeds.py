import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pedago_ml.aggregate import aggregate_runs
from pedago_ml.base.tuning import get_subconfig
from pedago_ml.features.splitter import DataSplitter
from pedago_ml.ml_models.rasch_joint import RaschJointModel
from pedago_ml.utils.config import HistoryBasedPipelineConfig

CONFIG_PATH = (
    Path(__file__).resolve().parents[1] / "pedago_ml_configs" / "history_based.yaml"
)


def _simulated_responses(seed: int = 0) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    theta = np.linspace(-2.0, 2.0, 200)
    beta = np.linspace(-1.5, 1.5, 12)
    prob = 1.0 / (1.0 + np.exp(-(theta[:, None] - beta[None, :])))
    result = (rng.random(prob.shape) < prob).astype(int)
    df = pd.DataFrame(
        {
            "StudentID": np.repeat(np.arange(len(theta)), len(beta)),
            "QuestionID": np.tile(np.arange(1, len(beta) + 1), len(theta)),
            "Result": result.ravel(),
        }
    )
    return df, theta, beta


def test_rasch_joint_recovers_ability_and_difficulty_order():
    config = HistoryBasedPipelineConfig.load_config(CONFIG_PATH)
    df, theta, beta = _simulated_responses()
    model = RaschJointModel(config=config, model_config=config.rasch_config)
    model.fit(df)

    est_theta = np.array([model.ability_[u] for u in range(len(theta))])
    est_beta = np.array([model.difficulty_[i + 1] for i in range(len(beta))])
    assert np.corrcoef(est_theta, theta)[0, 1] > 0.8
    assert np.corrcoef(est_beta, beta)[0, 1] > 0.95
    assert model.n_iter_ < config.rasch_config.model_params.max_iter

    metrics = model.evaluate(df)
    assert {"log_loss", "accuracy", "f1", "auc"} <= set(metrics)
    assert metrics["auc"] > 0.7


def test_rasch_joint_unseen_rows_fall_back_to_prior_mean():
    config = HistoryBasedPipelineConfig.load_config(CONFIG_PATH)
    df, _, _ = _simulated_responses()
    model = RaschJointModel(config=config, model_config=config.rasch_config)
    model.fit(df)

    unseen = pd.DataFrame({"StudentID": [10_000], "QuestionID": [10_000]})
    np.testing.assert_allclose(model.predict_proba(unseen), [0.5])


def test_rasch_registered_in_model_registry():
    config = HistoryBasedPipelineConfig.load_config(CONFIG_PATH)
    model_config, model_cls, needs_val_fit = get_subconfig(config, "rasch")
    assert model_cls is RaschJointModel
    assert model_config.tuning is not None
    assert model_config.tuning.metric == "log_loss"
    assert needs_val_fit is False


def test_splitter_seed_changes_split_and_default_is_stable():
    config = HistoryBasedPipelineConfig.load_config(CONFIG_PATH)
    assert config.splitter.seed == 12
    df, _, _ = _simulated_responses()

    def test_items(seed: int) -> set[tuple[int, int]]:
        cfg = config.model_copy(deep=True)
        cfg.splitter.seed = seed
        _, _, test_df = DataSplitter(config=cfg).split_per_student_random(df)
        return set(zip(test_df["StudentID"], test_df["QuestionID"]))

    assert test_items(12) == test_items(12)
    assert test_items(12) != test_items(13)


def test_aggregate_runs_mean_and_std(tmp_path):
    for idx, value in enumerate([0.5, 0.7]):
        run_dir = tmp_path / f"seed_{idx}"
        run_dir.mkdir()
        (run_dir / "eval_metrics.json").write_text(
            json.dumps({"param_source": "tune", "test_ml_auc": value}),
            encoding="utf-8",
        )

    table = aggregate_runs(sorted(tmp_path.iterdir()), label="xgb")
    row = table.set_index("metric").loc["test_ml_auc"]
    assert row["label"] == "xgb"
    assert row["mean"] == pytest.approx(0.6)
    assert row["std"] == pytest.approx(np.std([0.5, 0.7], ddof=1))
    assert int(row["n"]) == 2
    assert "param_source" not in set(table["metric"])

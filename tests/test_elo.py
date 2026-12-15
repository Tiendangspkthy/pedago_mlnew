import numpy as np
import pandas as pd

from pedago_ml.ml_models.elo import EloModel
from pedago_ml.psychometrics.elo import elo_k, run_elo_episode, tune_elo_k
from pedago_ml.utils.config import EloModelConfig, HistoryBasedPipelineConfig


def _config() -> HistoryBasedPipelineConfig:
    return HistoryBasedPipelineConfig(
        interaction_data_path="unused.csv",
        item_data_path="unused.csv",
        user_id="StudentID",
        item_id="QuestionID",
        target="Result",
        item_features=[],
        splitter={"train_ratio": 0.5, "val_ratio": 0.2, "test_ratio": 0.3},
        smoothing=5,
    )


def _simulated(n_students: int = 400, n_items: int = 12) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    theta = rng.normal(0, 1, n_students)
    beta = np.linspace(-1.5, 1.5, n_items)
    p = 1 / (1 + np.exp(-(theta[:, None] - beta[None, :])))
    y = (rng.random(p.shape) < p).astype(int)
    u, i = np.meshgrid(np.arange(n_students), np.arange(n_items), indexing="ij")
    return pd.DataFrame(
        {"StudentID": u.ravel(), "QuestionID": i.ravel(), "Result": y.ravel()}
    )


def test_elo_k_decreases() -> None:
    assert elo_k(0, 1.0, 0.05) == 1.0
    assert elo_k(10, 1.0, 0.05) < elo_k(1, 1.0, 0.05)


def test_elo_model_recovers_item_order() -> None:
    df = _simulated()
    model = EloModel(_config(), EloModelConfig()).fit(df)
    diff = [model.difficulty_[i] for i in range(12)]
    assert np.corrcoef(diff, np.linspace(-1.5, 1.5, 12))[0, 1] > 0.9
    proba = model.predict_proba(df)
    assert proba.shape == (len(df),) and ((proba > 0) & (proba < 1)).all()


def test_elo_episode_targets_probability() -> None:
    difficulty = {i: float(b) for i, b in enumerate(np.linspace(-2, 2, 9))}
    responses = {i: 1 for i in difficulty}
    steps, theta = run_elo_episode(
        responses, difficulty, target=0.65, alpha=1.0, beta=0.05, n_items=3
    )
    assert len(steps) == 3 and len({s.item for s in steps}) == 3
    assert abs(steps[0].expected_p - 0.65) == min(
        abs(1 / (1 + np.exp(b)) - 0.65) for b in difficulty.values()
    )
    assert theta > 0  # all answers correct -> skill goes up


def test_tune_elo_k_returns_grid_value() -> None:
    df = _simulated(60, 9)
    students = [
        dict(zip(g["QuestionID"], g["Result"])) for _, g in df.groupby("StudentID")
    ]
    difficulty = {i: float(b) for i, b in enumerate(np.linspace(-1.5, 1.5, 9))}
    alpha, beta, loss = tune_elo_k(
        students,
        difficulty,
        target=0.65,
        n_items=4,
        alphas=[0.5, 1.0],
        betas=[0.0, 0.1],
    )
    assert alpha in (0.5, 1.0) and beta in (0.0, 0.1) and np.isfinite(loss)

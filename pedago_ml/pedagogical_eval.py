"""Model-independent pedagogical evaluation of per-student rankings.

The ZPD / Flow metrics reported by the theory layers are computed from the
evaluated model's own predicted probability, so a ZPD-reranked list is
"aligned" partly by construction. This module judges the top-K items with
signals that do not come from the evaluated model:

- realized: the observed results of the recommended items (model-free).
  For a ZPD-style target p* = 0.65, a realized success rate near 0.65 is the
  goal; ~0.9 means the recommendations are too easy.
- oracle: a Rasch / IRT-1PL model fitted on ALL responses, including the
  hidden val/test answers, gives p_oracle = sigmoid(theta_u - beta_i). This
  is used only to evaluate and is never seen by the ranking models.

Every ranking is judged against the same band, so ML-only, ZPD-, Flow-reranked
and random lists are directly comparable.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from pedago_ml.ml_models.rasch_joint import RaschJointModel
from pedago_ml.utils.config import HistoryBasedPipelineConfig

ORACLE_P_COL = "oracle_p"


@dataclass(frozen=True)
class EvaluationBand:
    """Probability band [lower, upper] with target probability p*."""

    lower: float
    target: float
    upper: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.lower <= self.target <= self.upper <= 1.0:
            raise ValueError("Band must satisfy 0 <= lower <= target <= upper <= 1")


def band_metrics(
    realized: np.ndarray, oracle_p: np.ndarray, band: EvaluationBand
) -> dict[str, float]:
    """Realized and oracle metrics for a set of recommended items."""
    if len(oracle_p) == 0:
        raise ValueError("No recommended items to evaluate.")
    return {
        "realized_accuracy": float(np.mean(realized)),
        "realized_gap": float(abs(np.mean(realized) - band.target)),
        "oracle_in_band_rate": float(
            np.mean((oracle_p >= band.lower) & (oracle_p <= band.upper))
        ),
        "oracle_too_easy_rate": float(np.mean(oracle_p > band.upper)),
        "oracle_too_hard_rate": float(np.mean(oracle_p < band.lower)),
        "oracle_mean_abs_gap": float(np.mean(np.abs(oracle_p - band.target))),
    }


class PedagogicalEvaluator:
    """Judge top-K recommendations by observed results and a full-data oracle."""

    def __init__(
        self,
        config: HistoryBasedPipelineConfig,
        band: EvaluationBand,
        top_k: int,
    ) -> None:
        if top_k < 1:
            raise ValueError("top_k must be >= 1")
        self.config = config
        self.band = band
        self.top_k = top_k
        self.oracle = RaschJointModel(config=config, model_config=config.rasch_config)
        self._fitted = False

    def fit_oracle(self, full_df: pd.DataFrame) -> "PedagogicalEvaluator":
        """Fit the oracle on every observed response (evaluation only)."""
        self.oracle.fit(full_df)
        self._fitted = True
        return self

    def oracle_proba(self, df: pd.DataFrame) -> np.ndarray:
        """Oracle P(correct) for each row (student, item)."""
        if not self._fitted:
            raise RuntimeError("Call fit_oracle() first.")
        return self.oracle.predict_proba(df).astype(np.float64)

    def evaluate_ranking(self, df: pd.DataFrame, rank_col: str) -> dict[str, float]:
        """Metrics over each student's top-K rows by ``rank_col`` (1 = best)."""
        top = df[df[rank_col] <= self.top_k]
        return band_metrics(
            top[self.config.target].to_numpy(dtype=np.float64),
            self.oracle_proba(top),
            self.band,
        )

    def evaluate_random(self, df: pd.DataFrame) -> dict[str, float]:
        """Expected metrics of a uniformly random top-K: the candidate average.

        Each student's candidates are weighted equally, so this equals the
        expectation of a random K-subset per student.
        """
        weights = 1.0 / df.groupby(self.config.user_id)[self.config.user_id].transform(
            "size"
        ).to_numpy(dtype=np.float64)
        weights = weights / weights.sum()
        realized = df[self.config.target].to_numpy(dtype=np.float64)
        oracle_p = self.oracle_proba(df)
        in_band = (oracle_p >= self.band.lower) & (oracle_p <= self.band.upper)
        mean_realized = float(np.sum(weights * realized))
        return {
            "realized_accuracy": mean_realized,
            "realized_gap": abs(mean_realized - self.band.target),
            "oracle_in_band_rate": float(np.sum(weights * in_band)),
            "oracle_too_easy_rate": float(
                np.sum(weights * (oracle_p > self.band.upper))
            ),
            "oracle_too_hard_rate": float(
                np.sum(weights * (oracle_p < self.band.lower))
            ),
            "oracle_mean_abs_gap": float(
                np.sum(weights * np.abs(oracle_p - self.band.target))
            ),
        }

    def evaluate_all(
        self, df: pd.DataFrame, rank_cols: dict[str, str]
    ) -> dict[str, float]:
        """``ped_<name>_<metric>`` for each ranking plus ``ped_random_*``."""
        metrics: dict[str, float] = {}
        for name, rank_col in rank_cols.items():
            for key, value in self.evaluate_ranking(df, rank_col).items():
                metrics[f"ped_{name}_{key}"] = value
        for key, value in self.evaluate_random(df).items():
            metrics[f"ped_random_{key}"] = value
        return metrics

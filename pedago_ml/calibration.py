"""Post-hoc probability calibration and calibration metrics.

ZPD / Flow reranking reads the *value* of P(correct), not only its order, so a
model whose probabilities are systematically too high or too low pushes the
reranked list away from the target band. ``CalibratedModel`` wraps any fitted
model and maps its probabilities through a calibrator fitted on validation data:

- platt: logistic regression on logit(p) (2 parameters, monotone, smooth)
- isotonic: non-decreasing step function (monotone; may create ties)
"""

from __future__ import annotations

from typing import Any, Literal

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)

from pedago_ml.base.ml_model import BaseMLModel

CalibrationMethod = Literal["none", "platt", "isotonic"]
_EPS = 1e-6


def _clip(p: np.ndarray) -> np.ndarray:
    return np.clip(np.asarray(p, dtype=np.float64), _EPS, 1.0 - _EPS)


def _logit(p: np.ndarray) -> np.ndarray:
    p = _clip(p)
    return np.log(p / (1.0 - p))


def reliability_table(
    y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10
) -> pd.DataFrame:
    """Equal-width bins on [0, 1]: count, mean predicted p, observed rate."""
    y_true = np.asarray(y_true, dtype=np.float64)
    y_prob = np.asarray(y_prob, dtype=np.float64)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    bin_idx = np.clip(np.digitize(y_prob, edges[1:-1], right=True), 0, n_bins - 1)
    rows = []
    for b in range(n_bins):
        mask = bin_idx == b
        count = int(mask.sum())
        rows.append(
            {
                "bin": b,
                "lower": float(edges[b]),
                "upper": float(edges[b + 1]),
                "count": count,
                "mean_predicted": float(y_prob[mask].mean()) if count else np.nan,
                "observed_rate": float(y_true[mask].mean()) if count else np.nan,
            }
        )
    return pd.DataFrame(rows)


def calibration_metrics(
    y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10
) -> dict[str, float]:
    """Brier score, expected (ECE) and maximum (MCE) calibration error."""
    table = reliability_table(y_true, y_prob, n_bins).dropna()
    weights = table["count"] / table["count"].sum()
    gaps = (table["mean_predicted"] - table["observed_rate"]).abs()
    return {
        "brier": float(brier_score_loss(np.asarray(y_true, dtype=int), y_prob)),
        "ece": float((weights * gaps).sum()),
        "mce": float(gaps.max()),
        "mean_predicted": float(np.mean(y_prob)),
        "observed_rate": float(np.mean(y_true)),
    }


def binary_metrics(
    y_true: np.ndarray, y_prob: np.ndarray, threshold: float = 0.5
) -> dict[str, float]:
    """Same keys as the models' ``evaluate`` (log_loss, accuracy, ..., auc)."""
    y_true = np.asarray(y_true, dtype=int)
    y_pred = (np.asarray(y_prob) >= threshold).astype(int)
    return {
        "log_loss": float(log_loss(y_true, _clip(y_prob), labels=[0, 1])),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "auc": (
            float(roc_auc_score(y_true, y_prob))
            if len(np.unique(y_true)) == 2
            else float("nan")
        ),
    }


class ProbabilityCalibrator:
    """Map raw probabilities to calibrated ones (fit on held-out labels)."""

    def __init__(self, method: CalibrationMethod) -> None:
        self.method = method
        self._platt: LogisticRegression | None = None
        self._isotonic: IsotonicRegression | None = None

    def fit(self, y_true: np.ndarray, y_prob: np.ndarray) -> "ProbabilityCalibrator":
        """Fit the mapping from raw probabilities to observed outcomes."""
        y_true = np.asarray(y_true, dtype=int)
        if self.method == "platt":
            self._platt = LogisticRegression(C=1e6, max_iter=1000)
            self._platt.fit(_logit(y_prob).reshape(-1, 1), y_true)
        elif self.method == "isotonic":
            self._isotonic = IsotonicRegression(
                y_min=_EPS, y_max=1.0 - _EPS, out_of_bounds="clip"
            )
            self._isotonic.fit(np.asarray(y_prob, dtype=np.float64), y_true)
        return self

    def transform(self, y_prob: np.ndarray) -> np.ndarray:
        """Calibrated probabilities, clipped to (0, 1); identity for "none"."""
        if self.method == "platt":
            if self._platt is None:
                raise RuntimeError("Call fit() before transform().")
            out = self._platt.predict_proba(_logit(y_prob).reshape(-1, 1))[:, 1]
        elif self.method == "isotonic":
            if self._isotonic is None:
                raise RuntimeError("Call fit() before transform().")
            out = self._isotonic.predict(np.asarray(y_prob, dtype=np.float64))
        else:
            out = np.asarray(y_prob, dtype=np.float64)
        return _clip(out).astype(np.float32)


class CalibratedModel(BaseMLModel):
    """A fitted model whose probabilities pass through a calibrator.

    ``fit(df)`` fits only the calibrator, on labelled held-out data (the
    validation split); the wrapped model must already be trained.
    """

    def __init__(self, base: BaseMLModel, method: CalibrationMethod) -> None:
        super().__init__(config=base.config, model_config=base.model_config)
        self.base = base
        self.calibrator = ProbabilityCalibrator(method)

    def fit(
        self, train_df: pd.DataFrame, *_args: Any, **_kwargs: Any
    ) -> "CalibratedModel":
        y_true = train_df[self.target_col].astype(int).to_numpy()
        self.calibrator.fit(y_true, self.base.predict_proba(train_df))
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        return self.calibrator.transform(self.base.predict_proba(df))

    def evaluate(self, df: pd.DataFrame) -> dict[str, float]:
        y_true = df[self.target_col].astype(int).to_numpy()
        return binary_metrics(y_true, self.predict_proba(df), self.threshold)

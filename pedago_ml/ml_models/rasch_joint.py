from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)

from pedago_ml.base.ml_model import BaseMLModel
from pedago_ml.utils.config import HistoryBasedPipelineConfig, RaschJointModelConfig
from pedago_ml.utils.logger import logger


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


class RaschJointModel(BaseMLModel):
    """
    Rasch / IRT-1PL baseline for history-based correctness prediction.

    P(correct | u, i) = sigmoid(theta_u - beta_i). Abilities and difficulties are
    fitted jointly on the observed (train) responses as a MAP estimate with
    Gaussian priors theta ~ N(0, ability_prior_std^2) and
    beta ~ N(0, difficulty_prior_std^2), using alternating block Newton updates.
    Students or items unseen in training fall back to the prior mean 0.
    """

    def __init__(
        self,
        config: HistoryBasedPipelineConfig,
        model_config: RaschJointModelConfig,
    ) -> None:
        super().__init__(config=config, model_config=model_config)
        self.params = model_config.model_params
        self.ability_: dict[Any, float] = {}
        self.difficulty_: dict[Any, float] = {}
        self.n_iter_: int = 0

    def fit(
        self, train_df: pd.DataFrame, *_args: Any, **_kwargs: Any
    ) -> "RaschJointModel":
        if train_df.empty:
            raise ValueError("train_df must not be empty.")

        user_idx, users = pd.factorize(train_df[self.user_col], sort=True)
        item_idx, items = pd.factorize(train_df[self.item_col], sort=True)
        y = train_df[self.target_col].astype(np.float64).to_numpy()

        prec_theta = 1.0 / float(self.params.ability_prior_std) ** 2
        prec_beta = 1.0 / float(self.params.difficulty_prior_std) ** 2
        theta = np.zeros(len(users), dtype=np.float64)
        beta = np.zeros(len(items), dtype=np.float64)

        for iteration in range(1, int(self.params.max_iter) + 1):
            p = _sigmoid(theta[user_idx] - beta[item_idx])
            grad = np.bincount(user_idx, y - p, len(users)) - prec_theta * theta
            hess = np.bincount(user_idx, p * (1.0 - p), len(users)) + prec_theta
            step_theta = grad / hess
            theta += step_theta

            p = _sigmoid(theta[user_idx] - beta[item_idx])
            grad = -np.bincount(item_idx, y - p, len(items)) - prec_beta * beta
            hess = np.bincount(item_idx, p * (1.0 - p), len(items)) + prec_beta
            step_beta = grad / hess
            beta += step_beta

            self.n_iter_ = iteration
            if max(np.abs(step_theta).max(), np.abs(step_beta).max()) < float(
                self.params.tol
            ):
                break

        self.ability_ = dict(zip(users.tolist(), theta.tolist()))
        self.difficulty_ = dict(zip(items.tolist(), beta.tolist()))
        logger.info(
            "Fitted RaschJointModel: {} students, {} items, {} iterations",
            len(users),
            len(items),
            self.n_iter_,
        )
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        if not self.difficulty_:
            raise RuntimeError("Call fit() before predict_proba().")
        theta = df[self.user_col].map(self.ability_).fillna(0.0).to_numpy(np.float64)
        beta = df[self.item_col].map(self.difficulty_).fillna(0.0).to_numpy(np.float64)
        return _sigmoid(theta - beta).astype(np.float32)

    def evaluate(self, df: pd.DataFrame) -> dict[str, float]:
        if self.target_col not in df.columns:
            raise ValueError(f"Missing target column: {self.target_col}")
        y_true = df[self.target_col].astype(int).to_numpy()
        y_score = self.predict_proba(df)
        y_pred = (y_score >= self.threshold).astype(int)

        metrics = {
            "log_loss": float(log_loss(y_true, y_score, labels=[0, 1])),
            "accuracy": float(accuracy_score(y_true, y_pred)),
            "recall": float(recall_score(y_true, y_pred, zero_division=0)),
            "precision": float(precision_score(y_true, y_pred, zero_division=0)),
            "f1": float(f1_score(y_true, y_pred, zero_division=0)),
            "auc": (
                float(roc_auc_score(y_true, y_score))
                if len(np.unique(y_true)) == 2
                else float("nan")
            ),
        }
        logger.info("=" * 20 + " RASCH METRICS " + "=" * 20)
        for key, val in metrics.items():
            logger.info("{:<20}: {}".format(key, val))
        return metrics

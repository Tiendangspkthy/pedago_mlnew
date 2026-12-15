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
from pedago_ml.psychometrics.elo import elo_k, sigmoid
from pedago_ml.utils.config import EloModelConfig, HistoryBasedPipelineConfig
from pedago_ml.utils.logger import logger


class EloModel(BaseMLModel):
    """
    Elo rating baseline for adaptive practice (Pelanek, 2016).

    P(correct | u, i) = sigmoid(theta_u - d_i). Student skills and item
    difficulties start at 0 and are updated after every training response:
    theta_u += K(n_u) * (y - p), d_i -= K(n_i) * (y - p), with the uncertainty
    function K(n) = alpha / (1 + beta * n) of the number of previous updates.
    The dataset has no time stamps, so responses are processed in a random
    order fixed by ``random_state``. Unseen students or items fall back to 0.
    """

    def __init__(
        self,
        config: HistoryBasedPipelineConfig,
        model_config: EloModelConfig,
    ) -> None:
        super().__init__(config=config, model_config=model_config)
        self.params = model_config.model_params
        self.skill_: dict[Any, float] = {}
        self.difficulty_: dict[Any, float] = {}

    def fit(self, train_df: pd.DataFrame, *_args: Any, **_kwargs: Any) -> "EloModel":
        if train_df.empty:
            raise ValueError("train_df must not be empty.")
        user_idx, users = pd.factorize(train_df[self.user_col], sort=True)
        item_idx, items = pd.factorize(train_df[self.item_col], sort=True)
        y = train_df[self.target_col].astype(np.float64).to_numpy()

        theta = np.zeros(len(users))
        diff = np.zeros(len(items))
        n_user = np.zeros(len(users), dtype=np.int64)
        n_item = np.zeros(len(items), dtype=np.int64)
        alpha, beta = float(self.params.alpha), float(self.params.beta)
        rng = np.random.default_rng(int(self.params.random_state))
        for _ in range(int(self.params.n_passes)):
            for r in rng.permutation(len(y)):
                u, i = user_idx[r], item_idx[r]
                err = y[r] - sigmoid(theta[u] - diff[i])
                theta[u] += elo_k(n_user[u], alpha, beta) * err
                diff[i] -= elo_k(n_item[i], alpha, beta) * err
                n_user[u] += 1
                n_item[i] += 1

        self.skill_ = dict(zip(users.tolist(), theta.tolist()))
        self.difficulty_ = dict(zip(items.tolist(), diff.tolist()))
        logger.info(
            "Fitted EloModel: {} students, {} items, {} responses",
            len(users),
            len(items),
            len(y),
        )
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        if not self.difficulty_:
            raise RuntimeError("Call fit() before predict_proba().")
        theta = df[self.user_col].map(self.skill_).fillna(0.0).to_numpy(np.float64)
        diff = df[self.item_col].map(self.difficulty_).fillna(0.0).to_numpy(np.float64)
        return sigmoid(theta - diff).astype(np.float32)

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
        logger.info("=" * 20 + " ELO METRICS " + "=" * 20)
        for key, val in metrics.items():
            logger.info("{:<20}: {}".format(key, val))
        return metrics

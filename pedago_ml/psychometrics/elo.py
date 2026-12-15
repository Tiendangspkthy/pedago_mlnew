"""Elo rating helpers (Pelanek, 2016) for the Elo baselines of both phases.

Cold-start baseline ("target success rate"): the student's skill starts at
``initial_theta`` and is updated by Elo after each response, using the
calibrated item difficulties of the shared item bank; each step asks the
unasked item whose predicted success probability is closest to the target.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import numpy as np


def sigmoid(x: Any) -> Any:  # float or array, like np.exp
    return 1.0 / (1.0 + np.exp(-x))


def elo_k(n_updates: int, alpha: float, beta: float) -> float:
    """Uncertainty function K(n) = alpha / (1 + beta * n)."""
    return alpha / (1.0 + beta * float(n_updates))


@dataclass(frozen=True)
class EloStep:
    item: int
    expected_p: float
    response: int
    theta_after: float


def run_elo_episode(
    responses: Mapping[int, int],
    difficulty: Mapping[int, float],
    *,
    target: float,
    alpha: float,
    beta: float,
    n_items: int,
    initial_theta: float = 0.0,
) -> tuple[list[EloStep], float]:
    """Simulate one target-success-rate episode; return the steps and final skill."""
    theta = float(initial_theta)
    remaining = sorted(difficulty)
    steps: list[EloStep] = []
    for n in range(min(n_items, len(remaining))):
        probs = [float(sigmoid(theta - difficulty[i])) for i in remaining]
        j = int(np.argmin([abs(p - target) for p in probs]))
        item, p = remaining.pop(j), probs[j]
        y = int(responses[item])
        theta += elo_k(n, alpha, beta) * (y - p)
        steps.append(EloStep(item=item, expected_p=p, response=y, theta_after=theta))
    return steps, theta


def tune_elo_k(
    students: Sequence[Mapping[int, int]],
    difficulty: Mapping[int, float],
    *,
    target: float,
    n_items: int,
    alphas: Sequence[float],
    betas: Sequence[float],
    initial_theta: float = 0.0,
) -> tuple[float, float, float]:
    """Grid search of (alpha, beta) on calibration students.

    Criterion: log loss of the final skill on each student's items that were not
    asked during the episode. Returns (alpha, beta, best log loss).
    """
    best = (float(alphas[0]), float(betas[0]), float("inf"))
    for alpha, beta in itertools.product(alphas, betas):
        losses: list[float] = []
        for responses in students:
            steps, theta = run_elo_episode(
                responses,
                difficulty,
                target=target,
                alpha=alpha,
                beta=beta,
                n_items=n_items,
                initial_theta=initial_theta,
            )
            asked = {s.item for s in steps}
            for item, y in responses.items():
                if item in asked or item not in difficulty:
                    continue
                p = float(np.clip(sigmoid(theta - difficulty[item]), 1e-6, 1 - 1e-6))
                losses.append(-(y * np.log(p) + (1 - y) * np.log(1 - p)))
        loss = float(np.mean(losses))
        if loss < best[2]:
            best = (float(alpha), float(beta), loss)
    return best

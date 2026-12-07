"""Aggregate eval_metrics.json across repeated runs (e.g. seeds) as mean ± std.

Usage:
    python -m pedago_ml.aggregate outputs/$USER/seeds/*/history_based/xgb \\
        [--label xgb] [--out summary.csv]

Each positional argument is a run directory containing ``eval_metrics.json``
(or the json file itself). Non-numeric values are ignored.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


def load_metrics(run_path: Path | str) -> dict[str, float]:
    """Numeric metrics from one run directory or eval_metrics.json path."""
    path = Path(run_path)
    if path.is_dir():
        path = path / "eval_metrics.json"
    with path.open("r", encoding="utf-8") as metrics_file:
        payload = json.load(metrics_file)
    return {
        key: float(value)
        for key, value in payload.items()
        if isinstance(value, (int, float)) and not isinstance(value, bool)
    }


def aggregate_runs(
    run_paths: list[Path | str], label: str | None = None
) -> pd.DataFrame:
    """One row per metric: mean, sample std (ddof=1), min, max, n runs."""
    if not run_paths:
        raise ValueError("run_paths must not be empty.")
    runs = pd.DataFrame([load_metrics(p) for p in run_paths])
    summary = pd.DataFrame(
        {
            "mean": runs.mean(),
            "std": runs.std(ddof=1) if len(runs) > 1 else np.nan,
            "min": runs.min(),
            "max": runs.max(),
            "n": runs.count(),
        }
    )
    summary.index.name = "metric"
    summary = summary.reset_index()
    if label is not None:
        summary.insert(0, "label", label)
    return summary


def format_mean_std(mean: float, std: float, digits: int = 4) -> str:
    """Format as "mean ± std" (just the mean when std is undefined)."""
    if math.isnan(std):
        return f"{mean:.{digits}f}"
    return f"{mean:.{digits}f} ± {std:.{digits}f}"


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Aggregate eval_metrics.json over runs as mean ± std."
    )
    parser.add_argument("runs", nargs="+", help="Run dirs or eval_metrics.json files")
    parser.add_argument("--label", default=None, help="Label column value")
    parser.add_argument("--out", default=None, help="Optional CSV output path")
    cli_args = parser.parse_args()

    table = aggregate_runs(cli_args.runs, label=cli_args.label)
    if cli_args.out:
        table.to_csv(cli_args.out, index=False)
    for _, row in table.iterrows():
        print(
            f"{row['metric']:<40} {format_mean_std(row['mean'], row['std'])}"
            f"  (n={int(row['n'])})"
        )

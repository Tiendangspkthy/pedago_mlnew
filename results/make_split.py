"""Split sensitivity (70/20/10 vs 50/20/30) with an oracle ceiling.

    python results/make_split.py RUN_50 RUN_70 OUT_DIR

RUN_50 / RUN_70 hold <calibration>/seed_<s>/<model>/ (calibration none and
platt). For each split and seed the ceiling is the best top-2 in-band rate any
ranking could reach on that student's test candidates: sum_s min(2, n_in(s)) /
sum_s min(2, n(s)), with "in band" judged by the same full-data Rasch oracle
the pipeline uses. The normalized gain of a ranking is
(in_band - random) / (ceiling - random): 0 = random, 1 = ceiling.
Outputs: ceiling_split.csv, summary_split.csv, tables.md
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from loguru import logger

from pedago_ml.aggregate import load_metrics
from pedago_ml.pipelines.history_based import HistoryBasedPipeline
from pedago_ml.utils.config import HistoryBasedPipelineConfig

SEEDS = [12, 13, 14, 15, 16]
MODELS = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "KT",
    "ncf": "NCF",
}
CALS = {"none": "Uncalibrated", "platt": "Platt"}
TOP_K = 2


def candidates(run: Path, seed: int) -> pd.DataFrame:
    """Test (student, item) pairs of one seed; identical for every model."""
    pairs = None
    for model in MODELS:
        df = pd.read_csv(run / "none" / f"seed_{seed}" / model / "test_ranked.csv")
        cur = df[["StudentID", "QuestionID"]].sort_values(["StudentID", "QuestionID"])
        cur = cur.reset_index(drop=True)
        if pairs is not None and not pairs.equals(cur):
            raise ValueError(f"candidate sets differ across models: {run} seed {seed}")
        pairs = cur
    return pairs


def ceilings(evaluator, runs: dict[str, Path]) -> pd.DataFrame:
    lo, hi = evaluator.band.lower, evaluator.band.upper
    rows = []
    for split, run in runs.items():
        for s in SEEDS:
            df = candidates(run, s)
            p = evaluator.oracle_proba(df)
            df["in_band"] = (p >= lo) & (p <= hi)
            g = df.groupby("StudentID")["in_band"].agg(["size", "sum"])
            rows.append(
                {
                    "split": split,
                    "seed": s,
                    "candidates_per_student": g["size"].mean(),
                    "in_band_candidates_per_student": g["sum"].mean(),
                    "students_without_in_band": (g["sum"] == 0).mean(),
                    "ceiling_in_band": np.minimum(TOP_K, g["sum"]).sum()
                    / np.minimum(TOP_K, g["size"]).sum(),
                }
            )
    return pd.DataFrame(rows)


METRICS = [
    "test_ml_auc",
    "test_ml_log_loss",
    "test_cal_ece",
    "ped_ml_oracle_in_band_rate",
    "ped_random_oracle_in_band_rate",
    "ped_zpd_oracle_in_band_rate",
    "ped_zpd_realized_accuracy",
    "ped_flow_oracle_in_band_rate",
]


def collect(runs: dict[str, Path], ceil: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for split, run in runs.items():
        for cal in CALS:
            for model in MODELS:
                for s in SEEDS:
                    m = load_metrics(run / cal / f"seed_{s}" / model)
                    c = ceil[(ceil["split"] == split) & (ceil["seed"] == s)]
                    c = float(c["ceiling_in_band"].iloc[0])
                    row = {
                        "split": split,
                        "calibration": cal,
                        "model": model,
                        "seed": s,
                    }
                    row |= {k: m[k] for k in METRICS}
                    rnd = m["ped_random_oracle_in_band_rate"]
                    for rk in ("ml", "zpd", "flow"):
                        row[f"ped_{rk}_normalized_gain"] = (
                            m[f"ped_{rk}_oracle_in_band_rate"] - rnd
                        ) / (c - rnd)
                    rows.append(row)
    return pd.DataFrame(rows)


def fmt(x: pd.Series) -> str:
    return f"{x.mean():.3f} ± {x.std(ddof=1):.3f}"


def md_table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows])


def tables(raw: pd.DataFrame, ceil: pd.DataFrame, splits: list[str]) -> str:
    t_ceil = [
        [split]
        + [
            fmt(ceil[ceil["split"] == split][k])
            for k in (
                "candidates_per_student",
                "in_band_candidates_per_student",
                "students_without_in_band",
                "ceiling_in_band",
            )
        ]
        + [
            fmt(
                raw[
                    (raw["split"] == split)
                    & (raw["calibration"] == "none")
                    & (raw["model"] == "rasch")
                ]["ped_random_oracle_in_band_rate"]
            )
        ]
        for split in splits
    ]

    def by_split(metric: str, cal: str) -> list[list[str]]:
        return [
            [MODELS[m], CALS[cal]]
            + [
                fmt(
                    raw[
                        (raw["split"] == sp)
                        & (raw["calibration"] == cal)
                        & (raw["model"] == m)
                    ][metric]
                )
                for sp in splits
            ]
            for m in MODELS
        ]

    parts = [
        "# Split sensitivity: 70/20/10 vs 50/20/30 (mean ± std, seeds 12–16)",
        "Same protocol for both splits: 40 Optuna trials on validation log_loss, "
        "calibration none / Platt, top-2, independent evaluation. Note: the "
        "splitter floors n·(train+val) and 0.7 + 0.2 = 0.8999… in floating point, "
        'so "70/20/10" is 21/5/4 items per student (50/20/30 is exactly 15/6/9). '
        "Generated by "
        "`results/make_split.py`; do not edit by hand.",
        "## S1. Candidate pool and oracle ceiling (top-2)",
        md_table(
            [
                "Split",
                "Test items / student",
                "In-band items / student",
                "Students with none in band",
                "Ceiling in-band rate",
                "Random in-band rate",
            ],
            t_ceil,
        ),
    ]
    for title, metric, cals in (
        ("S2. Test AUC", "test_ml_auc", ["none"]),
        ("S3. Test LogLoss", "test_ml_log_loss", ["none", "platt"]),
        (
            "S4. ZPD rerank: oracle in-band rate",
            "ped_zpd_oracle_in_band_rate",
            ["none", "platt"],
        ),
        (
            "S5. ZPD rerank: normalized gain (0 = random, 1 = ceiling)",
            "ped_zpd_normalized_gain",
            ["none", "platt"],
        ),
        ("S6. ML-only ranking: normalized gain", "ped_ml_normalized_gain", ["none"]),
    ):
        rows = [r for cal in cals for r in by_split(metric, cal)]
        parts += [f"## {title}", md_table(["Model", "Calibration"] + splits, rows)]
    return "\n\n".join(parts) + "\n"


def main() -> None:
    run50, run70, out_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)
    logger.remove()
    config = HistoryBasedPipelineConfig.load_config(
        run50 / "configs" / "history_based_test30.yaml"
    )
    pipeline = HistoryBasedPipeline(config)
    evaluator = pipeline._pedagogical_evaluator()  # pylint: disable=protected-access
    evaluator.fit_oracle(pipeline.data_loader.run())
    runs = {"50/20/30": run50, "70/20/10": run70}
    ceil = ceilings(evaluator, runs)
    ceil.to_csv(out_dir / "ceiling_split.csv", index=False)
    raw = collect(runs, ceil)
    raw.to_csv(out_dir / "runs_split.csv", index=False)
    (out_dir / "tables.md").write_text(tables(raw, ceil, list(runs)), encoding="utf-8")
    print("wrote", sorted(p.name for p in out_dir.iterdir()))


if __name__ == "__main__":
    main()

"""Paired tests w=1 vs w=0.6 (ZPD re-ranking, Platt), same method as make_stats.py.

    python w_stats.py STEP6_RUN STEP5_RUN OUT.csv   (cwd = repo root of paper_results)
"""
import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "results")
ms = importlib.import_module("make_stats")
from pedago_ml.pipelines.history_based import HistoryBasedPipeline  # noqa: E402
from pedago_ml.utils.config import HistoryBasedPipelineConfig  # noqa: E402

step6, step5, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ms.logger.remove()
config = HistoryBasedPipelineConfig.load_config(
    step5 / "configs" / "history_based_test30.yaml"
)
pipe = HistoryBasedPipeline(config)
ev = pipe._pedagogical_evaluator()
ev.fit_oracle(pipe.data_loader.run())
lo, hi = ev.band.lower, ev.band.upper
frames = {}
for s in ms.SEEDS:
    parts = []
    for w in ("0.6", "1.0"):
        for model in ms.MODELS:
            df = pd.read_csv(
                step6 / "platt" / f"w{w}" / f"seed_{s}" / model / "test_ranked.csv"
            )
            df = df[["StudentID", "QuestionID", "Result", "zpd_rank"]].copy()
            df["model"], df["calibration"] = model, w
            parts.append(df)
    f = pd.concat(parts, ignore_index=True)
    items = f[["StudentID", "QuestionID"]].drop_duplicates()
    p = ev.oracle_proba(items)
    items["in_band"] = (p >= lo) & (p <= hi)
    frames[s] = f.merge(items, on=["StudentID", "QuestionID"], how="left")
rows = []
for model, name in ms.MODELS.items():
    for metric in ("in_band", "realized"):
        diff = pd.concat(
            {
                s: ms.student_metric(
                    f[(f.model == model) & (f.calibration == "1.0")], "zpd", metric
                )
                - ms.student_metric(
                    f[(f.model == model) & (f.calibration == "0.6")], "zpd", metric
                )
                for s, f in frames.items()
            },
            axis=1,
        )
        est, a, b = ms.shared_bootstrap(diff)
        means = {
            w: np.mean(
                [
                    ms.student_metric(
                        f[(f.model == model) & (f.calibration == w)], "zpd", metric
                    ).mean()
                    for f in frames.values()
                ]
            )
            for w in ("0.6", "1.0")
        }
        rows.append(
            {
                "comparison": f"ZPD w=1 vs w=0.6 ({name}, Platt)",
                "metric": metric,
                "mean_w06": means["0.6"],
                "mean_w1": means["1.0"],
                "estimate": est,
                "ci_low": a,
                "ci_high": b,
                "p": ms.wilcoxon_p(diff.mean(axis=1)),
            }
        )
df = pd.DataFrame(rows)
df["p_holm"] = ms.holm(df["p"].to_numpy())
df.to_csv(out, index=False)
print(df.round(4).to_string())

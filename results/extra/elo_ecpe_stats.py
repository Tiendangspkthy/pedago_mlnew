"""Elo baseline (both datasets) and ECPE replication: summaries and paired tests.

    python results/extra/elo_ecpe_stats.py OUTPUTS_DIR results/stats

OUTPUTS_DIR holds step4/, step5/, step6_tradeoff/ (AEGlobal), elo_aeg/ and ecpe/
(see results/extra/run_elo_ecpe.sh). Same methods as results/make_stats.py:
student = unit of analysis, seed-shared (history) or seed-stratified (cold start)
bootstrap, Wilcoxon / bootstrap p-values, Holm adjustment within this file.
Writes second_dataset_history.csv, second_dataset_cold.csv, elo_ecpe_tests.csv.
"""

import importlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "results")
ms = importlib.import_module("make_stats")
from pedago_ml.pipelines.history_based import HistoryBasedPipeline  # noqa: E402
from pedago_ml.utils.config import HistoryBasedPipelineConfig  # noqa: E402

O, OUT = Path(sys.argv[1]), Path(sys.argv[2])
SEEDS = ms.SEEDS
MODELS = ["rasch", "xgb", "knowledge_tracing", "ncf", "elo"]
NAMES = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "Mastery-LR",
    "ncf": "NCF",
    "elo": "Elo",
}
POLICIES = ["random", "fixed", "cat", "weighted", "filter", "elo"]
COLS = ["StudentID", "QuestionID", "Result", "ml_rank", "zpd_rank"]


def hist_dir(ds: str, model: str, variant: str, s: int) -> Path:
    """variant: none | platt | platt_w1 | none_w1 (w = ZPD weight 0.6 or 1)."""
    if ds == "ecpe":
        return O / "ecpe" / "history" / variant / f"seed_{s}" / model
    if model == "elo":
        return O / "elo_aeg" / "history" / variant / f"seed_{s}" / model
    if variant == "platt_w1":
        return O / "step6_tradeoff" / "platt" / "w1.0" / f"seed_{s}" / model
    return O / "step5" / variant / f"seed_{s}" / model


def cs_dir(ds: str, policy: str, s: int) -> Path:
    if ds == "ecpe":
        return O / "ecpe" / "cold_start" / f"seed_{s}" / policy
    if policy == "elo":
        return O / "elo_aeg" / "cold_start" / f"seed_{s}" / policy
    return O / "step4" / "cold_start" / f"seed_{s}" / policy


def evaluator(ds: str):
    cfg = {
        "aeg": O / "elo_aeg" / "configs" / "history_based_test30.yaml",
        "ecpe": O / "ecpe" / "configs" / "history_based_test30.yaml",
    }[ds]
    pipe = HistoryBasedPipeline(HistoryBasedPipelineConfig.load_config(cfg))
    ev = pipe._pedagogical_evaluator()  # pylint: disable=protected-access
    ev.fit_oracle(pipe.data_loader.run())
    return ev


def frames(ds: str, ev) -> dict[int, pd.DataFrame]:
    lo, hi = ev.band.lower, ev.band.upper
    out = {}
    for s in SEEDS:
        parts = []
        for m in MODELS:
            variants = ["none", "platt", "platt_w1"] + (
                ["none_w1"] if m == "elo" else []
            )
            for v in variants:
                df = pd.read_csv(hist_dir(ds, m, v, s) / "test_ranked.csv")[COLS]
                df["model"], df["variant"] = m, v
                parts.append(df)
        f = pd.concat(parts, ignore_index=True)
        items = f[["StudentID", "QuestionID"]].drop_duplicates()
        p = ev.oracle_proba(items)
        items["in_band"] = (p >= lo) & (p <= hi)
        out[s] = f.merge(items, on=["StudentID", "QuestionID"], how="left")
    return out


def sel(f: pd.DataFrame, m: str, v: str) -> pd.DataFrame:
    return f[(f.model == m) & (f.variant == v)]


def per_student(fr, m, v, ranking, metric) -> pd.DataFrame:
    return pd.concat(
        {s: ms.student_metric(sel(f, m, v), ranking, metric) for s, f in fr.items()},
        axis=1,
    )


def history_summary(ds: str, fr) -> list[dict]:
    rows = []
    for m in MODELS:
        ev_json = {
            v: [
                json.load(open(hist_dir(ds, m, v, s) / "eval_metrics.json"))
                for s in SEEDS
            ]
            for v in ("none", "platt")
        }
        ceil = []
        for f in fr.values():
            g = sel(f, m, "none").groupby("StudentID")["in_band"].sum()
            ceil.append(float((np.minimum(g, ms.TOP_K) / ms.TOP_K).mean()))
        row = {
            "dataset": ds,
            "model": m,
            "auc": np.mean([e["test_ml_auc"] for e in ev_json["none"]]),
            "auc_sd": np.std([e["test_ml_auc"] for e in ev_json["none"]], ddof=1),
            "ece_none": np.mean([e["test_cal_ece"] for e in ev_json["none"]]),
            "ece_platt": np.mean([e["test_cal_ece"] for e in ev_json["platt"]]),
            "ceiling": np.mean(ceil),
        }
        for key, (v, rk) in {
            "ml": ("none", "ml"),
            "random": ("none", "random"),
            "zpd_none": ("none", "zpd"),
            "zpd_platt": ("platt", "zpd"),
            "zpd_platt_w1": ("platt_w1", "zpd"),
            "target_none_w1": ("none_w1", "zpd"),
        }.items():
            if v == "none_w1" and m != "elo":
                continue
            for metric in ("in_band", "realized"):
                x = per_student(fr, m, v, rk, metric).mean(axis=0)
                row[f"{key}_{metric}"] = x.mean()
                row[f"{key}_{metric}_sd"] = x.std(ddof=1)
        r, c = row["random_in_band"], row["ceiling"]
        row["gain_platt"] = (row["zpd_platt_in_band"] - r) / (c - r)
        rows.append(row)
    return rows


def paired(fr, a, b, metric, label, family) -> dict:
    diff = per_student(fr, *a, metric) - per_student(fr, *b, metric)
    est, lo, hi = ms.shared_bootstrap(diff)
    return {
        "family": family,
        "comparison": label,
        "metric": metric,
        "estimate": est,
        "ci_low": lo,
        "ci_high": hi,
        "p": ms.wilcoxon_p(diff.mean(axis=1)),
    }


def history_tests(ds: str, fr) -> list[dict]:
    tag = ds.upper()
    rows = []
    for w, v in (("0.6", "platt"), ("1", "platt_w1")):
        for metric in ("in_band", "realized"):
            rows.append(
                paired(
                    fr,
                    ("rasch", v, "zpd"),
                    ("elo", "none_w1", "zpd"),
                    metric,
                    f"{tag}: Rasch + Platt, ZPD w={w} vs Elo target",
                    "Elo baseline",
                )
            )
    if ds != "ecpe":
        return rows
    for m in MODELS:
        rows.append(
            paired(
                fr,
                (m, "platt", "zpd"),
                (m, "platt", "ml"),
                "in_band",
                f"ECPE: ZPD vs ML-only ({NAMES[m]}, Platt)",
                "ECPE replication",
            )
        )
        rows.append(
            paired(
                fr,
                (m, "platt", "zpd"),
                (m, "none", "zpd"),
                "in_band",
                f"ECPE: Platt vs uncalibrated, ZPD ({NAMES[m]})",
                "ECPE replication",
            )
        )
    rows.append(
        paired(
            fr,
            ("rasch", "platt", "zpd"),
            ("rasch", "platt", "random"),
            "in_band",
            "ECPE: ZPD vs random (Rasch 1PL, Platt)",
            "ECPE replication",
        )
    )
    rows.append(
        paired(
            fr,
            ("rasch", "platt", "ml"),
            ("rasch", "platt", "random"),
            "in_band",
            "ECPE: ML-only vs random (Rasch 1PL, Platt)",
            "ECPE replication",
        )
    )
    rows.append(
        paired(
            fr,
            ("rasch", "platt", "zpd"),
            ("ncf", "platt", "zpd"),
            "in_band",
            "ECPE: Rasch 1PL vs NCF, ZPD + Platt",
            "ECPE replication",
        )
    )
    return rows


def cold_frames(ds: str, band) -> dict:
    out: dict = {p: {} for p in POLICIES}
    for p in POLICIES:
        for s in SEEDS:
            d = cs_dir(ds, p, s)
            summ = pd.read_csv(d / "student_summary.csv").set_index("StudentID")
            trace = pd.read_csv(d / "step_trace.csv")
            beta = pd.read_csv(d / "item_difficulty.csv").set_index("QuestionID")[
                "item_difficulty"
            ]
            logit = trace["StudentID"].map(summ["theta_oracle"]) - trace[
                "QuestionID"
            ].map(beta)
            prob = 1.0 / (1.0 + np.exp(-logit))
            trace["in_band"] = (prob >= band.lower) & (prob <= band.upper)
            g = trace.groupby("StudentID")
            err = summ["theta_estimate"] - summ["theta_oracle"]
            out[p][s] = pd.DataFrame(
                {
                    "sq_err": err**2,
                    "bias": err,
                    "in_band": g["in_band"].mean(),
                    "realized": g["response"].mean(),
                }
            )
    return out


def cold_summary(ds: str, cs) -> list[dict]:
    rows = []
    for p in POLICIES:
        per_seed = {
            "theta_rmse": [np.sqrt(cs[p][s]["sq_err"].mean()) for s in SEEDS],
            "theta_bias": [cs[p][s]["bias"].mean() for s in SEEDS],
            "in_band": [cs[p][s]["in_band"].mean() for s in SEEDS],
            "realized": [cs[p][s]["realized"].mean() for s in SEEDS],
        }
        row = {"dataset": ds, "policy": p}
        for k, v in per_seed.items():
            row[k], row[f"{k}_sd"] = np.mean(v), np.std(v, ddof=1)
        rows.append(row)
    return rows


def cold_tests(ds: str, cs) -> list[dict]:
    tag = ds.upper()
    rmse = lambda x: float(np.sqrt(np.mean(x)))  # noqa: E731
    pairs = [("weighted", "elo"), ("filter", "elo")]
    if ds == "ecpe":
        pairs += [
            ("weighted", "cat"),
            ("filter", "cat"),
            ("cat", "random"),
            ("cat", "fixed"),
            ("elo", "cat"),
        ]
    rows = []
    for a, b in pairs:
        family = "Elo baseline" if "elo" in (a, b) else "ECPE replication"
        est, lo, hi, p = ms.stratified_bootstrap(cs[a], cs[b], "sq_err", rmse)
        rows.append(
            {
                "family": family,
                "comparison": f"{tag} cold start: {a} vs {b}",
                "metric": "theta_rmse",
                "estimate": est,
                "ci_low": lo,
                "ci_high": hi,
                "p": p,
            }
        )
        for col in ("in_band", "realized"):
            est, lo, hi, _ = ms.stratified_bootstrap(cs[a], cs[b], col, np.mean)
            d = (
                pd.concat(
                    [cs[a][s][col] - cs[b][s][col].loc[cs[a][s].index] for s in SEEDS]
                )
                .groupby(level=0)
                .mean()
            )
            rows.append(
                {
                    "family": family,
                    "comparison": f"{tag} cold start: {a} vs {b}",
                    "metric": col,
                    "estimate": est,
                    "ci_low": lo,
                    "ci_high": hi,
                    "p": ms.wilcoxon_p(d),
                }
            )
    return rows


def main() -> None:
    ms.logger.remove()
    hist_rows, cold_rows, tests = [], [], []
    for ds in ("aeg", "ecpe"):
        ev = evaluator(ds)
        fr = frames(ds, ev)
        hist_rows += history_summary(ds, fr)
        tests += history_tests(ds, fr)
        cs = cold_frames(ds, ev.band)
        cold_rows += cold_summary(ds, cs)
        tests += cold_tests(ds, cs)
        print("done", ds)
    t = pd.DataFrame(tests)
    t["p_holm"] = ms.holm(t["p"].to_numpy())
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(hist_rows).to_csv(OUT / "second_dataset_history.csv", index=False)
    pd.DataFrame(cold_rows).to_csv(OUT / "second_dataset_cold.csv", index=False)
    t.to_csv(OUT / "elo_ecpe_tests.csv", index=False)
    pd.set_option("display.width", 250)
    print(pd.DataFrame(hist_rows).round(3).to_string())
    print(pd.DataFrame(cold_rows).round(3).to_string())
    print(t.round(4).to_string())


if __name__ == "__main__":
    main()

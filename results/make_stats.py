"""Paired significance tests with the student as the unit.

    python results/make_stats.py HISTORY_RUN COLD_START_RUN OUT_DIR

HISTORY_RUN holds <calibration>/seed_<s>/<model>/test_ranked.csv (step 5,
split 50/20/30); COLD_START_RUN holds seed_<s>/<policy>/ (step 4 cold-start,
max 10 questions). Run from the repo root (the oracle is refitted on the data).

Method (same for every comparison of A vs B):
- per seed and student, the metric of A and of B on that student's items
  (history: the top-2 of the ranking; cold-start: the asked questions);
- estimate = seed-averaged mean over students of A - B (equals the difference
  of the reported means);
- 95% CI: cluster bootstrap over students, 2000 resamples. History students
  appear in every seed, so one resample of students is shared by all seeds;
  cold-start evaluation students differ by seed, so each seed is resampled
  separately;
- p: Wilcoxon signed-rank on the per-student difference averaged over the
  seeds the student appears in (AUC and theta RMSE are not per-student means:
  their p comes from the bootstrap, 2 * min tail, floored at 1 / B);
- Holm correction over all comparisons in the file.
Outputs: stats.csv, tables.md
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from loguru import logger
from scipy.stats import wilcoxon
from sklearn.metrics import roc_auc_score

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
POLICIES = {
    "random": "Random",
    "fixed": "Fixed",
    "cat": "CAT",
    "weighted": "ZPD weighted",
    "filter": "ZPD filter",
}
TOP_K = 2
B = 2000
B_AUC = 1000
RNG = np.random.default_rng(20261208)


# ----------------------------------------------------------------- history
def history_frames(run: Path, evaluator) -> dict[int, pd.DataFrame]:
    """Per seed: one row per (student, item, model, calibration) with ranks."""
    lo, hi = evaluator.band.lower, evaluator.band.upper
    out = {}
    for s in SEEDS:
        parts = []
        for cal in CALS:
            for model in MODELS:
                df = pd.read_csv(run / cal / f"seed_{s}" / model / "test_ranked.csv")
                df = df[
                    [
                        "StudentID",
                        "QuestionID",
                        "Result",
                        "pred_proba",
                        "ml_rank",
                        "zpd_rank",
                        "flow_rank",
                    ]
                ].copy()
                df["model"], df["calibration"] = model, cal
                parts.append(df)
        frame = pd.concat(parts, ignore_index=True)
        items = frame[["StudentID", "QuestionID"]].drop_duplicates()
        items["in_band"] = (lambda p: (p >= lo) & (p <= hi))(
            evaluator.oracle_proba(items)
        )
        out[s] = frame.merge(items, on=["StudentID", "QuestionID"], how="left")
    return out


def student_metric(frame: pd.DataFrame, ranking: str, metric: str) -> pd.Series:
    """Per student: in-band rate or realized accuracy of the top-K (or random)."""
    col = {"in_band": "in_band", "realized": "Result"}[metric]
    if ranking == "random":  # expectation of a random K-subset = candidate mean
        return frame.groupby("StudentID")[col].mean()
    top = frame[frame[f"{ranking}_rank"] <= TOP_K]
    return top.groupby("StudentID")[col].mean()


def shared_bootstrap(diff: pd.DataFrame) -> tuple[float, float, float]:
    """diff: students x seeds (same students in every seed). Mean, 95% CI."""
    mat = diff.to_numpy(dtype=np.float64)
    est = float(np.nanmean(np.nanmean(mat, axis=0)))
    idx = RNG.integers(0, len(mat), size=(B, len(mat)))
    boots = np.array([np.nanmean(np.nanmean(mat[i], axis=0)) for i in idx])
    return est, *np.percentile(boots, [2.5, 97.5])


def wilcoxon_p(per_student: pd.Series) -> float:
    d = per_student.dropna().to_numpy()
    d = d[d != 0]
    return float(wilcoxon(d).pvalue) if len(d) else 1.0


def history_tests(frames: dict[int, pd.DataFrame]) -> list[dict]:
    rows = []

    def paired(label, family, a_sel, b_sel, metric):
        diff = pd.concat(
            {
                s: student_metric(*a_sel(f), metric) - student_metric(*b_sel(f), metric)
                for s, f in frames.items()
            },
            axis=1,
        )
        est, lo, hi = shared_bootstrap(diff)
        rows.append(
            {
                "family": family,
                "comparison": label,
                "metric": metric,
                "estimate": est,
                "ci_low": lo,
                "ci_high": hi,
                "p": wilcoxon_p(diff.mean(axis=1)),
                "p_source": "wilcoxon",
                "n_students": int(diff.notna().any(axis=1).sum()),
            }
        )

    def sel(model, cal, ranking):
        return lambda f: (f[(f["model"] == model) & (f["calibration"] == cal)], ranking)

    for model, name in MODELS.items():
        for cal in CALS:
            tag = f"{name}, {CALS[cal]}"
            for metric in ("in_band", "realized"):
                paired(
                    f"ZPD vs ML-only ({tag})",
                    "H1 rerank",
                    sel(model, cal, "zpd"),
                    sel(model, cal, "ml"),
                    metric,
                )
                paired(
                    f"ZPD vs random ({tag})",
                    "H1 rerank",
                    sel(model, cal, "zpd"),
                    sel(model, cal, "random"),
                    metric,
                )
        paired(
            f"Platt vs uncalibrated, ZPD ({name})",
            "H2 calibration",
            sel(model, "platt", "zpd"),
            sel(model, "none", "zpd"),
            "in_band",
        )
    names = list(MODELS)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            paired(
                f"{MODELS[a]} vs {MODELS[b]}, ZPD + Platt",
                "H3 models",
                sel(a, "platt", "zpd"),
                sel(b, "platt", "zpd"),
                "in_band",
            )
    rows += auc_tests(frames)
    return rows


def auc_tests(frames: dict[int, pd.DataFrame]) -> list[dict]:
    """Pairwise test-AUC differences (uncalibrated), shared student bootstrap."""
    wide = {}
    for s, f in frames.items():
        f = f[f["calibration"] == "none"]
        w = f.pivot_table(
            index=["StudentID", "QuestionID"], columns="model", values="pred_proba"
        ).reset_index()
        y = f.drop_duplicates(["StudentID", "QuestionID"]).set_index(
            ["StudentID", "QuestionID"]
        )["Result"]
        w["Result"] = y.loc[list(zip(w["StudentID"], w["QuestionID"]))].to_numpy()
        wide[s] = w
    students = np.sort(wide[SEEDS[0]]["StudentID"].unique())
    pos = {s: np.searchsorted(students, wide[s]["StudentID"].to_numpy()) for s in SEEDS}
    rows = []
    names = list(MODELS)
    pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1 :]]
    boots = {p: [] for p in pairs}
    for _ in range(B_AUC):
        counts = np.bincount(
            RNG.integers(0, len(students), len(students)), minlength=len(students)
        )
        acc = {p: 0.0 for p in pairs}
        for s in SEEDS:
            w = counts[pos[s]]
            keep = w > 0
            y = wide[s]["Result"].to_numpy()[keep]
            auc = {
                m: roc_auc_score(y, wide[s][m].to_numpy()[keep], sample_weight=w[keep])
                for m in names
            }
            for a, b in pairs:
                acc[(a, b)] += (auc[a] - auc[b]) / len(SEEDS)
        for p in pairs:
            boots[p].append(acc[p])
    for a, b in pairs:
        est = np.mean(
            [
                roc_auc_score(wide[s]["Result"], wide[s][a])
                - roc_auc_score(wide[s]["Result"], wide[s][b])
                for s in SEEDS
            ]
        )
        bt = np.array(boots[(a, b)])
        p = max(2 * min((bt <= 0).mean(), (bt >= 0).mean()), 1 / B_AUC)
        rows.append(
            {
                "family": "H4 AUC",
                "comparison": f"{MODELS[a]} vs {MODELS[b]}",
                "metric": "auc",
                "estimate": float(est),
                "ci_low": float(np.percentile(bt, 2.5)),
                "ci_high": float(np.percentile(bt, 97.5)),
                "p": float(p),
                "p_source": "bootstrap",
                "n_students": len(students),
            }
        )
    return rows


# --------------------------------------------------------------- cold-start
def cold_start_students(run: Path, band) -> dict[str, dict[int, pd.DataFrame]]:
    """Per policy and seed: per-student squared/abs theta error, in-band, acc."""
    out: dict[str, dict[int, pd.DataFrame]] = {p: {} for p in POLICIES}
    for policy in POLICIES:
        for s in SEEDS:
            d = run / f"seed_{s}" / policy
            summ = pd.read_csv(d / "student_summary.csv").set_index("StudentID")
            trace = pd.read_csv(d / "step_trace.csv")
            beta = pd.read_csv(d / "item_difficulty.csv").set_index("QuestionID")[
                "item_difficulty"
            ]
            logit = trace["StudentID"].map(summ["theta_oracle"]) - trace[
                "QuestionID"
            ].map(beta)
            p = 1.0 / (1.0 + np.exp(-logit))
            trace["in_band"] = (p >= band.lower) & (p <= band.upper)
            g = trace.groupby("StudentID")
            err = summ["theta_estimate"] - summ["theta_oracle"]
            out[policy][s] = pd.DataFrame(
                {
                    "sq_err": err**2,
                    "abs_err": err.abs(),
                    "in_band": g["in_band"].mean(),
                    "realized": g["response"].mean(),
                }
            )
    return out


def stratified_bootstrap(
    a: dict, b: dict, col: str, stat
) -> tuple[float, float, float, float]:
    """Seed-stratified student bootstrap of stat(A) - stat(B); also 2-sided p."""
    est = np.mean([stat(a[s][col]) - stat(b[s][col]) for s in SEEDS])
    boots = np.zeros(B)
    for s in SEEDS:
        va, vb = a[s][col].to_numpy(), b[s][col].loc[a[s].index].to_numpy()
        idx = RNG.integers(0, len(va), size=(B, len(va)))
        boots += np.array([stat(va[i]) - stat(vb[i]) for i in idx]) / len(SEEDS)
    p = max(2 * min((boots <= 0).mean(), (boots >= 0).mean()), 1 / B)
    return float(est), *np.percentile(boots, [2.5, 97.5]), float(p)


def cold_start_tests(cs: dict) -> list[dict]:
    rmse = lambda x: float(np.sqrt(np.mean(x)))  # noqa: E731
    rows = []
    for a, b in (
        ("filter", "cat"),
        ("weighted", "cat"),
        ("filter", "weighted"),
        ("cat", "fixed"),
        ("cat", "random"),
        ("fixed", "random"),
    ):
        label = f"{POLICIES[a]} vs {POLICIES[b]}"
        est, lo, hi, p = stratified_bootstrap(cs[a], cs[b], "sq_err", rmse)
        rows.append(
            {
                "family": "C1 cold-start",
                "comparison": label,
                "metric": "theta_rmse",
                "estimate": est,
                "ci_low": lo,
                "ci_high": hi,
                "p": p,
                "p_source": "bootstrap",
                "n_students": len(set().union(*(cs[a][s].index for s in SEEDS))),
            }
        )
        for col in ("in_band", "realized"):
            est, lo, hi, _ = stratified_bootstrap(cs[a], cs[b], col, np.mean)
            per_student = (
                pd.concat(
                    [cs[a][s][col] - cs[b][s][col].loc[cs[a][s].index] for s in SEEDS]
                )
                .groupby(level=0)
                .mean()
            )
            rows.append(
                {
                    "family": "C1 cold-start",
                    "comparison": label,
                    "metric": col,
                    "estimate": est,
                    "ci_low": lo,
                    "ci_high": hi,
                    "p": wilcoxon_p(per_student),
                    "p_source": "wilcoxon",
                    "n_students": len(per_student),
                }
            )
    return rows


# ------------------------------------------------------------------ output
def holm(p: np.ndarray) -> np.ndarray:
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(running, 1.0)
    return adj


def fmt_p(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def tables(df: pd.DataFrame) -> str:
    parts = [
        "# Paired significance tests (student = unit; seeds 12–16)",
        "Estimate = A − B (seed-averaged); 95% CI from a cluster bootstrap over "
        "students; p from Wilcoxon signed-rank on per-student differences (AUC, θ "
        "RMSE: bootstrap, floored at 1/B, so their Holm values are upper bounds); "
        "p_holm = Holm over all rows. Students = distinct students. History: split 50/20/30, "
        "top-2, step 5 runs. Cold-start: step 4 runs (max 10 questions). Generated "
        "by `results/make_stats.py`; do not edit by hand.",
    ]
    for family, sub in df.groupby("family", sort=True):
        rows = [
            "| Comparison (A vs B) | Metric | A − B | 95% CI | p | p (Holm) | Students |",
            "|---|---|---|---|---|---|---|",
        ]
        for _, r in sub.iterrows():
            rows.append(
                f"| {r['comparison']} | {r['metric']} | {r['estimate']:+.3f} | "
                f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}] | {fmt_p(r['p'])} | "
                f"{fmt_p(r['p_holm'])} | {r['n_students']} |"
            )
        parts += [f"## {family}", "\n".join(rows)]
    return "\n\n".join(parts) + "\n"


def main() -> None:
    hist_run, cs_run, out_dir = (Path(a) for a in sys.argv[1:4])
    out_dir.mkdir(parents=True, exist_ok=True)
    logger.remove()
    config = HistoryBasedPipelineConfig.load_config(
        hist_run / "configs" / "history_based_test30.yaml"
    )
    pipeline = HistoryBasedPipeline(config)
    evaluator = pipeline._pedagogical_evaluator()  # pylint: disable=protected-access
    evaluator.fit_oracle(pipeline.data_loader.run())
    rows = history_tests(history_frames(hist_run, evaluator))
    rows += cold_start_tests(cold_start_students(cs_run, evaluator.band))
    df = pd.DataFrame(rows)
    df["p_holm"] = holm(df["p"].to_numpy())
    df.to_csv(out_dir / "stats.csv", index=False)
    (out_dir / "tables.md").write_text(tables(df), encoding="utf-8")
    print("tests:", len(df), "wrote", sorted(p.name for p in out_dir.iterdir()))


if __name__ == "__main__":
    main()

"""Main paper tables (T2-T5) from the committed result CSVs.

    python results/make_paper.py [RESULTS_DIR]

Reads only files under results/ (no raw outputs needed) and writes
results/paper/tables.md, results/paper/tables.tex (booktabs) and copies
the selected figures to results/paper/figures/. Every number
is mean ± std over seeds 12-16 unless stated; significance marks come from
results/stats/stats.csv (Holm-adjusted). See results/paper/PLAN.md.
"""

import shutil
import sys
from pathlib import Path

import pandas as pd

MODELS = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "Mastery-LR",
    "ncf": "NCF",
}
STATS_NAME = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "KT",
    "ncf": "NCF",
}
# results/<source> -> results/paper/figures/<name> (.pdf and .png)
FIGURES = {
    "step5/reliability_step5": "fig2_reliability",
    "step6/tradeoff_step6": "fig3_weight_tradeoff",
    "step7/curve_step7": "fig4_coldstart_rmse_curve",
    "step8/band_step8": "fig5_band_sensitivity",
    "step7/stopping_step7": "figA1_stopping_rule",
}
POLICIES = {
    "random": "Random",
    "fixed": "Fixed form",
    "cat": "CAT (max. info.)",
    "weighted": "ZPD weighted",
    "filter": "ZPD filter",
}


def pm(mean: float, std: float, digits: int = 3) -> str:
    return f"{mean:.{digits}f} ± {std:.{digits}f}"


class Table:
    """A small table rendered to markdown and LaTeX."""

    def __init__(self, title: str, caption: str, header: list[str]) -> None:
        self.title, self.caption, self.header = title, caption, header
        self.rows: list[list[str]] = []

    def add(self, row: list[str]) -> None:
        self.rows.append(row)

    def markdown(self) -> str:
        lines = [
            f"## {self.title}",
            "",
            self.caption,
            "",
            "| " + " | ".join(self.header) + " |",
            "|" + "---|" * len(self.header),
        ]
        lines += ["| " + " | ".join(r) + " |" for r in self.rows]
        return "\n".join(lines)

    def latex(self) -> str:
        def esc(text: str) -> str:
            return (
                text.replace("±", r"$\pm$")
                .replace("→", r"$\rightarrow$")
                .replace("θ", r"$\theta$")
                .replace("p*", r"$p^*$")
                .replace("≥", r"$\geq$")
                .replace("%", r"\%")
                .replace("_", r"\_")
                .replace("†", r"$^\dagger$")
                .replace("−", "$-$")
            )

        cols = "l" * 1 + "c" * (len(self.header) - 1)
        body = [
            r"\begin{table}[t]",
            r"\centering",
            r"\small",
            rf"\caption{{{esc(self.caption)}}}",
            rf"\begin{{tabular}}{{{cols}}}",
            r"\toprule",
            " & ".join(esc(h) for h in self.header) + r" \\",
            r"\midrule",
        ]
        body += [" & ".join(esc(c) for c in r) + r" \\" for r in self.rows]
        body += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
        return "\n".join(body)


def get(df: pd.DataFrame, **keys) -> pd.Series:
    sel = df
    for k, v in keys.items():
        sel = sel[sel[k] == v]
    if len(sel) != 1:
        raise KeyError(f"{keys}: {len(sel)} rows")
    return sel.iloc[0]


def p_mark(stats: pd.DataFrame, comparison: str) -> str:
    r = get(stats, comparison=comparison)
    return "†" if r["p_holm"] < 0.05 else ""


def t2_prediction(s5: pd.DataFrame) -> Table:
    t = Table(
        "T2. Prediction and calibration",
        "Prediction and calibration on the test split (50/20/30, 5 seeds). Every model "
        "is tuned with 40 Optuna trials on validation log-loss; Platt scaling is fitted "
        "on validation predictions. Values: mean ± std.",
        [
            "Model",
            "AUC",
            "LogLoss (uncal. → Platt)",
            "ECE (uncal. → Platt)",
            "Brier (Platt)",
        ],
    )
    for m, name in MODELS.items():

        def v(metric, cal):
            return get(s5, label=m, calibration=cal, metric=metric)

        auc = v("test_ml_auc", "none")
        t.add(
            [
                name,
                pm(auc["mean"], auc["std"]),
                f"{v('test_ml_log_loss', 'none')['mean']:.3f} → "
                f"{v('test_ml_log_loss', 'platt')['mean']:.3f}",
                f"{v('test_cal_ece', 'none')['mean']:.3f} → "
                f"{v('test_cal_ece', 'platt')['mean']:.3f}",
                pm(
                    v("test_cal_brier", "platt")["mean"],
                    v("test_cal_brier", "platt")["std"],
                ),
            ]
        )
    return t


def t3_history(runs: pd.DataFrame, ceil: pd.DataFrame, stats: pd.DataFrame) -> Table:
    c = ceil[ceil["split"] == "50/20/30"]["ceiling_in_band"]
    t = Table(
        "T3. History-based recommendation: pedagogical fit of the top-2",
        "Share of the two recommended items inside the ZPD band [0.55, 0.75] (oracle "
        "Rasch fitted on all responses), split 50/20/30, w = 0.6. Ceiling (best possible "
        f"top-2) = {c.mean():.3f} ± {c.std(ddof=1):.3f}; normalized gain = "
        "(in-band − random) / (ceiling − random). Realized accuracy is the observed "
        "correct rate of the recommended items (target 0.65). † Platt differs from "
        "uncalibrated (paired Wilcoxon, Holm p < 0.05). ZPD vs ML-only and vs random: "
        "Holm p < 0.001 for every model.",
        [
            "Model",
            "ML-only",
            "Random",
            "ZPD (uncal.)",
            "ZPD (Platt)",
            "Flow (Platt)",
            "Norm. gain ZPD (Platt)",
            "Realized acc. ZPD (Platt)",
        ],
    )
    r50 = runs[runs["split"] == "50/20/30"]
    for m, name in MODELS.items():

        def col(metric, cal):
            x = r50[(r50["model"] == m) & (r50["calibration"] == cal)][metric]
            return pm(x.mean(), x.std(ddof=1))

        mark = p_mark(stats, f"Platt vs uncalibrated, ZPD ({STATS_NAME[m]})")
        t.add(
            [
                name,
                col("ped_ml_oracle_in_band_rate", "none"),
                col("ped_random_oracle_in_band_rate", "none"),
                col("ped_zpd_oracle_in_band_rate", "none"),
                col("ped_zpd_oracle_in_band_rate", "platt") + mark,
                col("ped_flow_oracle_in_band_rate", "platt"),
                col("ped_zpd_normalized_gain", "platt"),
                col("ped_zpd_realized_accuracy", "platt"),
            ]
        )
    return t


def t4_cold_start(cs: pd.DataFrame, stats: pd.DataFrame) -> Table:
    t = Table(
        "T4. Cold-start diagnosis (10 questions)",
        "Cold-start diagnosis of 770 held-out students per seed with 10 questions. θ "
        "error is measured against the oracle θ (all 30 responses). Δ vs CAT: "
        "student-cluster bootstrap 95% CI; p: Holm-adjusted.",
        [
            "Policy",
            "θ RMSE",
            "θ bias",
            "In-band (oracle)",
            "Realized acc. (→ 0.65)",
            "Δ RMSE vs CAT [95% CI], p",
        ],
    )
    for p, name in POLICIES.items():

        def v(metric):
            r = get(cs, label=p, metric=metric)
            return pm(r["mean"], r["std"])

        delta = ""
        if p in ("weighted", "filter"):
            r = get(stats, comparison=f"{POLICIES[p]} vs CAT", metric="theta_rmse")
            ph = "< 0.001" if r["p_holm"] < 0.001 else f"{r['p_holm']:.3f}"
            delta = (
                f"{r['estimate']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}], "
                f"p = {ph}"
            )
        t.add(
            [
                name,
                v("theta_rmse"),
                v("theta_bias"),
                v("oracle_in_band_rate"),
                v("realized_accuracy"),
                delta,
            ]
        )
    return t


def t5_sensitivity(
    s6: pd.DataFrame, s8: pd.DataFrame, runs: pd.DataFrame, ceil: pd.DataFrame
) -> Table:
    t = Table(
        "T5. Sensitivity of the framework",
        "Sensitivity to the ZPD weight w, the band and the evaluation split. History: "
        "Rasch 1PL + Platt, top-2; cold-start: ZPD weighted, 10 questions. Full grids "
        "for all models are in the appendix tables.",
        [
            "Factor",
            "Setting",
            "In-band (history)",
            "Realized acc. (history)",
            "Norm. gain / ceiling",
            "Realized acc. (cold-start)",
        ],
    )
    for w in (0.0, 0.25, 0.30, 0.6, 1.0):

        def v(metric):
            r = get(s6, calibration="platt", w=w, model="rasch", metric=metric)
            return pm(r["mean"], r["std"])

        t.add(
            [
                "Weight w",
                f"{w:g}" + (" (default)" if w == 0.6 else ""),
                v("ped_zpd_oracle_in_band_rate"),
                v("ped_zpd_realized_accuracy"),
                "",
                "",
            ]
        )
    bands = {
        "hard": "[0.45, 0.65], p* = 0.55",
        "narrow": "[0.60, 0.70], p* = 0.65",
        "default": "[0.55, 0.75], p* = 0.65",
        "wide": "[0.50, 0.80], p* = 0.65",
        "easy": "[0.65, 0.85], p* = 0.75",
    }
    for b, label in bands.items():
        h = s8[
            (s8["part"] == "history")
            & (s8["band"] == b)
            & (s8["calibration"] == "platt")
            & (s8["label"] == "rasch")
        ]
        c = s8[
            (s8["part"] == "cold_start")
            & (s8["band"] == b)
            & (s8["label"] == "weighted")
        ]

        def f(x):
            return pm(x.mean(), x.std(ddof=1))

        t.add(
            [
                "Band",
                f"{b} {label}",
                f(h["ped_zpd_oracle_in_band_rate"]),
                f(h["ped_zpd_realized_accuracy"]),
                f(h["ped_zpd_normalized_gain"]),
                f(c["realized_accuracy"]),
            ]
        )
    for split, items in (("50/20/30", "15/6/9"), ("70/20/10", "21/5/4")):
        r = runs[
            (runs["split"] == split)
            & (runs["model"] == "rasch")
            & (runs["calibration"] == "platt")
        ]
        c = ceil[ceil["split"] == split]["ceiling_in_band"]
        t.add(
            [
                "Split",
                f"{split} ({items} items/student)",
                pm(
                    r["ped_zpd_oracle_in_band_rate"].mean(),
                    r["ped_zpd_oracle_in_band_rate"].std(ddof=1),
                ),
                pm(
                    r["ped_zpd_realized_accuracy"].mean(),
                    r["ped_zpd_realized_accuracy"].std(ddof=1),
                ),
                f"{r['ped_zpd_normalized_gain'].mean():.3f} / ceiling {c.mean():.3f}",
                "",
            ]
        )
    return t


def main() -> None:
    res = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("results")
    s5 = pd.read_csv(res / "step5" / "summary_step5.csv")
    runs = pd.read_csv(res / "split" / "runs_split.csv")
    ceil = pd.read_csv(res / "split" / "ceiling_split.csv")
    stats = pd.read_csv(res / "stats" / "stats.csv")
    cs = pd.read_csv(res / "step4" / "summary_cold_start.csv")
    s6 = pd.read_csv(res / "step6" / "summary_step6.csv")
    s8 = pd.read_csv(res / "step8" / "summary_step8.csv")
    tables = [
        t2_prediction(s5),
        t3_history(runs, ceil, stats),
        t4_cold_start(cs, stats),
        t5_sensitivity(s6, s8, runs, ceil),
    ]
    out = res / "paper"
    out.mkdir(exist_ok=True)
    (out / "tables.md").write_text(
        "# Main paper tables (generated by `results/make_paper.py`; do not edit)\n\n"
        + "\n\n".join(t.markdown() for t in tables)
        + "\n",
        encoding="utf-8",
    )
    (out / "tables.tex").write_text(
        "% Generated by results/make_paper.py; needs \\usepackage{booktabs}\n\n"
        + "\n\n".join(t.latex() for t in tables)
        + "\n",
        encoding="utf-8",
    )
    figures = out / "figures"
    figures.mkdir(exist_ok=True)
    for src, dst in FIGURES.items():
        for ext in (".pdf", ".png"):
            shutil.copyfile(res / (src + ext), figures / (dst + ext))
    print("wrote", out / "tables.md", out / "tables.tex", f"and {len(FIGURES)} figures")


if __name__ == "__main__":
    main()

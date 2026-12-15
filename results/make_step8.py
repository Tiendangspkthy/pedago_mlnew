"""Aggregate the ZPD band sensitivity (step 8).

    python results/make_step8.py STEP8_DIR STEP5_DIR STEP4_COLD_START_DIR OUT_DIR

STEP8_DIR holds history/<band>/<cal>/seed_<s>/<model>/ and
cold_start/<band>/seed_<s>/<policy>/ from results/reproduce_step8.sh. The
default band [0.55, 0.65, 0.75] is taken from step 5 (history, same tuned
parameters) and step 4 (cold-start, same configuration). Run from the repo root:
the oracle is refitted to compute each band's top-2 ceiling.
Outputs: summary_step8.csv, tables.md, band_step8.png/.pdf
"""

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from loguru import logger

from pedago_ml.aggregate import load_metrics
from pedago_ml.pipelines.history_based import HistoryBasedPipeline
from pedago_ml.utils.config import HistoryBasedPipelineConfig

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SEEDS = [12, 13, 14, 15, 16]
# ordered from hardest to easiest target
BANDS = {
    "hard": (0.45, 0.55, 0.65),
    "narrow": (0.60, 0.65, 0.70),
    "default": (0.55, 0.65, 0.75),
    "wide": (0.50, 0.65, 0.80),
    "easy": (0.65, 0.75, 0.85),
}
MODELS = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "Mastery-LR",
    "ncf": "NCF",
}
CALS = {"none": "Uncalibrated", "platt": "Platt"}
POLICIES = {
    "filter": "ZPD filter",
    "weighted": "ZPD weighted",
    "cat": "CAT",
    "random": "Random",
}
TOP_K = 2
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TEXT, MUTED, LIGHT, GRID = "#191919", "#666666", "#9c9c9c", "#e6e6e6"


def band_label(name: str) -> str:
    lo, tg, up = BANDS[name]
    return f"{name}\n[{lo:.2f}, {up:.2f}]\np*={tg:.2f}"


def history_dir(step8: Path, step5: Path, band: str, cal: str, s: int, m: str) -> Path:
    if band == "default":
        return step5 / cal / f"seed_{s}" / m
    return step8 / "history" / band / cal / f"seed_{s}" / m


def ceilings(evaluator, step5: Path) -> pd.DataFrame:
    rows = []
    for s in SEEDS:
        df = pd.read_csv(step5 / "none" / f"seed_{s}" / "rasch" / "test_ranked.csv")
        df = df[["StudentID", "QuestionID"]]
        p = evaluator.oracle_proba(df)
        for band, (lo, _, up) in BANDS.items():
            inb = pd.Series((p >= lo) & (p <= up), index=df.index)
            g = inb.groupby(df["StudentID"]).agg(["size", "sum"])
            rows.append(
                {
                    "band": band,
                    "seed": s,
                    "ceiling": np.minimum(TOP_K, g["sum"]).sum()
                    / np.minimum(TOP_K, g["size"]).sum(),
                }
            )
    return pd.DataFrame(rows)


HIST_METRICS = [
    "ped_zpd_oracle_in_band_rate",
    "ped_zpd_realized_accuracy",
    "ped_zpd_oracle_too_easy_rate",
    "ped_zpd_oracle_too_hard_rate",
    "ped_ml_oracle_in_band_rate",
    "ped_random_oracle_in_band_rate",
]


def history(step8: Path, step5: Path, ceil: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for band in BANDS:
        for cal in CALS:
            for m in MODELS:
                for s in SEEDS:
                    met = load_metrics(history_dir(step8, step5, band, cal, s, m))
                    c = float(
                        ceil[(ceil["band"] == band) & (ceil["seed"] == s)][
                            "ceiling"
                        ].iloc[0]
                    )
                    rnd = met["ped_random_oracle_in_band_rate"]
                    row = {
                        "part": "history",
                        "band": band,
                        "calibration": cal,
                        "label": m,
                        "seed": s,
                        "ceiling": c,
                    }
                    row |= {k: met[k] for k in HIST_METRICS}
                    row["ped_zpd_normalized_gain"] = (
                        met["ped_zpd_oracle_in_band_rate"] - rnd
                    ) / (c - rnd)
                    rows.append(row)
    return pd.DataFrame(rows)


CS_METRICS = [
    "oracle_in_band_rate",
    "realized_accuracy",
    "theta_rmse",
    "theta_bias",
    "oracle_too_easy_rate",
    "oracle_too_hard_rate",
]


def cold_start(step8: Path, step4_cs: Path) -> pd.DataFrame:
    rows = []
    for band in BANDS:
        for pol in POLICIES:
            for s in SEEDS:
                d = (
                    step4_cs / f"seed_{s}" / pol
                    if band == "default"
                    else step8 / "cold_start" / band / f"seed_{s}" / pol
                )
                met = load_metrics(d)
                rows.append(
                    {"part": "cold_start", "band": band, "label": pol, "seed": s}
                    | {k: met[k] for k in CS_METRICS}
                )
    return pd.DataFrame(rows)


def fmt(x: pd.Series) -> str:
    return f"{x.mean():.3f} ± {x.std(ddof=1):.3f}"


def md_table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows])


def tables(hist: pd.DataFrame, cs: pd.DataFrame) -> str:
    bands = list(BANDS)
    head = ["Model", "Calibration"] + [
        f"{b} [{BANDS[b][0]:.2f}, {BANDS[b][2]:.2f}] p*={BANDS[b][1]:.2f}"
        for b in bands
    ]

    def hist_table(metric: str) -> str:
        rows = [
            [MODELS[m], CALS[c]]
            + [
                fmt(
                    hist[
                        (hist["band"] == b)
                        & (hist["calibration"] == c)
                        & (hist["label"] == m)
                    ][metric]
                )
                for b in bands
            ]
            for m in MODELS
            for c in CALS
        ]
        ref = hist[(hist["calibration"] == "none") & (hist["label"] == "rasch")]
        rows += (
            [
                ["Ceiling (oracle)", "–"]
                + [fmt(ref[ref["band"] == b]["ceiling"]) for b in bands],
                ["Random", "–"]
                + [
                    fmt(ref[ref["band"] == b]["ped_random_oracle_in_band_rate"])
                    for b in bands
                ],
            ]
            if metric.endswith("in_band_rate")
            else []
        )
        return md_table(head, rows)

    def cs_table(metric: str) -> str:
        rows = [
            [POLICIES[p]]
            + [fmt(cs[(cs["band"] == b) & (cs["label"] == p)][metric]) for b in bands]
            for p in POLICIES
        ]
        return md_table(["Policy"] + head[2:], rows)

    parts = [
        "# Step 8 tables: ZPD band sensitivity (mean ± std, seeds 12–16)",
        "The band is used both to rerank / select and to judge the result. History: "
        "split 50/20/30, w = 0.6, step-5 tuned parameters, top-2; the default band "
        "is step 5. Cold-start: max 10 questions; the default band is step 4. "
        "Generated by `results/make_step8.py`; do not edit by hand.",
    ]
    for title, metric in (
        (
            "T9a. History, ZPD rerank: oracle in-band rate",
            "ped_zpd_oracle_in_band_rate",
        ),
        (
            "T9b. History, ZPD rerank: normalized gain (0 = random, 1 = ceiling)",
            "ped_zpd_normalized_gain",
        ),
        (
            "T9c. History, ZPD rerank: realized accuracy (target p*)",
            "ped_zpd_realized_accuracy",
        ),
    ):
        parts += [f"## {title}", hist_table(metric)]
    for title, metric in (
        ("T9d. Cold-start: oracle in-band rate", "oracle_in_band_rate"),
        ("T9e. Cold-start: realized accuracy (target p*)", "realized_accuracy"),
        ("T9f. Cold-start: θ RMSE", "theta_rmse"),
    ):
        parts += [f"## {title}", cs_table(metric)]
    return "\n\n".join(parts) + "\n"


def _style(ax) -> None:
    ax.grid(color=GRID, linewidth=0.6)
    ax.tick_params(colors=MUTED, labelsize=7)
    for spine in ax.spines.values():
        spine.set_color(GRID)


def _targets(ax, x) -> None:
    ax.scatter(
        x,
        [BANDS[b][1] for b in BANDS],
        marker="_",
        s=260,
        color=TEXT,
        linewidths=2,
        zorder=4,
        label="target p*",
    )


def figure(hist: pd.DataFrame, cs: pd.DataFrame, path: Path) -> None:
    plt.rcParams.update({"font.size": 9, "text.color": TEXT, "axes.labelcolor": TEXT})
    x = np.arange(len(BANDS))
    labels = [band_label(b) for b in BANDS]
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True)
    h = hist[hist["calibration"] == "platt"]
    style = {
        "rasch": (BLUE, "o", "-"),
        "xgb": (ORANGE, "s", "--"),
        "ncf": (AQUA, "^", ":"),
        "knowledge_tracing": (LIGHT, "D", "-."),
    }
    for i, (metric, ylabel) in enumerate(
        (
            ("ped_zpd_oracle_in_band_rate", "In-band rate (oracle)"),
            ("ped_zpd_realized_accuracy", "Realized accuracy"),
        )
    ):
        ax = axes[i, 0]
        if i == 0:
            ref = hist[(hist["calibration"] == "none") & (hist["label"] == "rasch")]
            ax.plot(
                x,
                [ref[ref["band"] == b]["ceiling"].mean() for b in BANDS],
                color=MUTED,
                linestyle=(0, (4, 2)),
                linewidth=1.2,
                label="ceiling",
            )
        else:
            _targets(ax, x)
        for m, (c, mk, ls) in style.items():
            ax.plot(
                x,
                [h[(h["band"] == b) & (h["label"] == m)][metric].mean() for b in BANDS],
                color=c,
                marker=mk,
                linestyle=ls,
                linewidth=2,
                markersize=5,
                markeredgecolor="white",
                markeredgewidth=0.6,
                label=f"{MODELS[m]}",
            )
        ax.set_ylabel(ylabel)
        _style(ax)
    axes[0, 0].set_title("History-based: ZPD rerank (Platt, top-2)", fontsize=10)
    axes[0, 0].legend(frameon=False, fontsize=7, ncol=2)
    cstyle = {
        "filter": (AQUA, "^", "-"),
        "weighted": (ORANGE, "s", "-"),
        "cat": (BLUE, "o", "-"),
        "random": (LIGHT, None, (0, (1, 1.5))),
    }
    for i, (metric, ylabel) in enumerate(
        (
            ("oracle_in_band_rate", "In-band rate (oracle)"),
            ("realized_accuracy", "Realized accuracy"),
        )
    ):
        ax = axes[i, 1]
        if i == 1:
            _targets(ax, x)
        for p, (c, mk, ls) in cstyle.items():
            ax.plot(
                x,
                [
                    cs[(cs["band"] == b) & (cs["label"] == p)][metric].mean()
                    for b in BANDS
                ],
                color=c,
                marker=mk,
                linestyle=ls,
                linewidth=2,
                markersize=5,
                markeredgecolor="white",
                markeredgewidth=0.6,
                label=POLICIES[p],
            )
        _style(ax)
    axes[0, 1].set_title("Cold-start: question selection (10 questions)", fontsize=10)
    axes[0, 1].legend(frameon=False, fontsize=7, ncol=2)
    axes[1, 1].legend(frameon=False, fontsize=7, ncol=2)
    for ax in axes[1]:
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    step8, step5, step4_cs, out_dir = (Path(a) for a in sys.argv[1:5])
    out_dir.mkdir(parents=True, exist_ok=True)
    logger.remove()
    config = HistoryBasedPipelineConfig.load_config(
        step5 / "configs" / "history_based_test30.yaml"
    )
    pipeline = HistoryBasedPipeline(config)
    evaluator = pipeline._pedagogical_evaluator()  # pylint: disable=protected-access
    evaluator.fit_oracle(pipeline.data_loader.run())
    ceil = ceilings(evaluator, step5)
    hist = history(step8, step5, ceil)
    cs = cold_start(step8, step4_cs)
    pd.concat([hist, cs], ignore_index=True).to_csv(
        out_dir / "summary_step8.csv", index=False
    )
    (out_dir / "tables.md").write_text(tables(hist, cs), encoding="utf-8")
    figure(hist, cs, out_dir / "band_step8.png")
    print("wrote", sorted(p.name for p in out_dir.iterdir()))


if __name__ == "__main__":
    main()

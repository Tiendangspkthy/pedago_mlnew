"""Aggregate the cold-start stopping-rule sweep (queue Q3, step 7).

    python results/make_step7.py RUN_DIR OUT_DIR

RUN_DIR holds thr<thr>_max<max>/seed_<s>/<policy>/ written by
results/reproduce_followups.sh. Outputs:
  curve_step7.csv     theta error vs number of questions asked (1..20), rebuilt
                      exactly from step_trace.csv (grid posterior, prior N(0,1))
  stopping_step7.csv  per (threshold, max, policy): metrics mean/std over seeds
  tables.md, curve_step7.png/.pdf, stopping_step7.png/.pdf
"""

import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SEEDS = [12, 13, 14, 15, 16]
THRESHOLDS = ["0.01", "0.25", "0.30", "0.35", "0.40", "0.50"]
MAXES = [10, 20]
POLICIES = {
    "random": "Random",
    "fixed": "Fixed order",
    "cat": "CAT (max info)",
    "weighted": "ZPD weighted",
    "filter": "ZPD filter",
}
ADAPTIVE = ["cat", "weighted", "filter"]
# Three validated categorical slots for the adaptive policies; non-adaptive
# baselines are context series in neutral gray, told apart by dash pattern.
STYLE = {
    "cat": {"color": "#257de0", "marker": "o", "linestyle": "-"},
    "weighted": {"color": "#f47230", "marker": "s", "linestyle": "-"},
    "filter": {"color": "#00b894", "marker": "^", "linestyle": "-"},
    "random": {"color": "#9c9c9c", "marker": None, "linestyle": (0, (1, 1.5))},
    "fixed": {"color": "#666666", "marker": None, "linestyle": (0, (4, 2))},
}
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
GRID_THETA = np.linspace(-4.0, 4.0, 81)  # = posterior_config in cold_start.yaml
PRIOR = np.exp(-0.5 * GRID_THETA**2)
PRIOR /= PRIOR.sum()
Z95 = 1.959964


def per_step_errors(run: Path) -> pd.DataFrame:
    """theta estimate after each answered question, vs the oracle theta."""
    trace = pd.read_csv(run / "step_trace.csv").sort_values(["StudentID", "step_idx"])
    summary = pd.read_csv(run / "student_summary.csv").set_index("StudentID")
    items = pd.read_csv(run / "item_difficulty.csv")
    beta = dict(zip(items["QuestionID"], items["item_difficulty"]))
    rows = []
    for sid, grp in trace.groupby("StudentID"):
        post = PRIOR.copy()
        oracle = float(summary.at[sid, "theta_oracle"])
        for n, (q, r) in enumerate(zip(grp["QuestionID"], grp["response"]), start=1):
            p = 1.0 / (1.0 + np.exp(-(GRID_THETA - beta[q])))
            post = post * (p if r == 1 else 1.0 - p)
            post /= post.sum()
            mean = float((GRID_THETA * post).sum())
            sd = float(np.sqrt(((GRID_THETA - mean) ** 2 * post).sum()))
            rows.append((sid, n, mean - oracle, sd, abs(mean - oracle) <= Z95 * sd))
        # sanity: the rebuilt final estimate must equal the pipeline's
        if abs(mean - float(summary.at[sid, "theta_estimate"])) > 1e-5:
            raise ValueError(f"posterior rebuild mismatch in {run} student {sid}")
    return pd.DataFrame(rows, columns=["student", "n", "err", "sd", "covered"])


def curves(run_dir: Path) -> pd.DataFrame:
    """Per policy and n: RMSE/bias/SD/coverage per seed, then mean/std."""
    per_seed = []
    for policy in POLICIES:
        for s in SEEDS:
            run = run_dir / "thr0.01_max20" / f"seed_{s}" / policy
            if not (run / "step_trace.csv").exists():
                continue
            e = per_step_errors(run)
            g = e.groupby("n")
            per_seed.append(
                pd.DataFrame(
                    {
                        "policy": policy,
                        "seed": s,
                        "n": g.size().index,
                        "rmse": np.sqrt(
                            g["err"].apply(lambda x: (x**2).mean())
                        ).values,
                        "bias": g["err"].mean().values,
                        "posterior_sd": g["sd"].mean().values,
                        "coverage_95": g["covered"].mean().values,
                        "n_students": g.size().values,
                    }
                )
            )
    df = pd.concat(per_seed, ignore_index=True)
    agg = df.groupby(["policy", "n"]).agg(
        rmse_mean=("rmse", "mean"),
        rmse_std=("rmse", "std"),
        bias_mean=("bias", "mean"),
        posterior_sd_mean=("posterior_sd", "mean"),
        coverage_95_mean=("coverage_95", "mean"),
        n_seeds=("seed", "nunique"),
    )
    return agg.reset_index()


STOP_METRICS = [
    "avg_questions_to_stop",
    "theta_rmse",
    "theta_bias",
    "coverage_95",
    "oracle_in_band_rate",
    "realized_accuracy",
    "stopped_early_rate",
]


def stopping(run_dir: Path) -> pd.DataFrame:
    rows = []
    for thr in THRESHOLDS:
        for mx in MAXES:
            for policy in POLICIES:
                for s in SEEDS:
                    run = run_dir / f"thr{thr}_max{mx}" / f"seed_{s}" / policy
                    if not (run / "eval_metrics.json").exists():
                        continue
                    m = json.loads((run / "eval_metrics.json").read_text())
                    n_q = pd.read_csv(run / "student_summary.csv")["n_questions"]
                    m["stopped_early_rate"] = float((n_q < mx).mean())
                    rows.append(
                        {
                            "threshold": float(thr),
                            "max_questions": mx,
                            "policy": policy,
                            "seed": s,
                        }
                        | {k: m.get(k, np.nan) for k in STOP_METRICS}
                    )
    df = pd.DataFrame(rows)
    keys = ["threshold", "max_questions", "policy"]
    out = df.groupby(keys)[STOP_METRICS].agg(["mean", "std"])
    out.columns = [f"{a}_{b}" for a, b in out.columns]
    out["n_seeds"] = df.groupby(keys)["seed"].nunique()
    return out.reset_index()


def fmt(mean: float, std: float) -> str:
    return "–" if pd.isna(mean) else f"{mean:.3f} ± {0.0 if pd.isna(std) else std:.3f}"


def md_table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows])


def tables(curve: pd.DataFrame, stop: pd.DataFrame) -> str:
    ns = [1, 3, 5, 10, 15, 20]
    t7a = []
    for policy, name in POLICIES.items():
        row = [name]
        for n in ns:
            c = curve[(curve["policy"] == policy) & (curve["n"] == n)]
            row.append(
                fmt(c["rmse_mean"].iloc[0], c["rmse_std"].iloc[0]) if len(c) else "–"
            )
        t7a.append(row)
    t7b = []
    for _, r in stop.sort_values(["max_questions", "policy", "threshold"]).iterrows():
        if r["policy"] not in ADAPTIVE:
            continue
        t7b.append(
            [
                POLICIES[r["policy"]],
                f"{int(r['max_questions'])}",
                f"{r['threshold']:.2f}",
            ]
            + [fmt(r[f"{k}_mean"], r[f"{k}_std"]) for k in STOP_METRICS]
        )
    return (
        "\n\n".join(
            [
                "# Step 7 tables: cold-start stopping rule (mean ± std, seeds 12–16)",
                "Generated by `results/make_step7.py`; do not edit by hand. θ error is measured "
                "against the oracle θ (Rasch fitted on all responses). Curves are rebuilt "
                "from the step traces of runs with max 20 questions and threshold 0.01 "
                "(no early stop).",
                "## T7a. θ RMSE after n questions",
                md_table(["Policy"] + [f"n={n}" for n in ns], t7a),
                "## T7b. Stopping rule: posterior-variance threshold × max questions",
                md_table(
                    [
                        "Policy",
                        "Max",
                        "Var. threshold",
                        "Avg. questions",
                        "θ RMSE",
                        "θ bias",
                        "95% coverage",
                        "In band (oracle)",
                        "Realized acc.",
                        "Stopped early",
                    ],
                    t7b,
                ),
            ]
        )
        + "\n"
    )


def _style_axes(ax) -> None:
    ax.grid(color=GRID, linewidth=0.6)
    ax.tick_params(colors=MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(GRID)


def curve_figure(curve: pd.DataFrame, path: Path) -> None:
    plt.rcParams.update({"font.size": 9, "text.color": TEXT, "axes.labelcolor": TEXT})
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for policy, name in POLICIES.items():
        c = curve[curve["policy"] == policy].sort_values("n")
        if c.empty:
            continue
        st = STYLE[policy]
        ax.fill_between(
            c["n"],
            c["rmse_mean"] - c["rmse_std"],
            c["rmse_mean"] + c["rmse_std"],
            color=st["color"],
            alpha=0.12,
            linewidth=0,
        )
        ax.plot(
            c["n"],
            c["rmse_mean"],
            color=st["color"],
            linestyle=st["linestyle"],
            marker=st["marker"],
            markersize=4,
            markeredgecolor="white",
            markeredgewidth=0.6,
            linewidth=2,
            label=name,
            zorder=3,
        )
    ax.axvline(10, color=MUTED, linewidth=0.8, linestyle=(0, (2, 2)))
    ax.text(
        10.2,
        ax.get_ylim()[1] * 0.97,
        "default max = 10",
        color=MUTED,
        fontsize=7,
        va="top",
    )
    ax.set_xlabel("Questions answered")
    ax.set_ylabel("θ RMSE vs oracle")
    ax.set_xlim(0.5, 20.5)
    ax.set_xticks([1, 5, 10, 15, 20])
    _style_axes(ax)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def stopping_figure(stop: pd.DataFrame, path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, metric, ylabel in (
        (axes[0], "theta_rmse", "θ RMSE vs oracle"),
        (axes[1], "oracle_in_band_rate", "In-band rate (oracle)"),
    ):
        for policy in ADAPTIVE:
            sub = stop[(stop["policy"] == policy) & (stop["max_questions"] == 20)]
            sub = sub.sort_values("avg_questions_to_stop_mean")
            st = STYLE[policy]
            ax.plot(
                sub["avg_questions_to_stop_mean"],
                sub[f"{metric}_mean"],
                color=st["color"],
                marker=st["marker"],
                linestyle=st["linestyle"],
                linewidth=2,
                markersize=5,
                markeredgecolor="white",
                markeredgewidth=0.6,
                label=POLICIES[policy],
            )
            if policy == "cat":
                for _, r in sub.iterrows():
                    ax.annotate(
                        f"{r['threshold']:.2f}",
                        (r["avg_questions_to_stop_mean"], r[f"{metric}_mean"]),
                        xytext=(0, 6),
                        textcoords="offset points",
                        ha="center",
                        fontsize=7,
                        color=MUTED,
                    )
        ax.set_xlabel("Average questions asked (max 20)")
        ax.set_ylabel(ylabel)
        _style_axes(ax)
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    run_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    curve = curves(run_dir)
    curve.to_csv(out_dir / "curve_step7.csv", index=False)
    stop = stopping(run_dir)
    stop.to_csv(out_dir / "stopping_step7.csv", index=False)
    (out_dir / "tables.md").write_text(tables(curve, stop), encoding="utf-8")
    curve_figure(curve, out_dir / "curve_step7.png")
    stopping_figure(stop, out_dir / "stopping_step7.png")
    print("wrote", sorted(p.name for p in out_dir.iterdir()))


if __name__ == "__main__":
    main()

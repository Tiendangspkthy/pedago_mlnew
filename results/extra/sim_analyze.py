"""Cold-start simulation with known truth: per-policy RMSE vs true theta, in-band by true p.

    python sim_analyze.py outputs/$USER/sim_cold_start results/stats
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
th = pd.read_csv(ROOT / "data" / "theta_true.csv")
be = pd.read_csv(ROOT / "data" / "beta_true.csv")
beta = dict(zip(be.QuestionID, be.beta_true))
POL = ["random", "fixed", "cat", "weighted", "filter"]
SEEDS = range(12, 17)
rows, err, band = [], {}, {}
for s in SEEDS:
    for p in POL:
        d = ROOT / "runs" / f"seed_{s}" / p
        ss = pd.read_csv(d / "student_summary.csv").merge(th, on="StudentID")
        tr = pd.read_csv(d / "step_trace.csv").merge(th, on="StudentID")
        tr["p_true"] = 1 / (1 + np.exp(-(tr.theta_true - tr.QuestionID.map(beta))))
        e = ss.theta_estimate - ss.theta_true
        err[(s, p)] = (
            ss.set_index("StudentID").theta_estimate
            - ss.set_index("StudentID").theta_true
        )
        band[(s, p)] = (
            tr.assign(b=tr.p_true.between(0.55, 0.75)).groupby("StudentID").b.mean()
        )
        rows.append(
            dict(
                seed=s,
                policy=p,
                n=len(ss),
                rmse_true=np.sqrt((e**2).mean()),
                bias_true=e.mean(),
                rmse_oracle=np.sqrt(
                    ((ss.theta_estimate - ss.theta_oracle) ** 2).mean()
                ),
                rmse_oracle_vs_true=np.sqrt(
                    ((ss.theta_oracle - ss.theta_true) ** 2).mean()
                ),
                in_band_true=tr.p_true.between(0.55, 0.75).mean(),
                mean_p_true=tr.p_true.mean(),
                realized=tr.response.mean(),
                n_items=ss.n_questions.mean(),
            )
        )
per = pd.DataFrame(rows)
summ = per.groupby("policy", sort=False).agg(["mean", "std"]).drop(columns="seed")
summ.columns = [f"{a}_{b}" for a, b in summ.columns]
summ = summ.reset_index()
# paired comparison vs CAT: diff of RMSE, student bootstrap within seed, averaged over seeds
rng = np.random.default_rng(20261208)
B = 2000
tests = []
for p in ["weighted", "filter", "random", "fixed"]:
    boots = np.zeros(B)
    est = []
    sq_diff = []
    for s in SEEDS:
        a, c = err[(s, p)], err[(s, "cat")].reindex(err[(s, p)].index)
        a2, c2 = (a**2).to_numpy(), (c**2).to_numpy()
        est.append(np.sqrt(a2.mean()) - np.sqrt(c2.mean()))
        sq_diff.append(a2 - c2)
        idx = rng.integers(0, len(a2), size=(B, len(a2)))
        boots += np.sqrt(a2[idx].mean(1)) - np.sqrt(c2[idx].mean(1))
    boots /= len(SEEDS)
    pv = wilcoxon(np.concatenate(sq_diff)).pvalue
    tests.append(
        dict(
            comparison=f"{p} vs cat",
            metric="rmse_true",
            estimate=np.mean(est),
            ci_low=np.quantile(boots, 0.025),
            ci_high=np.quantile(boots, 0.975),
            p=pv,
        )
    )
for p in ["weighted", "filter"]:
    boots = np.zeros(B)
    est = []
    diffs = []
    for s in SEEDS:
        a = band[(s, p)]
        c = band[(s, "cat")].reindex(a.index)
        dd = (a - c).to_numpy()
        est.append(dd.mean())
        diffs.append(dd)
        idx = rng.integers(0, len(dd), size=(B, len(dd)))
        boots += dd[idx].mean(1)
    boots /= len(SEEDS)
    tests.append(
        dict(
            comparison=f"{p} vs cat",
            metric="in_band_true",
            estimate=np.mean(est),
            ci_low=np.quantile(boots, 0.025),
            ci_high=np.quantile(boots, 0.975),
            p=wilcoxon(np.concatenate(diffs)).pvalue,
        )
    )
t = pd.DataFrame(tests)
m = len(t)
o = np.argsort(t.p.to_numpy())  # Holm step-down
t["p_holm"] = 0.0
t.loc[t.index[o], "p_holm"] = np.maximum.accumulate(
    (m - np.arange(m)) * t.p.to_numpy()[o]
).clip(max=1)
per.to_csv(OUT / "sim_runs.csv", index=False)
summ.to_csv(OUT / "sim_summary.csv", index=False)
t.to_csv(OUT / "sim_tests.csv", index=False)
pd.set_option("display.width", 250)
print(summ.round(4).to_string())
print(t.to_string())

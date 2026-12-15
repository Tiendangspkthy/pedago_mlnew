"""Section 5.7 (robustness checks) and the seed tables of Appendix B (English)."""

from .common import Manuscript, Results, ci, num, pm, pval, sgn
from .results import POLICIES

SIM_POLICIES = ["random", "fixed", "cat", "weighted", "filter"]


def _sim_table(m: Manuscript, d: Results) -> None:
    rows = []
    for p in SIM_POLICIES:
        s = d.sim.loc[p]
        delta, pv = "", ""
        if p != "cat":
            r = d.sim_test(p, "rmse_true")
            delta, pv = f"{sgn(r['estimate'])} {ci(r)}", pval(r["p_holm"])
        rows.append(
            [POLICIES[p]]
            + [
                num(s[f"{k}_mean"])
                for k in (
                    "rmse_true",
                    "bias_true",
                    "rmse_oracle",
                    "in_band_true",
                    "realized",
                )
            ]
            + [delta, pv]
        )
    sd_max = (
        d.sim[[c for c in d.sim.columns if c.endswith("_std")]]
        .drop(columns=["n_std", "n_items_std"])
        .to_numpy()
        .max()
    )
    m.table(
        "sim",
        f"""Cold-start diagnosis on simulated responses with known ability (10 items, 770
        evaluation students per replication; means over five simulated datasets, standard
        deviations ≤ {num(sd_max)}). The in-band rate uses the true success probability.
        ΔRMSE: difference in RMSE (true <i>θ</i>) from CAT with the 95% bootstrap CI and the
        Holm-adjusted <i>p</i>-value.""",
        [
            "Policy",
            "RMSE (true <i>θ</i>)",
            "Bias (true <i>θ</i>)",
            "RMSE (<i>θ</i><super>ref</super>)",
            "In-band rate",
            "Realized accuracy",
            "ΔRMSE vs. CAT [95% CI]",
            "<i>p</i><sub>Holm</sub>",
        ],
        rows,
        [2.6, 1.9, 1.9, 1.9, 1.9, 1.9, 3.3, 1.2],
    )


def robustness(m: Manuscript, d: Results) -> None:
    m.h("5.7 Robustness checks", 2)
    s = d.sim
    m.p(
        f"""<b>Simulation with known ability.</b> In the cold-start analysis (Section 5.3) the
        reference ability is itself estimated from the same responses, which makes the RMSE
        optimistic (Section 6.5). To evaluate against a known truth, we generated five
        datasets of 3,850 × 30 responses from the Rasch model, using the abilities and
        difficulties of the oracle as true parameters (<i>y<sub>ui</sub></i> ~
        Bernoulli(σ(<i>θ<sub>u</sub></i> − <i>β<sub>i</sub></i>))), and reran the complete
        cold-start pipeline (item calibration on the calibration students, diagnosis of the
        evaluation students) with the same settings as in Section 5.3. {m.tn('sim')} shows
        the results. Errors relative to the true ability are considerably larger than those
        relative to a reference re-estimated from the simulated responses ({num(s.loc['cat',
        'rmse_true_mean'])} vs. {num(s.loc['cat', 'rmse_oracle_mean'])} for CAT), confirming
        that the RMSE values in {m.tn('cold')} understate the absolute error. The ranking of the
        policies is largely preserved: only the weighted mode and the fixed form swap
        places.""",
    )
    _sim_table(m, d)
    w_r, f_r = d.sim_test("weighted", "rmse_true"), d.sim_test("filter", "rmse_true")
    w_b, f_b = d.sim_test("weighted", "in_band_true"), d.sim_test(
        "filter", "in_band_true"
    )
    m.p(
        f"""Against the true ability, the ZPD constraint has a small cost in precision that the
        real-data analysis could not detect: the RMSE of the weighted mode exceeds that of CAT
        by {sgn(w_r['estimate'])} (95% CI {ci(w_r)}; <i>p</i><sub>Holm</sub> =
        {num(w_r['p_holm'], 3)}) and that of the filter mode by {sgn(f_r['estimate'])} (95% CI
        {ci(f_r)}), that is, about 2–3%. Both are much smaller than the advantage of CAT over
        the fixed form or random selection. The pedagogical benefit is confirmed with the true
        success probabilities: relative to CAT, the in-band rate increases by
        {sgn(w_b['estimate'])} (95% CI {ci(w_b)}) in the weighted mode and by
        {sgn(f_b['estimate'])} in the filter mode (both <i>p</i><sub>Holm</sub> &lt; .001), and
        the realized accuracy of the weighted mode is {num(s.loc['weighted', 'realized_mean'])}
        against {num(s.loc['cat', 'realized_mean'])} for CAT (target 0.65).""",
    )
    x_auc, n_auc = d.sv("xgb", "test_ml_auc"), d.sv("ncf", "test_ml_auc")
    x_b, n_b = d.sv("xgb", "ped_zpd_oracle_in_band_rate"), d.sv(
        "ncf", "ped_zpd_oracle_in_band_rate"
    )
    m.p(
        f"""<b>Model seeds.</b> In the main experiments the five replications vary the data split,
        while the random seeds of the models and of the hyperparameter search are fixed
        ({m.tn('seeds')}). To quantify the remaining source of variation, we reran the two
        stochastic predictors (XGBoost and NCF) with five model seeds (12–16) on the split of
        replication 12, with the tuned hyperparameters and Platt scaling ({m.tn('seedvar')}).
        Model seeds affect prediction much less than the data split (standard deviation of the
        AUC: {num(x_auc['model_seed_sd'], 4)} vs. {num(x_auc['split_seed_sd'], 4)} for XGBoost,
        {num(n_auc['model_seed_sd'], 4)} vs. {num(n_auc['split_seed_sd'], 4)} for NCF). For the
        in-band rate after re-ranking, the model seed matters little for XGBoost (standard
        deviation {num(x_b['model_seed_sd'])}) but is comparable to the split for NCF
        ({num(n_b['model_seed_sd'])} vs. {num(n_b['split_seed_sd'])}; range
        {num(n_b['model_seed_min'])}–{num(n_b['model_seed_max'])}). Even the best NCF seed
        remains below Rasch ({num(d.s5v('rasch', 'platt', 'ped_zpd_oracle_in_band_rate')['mean'])}),
        so the comparison of predictors in Section 5.2 is unaffected. Rasch and Mastery-LR are
        estimated deterministically.""",
    )


SEED_ROWS = [
    [
        "Data split, history-based phase",
        "Replication seed 12–16; per-student shuffles use a seed derived from the MD5 hash of "
        "(replication seed, student ID)",
        "Yes",
    ],
    [
        "Calibration/evaluation split, cold-start phase",
        "Replication seed 12–16",
        "Yes",
    ],
    [
        "Model training (XGBoost <i>random_state</i>; NCF Python, NumPy and PyTorch seeds)",
        "12",
        "No (varied separately, Table B2)",
    ],
    ["Hyperparameter search (Optuna TPE sampler)", "12", "No"],
    ["Order of training responses for Elo", "12", "No"],
    [
        "Calibration students used to choose <i>K</i>(<i>n</i>) of the Elo cold-start "
        "baseline (1,000)",
        "Replication seed 12–16",
        "Yes",
    ],
    [
        "Rasch MAP, Mastery-LR, Platt scaling, isotonic regression",
        "Deterministic",
        "–",
    ],
    ["Cluster bootstrap for confidence intervals", "20261208", "–"],
    [
        "Simulated responses (Section 5.7)",
        "NumPy <i>default_rng</i>(1000 + replication seed)",
        "Yes",
    ],
]
METRICS = [
    ("test_ml_auc", "AUC"),
    ("test_cal_ece", "ECE (Platt)"),
    ("ped_zpd_oracle_in_band_rate", "In-band rate"),
    ("ped_zpd_realized_accuracy", "Realized accuracy"),
]
NAMES = {"xgb": "XGBoost", "ncf": "NCF"}


def seed_tables(m: Manuscript, d: Results) -> None:
    m.p(
        f"""{m.tn('seeds')} lists every source of randomness and whether it varies across the
        five replications; {m.tn('seedvar')} reports the model-seed experiment of Section
        5.7.""",
    )
    m.table(
        "seeds",
        "Sources of randomness.",
        ["Source", "Seed", "Varies across replications"],
        SEED_ROWS,
        [6.0, 7.0, 3.6],
        left_cols=2,
    )
    rows = []
    for k, name in NAMES.items():
        for metric, label in METRICS:
            r = d.sv(k, metric)
            rows.append(
                [
                    name,
                    label,
                    pm(r["model_seed_mean"], r["model_seed_sd"], 4),
                    f"{num(r['model_seed_min'], 4)}–{num(r['model_seed_max'], 4)}",
                    pm(r["split_seed_mean"], r["split_seed_sd"], 4),
                ]
            )
    m.table(
        "seedvar",
        """Variation due to the model seed (seeds 12–16, data split of replication 12) compared
        with variation due to the data split (replications 12–16, model seed 12); Platt
        scaling, ZPD re-ranking with <i>w</i> = 0.6.""",
        [
            "Model",
            "Metric",
            "Model seeds: mean ± SD",
            "Model seeds: range",
            "Data splits: mean ± SD",
        ],
        rows,
        [2.2, 3.2, 3.8, 3.6, 3.8],
        left_cols=2,
    )

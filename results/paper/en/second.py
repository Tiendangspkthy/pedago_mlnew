"""Sections 5.8 (second dataset, ECPE) and 5.9 (Elo baseline) of the English manuscript."""

from .common import Manuscript, Results, ci, num, pm, pval, sgn

MODELS = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "Mastery-LR",
    "ncf": "NCF",
    "elo": "Elo",
}
DATASETS = {"aeg": "Mathematics", "ecpe": "ECPE"}


def _range(values) -> str:
    return f"{num(min(values))}–{num(max(values))}"


def _pct(values) -> str:
    return f"{round(100 * min(values))}–{round(100 * max(values))}%"


def ecpe_replication(m: Manuscript, d: Results) -> None:
    m.h("5.8 Replication on a second dataset", 2)
    rows = []
    for k, name in MODELS.items():
        h = d.hist2("ecpe", k)
        rows.append(
            [
                name,
                pm(h["auc"], h["auc_sd"]),
                f"{num(h['ece_none'])} → {num(h['ece_platt'])}",
                pm(h["ml_in_band"], h["ml_in_band_sd"]),
                pm(h["zpd_platt_in_band"], h["zpd_platt_in_band_sd"]),
                pm(h["zpd_platt_realized"], h["zpd_platt_realized_sd"]),
                num(h["gain_platt"]),
            ]
        )
    r = d.hist2("ecpe", "rasch")
    ml_rand = d.test2("ECPE: ML-only vs random (Rasch 1PL, Platt)", "in_band")
    zpd_ml = [
        d.test2(f"ECPE: ZPD vs ML-only ({n}, Platt)", "in_band")["estimate"]
        for n in MODELS.values()
    ]
    kt_cal = d.test2("ECPE: Platt vs uncalibrated, ZPD (Mastery-LR)", "in_band")
    r_n = d.test2("ECPE: Rasch 1PL vs NCF, ZPD + Platt", "in_band")
    m.p(
        f"""To assess whether the findings generalize beyond one item bank and one domain, the
        complete history-based and cold-start experiments were repeated on the ECPE data
        (Section 4.1) with the same settings, five predictors (the four above plus Elo; Section
        4.3), and five replications. ECPE differs from the mathematics data in domain (English
        grammar), size of the bank (28 items) and, above all, difficulty: the overall proportion
        correct is 0.715, so most items are easy for most test takers. {m.tn('ecpe')} summarises
        the history-based phase. Accuracy-oriented ranking again selects items that are too easy:
        its in-band rate ({_range([d.hist2('ecpe', k)['ml_in_band'] for k in MODELS])}) is lower
        than that of random selection ({num(r['random_in_band'])}; Rasch, difference
        {sgn(ml_rand['estimate'])}, 95% CI {ci(ml_rand)}), with realized accuracy of
        {_range([d.hist2('ecpe', k)['ml_realized'] for k in MODELS])}. ZPD re-ranking raises the
        in-band rate by {_range(zpd_ml)} for all five predictors (all <i>p</i><sub>Holm</sub>
        &lt; .001), closing {_pct([d.hist2('ecpe', k)['gain_platt'] for k in MODELS])} of the
        gap to the upper bound (<i>C</i> = {num(r['ceiling'])}). Most predictors are already well
        calibrated on these data; Platt scaling improves re-ranking only for the least calibrated
        one, Mastery-LR ({sgn(kt_cal['estimate'])}, <i>p</i><sub>Holm</sub> =
        {pval(kt_cal['p_holm'])}), and changes the in-band rate of the others by less than
        0.005. Rasch again re-ranks best, ahead of NCF by
        {sgn(r_n['estimate'])} (95% CI {ci(r_n)}).""",
    )
    m.table(
        "ecpe",
        f"""History-based phase on the ECPE data (2,922 test takers, 28 items, split 14/5/9;
        mean ± standard deviation over five replications). In-band rates from the oracle;
        random selection: {num(r['random_in_band'])}; upper bound <i>C</i> =
        {num(r['ceiling'])}. ZPD re-ranking with <i>w</i> = 0.6.""",
        [
            "Predictor",
            "AUC",
            "ECE (uncalibrated → Platt)",
            "In-band rate, ML-only",
            "In-band rate, ZPD + Platt",
            "Realized accuracy, ZPD + Platt",
            "<i>G</i>",
        ],
        rows,
        [2.4, 2.1, 2.7, 2.3, 2.5, 2.6, 2.0],
    )
    w, f = d.cold2("ecpe", "weighted"), d.cold2("ecpe", "cat")
    w_rm = d.test2("ECPE cold start: weighted vs cat", "theta_rmse")
    w_ib = d.test2("ECPE cold start: weighted vs cat", "in_band")
    c_rd = d.test2("ECPE cold start: cat vs random", "theta_rmse")
    c_fx = d.test2("ECPE cold start: cat vs fixed", "theta_rmse")
    m.p(
        f"""The cold-start results also replicate (rows for ECPE in {m.tn('elo')}). CAT estimates
        ability more precisely than random selection (ΔRMSE = {sgn(c_rd['estimate'])}) and the
        fixed form ({sgn(c_fx['estimate'])}; both <i>p</i><sub>Holm</sub> &lt; .05). The weighted
        ZPD mode reaches the same RMSE as CAT ({num(w['theta_rmse'])} vs. {num(f['theta_rmse'])};
        difference {sgn(w_rm['estimate'])}, 95% CI {ci(w_rm)}) while increasing the in-band rate
        by {sgn(w_ib['estimate'])} (<i>p</i><sub>Holm</sub> &lt; .001) and bringing realized
        accuracy to {num(w['realized'])} (CAT: {num(f['realized'])}). Because ECPE is easy, even
        CAT yields a realized accuracy above 0.5, and random selection is far above the target
        ({num(d.cold2('ecpe', 'random')['realized'])}).""",
    )


ELO_ROWS = [
    ("history", "elo_target", "Elo, target success rate (uncalibrated, <i>w</i> = 1)"),
    ("history", "zpd06", "Framework: Rasch + Platt, ZPD <i>w</i> = 0.6"),
    ("history", "zpd1", "Framework: Rasch + Platt, ZPD <i>w</i> = 1"),
    ("cold", "elo", "Elo, target success rate"),
    ("cold", "weighted", "Framework: ZPD, weighted mode"),
    ("cold", "filter", "Framework: ZPD, filter mode"),
    ("cold", "cat", "CAT"),
]


def _elo_cells(d: Results, ds: str, phase: str, key: str) -> list[str]:
    if phase == "history":
        h = d.hist2(ds, "elo" if key == "elo_target" else "rasch")
        col = {
            "elo_target": "target_none_w1",
            "zpd06": "zpd_platt",
            "zpd1": "zpd_platt_w1",
        }[key]
        return [
            pm(h[f"{col}_in_band"], h[f"{col}_in_band_sd"]),
            pm(h[f"{col}_realized"], h[f"{col}_realized_sd"]),
            "–",
        ]
    c = d.cold2(ds, key)
    return [
        pm(c["in_band"], c["in_band_sd"]),
        pm(c["realized"], c["realized_sd"]),
        pm(c["theta_rmse"], c["theta_rmse_sd"]),
    ]


def elo_comparison(m: Manuscript, d: Results) -> None:
    m.h("5.9 Comparison with Elo-based target selection", 2)
    t = d.test2
    a1, e1 = (
        t(f"{ds.upper()}: Rasch + Platt, ZPD w=1 vs Elo target", "in_band")
        for ds in ("aeg", "ecpe")
    )
    a6 = t("AEG: Rasch + Platt, ZPD w=0.6 vs Elo target", "in_band")
    ea, ee = d.hist2("aeg", "elo"), d.hist2("ecpe", "elo")
    m.p(
        f"""Adaptive practice systems often model learners with the Elo rating system and select
        items whose predicted success probability is closest to a target (Pelánek, 2016;
        Papoušek et al., 2016). {m.tn('elo')} compares this approach with the framework on both
        datasets. As a predictor, Elo performs like the Rasch model (AUC {num(ea['auc'])} and
        {num(ee['auc'])}; normalized gain with ZPD re-ranking {num(ea['gain_platt'])} and
        {num(ee['gain_platt'])}). In the history-based phase, Elo target selection reaches an
        in-band rate of {num(ea['target_none_w1_in_band'])} (mathematics) and
        {num(ee['target_none_w1_in_band'])} (ECPE), with realized accuracy close to the target. The
        framework with the default weight <i>w</i> = 0.6 is below it on the mathematics data
        ({sgn(a6['estimate'])}), whereas with <i>w</i> = 1 it is above it on both datasets, by
        {sgn(a1['estimate'])} (95% CI {ci(a1)}) and {sgn(e1['estimate'])} (95% CI {ci(e1)}; both
        <i>p</i><sub>Holm</sub> &lt; .001). The differences are small: with a well-calibrated
        IRT-type predictor and <i>w</i> = 1, the framework and Elo target selection rank items by
        almost the same criterion. The framework generalizes this approach to arbitrary
        predictors, and its benefit lies in the calibration step for predictors that are not
        well calibrated ({m.tn('hist')}) and in the evaluation protocol.""",
    )
    rows = []
    for ds, ds_name in DATASETS.items():
        for phase, key, label in ELO_ROWS:
            phase_name = "History-based" if phase == "history" else "Cold start"
            rows.append([ds_name, phase_name, label] + _elo_cells(d, ds, phase, key))
    m.table(
        "elo",
        """Elo-based target-success-rate selection compared with the framework (mean ± standard
        deviation over five replications; target <i>p</i>* = 0.65). History-based phase: top-2
        of 9 candidate items; cold start: 10 items, RMSE relative to the reference ability
        <i>θ</i><super>ref</super>.""",
        [
            "Data",
            "Phase",
            "Method",
            "In-band rate",
            "Realized accuracy",
            "RMSE of <i>θ</i>",
        ],
        rows,
        [2.1, 2.2, 5.5, 2.3, 2.3, 2.2],
        left_cols=3,
    )
    wa = t("AEG cold start: weighted vs elo", "theta_rmse")
    fa = t("AEG cold start: filter vs elo", "theta_rmse")
    we = t("ECPE cold start: weighted vs elo", "theta_rmse")
    wbe = t("ECPE cold start: weighted vs elo", "in_band")
    eb = d.cold2("ecpe", "elo")
    m.p(
        f"""In the cold-start phase the comparison depends on the data. On the mathematics data,
        Elo target selection matches the ZPD modes in pedagogical fit and estimates ability as
        precisely as the filter mode (95% CI of the difference {ci(fa)}), whereas the RMSE of the
        weighted mode is higher by {num(wa['estimate'])} (95% CI {ci(wa)}). On the easier ECPE
        data, Elo keeps a slightly higher in-band rate ({sgn(-wbe['estimate'])} over the
        weighted mode) but its ability estimates are clearly less
        precise: the weighted mode has an RMSE lower by {num(-we['estimate'])} (95% CI {ci(we)};
        <i>p</i><sub>Holm</sub> = {pval(we['p_holm'])}), and the Elo estimate is negatively biased
        ({num(eb['theta_bias'])}) because an estimate that starts at 0 needs many updates to reach the
        high abilities typical of this test. The Bayesian diagnosis also provides a posterior
        variance, which enables the stopping rule and credible intervals that Elo lacks. Because
        the reference ability is itself a posterior mean under the Rasch model, this RMSE
        comparison may favour the posterior-based policies; the comparison of pedagogical fit
        does not depend on the estimator.""",
    )

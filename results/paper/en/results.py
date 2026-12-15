"""Section 5 (results) of the English manuscript. Every table is read from the CSVs."""

from pathlib import Path

from .common import Manuscript, Results, ci, mpm, num, pm, pval, sgn

MODELS = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "Mastery-LR",
    "ncf": "NCF",
}
POLICIES = {
    "random": "Random",
    "fixed": "Fixed form",
    "cat": "CAT",
    "weighted": "ZPD, weighted mode",
    "filter": "ZPD, filter mode",
}
STATS_POLICY = {"weighted": "ZPD weighted", "filter": "ZPD filter"}
KT = "knowledge_tracing"


def prediction(m: Manuscript, d: Results, fig_dir: Path) -> None:
    m.h("5 Results")
    m.h("5.1 Prediction and calibration", 2)
    rows = []
    for k, name in MODELS.items():
        auc = d.s5v(k, "none", "test_ml_auc")
        brier = d.s5v(k, "platt", "test_cal_brier")
        rows.append(
            [
                name,
                pm(auc["mean"], auc["std"]),
                f"{num(d.s5v(k, 'none', 'test_ml_log_loss')['mean'])} → "
                f"{num(d.s5v(k, 'platt', 'test_ml_log_loss')['mean'])}",
                num(d.s5v(k, "none", "test_cal_ece")["mean"]),
                num(d.s5v(k, "platt", "test_cal_ece")["mean"]),
                num(d.s5v(k, "isotonic", "test_cal_ece")["mean"]),
                pm(brier["mean"], brier["std"]),
            ]
        )
    m.table(
        "pred",
        """Predictive performance and calibration on the test set (50/20/30 split, five
        replications). All models were tuned with 40 trials on validation log loss.""",
        [
            "Model",
            "AUC",
            "Log loss (uncal. → Platt)",
            "ECE (uncal.)",
            "ECE (Platt)",
            "ECE (isotonic)",
            "Brier (Platt)",
        ],
        rows,
        [2.2, 2.4, 3.2, 2.0, 2.0, 2.0, 2.8],
    )
    v = d.s5v
    exp = d.max_auc_change()
    m.p(
        f"""{m.tn('pred')} shows that the four predictors discriminate similarly, with AUC between
        {num(v(KT, 'none', 'test_ml_auc')['mean'])} (Mastery-LR) and
        {num(v('ncf', 'none', 'test_ml_auc')['mean'])} (NCF); the differences are statistically
        significant but small (0.006–0.020; {m.tn('stats')}). The models differ mainly in
        calibration. Mastery-LR has an ECE of {num(v(KT, 'none', 'test_cal_ece')['mean'])} with an
        S-shaped reliability curve, indicating that its predictions are compressed towards the
        middle ({m.fn('reliability')}), whereas Rasch and NCF are already well calibrated. Platt
        scaling reduces the ECE of Mastery-LR to {num(v(KT, 'platt', 'test_cal_ece')['mean'])} and its log
        loss from {num(v(KT, 'none', 'test_ml_log_loss')['mean'])} to
        {num(v(KT, 'platt', 'test_ml_log_loss')['mean'])} without changing the AUC (maximum
        absolute change over 20 runs: {num(exp * 1e9, 1)} × 10<super>−9</super>), as expected from
        an order-preserving transformation.""",
    )
    m.figure(
        "reliability",
        fig_dir / "fig2_reliability.png",
        """Reliability diagrams on the test set, pooled over five replications. The horizontal axis
        is the mean predicted probability in each bin and the vertical axis the observed
        proportion correct; the diagonal denotes perfect calibration and the grey band the ZPD.
        Platt scaling removes the S-shape of the Mastery-LR model.""",
    )


def history(m: Manuscript, d: Results) -> None:
    m.h("5.2 Accuracy-oriented ranking and ZPD re-ranking (RQ1, RQ2)", 2)
    rows = []
    for k, name in MODELS.items():
        sig = d.st(f"Platt vs uncalibrated, ZPD ({name})", "in_band")["p_holm"] < 0.05
        rows.append(
            [
                name,
                mpm(d.r50(k, "none", "ped_ml_oracle_in_band_rate")),
                mpm(d.r50(k, "none", "ped_random_oracle_in_band_rate")),
                mpm(d.r50(k, "none", "ped_zpd_oracle_in_band_rate")),
                mpm(d.r50(k, "platt", "ped_zpd_oracle_in_band_rate"))
                + ("†" if sig else ""),
                mpm(d.r50(k, "platt", "ped_flow_oracle_in_band_rate")),
                mpm(d.r50(k, "platt", "ped_zpd_normalized_gain")),
                mpm(d.r50(k, "platt", "ped_zpd_realized_accuracy")),
            ]
        )
    m.table(
        "hist",
        f"""In-band rate of the two recommended items for the ZPD band [0.55, 0.75] according to
        the oracle (50/20/30 split, <i>w</i> = 0.6). Upper bound <i>C</i> =
        {mpm(d.ceiling('50/20/30'))}. † Difference between Platt and uncalibrated is significant
        (Wilcoxon, <i>p</i><sub>Holm</sub> &lt; .05). ZPD re-ranking differs significantly from
        ML-only ranking and from random selection for all four models (<i>p</i><sub>Holm</sub> &lt;
        .001).""",
        [
            "Model",
            "ML-only",
            "Random",
            "ZPD (uncal.)",
            "ZPD (Platt)",
            "Flow (Platt)",
            "Normalized gain <i>G</i>, ZPD (Platt)",
            "Realized accuracy, ZPD (Platt)",
        ],
        rows,
        [1.55, 2.15, 2.15, 2.15, 2.25, 2.15, 2.1, 2.1],
    )
    ml_gain = d.r50("rasch", "none", "ped_ml_normalized_gain").mean()
    m.p(
        f"""<b>RQ1: Accuracy-oriented ranking is less appropriate than random selection.</b> When
        items are ranked by predicted probability alone, only 4.7–6.0% of the recommended items
        fall in the ZPD band, compared with 14.7% under random selection, and the normalized gain
        is negative ({num(ml_gain, 2)} for Rasch). Between 92% and 94% of the recommended items are
        too easy, and the realized accuracy on them is about 0.90 ({m.tn('hist')};
        {m.tn('sens')}, row <i>w</i> = 0).""",
    )
    z = d.st("ZPD vs ML-only (Rasch 1PL, Platt)", "in_band")
    m.p(
        f"""<b>RQ2: Re-ranking closes most of the gap to the upper bound.</b> With Platt
        calibration, ZPD re-ranking raises the in-band rate to 0.375–0.481. For Rasch, the
        difference from ML-only ranking is {sgn(z['estimate'])} (95% CI {ci(z)}). The normalized
        gain ranges from 0.505 (Mastery-LR) to 0.739 (Rasch); that is, re-ranking closes 50–74% of the gap
        between random selection and the upper bound. Realized accuracy falls from about 0.90 to
        0.69–0.71, much closer to the target of 0.65.""",
    )
    k_, x_, n_ = (
        d.st(f"Platt vs uncalibrated, ZPD ({name})", "in_band")
        for name in ("KT", "XGBoost", "NCF")
    )
    sd = [
        d.r50(KT, c, "ped_zpd_oracle_in_band_rate").std(ddof=1)
        for c in ("none", "platt")
    ]
    m.p(
        f"""<b>RQ2: Calibration is a prerequisite.</b> Platt scaling improves re-ranking for poorly
        calibrated models, by {sgn(k_['estimate'])} (95% CI {ci(k_)}) for Mastery-LR and
        {sgn(x_['estimate'])} for XGBoost, and reduces the between-replication standard deviation
        of Mastery-LR about tenfold (from {num(sd[0])} to {num(sd[1])}). For well-calibrated models it
        brings no benefit: Rasch is unchanged and NCF decreases slightly ({sgn(n_['estimate'])}).
        Isotonic regression attains the lowest ECE ({m.tn('pred')}) but re-ranks worse than Platt
        scaling (Rasch: {num(d.s5v('rasch', 'isotonic', 'ped_zpd_oracle_in_band_rate')['mean'])}
        vs. {num(d.s5v('rasch', 'platt', 'ped_zpd_oracle_in_band_rate')['mean'])}). Isotonic
        regression is a step function: for Rasch (seed 12) it yields only 114 distinct
        probabilities over 34,650 student–item pairs, so on average 21.7% of a student's candidates
        are tied and their order carries no information. A low ECE is therefore not sufficient;
        the calibration map must also be strictly order-preserving.""",
    )
    r_n, r_k = (
        d.st(f"Rasch 1PL vs {o}, ZPD + Platt", "in_band") for o in ("NCF", "KT")
    )
    m.p(
        f"""<b>Comparison of predictors.</b> Rasch yields the best re-ranking, exceeding NCF by
        {sgn(r_n['estimate'])} and Mastery-LR by {sgn(r_k['estimate'])} (<i>p</i><sub>Holm</sub> &lt; .001),
        although NCF has the higher AUC. The quality of re-ranking thus depends on the accuracy of
        probability values in the 0.55–0.75 range more than on overall discrimination. Because the
        oracle is itself a Rasch model, this comparison may favour Rasch (Section 6.5); however,
        the model-free realized accuracy shows the same pattern.""",
    )


def cold_start(m: Manuscript, d: Results, fig_dir: Path) -> None:
    m.h("5.3 Cold-start diagnosis (RQ3)", 2)
    rows = []
    for p, name in POLICIES.items():

        def v(metric, p=p):
            r = d.cs(p, metric)
            return pm(r["mean"], r["std"])

        delta = ""
        if p in STATS_POLICY:
            r = d.st(f"{STATS_POLICY[p]} vs CAT", "theta_rmse")
            delta = f"{sgn(r['estimate'])} {ci(r)}; <i>p</i> = {pval(r['p_holm'])}"
        rows.append(
            [
                name,
                v("theta_rmse"),
                v("theta_bias"),
                v("oracle_in_band_rate"),
                v("realized_accuracy"),
                delta,
            ]
        )
    m.table(
        "cold",
        """Cold-start diagnosis with 10 items (770 evaluation students per replication, five
        replications). Errors are relative to the reference ability <i>θ</i><super>ref</super>.
        Last column: RMSE difference from CAT with the 95% cluster-bootstrap CI and the
        Holm-adjusted <i>p</i>-value.""",
        [
            "Policy",
            "RMSE of <i>θ</i>",
            "Bias of <i>θ</i>",
            "In-band rate",
            "Realized accuracy (target 0.65)",
            "ΔRMSE vs. CAT",
        ],
        rows,
        [2.8, 2.3, 2.4, 2.3, 2.2, 4.6],
    )
    st = d.st
    cf, cr = st("CAT vs Fixed", "theta_rmse"), st("CAT vs Random", "theta_rmse")
    w_in, w_re = st("ZPD weighted vs CAT", "in_band"), st(
        "ZPD weighted vs CAT", "realized"
    )
    w_rm, f_rm = st("ZPD weighted vs CAT", "theta_rmse"), st(
        "ZPD filter vs CAT", "theta_rmse"
    )
    m.p(
        f"""{m.tn('cold')} shows that adaptive policies estimate ability more precisely than
        non-adaptive ones (CAT vs. fixed form: ΔRMSE = {sgn(cf['estimate'])}; vs. random:
        {sgn(cr['estimate'])}; both <i>p</i><sub>Holm</sub> &lt; .05). Because CAT selects items
        with a success probability near 0.5, students answer only 49% of them correctly, and the
        ability estimate has a negative bias (−0.089). Adding the ZPD constraint changes the
        difficulty of the administered items substantially: relative to CAT, the weighted mode
        increases the in-band rate by {sgn(w_in['estimate'])} and realized accuracy by
        {sgn(w_re['estimate'])}, bringing it to 0.655, close to the target of 0.65. On these data,
        this does not measurably reduce precision: the RMSE of the weighted mode does not differ
        significantly from that of CAT (<i>p</i><sub>Holm</sub> = {num(w_rm['p_holm'], 2)}), and
        the filter mode has a lower RMSE than CAT ({sgn(f_rm['estimate'])};
        <i>p</i><sub>Holm</sub> = {pval(f_rm['p_holm'])}). The bias of both ZPD modes is close to
        zero. Because the reference ability shares responses with the diagnosis, these RMSE values
        are optimistic; a simulation with known ability (Section 5.7) shows a small precision cost
        of the ZPD constraint of about 2–3%.""",
    )
    c5 = d.curve[d.curve["n"] == 5].set_index("policy")["rmse_mean"]
    c20 = d.curve[d.curve["n"] == 20].set_index("policy")["rmse_mean"]
    m.p(
        f"""{m.fn('curve')} extends the analysis to 20 items. For short tests, the ZPD policies
        estimate <i>θ</i> more precisely than CAT (RMSE after 5 items: filter {num(c5['filter'])},
        weighted {num(c5['weighted'])}, CAT {num(c5['cat'])}, fixed form {num(c5['fixed'])}, random
        {num(c5['random'])}). The adaptive policies converge after about 16 items; at 20 items CAT
        is slightly more precise ({num(c20['cat'])} vs. {num(c20['weighted'])}–{num(c20['filter'])}),
        by which point all three policies have used two thirds of the item bank.""",
    )
    m.figure(
        "curve",
        fig_dir / "fig4_coldstart_rmse_curve.png",
        """RMSE of <i>θ</i> against the number of items answered (1–20), mean ± standard deviation
        over five replications, computed from the step-by-step logs of runs without early
        stopping.""",
        13.5,
    )
    s = d.stop
    w40 = s[
        (s["policy"] == "weighted")
        & (s["max_questions"] == 10)
        & (s["threshold"].round(2) == 0.40)
    ].iloc[0]
    fewer = 1 - w40["avg_questions_to_stop_mean"] / 10
    m.p(
        f"""<b>Stopping rule.</b> With this item bank, the posterior variance after <i>n</i> items is
        approximately 1/(1 + 0.2<i>n</i>), about 0.33 after 10 items, so the default threshold of
        0.25 is never reached within 10 items. A sweep over thresholds (Appendix A, Fig. A1) shows
        that thresholds of 0.35–0.40 give a reasonable trade-off: with the weighted mode and a
        threshold of 0.40, the mean test length is {num(w40['avg_questions_to_stop_mean'], 1)} items
        ({fewer * 100:.0f}% shorter), with an RMSE of {num(w40['theta_rmse_mean'])} (vs.
        {num(d.cs('weighted', 'theta_rmse')['mean'])} with 10 items), an in-band rate of
        {num(w40['oracle_in_band_rate_mean'])}, and a realized accuracy of
        {num(w40['realized_accuracy_mean'])}.""",
    )


def sensitivity_table(m: Manuscript, d: Results) -> None:
    rows = []
    s6 = d.s6
    for w in (0.0, 0.25, 0.30, 0.6, 1.0):

        def v6(metric, w=w):
            r = s6[
                (s6["calibration"] == "platt")
                & (s6["w"] == w)
                & (s6["model"] == "rasch")
                & (s6["metric"] == metric)
            ].iloc[0]
            return pm(r["mean"], r["std"])

        rows.append(
            [
                "Weight <i>w</i>",
                num(w, 2) + (" (default)" if w == 0.6 else ""),
                v6("ped_zpd_oracle_in_band_rate"),
                v6("ped_zpd_realized_accuracy"),
                "",
                "",
            ]
        )
    bands = {
        "hard": "Hard: [0.45, 0.65], <i>p</i>* = 0.55",
        "narrow": "Narrow: [0.60, 0.70], <i>p</i>* = 0.65",
        "default": "Default: [0.55, 0.75], <i>p</i>* = 0.65",
        "wide": "Wide: [0.50, 0.80], <i>p</i>* = 0.65",
        "easy": "Easy: [0.65, 0.85], <i>p</i>* = 0.75",
    }
    s8 = d.s8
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
        rows.append(
            [
                "Target band",
                label,
                mpm(h["ped_zpd_oracle_in_band_rate"]),
                mpm(h["ped_zpd_realized_accuracy"]),
                mpm(h["ped_zpd_normalized_gain"]),
                mpm(c["realized_accuracy"]),
            ]
        )
    for split, items in (("50/20/30", "15/6/9"), ("70/20/10", "21/5/4")):
        r = d.runs[
            (d.runs["split"] == split)
            & (d.runs["model"] == "rasch")
            & (d.runs["calibration"] == "platt")
        ]
        rows.append(
            [
                "Data split",
                f"{split} ({items} items)",
                mpm(r["ped_zpd_oracle_in_band_rate"]),
                mpm(r["ped_zpd_realized_accuracy"]),
                f"{num(r['ped_zpd_normalized_gain'].mean())} (<i>C</i> = "
                f"{num(d.ceiling(split).mean())})",
                "",
            ]
        )
    m.table(
        "sens",
        """Sensitivity analysis. History-based phase: Rasch 1PL, Platt calibration, top-2.
        Cold-start phase: ZPD weighted mode, 10 items. Results for the other models are given in
        the supplementary material.""",
        [
            "Factor",
            "Value",
            "In-band rate (history)",
            "Realized accuracy (history)",
            "Normalized gain <i>G</i> (history)",
            "Realized accuracy (cold start)",
        ],
        rows,
        [2.4, 4.6, 2.4, 2.4, 2.4, 2.4],
        left_cols=2,
    )


def sensitivity(m: Manuscript, d: Results, fig_dir: Path) -> None:
    m.h("5.4 Sensitivity analyses (RQ4)", 2)
    sensitivity_table(m, d)
    m.p(
        f"""<b>Pedagogical weight <i>w</i>.</b> The effect of re-ranking appears after a sharp
        transition between <i>w</i> = 0.25 and <i>w</i> = 0.30 ({m.tn('sens')}, {m.fn('weight')}).
        Below it, the ranking coincides with ML-only ranking; above it, the in-band rate rises
        steeply. This is because the band score of an easy item is not zero but decreases within
        the tolerance <i>τ</i>, so an easy item (<i>p</i> ≈ 0.95) still outscores an item at the
        centre of the band until <i>w</i> is large enough. Above the transition, increasing
        <i>w</i> monotonically improves both the in-band rate and the proximity to the target; at
        <i>w</i> = 1 the realized accuracy for Rasch is 0.646, almost exactly on target. Since the
        prediction metrics do not depend on <i>w</i>, no trade-off arises from increasing <i>w</i>
        in offline evaluation.""",
    )
    wi = {k: d.wtest(k, "in_band") for k in ("Rasch 1PL", "XGBoost", "KT", "NCF")}
    wr = {k: d.wtest(k, "realized") for k in wi}
    est_i = [r["estimate"] for r in wi.values()]
    est_r = [r["estimate"] for r in wr.values()]
    acc = [r["mean_w1"] for r in wr.values()]
    p_max = max(r["p_holm"] for r in [*wi.values(), *wr.values()])
    m.p(
        f"""A paired comparison of <i>w</i> = 1 with the default <i>w</i> = 0.6 (Platt
        scaling, cluster bootstrap and Wilcoxon tests as in Section 4.5, Holm adjustment over
        the eight comparisons) confirms this for all four predictors: the in-band rate increases
        by {sgn(min(est_i))} to {sgn(max(est_i))} (Rasch: {sgn(wi['Rasch 1PL']['estimate'])},
        95% CI {ci(wi['Rasch 1PL'])}), and realized accuracy decreases by
        {num(-max(est_r))}–{num(-min(est_r))} to {num(min(acc))}–{num(max(acc))}
        (all <i>p</i><sub>Holm</sub> {'&lt; .001' if p_max < 0.001 else '= ' + pval(p_max)}).
        The default <i>w</i> = 0.6 was fixed before the experiments and is retained for the
        main results so that they are not tuned on the test data; the main results therefore
        understate what the re-ranking layer can achieve. At <i>w</i> = 1 the score depends on
        the predicted probability only through the band score, so calibration matters even more,
        and the predictor is still needed to place each item relative to the band.""",
    )
    m.figure(
        "weight",
        fig_dir / "fig3_weight_tradeoff.png",
        """ZPD in-band rate (top) and realized accuracy (bottom) as functions of the pedagogical
        weight <i>w</i> for the four models, uncalibrated and with Platt scaling (bands: ± one
        standard deviation over five replications).""",
    )
    m.p(
        f"""<b>Target band.</b> When the target band is changed, the normalized gain remains almost
        constant (Rasch: 0.72–0.79 across the five bands) and the ranking of the models is
        preserved ({m.fn('band')}), indicating that the framework follows the configured band. In
        the cold-start phase, the weighted mode tracks the target closely (realized accuracy 0.542 /
        0.655 / 0.757 for targets 0.55 / 0.65 / 0.75), whereas CAT stays at 0.49 regardless of the
        target. In the history-based phase with <i>w</i> = 0.6, realized accuracy follows the target
        but exceeds it by about 0.03–0.05 because the term (1 − <i>w</i>)·<i>p</i> favours easier
        items. A genuine trade-off between pedagogical and measurement objectives appears only when
        the target is far from 0.5: for the easy band (<i>p</i>* = 0.75), the RMSE of <i>θ</i> is
        0.389–0.406, above that of CAT (0.360), because easy items carry less Fisher
        information.""",
    )
    m.figure(
        "band",
        fig_dir / "fig5_band_sensitivity.png",
        """Sensitivity to the target band. Left: history-based re-ranking (Platt, top-2) compared
        with the upper bound. Right: cold-start item selection (10 items). Bottom row: realized
        accuracy against the target probability <i>p</i>* (black ticks).""",
    )
    m.p(
        f"""<b>Data split.</b> With a 70/20/10 split (21/5/4 items after rounding), each student has
        only four candidate items: {d.no_in_band('70/20/10') * 100:.0f}% of students have no
        in-band candidate, and the upper bound drops to {num(d.ceiling('70/20/10').mean())},
        compared with {num(d.ceiling('50/20/30').mean())} under the 50/20/30 split. ML-only ranking
        then performs at the level of random selection and the models can no longer be
        distinguished. The ranking of the models by predictive performance and by normalized gain
        is the same under both splits, so the main conclusions hold. However, evaluating question
        selection requires a sufficient number of candidate items, and the upper bound should be
        reported alongside the results.""",
    )


def self_reference(m: Manuscript, d: Results) -> None:
    m.h("5.5 Self-referential versus independent evaluation", 2)
    rows = []
    for k, name in MODELS.items():
        a = d.s5v(k, "none", "zpd_top2_zpd_alignment_rate")
        rows.append(
            [
                f"History-based: {name} + ZPD",
                pm(a["mean"], a["std"]),
                mpm(d.r50(k, "none", "ped_zpd_oracle_in_band_rate")),
            ]
        )
    for p in ("filter", "weighted", "cat"):
        a, b = d.cs(p, "zpd_alignment_rate"), d.cs(p, "oracle_in_band_rate")
        rows.append(
            [
                f"Cold start: {POLICIES[p]}",
                pm(a["mean"], a["std"]),
                pm(b["mean"], b["std"]),
            ]
        )
    kt_self = d.s5v(KT, "none", "zpd_top2_zpd_alignment_rate")["mean"]
    kt_ind = d.r50(KT, "none", "ped_zpd_oracle_in_band_rate").mean()
    m.p(
        f"""{m.tn('selfref')} compares the ZPD in-band rate computed from the predictions of the model
        that selected the items (self-referential evaluation) with the rate computed from the
        independent oracle. The self-referential metric reverses the ranking of the predictors: Mastery-LR
        ranks first ({num(kt_self)}) under self-referential evaluation but last ({num(kt_ind)})
        under independent evaluation. In the cold-start phase, the self-referential metric almost
        doubles the in-band rate of the ZPD policies, whereas for CAT the bias goes in the opposite
        direction ({num(d.cs('cat', 'zpd_alignment_rate')['mean'])} vs.
        {num(d.cs('cat', 'oracle_in_band_rate')['mean'])}). All results in this paper are therefore
        reported under independent evaluation.""",
    )
    m.table(
        "selfref",
        """ZPD in-band rate under self-referential evaluation (computed from the predictions of the
        selecting model) and under independent evaluation (oracle). History-based phase: 50/20/30
        split, uncalibrated; cold-start phase: 10 items.""",
        ["Method", "Self-referential", "Independent (oracle)"],
        rows,
        [7.6, 4.5, 4.5],
    )


STATS_ROWS = [
    (
        "ZPD vs ML-only (Rasch 1PL, Platt)",
        "in_band",
        "Rasch + Platt: ZPD re-ranking vs. ML-only",
    ),
    (
        "ZPD vs random (Rasch 1PL, Platt)",
        "in_band",
        "Rasch + Platt: ZPD re-ranking vs. random",
    ),
    (
        "ZPD vs ML-only (KT, Platt)",
        "in_band",
        "Mastery-LR + Platt: ZPD re-ranking vs. ML-only",
    ),
    (
        "Platt vs uncalibrated, ZPD (KT)",
        "in_band",
        "Mastery-LR: Platt vs. uncalibrated",
    ),
    (
        "Platt vs uncalibrated, ZPD (XGBoost)",
        "in_band",
        "XGBoost: Platt vs. uncalibrated",
    ),
    (
        "Platt vs uncalibrated, ZPD (Rasch 1PL)",
        "in_band",
        "Rasch: Platt vs. uncalibrated",
    ),
    ("Platt vs uncalibrated, ZPD (NCF)", "in_band", "NCF: Platt vs. uncalibrated"),
    ("Rasch 1PL vs NCF, ZPD + Platt", "in_band", "Rasch vs. NCF (ZPD + Platt)"),
    ("Rasch 1PL vs NCF", "auc", "Rasch vs. NCF"),
    ("ZPD filter vs CAT", "theta_rmse", "Cold start: filter mode vs. CAT"),
    ("ZPD weighted vs CAT", "theta_rmse", "Cold start: weighted mode vs. CAT"),
    ("ZPD weighted vs CAT", "in_band", "Cold start: weighted mode vs. CAT"),
    ("ZPD weighted vs CAT", "realized", "Cold start: weighted mode vs. CAT"),
    ("CAT vs Random", "theta_rmse", "Cold start: CAT vs. random"),
]
METRIC = {
    "in_band": "In-band rate",
    "auc": "AUC",
    "theta_rmse": "RMSE of <i>θ</i>",
    "realized": "Realized accuracy",
}


def tests(m: Manuscript, d: Results) -> None:
    m.h("5.6 Summary of statistical tests", 2)
    rows = []
    for comp, metric, label in STATS_ROWS:
        r = d.st(comp, metric)
        rows.append(
            [label, METRIC[metric], sgn(r["estimate"]), ci(r), pval(r["p_holm"])]
        )
    m.p(
        f"""{m.tn('stats')} lists the main comparisons. All 32 comparisons of ZPD re-ranking against
        ML-only ranking and random selection (in-band rate and realized accuracy, four models,
        with and without calibration) are significant after Holm adjustment
        (<i>p</i><sub>Holm</sub> &lt; .001); the complete set of 66 comparisons is provided in the
        supplementary material.""",
    )
    m.table(
        "stats",
        """Main paired comparisons (A vs. B). The student is the unit of analysis; 95% CIs from a
        cluster bootstrap; <i>p</i>-values Holm-adjusted over all 66 comparisons. Bootstrap
        <i>p</i>-values are bounded below by 1/<i>B</i> (<i>B</i> = 2,000), so the corresponding
        adjusted values are conservative.""",
        [
            "Comparison (A vs. B)",
            "Metric",
            "A − B",
            "95% CI",
            "<i>p</i><sub>Holm</sub>",
        ],
        rows,
        [7.0, 2.7, 1.8, 3.2, 1.9],
    )

"""Title page, abstract and Sections 1-4 of the English manuscript."""

from pathlib import Path

from .common import Manuscript

TITLE = (
    "Pedagogically Constrained Adaptive Question Selection: A Model-Agnostic Framework "
    "Combining Machine Learning, the Zone of Proximal Development, Flow Theory, and "
    "Rasch-Based Cold-Start Diagnosis"
)


SHORT_TITLE = "Pedagogically constrained adaptive question selection"


def title_page(m: Manuscript) -> None:
    m.front(
        TITLE,
        SHORT_TITLE,
        authors=[
            {
                "first": "Hai Yen",
                "last": "Nguyen",
                "affil": [1],
                "corresponding": True,
                "email": "[e-mail address]",
            },
            {
                "first": "[Co-author",
                "last": "name]",
                "affil": [2],
                "corresponding": False,
            },
        ],
        affils=[
            "[Department], [Institution], [City], [Country]",
            "[Department], [Institution], [City], [Country]",
        ],
    )


def abstract(m: Manuscript) -> None:
    m.abstract(
        """Adaptive practice systems typically select the next question by ranking items on the
        predicted probability of a correct response. We show that, when evaluated against an
        independent reference model, this accuracy-oriented ranking favours items that are too
        easy: 92–94% of the recommended items lie above the upper bound of the Zone of Proximal
        Development (ZPD), and pedagogical fit is lower than that of random selection. We propose
        a model-agnostic, two-phase framework for pedagogically constrained question selection. In
        the cold-start phase, ability is diagnosed with a Rasch model and a Bayesian grid
        posterior, and items are selected by Fisher information under a ZPD constraint. In the
        history-based phase, a ZPD/Flow re-ranking layer is applied to the calibrated predictions
        of any model. An independent evaluation protocol comprises an oracle reference model,
        model-free realized accuracy, a top-k upper bound, normalized gain, and student-level
        paired tests. On responses of 3,850 students to 30 mathematics items, with four
        predictors (Rasch, XGBoost, mastery-based logistic regression, neural collaborative
        filtering), re-ranking raised the in-band rate from 0.05–0.06 to 0.38–0.48, closing
        50–74% of the gap to the upper bound (p &lt; .001), provided that probabilities were
        calibrated. In the cold-start phase, ZPD-weighted selection brought realized accuracy to
        0.655 (target 0.65) at a small cost in measurement precision relative to computerized
        adaptive testing. The findings replicated on a public English-proficiency dataset (2,922
        test takers), and the framework performed comparably to Elo-based target-success-rate
        selection. Self-referential evaluation reversed the ranking of the predictors.""",
        [
            "adaptive learning",
            "zone of proximal development",
            "item response theory",
            "computerized adaptive testing",
            "probability calibration",
            "offline evaluation",
        ],
    )


def introduction(m: Manuscript) -> None:
    m.h("1 Introduction")
    m.p(
        """Adaptive practice systems decide which question a learner should attempt next. A common
        approach, inherited from recommender systems, is to train a model that predicts the
        probability of a correct response, ranging from item response theory (IRT) models (Lord,
        1980; Rasch, 1960) and knowledge tracing (Corbett &amp; Anderson, 1994; Piech et al., 2015)
        to neural recommenders such as neural collaborative filtering (NCF; He et al., 2017), and
        then to rank candidate items by this probability (Manouselis et al., 2011; Pelánek, 2017).
        However, the item with the highest probability of success is also the easiest one for that
        learner. The Zone of Proximal Development (ZPD; Vygotsky, 1978) and Flow theory
        (Csikszentmihalyi, 1990) suggest that learning is most productive when the challenge matches
        the learner's ability: tasks should be neither so easy that they bore the learner nor so
        hard that they discourage. The objective of the prediction task (accuracy) and the
        pedagogical objective (appropriate difficulty) therefore differ.""",
    )
    m.p(
        """Two further difficulties arise in practice. First, a new learner has no interaction
        history (the cold-start problem; Schein et al., 2002), so history-based predictors cannot
        be applied. Second, and less often discussed, is evaluation. When pedagogical fit is
        computed from the predictions of the same model that selected the items, the evaluation is
        <i>self-referential</i> and need not reflect the actual difficulty experienced by the
        learner. In our experiments, a self-referential metric ranks a mastery-based logistic regression
        model first among four predictors (0.93), whereas an independent evaluation ranks it last
        (0.29).""",
    )
    m.p(
        """This study does not propose a new predictive model. Its contribution is methodological: a
        framework and an evaluation protocol for pedagogically constrained question selection. The
        study is organised around four research questions:""",
    )
    m.bullets(
        [
            """<b>RQ1.</b> When evaluated independently of the predictor, how pedagogically
            appropriate are the items selected by accuracy-oriented ranking?""",
            """<b>RQ2.</b> To what extent does a model-agnostic ZPD/Flow re-ranking layer close the
            gap to the attainable upper bound, and what role does probability calibration
            play?""",
            """<b>RQ3.</b> In cold-start diagnosis, can a ZPD constraint bring item difficulty to the
            target level without sacrificing the precision of ability estimation relative to
            computerized adaptive testing (CAT)?""",
            """<b>RQ4.</b> How sensitive are these results to the configuration of the framework
            (pedagogical weight, target band, stopping threshold, and data split)?""",
        ]
    )
    m.p("In answering these questions, the paper makes four contributions:")
    m.bullets(
        [
            """<b>C1: A two-phase, model-agnostic framework</b> in which item difficulty is defined
            relative to each learner through the probability of a correct response. The cold-start
            phase diagnoses ability with a Rasch model and Bayesian updating under a ZPD constraint;
            the history-based phase adds a ZPD/Flow re-ranking layer on top of any predictor
            (Section 3).""",
            """<b>C2: An evaluation protocol that is independent of the evaluated model</b>,
            comprising an oracle reference model used only for evaluation, model-free realized
            accuracy, a top-k upper bound with a normalized gain, and paired tests with the student
            as the unit of analysis (Section 4).""",
            """<b>C3: Statistically tested evidence</b> answering RQ1–RQ3 for five predictors and
            four cold-start baselines, including Elo-based target selection, replicated on a second,
            public dataset (Section 5).""",
            """<b>C4: Configuration guidelines</b> derived from sensitivity analyses (RQ4; Sections 5.4
            and 6).""",
        ]
    )
    m.p(
        """The remainder of the paper is organised as follows. Section 2 reviews related work.
        Section 3 presents the framework. Section 4 describes the data, baselines, metrics, and
        statistical analysis. Section 5 reports the results, Section 6 discusses implications and
        limitations, and Section 7 concludes.""",
    )


def related_work(m: Manuscript) -> None:
    m.h("2 Related work")
    m.h("2.1 Learner modelling and educational recommender systems", 2)
    m.p(
        """Predicting whether a learner will answer an item correctly is a central task of learner
        modelling (Pelánek, 2017). In IRT, the Rasch (one-parameter logistic, 1PL) model expresses
        this probability as a logistic function of the difference between learner ability and item
        difficulty (Lord, 1980; Rasch, 1960). Knowledge tracing estimates skill mastery over time,
        from Bayesian knowledge tracing (Corbett &amp; Anderson, 1994) to deep and attention-based
        variants (Ghosh et al., 2020; Pandey &amp; Karypis, 2019; Piech et al., 2015) and
        factorization approaches (Vie &amp; Kashima, 2019); Elo-type rating systems offer a
        lightweight alternative (Pelánek, 2016). Recommender-system techniques such as NCF (He et
        al., 2017) and gradient-boosted trees such as XGBoost (Chen &amp; Guestrin, 2016) have also
        been applied to learner–item interaction data; Manouselis et al. (2011) review recommender
        systems in technology-enhanced learning. These approaches optimise predictive accuracy;
        appropriate difficulty is not an explicit objective.""",
    )
    m.h("2.2 ZPD, Flow, and instructional sequencing", 2)
    m.p(
        """The ZPD (Vygotsky, 1978) describes tasks that a learner cannot yet complete alone but can
        complete with appropriate support, and Flow theory (Csikszentmihalyi, 1990) emphasises the
        balance between challenge and skill. In IRT-based adaptive learning environments, a common
        operationalisation is to select items whose probability of success lies in a target range
        (Chen et al., 2005; Wauters et al., 2010). Empirical work favours a moderate rather than
        a maximal or minimal success rate. In an adaptive mathematics practice environment,
        higher pre-set success rates led learners to practise more, which was associated with
        larger gains (Jansen et al., 2013); in an adaptive practice system, easier questions
        favoured short-term engagement whereas more difficult ones favoured longer-term
        engagement and learning (Papoušek et al., 2016); and an analysis of gradient-based
        learning suggests that training is fastest at an error rate of about 15% (Wilson et al.,
        2019). Instructional sequencing has also been framed as a
        multi-armed bandit (Clement et al., 2015) or reinforcement learning problem (Doroudi et al.,
        2019). We adopt the target-range operationalisation, but isolate it as a component that is
        independent of the predictor and evaluate it with metrics that do not depend on the
        evaluated model.""",
    )
    m.h("2.3 Computerized adaptive testing and cold start", 2)
    m.p(
        """CAT selects the item with maximal Fisher information at the current ability estimate in
        order to estimate ability with as few items as possible (van der Linden &amp; Glas, 2010;
        Wainer, 2000). Under the Rasch model, information is maximal when the probability of a
        correct response is 0.5, which is considerably lower than the success rates recommended for
        practice. This implies a potential trade-off between measurement precision and appropriate
        difficulty, which we quantify in Sections 5.3–5.4. The cold-start problem in recommender
        systems more generally is analysed by Schein et al. (2002).""",
    )
    m.h("2.4 Probability calibration", 2)
    m.p(
        """A model can discriminate well (high AUC) while its predicted probabilities deviate
        systematically from observed frequencies. Post-hoc calibration methods include Platt scaling
        (Platt, 1999) and isotonic regression (Zadrozny &amp; Elkan, 2002); empirical comparisons
        are given by Niculescu-Mizil and Caruana (2005) and Guo et al. (2017). The expected
        calibration error (ECE; Naeini et al., 2015) is a widely used summary. Calibration matters
        particularly here because ZPD re-ranking uses the value of the probability, not only the
        order of the candidates.""",
    )


def framework(m: Manuscript, fig_dir: Path) -> None:
    m.h("3 Proposed framework")
    m.p(
        f"""{m.fn('framework')} gives an overview. Both phases share a learner-relative definition of
        difficulty (Section 3.1). The history-based phase consists of a predictor, a calibration
        step, and a re-ranking layer (Sections 3.2–3.3); the cold-start phase consists of item
        calibration, ability updating, item selection, and a stopping rule (Section 3.4).""",
    )
    m.figure(
        "framework",
        fig_dir / "fig1_framework_en.png",
        """Overview of the proposed framework. Both phases share a definition of difficulty based on
        the probability of a correct response. Shaded blocks are the pedagogical components. The
        independent evaluation (dashed) is used only for evaluation and plays no part in item
        selection.""",
    )
    m.h("3.1 Problem definition and learner-relative difficulty", 2)
    m.p(
        f"""Let <i>u</i> denote a student, <i>i</i> an item, and <i>y<sub>ui</sub></i> ∈ {{0, 1}} the
        scored response. A predictive model provides <i>p̂<sub>ui</sub></i> = P(<i>y<sub>ui</sub></i>
        = 1). Instead of assigning each item a fixed difficulty, we define difficulty relative to
        the learner through <i>p<sub>ui</sub></i>. Given a target band [<i>l</i>, <i>h</i>] and a
        target probability <i>p</i>* ∈ [<i>l</i>, <i>h</i>], item <i>i</i> is <i>too easy</i> for
        student <i>u</i> if <i>p<sub>ui</sub></i> &gt; <i>h</i>, <i>too hard</i> if
        <i>p<sub>ui</sub></i> &lt; <i>l</i>, and <i>in band</i> otherwise. We use a ZPD band of
        [0.55, 0.75] with <i>p</i>* = 0.65 and a Flow band of [0.45, 0.75] with <i>p</i>* = 0.60.
        These values lie between the success probability of 0.5 targeted by CAT and the higher
        success rates recommended for practice (Section 2.2); because the evidence does not
        identify a single optimal value, the band is treated as a design parameter and its
        effect is analysed in Section 5.4.
        The task is to select <i>k</i> items (<i>k</i> = 2 by default) per student such that they
        fall in the target band. {m.tn('notation')} summarises the notation.""",
    )
    m.table(
        "notation",
        "Notation.",
        ["Symbol", "Meaning"],
        [
            ["<i>u</i>, <i>i</i>", "Student, item"],
            [
                "<i>y<sub>ui</sub></i>",
                "Scored response of student <i>u</i> to item <i>i</i> (1 = correct)",
            ],
            [
                "<i>p̂<sub>ui</sub></i>, <i>p̃<sub>ui</sub></i>",
                "Predicted probability of a correct response, before and after calibration",
            ],
            ["[<i>l</i>, <i>h</i>], <i>p</i>*", "Target band and target probability"],
            ["<i>s</i>(<i>p</i>)", "Band score, Eqs. (2a)–(2b)"],
            ["<i>w</i>", "Pedagogical weight of the re-ranking layer, Eq. (3)"],
            [
                "<i>θ<sub>u</sub></i>, <i>β<sub>i</sub></i>",
                "Rasch ability and item difficulty",
            ],
            [
                "<i>p̄<sub>i</sub></i>, <i>Ī<sub>i</sub></i>",
                "Posterior-expected probability of success and Fisher information, Eq. (4)",
            ],
            ["<i>k</i>", "Number of items recommended per student"],
            [
                "<i>R</i>, <i>C</i>, <i>G</i>",
                "In-band rate, upper bound, normalized gain, Eq. (5)",
            ],
        ],
        [3.4, 13.2],
        left_cols=2,
    )
    m.h("3.2 Prediction and probability calibration", 2)
    m.p(
        """The framework accepts any model that outputs <i>p̂<sub>ui</sub></i>. Because the
        re-ranking layer uses probability values, we add Platt scaling (Platt, 1999), whose
        parameters <i>a</i> and <i>b</i> are fitted on the validation set:""",
    )
    m.eq(
        "<i>p̃<sub>ui</sub></i> = σ(<i>a</i> · logit(<i>p̂<sub>ui</sub></i>) + <i>b</i>),",
        1,
        r"\tilde{p}_{ui} = \sigma\bigl(a \cdot \operatorname{logit}(\hat{p}_{ui}) + b\bigr),",
    )
    m.p(
        """where σ is the logistic function. Since the transformation is strictly increasing (for
        <i>a</i> &gt; 0), the ranking, and hence the AUC, of the base model is preserved.""",
    )
    m.h("3.3 ZPD/Flow re-ranking", 2)
    m.p(
        """Each candidate item receives a band score <i>s</i>(<i>p</i>) ∈ [0, 1] that is piecewise
        linear in the probability: it equals 1 at <i>p</i>*, decreases linearly to <i>m</i> at the
        band edges, and decreases further to 0 within a tolerance <i>τ</i> outside the band:""",
    )
    m.eq(
        """<i>s</i>(<i>p</i>) = 1 − (1 − <i>m</i>) · |<i>p</i> − <i>p</i>*| / <i>d</i>(<i>p</i>),
        &nbsp; if <i>l</i> ≤ <i>p</i> ≤ <i>h</i>,""",
        "2a",
        r"s(p) = 1 - (1 - m)\,\frac{|p - p^{*}|}{d(p)}, \quad \text{if } l \le p \le h,",
    )
    m.eq(
        """<i>s</i>(<i>p</i>) = <i>m</i> · max(0, 1 − dist(<i>p</i>, [<i>l</i>, <i>h</i>]) /
        <i>τ</i>), &nbsp; otherwise,""",
        "2b",
        r"s(p) = m \cdot \max\Bigl(0,\; 1 - \frac{\operatorname{dist}(p, [l, h])}{\tau}\Bigr), \quad \text{otherwise},",
    )
    m.p(
        """where <i>d</i>(<i>p</i>) = <i>p</i>* − <i>l</i> if <i>p</i> ≤ <i>p</i>* and <i>h</i> −
        <i>p</i>* otherwise, dist(<i>p</i>, [<i>l</i>, <i>h</i>]) is the distance from <i>p</i> to
        the band, <i>m</i> = 0.7, and <i>τ</i> = 0.25. The final ranking score is a convex
        combination of the predicted probability and the band score with pedagogical weight
        <i>w</i> ∈ [0, 1]:""",
    )
    m.eq(
        """score<sub><i>ui</i></sub> = (1 − <i>w</i>) · <i>p̃<sub>ui</sub></i> + <i>w</i> ·
        <i>s</i>(<i>p̃<sub>ui</sub></i>),""",
        3,
        r"\mathrm{score}_{ui} = (1 - w)\,\tilde{p}_{ui} + w\,s(\tilde{p}_{ui}),",
    )
    m.p(
        """and the <i>k</i> highest-scoring items are recommended. Setting <i>w</i> = 0 recovers the
        accuracy-oriented (ML-only) ranking; the defaults are <i>w</i> = 0.6 for the ZPD band and
        <i>w</i> = 0.5 for the Flow band.""",
    )
    m.h("3.4 Cold-start ability diagnosis", 2)
    m.p(
        """<b>Item calibration.</b> On a set of calibration students, the Rasch difficulty of item
        <i>i</i> is estimated from its smoothed proportion correct, <i>β<sub>i</sub></i> =
        −logit((<i>c<sub>i</sub></i> + <i>α</i>) / (<i>n<sub>i</sub></i> + 2<i>α</i>)), where
        <i>c<sub>i</sub></i> and <i>n<sub>i</sub></i> are the numbers of correct and total responses
        and <i>α</i> = 2; values are clipped to [−6, 6].""",
    )
    m.p(
        """<b>Ability updating.</b> The ability <i>θ</i> of a new student has a N(0, 1) prior
        discretised on an 81-point grid over [−4, 4]. After each response, the posterior is updated
        with the Rasch likelihood P(<i>y</i> = 1 | <i>θ</i>) = σ(<i>θ</i> − <i>β<sub>i</sub></i>),
        and ability is estimated by the expected a posteriori (EAP) value.""",
    )
    m.p(
        """<b>Item selection.</b> Given the current posterior <i>π</i>(<i>θ</i>), each unused item has
        a posterior-expected probability of success <i>p̄<sub>i</sub></i> =
        Σ<sub><i>θ</i></sub> <i>π</i>(<i>θ</i>) σ(<i>θ</i> − <i>β<sub>i</sub></i>) and expected
        Fisher information <i>Ī<sub>i</sub></i> = Σ<sub><i>θ</i></sub> <i>π</i>(<i>θ</i>)
        σ(<i>θ</i> − <i>β<sub>i</sub></i>)[1 − σ(<i>θ</i> − <i>β<sub>i</sub></i>)]. The selection
        score of item <i>i</i> is""",
    )
    m.eq(
        """<i>S<sub>i</sub></i> = <i>Ī<sub>i</sub></i> − <i>λ</i> · <i>D<sub>i</sub></i> +
        <i>w<sub>z</sub></i> · max(0, 1 − |<i>p̄<sub>i</sub></i> − <i>p</i>*| /
        <i>τ<sub>z</sub></i>),""",
        4,
        r"S_i = \bar{I}_i - \lambda D_i + w_z \max\Bigl(0,\; 1 - \frac{|\bar{p}_i - p^{*}|}{\tau_z}\Bigr),",
    )
    m.p(
        """where <i>D<sub>i</sub></i> penalises repetition of the topic and category of the three most
        recently administered items (weight 0.5 each) and <i>λ</i> = 0.3. The last term, with
        <i>w<sub>z</sub></i> = 1 and <i>τ<sub>z</sub></i> = 0.25, is used in the <i>weighted</i>
        mode. In the <i>filter</i> mode it is replaced by restricting the candidates to items with
        <i>p̄<sub>i</sub></i> in the target band, whenever at least one such item exists. Removing
        the ZPD constraint and setting <i>λ</i> = 0 yields classical maximum-information CAT.""",
    )
    m.p(
        """<b>Stopping rule.</b> Diagnosis stops when the posterior variance of <i>θ</i> falls below a
        threshold (after at least three items) or when the maximum test length is reached (10 items
        by default).""",
    )


def design(m: Manuscript) -> None:
    m.h("4 Experimental design")
    m.h("4.1 Data", 2)
    m.p(
        f"""The dataset contains the scored responses of 3,850 students to the same 30 mathematics
        items, with no missing values. The overall proportion correct is 0.590, and item proportions
        correct range from 0.12 to 0.94. Each item is annotated with a topic (number: 15 items;
        geometry: 8; statistics: 7), a level (M1: 12; M2: 13; M3: 5), and one or more category labels
        (A–E). [Describe the data source, the population, the assessment context, and the ethical
        approval.] Because the response matrix is complete, every recommended item has an observed
        response, which allows offline evaluation without assumptions about unobserved
        student–item pairs. {m.tn('setup')} summarises the experimental setup.""",
    )
    m.p(
        """<b>Second dataset.</b> To test generalization, all experiments were repeated on the
        Examination for the Certificate of Proficiency in English (ECPE) data, a public dataset
        widely used in psychometric research (Templin &amp; Bradshaw, 2014; Templin &amp;
        Hoffman, 2013), distributed with the R
        package <i>edmdata</i> under the MIT licence. It contains the scored responses of 2,922
        test takers to 28 English grammar items with no missing values (overall proportion
        correct 0.715) and an expert-defined Q-matrix of three skills (morphosyntactic, cohesive,
        and lexical rules), which we use as category labels; the skill combination serves as the
        topic. With 28 items, the per-student split is 14/5/9, so that 9 candidate items remain
        per student, as in the main dataset (Appendix B).""",
    )
    m.h("4.2 Experimental setup", 2)
    m.table(
        "setup",
        "Experimental setup.",
        ["Component", "Setting"],
        [
            [
                "Data split (history-based)",
                """Per-student split of the 30 items in proportions 50/20/30: 15 items for training,
             6 for validation, and 9 for testing; 2 items are recommended among the 9 test items.
             Sensitivity analysis with 70/20/10 (21/5/4 items after rounding).""",
            ],
            [
                "Predictors",
                """Rasch 1PL (joint MAP estimation of <i>θ</i> and <i>β</i>); XGBoost (features:
             smoothed student and item proportions correct, topic, level, category labels); Mastery-LR
             (category-level mastery with Beta smoothing combined in a logistic regression); NCF
             (16-dimensional student and item embeddings, MLP with hidden layers of 64 and 32
             units); Elo (Pelánek, 2016; skill and difficulty updated after each training response
             with step size <i>K</i>(<i>n</i>) = <i>a</i>/(1 + <i>bn</i>), responses processed in a
             fixed random order because the data have no time stamps).""",
            ],
            [
                "Hyperparameter tuning",
                "Optuna (Akiba et al., 2019), 40 trials per model, minimising validation log loss.",
            ],
            [
                "Calibration",
                "None; Platt scaling; isotonic regression. Fitted on the validation set.",
            ],
            [
                "Re-ranking",
                "ZPD [0.55, 0.75], <i>p</i>* = 0.65, <i>w</i> = 0.6; Flow [0.45, 0.75], <i>p</i>* = 0.60, <i>w</i> = 0.5.",
            ],
            [
                "Cold start",
                "80% of students for item calibration, 20% (770 students) for evaluation; at most 10 items.",
            ],
            [
                "Oracle reference model",
                "Rasch 1PL fitted on all 3,850 × 30 responses; used for evaluation only.",
            ],
            [
                "Replications",
                """Five replication seeds (12–16) that determine the data split; the model and
             hyperparameter-search seeds are fixed (Table B1; model-seed variation in Section
             5.7). Results are reported as mean ± standard deviation.""",
            ],
        ],
        [3.8, 12.8],
    )
    m.p(
        """Mastery-LR (mastery-based logistic regression) is a deliberately simple model inspired
        by knowledge tracing: per-category mastery is estimated from the training responses and combined with item
        difficulty in a logistic regression. It is not a Bayesian or deep knowledge tracing model,
        and conclusions about Mastery-LR refer to this specification.""",
    )
    m.h("4.3 Baselines", 2)
    m.p(
        "The framework is compared with strategies used in previous work for each phase, and with a theoretical upper bound:"
    )
    m.bullets(
        [
            """<b>History-based phase:</b> (a) <i>ML-only ranking</i>, which recommends the items
            with the highest predicted probability of success, the standard strategy of recommender
            systems; (b) <i>random selection</i>, computed as the expectation over random choices of
            2 items; (c) four predictors representing the IRT, knowledge tracing, gradient boosting,
            and deep learning families, tuned under the same budget; (d) uncalibrated and
            isotonic-calibrated variants; and (e) <i>Elo target selection</i>, the approach of
            Elo-based adaptive practice systems, which ranks items by the closeness of the
            uncalibrated Elo prediction to <i>p</i>* (equivalent to ZPD re-ranking of Elo
            predictions with <i>w</i> = 1).""",
            """<b>Cold-start phase:</b> (a) <i>random selection</i>; (b) a <i>fixed form</i>, in
            which every student receives the same sequence of items ordered by expected information
            under the prior; and (c) <i>CAT</i> with maximum Fisher information (van der Linden
            &amp; Glas, 2010); and (d) <i>Elo target selection</i>, in which the student's
            skill starts at 0, is updated by Elo after each response using the calibrated item
            difficulties, and the item whose predicted success probability is closest to
            <i>p</i>* is asked next; <i>K</i>(<i>n</i>) is chosen by grid search on the
            calibration students.""",
            """<b>Upper bound:</b> the highest in-band rate that an ideal top-2 selection could reach
            on the candidate items, as determined by the oracle reference model.""",
        ]
    )
    m.h("4.4 Evaluation metrics", 2)
    m.p(
        """<b>Prediction and calibration.</b> AUC, log loss, Brier score, and ECE with 10 equal-width
        bins: ECE = Σ<sub><i>b</i></sub> (<i>n<sub>b</sub></i> / <i>N</i>) ·
        |<i>p̄<sub>b</sub></i> − <i>ȳ<sub>b</sub></i>|, where <i>n<sub>b</sub></i>,
        <i>p̄<sub>b</sub></i>, and <i>ȳ<sub>b</sub></i> are the number of predictions, their mean,
        and the observed proportion correct in bin <i>b</i>, and <i>N</i> is the total number of
        predictions.""",
    )
    m.p(
        """<b>Pedagogical fit.</b> To avoid self-referential evaluation, a Rasch reference model
        (oracle) is fitted on all responses and used only for evaluation; no method uses it to
        select items. For each recommended item, the oracle gives <i>p</i><super>ref</super><sub><i>ui</i></sub>
        = σ(<i>θ<sub>u</sub></i> − <i>β<sub>i</sub></i>). The <i>in-band rate</i> <i>R</i> is the
        proportion of recommended items with <i>p</i><super>ref</super> ∈ [<i>l</i>, <i>h</i>];
        the too-easy and too-hard rates are defined analogously. <i>Realized accuracy</i> is the
        observed proportion of correct responses to the recommended items; it does not depend on
        any model, and its ideal value is <i>p</i>*. All methods are scored against the same
        band.""",
    )
    m.p(
        """<b>Upper bound and normalized gain.</b> Let <i>n<sub>u</sub></i> be the number of candidate
        items of student <i>u</i> and <i>n</i><super>in</super><sub><i>u</i></sub> the number of
        candidates in band according to the oracle. The upper bound <i>C</i> and the normalized gain
        <i>G</i> of a method with in-band rate <i>R</i> are""",
    )
    m.eq(
        """<i>C</i> = Σ<sub><i>u</i></sub> min(<i>k</i>, <i>n</i><super>in</super><sub><i>u</i></sub>)
        / Σ<sub><i>u</i></sub> min(<i>k</i>, <i>n<sub>u</sub></i>), &nbsp;&nbsp; <i>G</i> = (<i>R</i>
        − <i>R</i><sub>rand</sub>) / (<i>C</i> − <i>R</i><sub>rand</sub>),""",
        5,
        r"C = \frac{\sum_u \min(k, n_u^{\mathrm{in}})}{\sum_u \min(k, n_u)}, \qquad G = \frac{R - R_{\mathrm{rand}}}{C - R_{\mathrm{rand}}},",
    )
    m.p(
        """where <i>R</i><sub>rand</sub> is the expected in-band rate of random selection. <i>G</i> = 0
        corresponds to random selection and <i>G</i> = 1 to the upper bound, which makes results
        comparable across settings with different candidate sets.""",
    )
    m.p(
        """<b>Cold-start metrics.</b> Root mean squared error (RMSE) and bias of the ability estimate
        with respect to the reference ability <i>θ</i><super>ref</super>, the EAP estimate from all
        30 responses of the student under the same prior and item parameters; mean test length;
        and the in-band rate and realized accuracy of the administered items.""",
    )
    m.h("4.5 Statistical analysis", 2)
    m.p(
        """The student is the unit of analysis. For each pair of methods A and B, the estimand is the
        mean difference A − B, averaged over replications. 95% confidence intervals are obtained by
        a cluster bootstrap over students with 2,000 resamples (Efron &amp; Tibshirani, 1993); in
        the history-based phase each student appears in all five replications, so each resample
        uses the same students for every replication. P-values are obtained from Wilcoxon
        signed-rank tests on per-student differences (Wilcoxon, 1945), or from the bootstrap for
        AUC and RMSE, and are adjusted with the Holm (1979) procedure over all 66 comparisons. The
        consequences of using a self-referential metric instead are analysed in Section 5.5.""",
    )

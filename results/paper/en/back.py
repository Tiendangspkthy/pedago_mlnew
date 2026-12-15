"""Sections 6-7, declarations, references and appendices of the English manuscript."""

from pathlib import Path

from . import robust
from .common import Manuscript, Results


def discussion(m: Manuscript) -> None:
    m.h("6 Discussion")
    m.h("6.1 Predictive and pedagogical objectives", 2)
    m.p(
        """The central finding is that accuracy-oriented ranking is not merely suboptimal but less
        pedagogically appropriate than random selection (RQ1). The effect occurs for all four
        families of predictors, which indicates that it stems from the ranking objective rather
        than from a particular model. Pedagogical constraints should therefore be designed as a
        separate, model-independent component, as in the proposed framework. With calibrated
        probabilities, such a component recovers most of the attainable pedagogical fit (RQ2), and
        in the cold-start phase it does so at only a small cost in measurement precision (RQ3).
        The same pattern on a second dataset from a different domain and with a different
        difficulty distribution (Section 5.8) indicates that these conclusions are not specific
        to one item bank.""",
    )
    m.p(
        """The comparison with Elo target selection (Section 5.9) clarifies what the framework
        adds. Selecting the item whose predicted success probability is closest to a target is
        already common in Elo-based practice systems, and with a well-calibrated IRT-type
        predictor and <i>w</i> = 1 the framework reduces to almost the same rule. Its
        contribution is therefore not a better ranking rule for such predictors but (i) a way to
        apply the rule to any predictor, with calibration as a necessary step for those that
        are not well calibrated; (ii) a cold-start diagnosis with a posterior distribution, which
        was more robust than Elo on the easier test and supports stopping rules; and (iii) an
        evaluation protocol that makes such comparisons possible without relying on the
        predictions of the evaluated model.""",
    )
    m.h("6.2 Configuration guidelines", 2)
    m.p("The sensitivity analyses (RQ4) lead to the following recommendations:")
    m.bullets(
        [
            """Check calibration (ECE and reliability diagrams) before re-ranking; apply Platt
            scaling to poorly calibrated models; no further calibration is needed for
            well-calibrated models; avoid isotonic regression when calibrated probabilities are
            used for ranking.""",
            """Use a pedagogical weight <i>w</i> ≥ 0.3, since re-ranking has no effect below this
            value; values close to 1 give the highest in-band rate and realized accuracy closest to
            the target (<i>w</i> = 1 was significantly better than <i>w</i> = 0.6 for all four
            predictors).""",
            """In the cold-start phase, prefer the weighted mode when appropriate difficulty is the
            priority, as it tracks the target most closely at a small loss of precision relative to
            CAT (about 2–3% in RMSE);
            use the filter mode when the precision of the ability estimate is the priority.""",
            """Calibrate the stopping threshold to the item bank; for the bank studied here, a
            threshold of 0.35–0.40 is appropriate.""",
            """In offline evaluation, ensure that each student has enough candidate items and
            always report the upper bound together with the results.""",
        ]
    )
    m.h("6.3 Self-referential evaluation", 2)
    m.p(
        """Self-referential metrics do not merely overstate results; they can reverse conclusions.
        A poorly calibrated model (Mastery-LR) concentrates its predicted probabilities in the target band
        and therefore appears to be the most ZPD-aligned model, whereas it is in fact the least
        aligned. We recommend that studies of pedagogically constrained recommendation report at
        least one model-free metric, such as realized accuracy, together with an independent
        reference model.""",
    )
    m.h("6.4 Pedagogical fit versus measurement precision", 2)
    m.p(
        """When the target probability lies between 0.55 and 0.65, the ZPD constraint costs little
        precision in ability estimation: the difference from CAT was not significant on the real
        data and amounted to about 2–3% of the RMSE in the simulation with known ability, much
        less than the advantage of any adaptive policy over a fixed form. For higher targets (easier items), the
        trade-off becomes pronounced. The target probability is therefore a design parameter to be
        chosen according to the purpose of each phase, diagnosis or practice.""",
    )
    m.h("6.5 Limitations and future work", 2)
    m.bullets(
        [
            """Both datasets are complete response matrices from tests with small banks (30 and
            28 items) and no information on temporal order, rather than logs of adaptive
            practice. The small banks limit the upper bound and reduce the benefit of the ZPD
            constraint for long tests (Fig. A1); validation on large, sparse practice logs
            remains necessary.""",
            """Offline evaluation measures the appropriateness of difficulty, not learning outcomes;
            effects on learning must be established in online experiments with learners.""",
            """The oracle is a Rasch model and may favour the Rasch predictor. However, the
            model-free realized accuracy shows the same pattern, and NCF, which is not a Rasch-type
            model, ranks second.""",
            """In the cold-start phase, the reference ability is estimated from all responses,
            including the administered items, so the RMSE measures agreement with the full-test
            estimate and is optimistic; the simulation in Section 5.7 quantifies this and confirms
            the main conclusions, but it assumes that the Rasch model holds. The 95% credible intervals of <i>θ</i> are conservative
            (coverage of about 0.99).""",
            """The Mastery-LR model is a simple mastery-based specification rather than BKT or DKT; the
            conclusions about Mastery-LR apply to this specification only.""",
        ]
    )
    m.p(
        """Future work includes validation on larger item banks and datasets with temporal order,
        comparison with sequential decision-making approaches such as bandits and reinforcement
        learning, and online experiments that measure learning outcomes. A further direction is a
        fully Bayesian treatment of both phases. Item parameters are currently point estimates;
        treating them, and the student abilities, as posterior distributions (Fox, 2010) would
        allow items to be selected by the posterior probability that the success probability lies
        in the target band, rather than by a point prediction. Representing students and items in
        a shared latent space, as in multidimensional IRT (Reckase, 2009) or variational IRT with
        neural encoders (Wu et al., 2020), would replace the single ability dimension and could
        unify the cold-start and history-based phases in one model; whether such a model improves
        pedagogical fit should be shown both formally and empirically with the evaluation
        protocol proposed here.""",
    )


def conclusion(m: Manuscript) -> None:
    m.h("7 Conclusion")
    m.p(
        """This paper presented a model-agnostic framework for pedagogically constrained question
        selection, comprising Rasch-based cold-start diagnosis and ZPD/Flow re-ranking for the
        history-based phase, together with an evaluation protocol that is independent of the
        evaluated model. Statistically tested experiments showed that (i) accuracy-oriented ranking
        is less pedagogically appropriate than random selection; (ii) re-ranking closes 50–74% of
        the gap to the upper bound when predicted probabilities are calibrated; and (iii) in the
        cold-start phase, the ZPD constraint brings item difficulty to the target level at only a
        small cost in measurement precision relative to CAT. These findings replicated on a
        second, public dataset, and the framework performed comparably to Elo-based
        target-success-rate selection, which it contains as a special case. The framework and the evaluation protocol
        are independent of the predictor and can be combined with future learner models.""",
    )


def declarations(m: Manuscript) -> None:
    m.h("Declarations")
    items = [
        ("Funding", "[To be completed by the authors.]"),
        (
            "Competing interests",
            "[To be confirmed by the authors, e.g. “The authors have no competing "
            "interests to declare that are relevant to the content of this article.”]",
        ),
        (
            "Ethics approval",
            "[Describe the origin of the response data and the ethical approval or "
            "exemption, including the approving body and reference number.]",
        ),
        (
            "Consent to participate",
            "[State how informed consent was obtained from students or their "
            "guardians, or why it was waived; describe the anonymisation of the data.]",
        ),
        (
            "Consent for publication",
            "Not applicable: no identifiable individual data are reported.",
        ),
        (
            "Data availability",
            "[State whether the response data can be shared and under which "
            "conditions.]",
        ),
        (
            "Code availability",
            "The code, configurations, reproduction scripts, and aggregated "
            "results are available at [repository URL]. Every table and figure in this paper is "
            "generated from the experiment outputs (Appendix B).",
        ),
        (
            "Author contributions",
            "[To be completed using the CRediT taxonomy, e.g. Conceptualization, "
            "Methodology, Software, Formal analysis, Writing – original draft, Writing – review &amp; "
            "editing.]",
        ),
        (
            "Use of generative AI",
            "[Springer Nature requires the use of large language models in preparing the "
            "manuscript to be documented. Describe which tool was used and for which tasks, "
            "e.g. drafting and language editing, and confirm that the authors checked all "
            "content and take full responsibility for it.]",
        ),
    ]
    for title, text in items:
        m.p(f"<b>{title}.</b> {text}")


REFERENCES = [
    "Akiba, T., Sano, S., Yanase, T., Ohta, T., &amp; Koyama, M. (2019). Optuna: A next-generation "
    "hyperparameter optimization framework. In <i>Proceedings of the 25th ACM SIGKDD International "
    "Conference on Knowledge Discovery &amp; Data Mining</i> (pp. 2623–2631). ACM.",
    "Chen, C.-M., Lee, H.-M., &amp; Chen, Y.-H. (2005). Personalized e-learning system using item "
    "response theory. <i>Computers &amp; Education, 44</i>(3), 237–255.",
    "Chen, T., &amp; Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In "
    "<i>Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and "
    "Data Mining</i> (pp. 785–794). ACM.",
    "Clement, B., Roy, D., Oudeyer, P.-Y., &amp; Lopes, M. (2015). Multi-armed bandits for "
    "intelligent tutoring systems. <i>Journal of Educational Data Mining, 7</i>(2), 20–48.",
    "Corbett, A. T., &amp; Anderson, J. R. (1994). Knowledge tracing: Modeling the acquisition of "
    "procedural knowledge. <i>User Modeling and User-Adapted Interaction, 4</i>(4), 253–278.",
    "Csikszentmihalyi, M. (1990). <i>Flow: The psychology of optimal experience</i>. Harper &amp; "
    "Row.",
    "Doroudi, S., Aleven, V., &amp; Brunskill, E. (2019). Where's the reward? A review of "
    "reinforcement learning for instructional sequencing. <i>International Journal of Artificial "
    "Intelligence in Education, 29</i>(4), 568–620.",
    "Efron, B., &amp; Tibshirani, R. J. (1993). <i>An introduction to the bootstrap</i>. Chapman "
    "&amp; Hall.",
    "Fox, J.-P. (2010). <i>Bayesian item response modeling: Theory and applications</i>. "
    "Springer.",
    "Ghosh, A., Heffernan, N., &amp; Lan, A. S. (2020). Context-aware attentive knowledge tracing. "
    "In <i>Proceedings of the 26th ACM SIGKDD International Conference on Knowledge Discovery "
    "&amp; Data Mining</i> (pp. 2330–2339). ACM.",
    "Guo, C., Pleiss, G., Sun, Y., &amp; Weinberger, K. Q. (2017). On calibration of modern neural "
    "networks. In <i>Proceedings of the 34th International Conference on Machine Learning</i> "
    "(pp. 1321–1330). PMLR.",
    "He, X., Liao, L., Zhang, H., Nie, L., Hu, X., &amp; Chua, T.-S. (2017). Neural collaborative "
    "filtering. In <i>Proceedings of the 26th International Conference on World Wide Web</i> "
    "(pp. 173–182).",
    "Holm, S. (1979). A simple sequentially rejective multiple test procedure. <i>Scandinavian "
    "Journal of Statistics, 6</i>(2), 65–70.",
    "Jansen, B. R. J., Louwerse, J., Straatemeier, M., Van der Ven, S. H. G., Klinkenberg, S., "
    "&amp; Van der Maas, H. L. J. (2013). The influence of experiencing success in math on math "
    "anxiety, perceived math competence, and math performance. <i>Learning and Individual "
    "Differences, 24</i>, 190–197.",
    "Lord, F. M. (1980). <i>Applications of item response theory to practical testing problems</i>. "
    "Lawrence Erlbaum.",
    "Manouselis, N., Drachsler, H., Vuorikari, R., Hummel, H., &amp; Koper, R. (2011). Recommender "
    "systems in technology enhanced learning. In F. Ricci, L. Rokach, B. Shapira, &amp; P. B. "
    "Kantor (Eds.), <i>Recommender systems handbook</i> (pp. 387–415). Springer.",
    "Naeini, M. P., Cooper, G. F., &amp; Hauskrecht, M. (2015). Obtaining well calibrated "
    "probabilities using Bayesian binning. In <i>Proceedings of the 29th AAAI Conference on "
    "Artificial Intelligence</i> (pp. 2901–2907).",
    "Niculescu-Mizil, A., &amp; Caruana, R. (2005). Predicting good probabilities with supervised "
    "learning. In <i>Proceedings of the 22nd International Conference on Machine Learning</i> "
    "(pp. 625–632).",
    "Pandey, S., &amp; Karypis, G. (2019). A self-attentive model for knowledge tracing. In "
    "<i>Proceedings of the 12th International Conference on Educational Data Mining</i> "
    "(pp. 384–389).",
    "Papoušek, J., Stanislav, V., &amp; Pelánek, R. (2016). Impact of question difficulty on "
    "engagement and learning. In <i>Intelligent Tutoring Systems: 13th International Conference, "
    "ITS 2016</i> (pp. 267–272). Springer.",
    "Pelánek, R. (2016). Applications of the Elo rating system in adaptive educational systems. "
    "<i>Computers &amp; Education, 98</i>, 169–179.",
    "Pelánek, R. (2017). Bayesian knowledge tracing, logistic models, and beyond: An overview of "
    "learner modeling techniques. <i>User Modeling and User-Adapted Interaction, 27</i>(3–5), "
    "313–350.",
    "Piech, C., Bassen, J., Huang, J., Ganguli, S., Sahami, M., Guibas, L. J., &amp; "
    "Sohl-Dickstein, J. (2015). Deep knowledge tracing. In <i>Advances in Neural Information "
    "Processing Systems 28</i> (pp. 505–513).",
    "Platt, J. (1999). Probabilistic outputs for support vector machines and comparisons to "
    "regularized likelihood methods. In A. J. Smola, P. Bartlett, B. Schölkopf, &amp; D. "
    "Schuurmans (Eds.), <i>Advances in large margin classifiers</i> (pp. 61–74). MIT Press.",
    "Rasch, G. (1960). <i>Probabilistic models for some intelligence and attainment tests</i>. "
    "Danish Institute for Educational Research.",
    "Reckase, M. D. (2009). <i>Multidimensional item response theory</i>. Springer.",
    "Schein, A. I., Popescul, A., Ungar, L. H., &amp; Pennock, D. M. (2002). Methods and metrics "
    "for cold-start recommendations. In <i>Proceedings of the 25th Annual International ACM "
    "SIGIR Conference on Research and Development in Information Retrieval</i> (pp. 253–260).",
    "Templin, J., &amp; Bradshaw, L. (2014). Hierarchical diagnostic classification models: A "
    "family of models for estimating and testing attribute hierarchies. <i>Psychometrika, "
    "79</i>(2), 317–339.",
    "Templin, J., &amp; Hoffman, L. (2013). Obtaining diagnostic classification model estimates "
    "using Mplus. <i>Educational Measurement: Issues and Practice, 32</i>(2), 37–50.",
    "van der Linden, W. J., &amp; Glas, C. A. W. (Eds.). (2010). <i>Elements of adaptive "
    "testing</i>. Springer.",
    "Vie, J.-J., &amp; Kashima, H. (2019). Knowledge tracing machines: Factorization machines for "
    "knowledge tracing. In <i>Proceedings of the 33rd AAAI Conference on Artificial "
    "Intelligence</i> (pp. 750–757).",
    "Vygotsky, L. S. (1978). <i>Mind in society: The development of higher psychological "
    "processes</i>. Harvard University Press.",
    "Wainer, H. (Ed.). (2000). <i>Computerized adaptive testing: A primer</i> (2nd ed.). Lawrence "
    "Erlbaum.",
    "Wauters, K., Desmet, P., &amp; Van den Noortgate, W. (2010). Adaptive item-based learning "
    "environments based on the item response theory: Possibilities and challenges. <i>Journal of "
    "Computer Assisted Learning, 26</i>(6), 549–562.",
    "Wilcoxon, F. (1945). Individual comparisons by ranking methods. <i>Biometrics Bulletin, "
    "1</i>(6), 80–83.",
    "Wilson, R. C., Shenhav, A., Straccia, M., &amp; Cohen, J. D. (2019). The Eighty Five Percent "
    "Rule for optimal learning. <i>Nature Communications, 10</i>, 4646.",
    "Wu, M., Davis, R. L., Domingue, B. W., Piech, C., &amp; Goodman, N. (2020). Variational item "
    "response theory: Fast, accurate, and expressive. In <i>Proceedings of the 13th International "
    "Conference on Educational Data Mining</i> (pp. 257–268).",
    "Zadrozny, B., &amp; Elkan, C. (2002). Transforming classifier scores into accurate multiclass "
    "probability estimates. In <i>Proceedings of the 8th ACM SIGKDD International Conference on "
    "Knowledge Discovery and Data Mining</i> (pp. 694–699).",
]


def references(m: Manuscript) -> None:
    m.h("References")
    keys = [r.split(" (")[0] for r in REFERENCES]
    assert keys == sorted(keys, key=str.lower), "references must be alphabetical (APA)"
    for r in REFERENCES:
        m.ref(r)


def appendices(m: Manuscript, fig_dir: Path, d: Results) -> None:
    m.appendix()
    m.h("Appendix A Stopping rule")
    m.image(
        fig_dir / "figA1_stopping_rule.png",
        "Fig. A1",
        """Effect of the stopping threshold in the cold-start phase (at most 20
        items): mean test length against the RMSE of <i>θ</i> (left) and the in-band rate (right)
        as the posterior-variance threshold varies (threshold values are annotated on the CAT
        curve). The in-band rate decreases for longer tests because the 30-item bank runs out of
        suitable items.""",
    )
    m.h("Appendix B Reproducibility")
    m.p(
        """The scripts <i>results/reproduce_step4.sh</i>, <i>reproduce_step5.sh</i>,
        <i>reproduce_followups.sh</i>, and <i>reproduce_step8.sh</i> rerun all experiments; the
        <i>make_*.py</i> scripts generate every table and figure from the outputs. The provenance
        of the data (with SHA-256 hashes) and the code version of each experimental step are
        recorded in <i>results/README.md</i>. The scripts in <i>results/extra/</i> rerun the
        robustness checks of Section 5.7 and the comparison of pedagogical weights, and
        <i>ecpe_prepare.py</i>, <i>elo_ecpe_configs.py</i>, <i>run_elo_ecpe.sh</i> and
        <i>elo_ecpe_stats.py</i> rerun the ECPE replication and the Elo baselines
        (Sections 5.8–5.9).""",
    )
    robust.seed_tables(m, d)

"""Build the English manuscript in the format of the Journal of Educational Data Mining
(JEDM): a named and an anonymized PDF, plus a self-contained LaTeX version.

    PYTHONPATH=results/paper uv run --no-project --with reportlab --with pandas \
        python -m en.jedm results results/paper/manuscript_jedm.pdf

writes manuscript_jedm.pdf, manuscript_jedm_anon.pdf, latex_jedm/ and latex_jedm.zip.
Sections 1-7 and the appendices are shared with the Springer version (en.build);
this module replaces the front matter, Section 4.3 (with a table of the compared
methods), the back matter (JEDM order: appendices, acknowledgments, declaration of
generative AI, references) and the reference style (ACM, see acm.py).
"""

import sys
from pathlib import Path

from . import back, front, results, robust, second
from .acm import acm
from .build import APP_TABLES, FIGURES
from .build import TABLES as SPRINGER_TABLES
from .common import Manuscript, Results
from .jedm_pdf import JedmPdfRenderer
from .jedm_tex import JedmTexRenderer

TABLES = SPRINGER_TABLES[:2] + ["methods"] + SPRINGER_TABLES[2:]

TITLE = (
    "Pedagogically Constrained Adaptive Question Selection: Model-Agnostic ZPD "
    "Re-Ranking, Rasch-Based Cold-Start Diagnosis, and Independent Offline Evaluation"
)
AUTHORS = [
    {
        "first": "Hai Yen",
        "last": "Nguyen",
        "affil": [1],
        "corresponding": True,
        "email": "[e-mail address]",
    },
    {"first": "[Co-author", "last": "name]", "affil": [2], "corresponding": False},
]
AFFILS = ["[Institution, City, Country]", "[Institution, City, Country]"]


def title_page(m: Manuscript, anonymous: bool) -> None:
    m.front(
        TITLE,
        front.SHORT_TITLE,
        authors=[] if anonymous else AUTHORS,
        affils=[] if anonymous else AFFILS,
    )


def abstract(m: Manuscript) -> None:
    m.abstract(
        """Adaptive practice systems select the next question by ranking items on the
        predicted probability of a correct response. Evaluated against an independent reference
        model, this accuracy-oriented ranking selects items that are too easy and is less
        pedagogically appropriate than random selection. We propose a model-agnostic, two-phase
        framework. In the cold-start phase, ability is estimated with a Rasch model and a
        Bayesian grid posterior, and items are selected by expected Fisher information under a
        Zone of Proximal Development (ZPD) constraint. In the history-based phase, the
        Platt-calibrated predictions of any model are re-ranked toward a target success
        probability. The evaluation protocol uses a Rasch oracle that takes no part in
        selection, model-free realized accuracy, a top-k upper bound with normalized gain, and
        student-level paired tests. On responses of 3,850 students to 30 mathematics items, the
        framework was compared with random selection, accuracy-oriented ranking, and Elo
        target selection for four predictors (Rasch, XGBoost, mastery-based logistic
        regression, neural collaborative filtering), and with random selection, a fixed form,
        maximum-information computerized adaptive testing (CAT), and Elo in the cold-start
        phase. With calibrated probabilities, re-ranking raised the in-band rate from 0.05–0.06 to
        0.38–0.48, closing 50–74% of the gap to the upper bound (p &lt; .001).
        ZPD-weighted cold-start selection brought realized accuracy to 0.655 (target 0.65) at a
        small cost in precision relative to CAT. The findings replicated on a public
        English-proficiency dataset (2,922 test takers). Elo target selection, a special case of
        the framework, performed comparably. A self-referential metric reversed the ranking of
        the predictors.""",
        [
            "adaptive learning",
            "zone of proximal development",
            "item response theory",
            "computerized adaptive testing",
            "probability calibration",
            "offline evaluation",
        ],
    )


def baselines(m: Manuscript) -> None:
    m.h("4.3 Baselines", 2)
    m.p(
        f"""{m.tn('methods')} lists the compared strategies. In the history-based phase,
        ML-only ranking and the framework are applied to every predictor in {m.tn('setup')}, all
        tuned under the same budget, and the calibration method and the weight <i>w</i> are
        varied as ablations. In the cold-start phase, all strategies use the same item
        difficulties and test length; all except Elo estimate ability with the grid posterior
        of Section 3.4.""",
    )
    hist, cold, same = "History-based", "Cold start", ""
    m.table(
        "methods",
        """Compared selection strategies. The history-based phase recommends <i>k</i> = 2 of
        the 9 candidate items of each student; the cold-start phase administers up to 10
        items.""",
        ["Phase", "Strategy", "Selection rule", "Role"],
        [
            [
                hist,
                "Random",
                "Two candidates at random (expectation over all choices)",
                "Baseline",
            ],
            [
                same,
                "ML-only ranking",
                """The <i>k</i> items with the highest predicted probability (Eq. 3 with
                <i>w</i> = 0); the standard recommender-system ranking""",
                "Baseline",
            ],
            [
                same,
                "Elo target selection",
                """The <i>k</i> items whose uncalibrated Elo prediction is closest to
                <i>p</i>*, as in adaptive practice systems (Pelánek, 2016); equals Eq. (3)
                on Elo predictions with <i>w</i> = 1""",
                "Baseline",
            ],
            [
                same,
                "ZPD / Flow re-ranking",
                """Eq. (3) on the calibrated probability <i>p̃</i>; <i>w</i> = 0.6 (ZPD) or
                0.5 (Flow)""",
                "Proposed",
            ],
            [
                same,
                "Upper bound",
                "The best top-<i>k</i> selection according to the oracle",
                "Reference",
            ],
            [cold, "Random", "A random unused item", "Baseline"],
            [
                same,
                "Fixed form",
                """The same sequence for every student, ordered by expected information under
                the prior""",
                "Baseline",
            ],
            [
                same,
                "CAT",
                """Maximum expected Fisher information (Eq. 4 with <i>λ</i> = 0 and no ZPD
                term; van der Linden &amp; Glas, 2010)""",
                "Baseline",
            ],
            [
                same,
                "Elo target selection",
                """The item whose Elo-predicted success probability is closest to
                <i>p</i>*; skill starts at 0 and <i>K</i>(<i>n</i>) is tuned on the
                calibration students""",
                "Baseline",
            ],
            [
                same,
                "ZPD, weighted / filter",
                """Eq. (4): the ZPD term is added to the score (weighted) or the candidates are
                restricted to the band (filter)""",
                "Proposed",
            ],
        ],
        [2.4, 3.6, 8.8, 1.8],
        left_cols=4,
    )


def back_matter(m: Manuscript, figs: Path, d: Results, anonymous: bool) -> None:
    back.appendices(m, figs, d)
    repo = "[anonymized for review]" if anonymous else "[repository URL]"
    m.p(
        f"""The code, configurations, reproduction scripts, and aggregated results are available
        at {repo}. [State whether the response data of the mathematics dataset can be shared
        and under which conditions.]""",
    )
    m.h("Acknowledgments")
    m.p(
        "[Removed for anonymous review.]"
        if anonymous
        else "[Acknowledgments and grant numbers, to be completed by the authors.]"
    )
    m.h("Declaration of generative AI software tools in the writing process")
    m.p(
        """[To be confirmed by the authors.] During the preparation of this work, the authors
        used Claude (Anthropic) in all sections in order to draft and edit the text and to write
        the scripts that generate the tables and figures from the experiment outputs. After
        using this tool/service, the authors reviewed and edited the content as needed and take
        full responsibility for the content of the publication.""",
    )
    m.h("References")
    for r in back.REFERENCES:
        m.ref(acm(r))


def manuscript(res: Path, anonymous: bool) -> Manuscript:
    figs = res / "paper" / "figures"
    d = Results(res)
    m = Manuscript(TABLES, FIGURES, APP_TABLES)
    title_page(m, anonymous)
    abstract(m)
    front.introduction(m)
    front.related_work(m)
    front.framework(m, figs)
    front.data(m)
    front.setup(m)
    baselines(m)
    front.metrics(m)
    front.statistics(m)
    results.prediction(m, d, figs)
    results.history(m, d)
    results.cold_start(m, d, figs)
    results.sensitivity(m, d, figs)
    results.self_reference(m, d)
    results.tests(m, d)
    robust.robustness(m, d)
    second.ecpe_replication(m, d)
    second.elo_comparison(m, d)
    back.discussion(m)
    back.conclusion(m)
    back_matter(m, figs, d, anonymous)
    return m


def main() -> None:
    res, out = Path(sys.argv[1]), Path(sys.argv[2])
    anon = out.with_name(out.stem + "_anon.pdf")
    JedmPdfRenderer().render(
        manuscript(res, False), out, TITLE, "Nguyen Hai Yen et al."
    )
    JedmPdfRenderer().render(manuscript(res, True), anon, TITLE, "Anonymous")
    zpath = JedmTexRenderer().render(
        manuscript(res, False), out.parent / "latex_jedm", title=TITLE
    )
    for f in (out, anon, zpath):
        print("wrote", f)


if __name__ == "__main__":
    main()

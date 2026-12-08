"""Build the English manuscript (PDF) from the committed results.

    PYTHONPATH=results/paper uv run --no-project --with reportlab --with pandas \
        python -m en.build results results/paper/manuscript_en.pdf

Every table is read from the CSVs under RESULTS_DIR; numbers in the text are read
from the same CSVs wherever they are computed, otherwise they were checked by hand.
Table and figure numbers are assigned from fixed keys, so cross-references cannot drift.
Figures: results/paper/figures/ (English originals from make_paper.py, Fig. 1 from
fig1_framework.py with "en").
"""

import sys
from pathlib import Path

from . import back, front, results
from .common import Manuscript, Results

TABLES = ["notation", "setup", "pred", "hist", "cold", "sens", "selfref", "stats"]
FIGURES = ["framework", "reliability", "curve", "weight", "band"]


def main() -> None:
    res, out = Path(sys.argv[1]), Path(sys.argv[2])
    figs = res / "paper" / "figures"
    d = Results(res)
    m = Manuscript(TABLES, FIGURES)
    front.title_page(m)
    front.abstract(m)
    front.introduction(m)
    front.related_work(m)
    front.framework(m, figs)
    front.design(m)
    results.prediction(m, d, figs)
    results.history(m, d)
    results.cold_start(m, d, figs)
    results.sensitivity(m, d, figs)
    results.self_reference(m, d)
    results.tests(m, d)
    back.discussion(m)
    back.conclusion(m)
    back.declarations(m)
    back.references(m)
    back.appendices(m, figs)
    m.build(
        out,
        title=front.TITLE,
        author="Nguyen Hai Yen et al.",
        running_head="Pedagogically constrained adaptive question selection",
    )
    print("wrote", out)


if __name__ == "__main__":
    main()

"""Dựng bản thảo tiếng Việt (PDF) từ các kết quả đã commit; cùng nội dung và cấu trúc
với bản tiếng Anh (en/), trình bày theo kiểu Springer Nature, phông DejaVu Serif.

    PYTHONPATH=results/paper uv run --no-project --with reportlab --with pandas \\
        python -m vi.build results results/paper/manuscript_vi.pdf

Hình: results/paper/figures/ (fig1_framework.png và các tệp vi_*.png từ figures_vi.py).
"""

import importlib
import sys
from pathlib import Path

from . import back, front, results, robust, second

# en/ is loaded with importlib so seed-isort-config does not add it to .isort.cfg
_b, _c = importlib.import_module("en.build"), importlib.import_module("en.common")
FIGURES, TABLES, APP_TABLES = _b.FIGURES, _b.TABLES, _b.APP_TABLES
Manuscript, Results, set_locale = _c.Manuscript, _c.Results, _c.set_locale
PdfRenderer = importlib.import_module("en.pdf").PdfRenderer


def main() -> None:
    res, out = Path(sys.argv[1]), Path(sys.argv[2])
    figs = res / "paper" / "figures"
    set_locale("vi")
    d = Results(res)
    m = Manuscript(TABLES, FIGURES, APP_TABLES)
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
    robust.robustness(m, d)
    second.ecpe_replication(m, d)
    second.elo_comparison(m, d)
    back.discussion(m)
    back.conclusion(m)
    back.declarations(m)
    back.references(m)
    back.appendices(m, figs, d)
    PdfRenderer(fontset="dejavu").render(
        m, out, title=front.TITLE, author="Nguyễn Hải Yến và cs."
    )
    print("wrote", out)


if __name__ == "__main__":
    main()

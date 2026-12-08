"""Shared layout, number formatting and result access for the English manuscript."""

from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak,
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

FONT_DIRS = [
    Path("/usr/share/fonts/truetype/dejavu"),
    Path(
        "/srv/pedago_ml/.venv/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf"
    ),
]
FONTS = {
    "Serif": "DejaVuSerif.ttf",
    "Serif-Bold": "DejaVuSerif-Bold.ttf",
    "Serif-Italic": "DejaVuSerif-Italic.ttf",
    "Serif-BoldItalic": "DejaVuSerif-BoldItalic.ttf",
    "Sans": "DejaVuSans.ttf",
    "Sans-Bold": "DejaVuSans-Bold.ttf",
    "Sans-Italic": "DejaVuSans-Oblique.ttf",
    "Sans-BoldItalic": "DejaVuSans-BoldOblique.ttf",
}
TEXT = colors.HexColor("#191919")
MUTED = colors.HexColor("#555555")
RULE = colors.HexColor("#999999")
HEAD_BG = colors.HexColor("#eef3fa")
WIDTH_CM = 16.6  # A4 minus 2 × 2.2 cm margins


def register_fonts() -> None:
    for name, file in FONTS.items():
        path = next(d / file for d in FONT_DIRS if (d / file).exists())
        pdfmetrics.registerFont(TTFont(name, str(path)))
    for fam in ("Serif", "Sans"):
        pdfmetrics.registerFontFamily(
            fam,
            normal=fam,
            bold=f"{fam}-Bold",
            italic=f"{fam}-Italic",
            boldItalic=f"{fam}-BoldItalic",
        )


def styles() -> dict[str, ParagraphStyle]:
    body = ParagraphStyle(
        "body",
        fontName="Serif",
        fontSize=10.5,
        leading=15.5,
        alignment=TA_JUSTIFY,
        textColor=TEXT,
        spaceAfter=7,
    )
    cell = ParagraphStyle(
        "cell", fontName="Sans", fontSize=7.4, leading=9.4, alignment=TA_CENTER
    )
    return {
        "body": body,
        "bullet": ParagraphStyle(
            "bullet", parent=body, leftIndent=16, bulletIndent=4, spaceAfter=4
        ),
        "h1": ParagraphStyle(
            "h1",
            fontName="Sans-Bold",
            fontSize=12.5,
            leading=16,
            spaceBefore=14,
            spaceAfter=7,
            textColor=TEXT,
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName="Sans-Bold",
            fontSize=10.8,
            leading=14,
            spaceBefore=9,
            spaceAfter=5,
            textColor=TEXT,
        ),
        "title": ParagraphStyle(
            "title",
            fontName="Sans-Bold",
            fontSize=16,
            leading=21,
            alignment=TA_CENTER,
            spaceAfter=14,
            textColor=TEXT,
        ),
        "center": ParagraphStyle("center", parent=body, alignment=TA_CENTER),
        "small": ParagraphStyle(
            "small", parent=body, fontSize=9, leading=12.5, alignment=TA_LEFT
        ),
        "abstract": ParagraphStyle(
            "abstract",
            parent=body,
            fontSize=10,
            leading=14.5,
            leftIndent=14,
            rightIndent=14,
        ),
        "eq": ParagraphStyle(
            "eq", parent=body, alignment=TA_CENTER, spaceBefore=2, spaceAfter=6
        ),
        "caption": ParagraphStyle(
            "caption",
            fontName="Serif",
            fontSize=9,
            leading=12,
            alignment=TA_JUSTIFY,
            textColor=TEXT,
            spaceBefore=3,
            spaceAfter=12,
        ),
        "cell": cell,
        "cell_l": ParagraphStyle("cell_l", parent=cell, alignment=TA_LEFT),
        "cell_h": ParagraphStyle("cell_h", parent=cell, fontName="Sans-Bold"),
        "ref": ParagraphStyle(
            "ref",
            parent=body,
            fontSize=9.4,
            leading=13,
            leftIndent=18,
            firstLineIndent=-18,
            alignment=TA_LEFT,
            spaceAfter=3,
        ),
    }


# ------------------------------------------------------------ number format
def num(x: float, d: int = 3) -> str:
    return f"{x:.{d}f}".replace("-", "−")


def pm(m: float, s: float, d: int = 3) -> str:
    return f"{num(m, d)} ± {num(s, d)}"


def sgn(x: float, d: int = 3) -> str:
    return ("+" if x >= 0 else "") + num(x, d)


def pval(p: float) -> str:
    return "&lt; .001" if p < 0.001 else num(p, 3).lstrip("0")


def ci(r: pd.Series) -> str:
    return f"[{num(r['ci_low'])}, {num(r['ci_high'])}]"


def mpm(x: pd.Series) -> str:
    return pm(x.mean(), x.std(ddof=1))


# ------------------------------------------------------------------ layout
class Manuscript:
    """A flowable story with numbered tables/figures assigned from fixed keys."""

    def __init__(self, tables: list[str], figures: list[str]):
        register_fonts()
        self.s = styles()
        self.story: list = []
        self.tables, self.figures = tables, figures
        self.count = {"table": 0, "fig": 0}

    def tn(self, key: str) -> str:
        return f"Table {self.tables.index(key) + 1}"

    def fn(self, key: str) -> str:
        return f"Fig. {self.figures.index(key) + 1}"

    def p(self, text: str, style: str = "body") -> None:
        self.story.append(Paragraph(" ".join(text.split()), self.s[style]))

    def h(self, text: str, level: int = 1) -> None:
        self.story.append(CondPageBreak(3.2 * cm))
        self.story.append(Paragraph(text, self.s["h1" if level == 1 else "h2"]))

    def bullets(self, items: list[str]) -> None:
        for it in items:
            self.story.append(
                Paragraph(" ".join(it.split()), self.s["bullet"], bulletText="•")
            )

    def space(self, h: float) -> None:
        self.story.append(Spacer(1, h))

    def eq(self, text: str, number) -> None:
        t = Table(
            [[Paragraph(text, self.s["eq"]), Paragraph(f"({number})", self.s["body"])]],
            colWidths=[15.2 * cm, 1.4 * cm],
        )
        t.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ]
            )
        )
        self.story.append(t)

    def table(self, key, caption, header, rows, widths, left_cols: int = 1) -> None:
        self.count["table"] += 1
        assert self.count["table"] == self.tables.index(key) + 1, key
        assert abs(sum(widths) - WIDTH_CM) < 0.05, (key, sum(widths))
        s = self.s
        data = [[Paragraph(h, s["cell_h"]) for h in header]]
        for r in rows:
            data.append(
                [
                    Paragraph(c, s["cell_l"] if j < left_cols else s["cell"])
                    for j, c in enumerate(r)
                ]
            )
        t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("LINEABOVE", (0, 0), (-1, 0), 0.9, TEXT),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.5, RULE),
                    ("LINEBELOW", (0, -1), (-1, -1), 0.9, TEXT),
                    ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 2.2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        cap = Paragraph(
            f"<b>{self.tn(key)}</b> " + " ".join(caption.split()), s["caption"]
        )
        self.story.append(KeepTogether([cap, t, Spacer(1, 12)]))

    def figure(self, key, path: Path, caption: str, width_cm: float = WIDTH_CM) -> None:
        self.count["fig"] += 1
        assert self.count["fig"] == self.figures.index(key) + 1, key
        self.image(path, f"<b>{self.fn(key)}</b> " + caption, width_cm)

    def image(self, path: Path, caption: str, width_cm: float = WIDTH_CM) -> None:
        img = Image(str(path))
        ratio = img.imageHeight / img.imageWidth  # read first: loads the image lazily
        img.drawWidth, img.drawHeight = width_cm * cm, width_cm * cm * ratio
        cap = Paragraph(" ".join(caption.split()), self.s["caption"])
        self.story.append(KeepTogether([img, cap]))

    def build(self, out: Path, title: str, author: str, running_head: str) -> None:
        assert self.count == {"table": len(self.tables), "fig": len(self.figures)}

        def deco(canvas, doc):
            canvas.saveState()
            canvas.setFont("Sans", 7.5)
            canvas.setFillColor(MUTED)
            canvas.drawString(2.2 * cm, 1.2 * cm, running_head)
            canvas.drawRightString(A4[0] - 2.2 * cm, 1.2 * cm, str(doc.page))
            canvas.restoreState()

        doc = SimpleDocTemplate(
            str(out),
            pagesize=A4,
            leftMargin=2.2 * cm,
            rightMargin=2.2 * cm,
            topMargin=2.0 * cm,
            bottomMargin=2.0 * cm,
            title=title,
            author=author,
        )
        doc.build(self.story, onFirstPage=deco, onLaterPages=deco)


# ------------------------------------------------------------------ results
class Results:
    """Read-only access to the committed result CSVs under results/."""

    def __init__(self, res: Path):
        self.res = res
        self.s5 = pd.read_csv(res / "step5" / "summary_step5.csv")
        self.runs = pd.read_csv(res / "split" / "runs_split.csv")
        self.ceil = pd.read_csv(res / "split" / "ceiling_split.csv")
        self.stats = pd.read_csv(res / "stats" / "stats.csv")
        self.cs4 = pd.read_csv(res / "step4" / "summary_cold_start.csv")
        self.s6 = pd.read_csv(res / "step6" / "summary_step6.csv")
        self.s8 = pd.read_csv(res / "step8" / "summary_step8.csv")
        self.curve = pd.read_csv(res / "step7" / "curve_step7.csv")
        self.stop = pd.read_csv(res / "step7" / "stopping_step7.csv")

    def s5v(self, model: str, cal: str, metric: str) -> pd.Series:
        s5 = self.s5
        r = s5[
            (s5["label"] == model)
            & (s5["calibration"] == cal)
            & (s5["metric"] == metric)
        ]
        assert len(r) == 1, (model, cal, metric)
        return r.iloc[0]

    def r50(self, model: str, cal: str, metric: str) -> pd.Series:
        r = self.runs
        x = r[
            (r["split"] == "50/20/30")
            & (r["model"] == model)
            & (r["calibration"] == cal)
        ]
        assert len(x) == 5
        return x[metric]

    def st(self, comparison: str, metric: str) -> pd.Series:
        s = self.stats
        r = s[(s["comparison"] == comparison) & (s["metric"] == metric)]
        assert len(r) == 1, (comparison, metric)
        return r.iloc[0]

    def cs(self, policy: str, metric: str) -> pd.Series:
        r = self.cs4[(self.cs4["label"] == policy) & (self.cs4["metric"] == metric)]
        assert len(r) == 1
        return r.iloc[0]

    def ceiling(self, split: str) -> pd.Series:
        return self.ceil[self.ceil["split"] == split]["ceiling_in_band"]

    def no_in_band(self, split: str) -> float:
        c = self.ceil
        return c[c["split"] == split]["students_without_in_band"].mean()

    def max_auc_change(self) -> float:
        r = self.runs[self.runs["split"] == "50/20/30"]
        p = r.pivot_table(
            index=["model", "seed"], columns="calibration", values="test_ml_auc"
        )
        return float((p["platt"] - p["none"]).abs().max())

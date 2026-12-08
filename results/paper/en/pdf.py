"""Render a recorded Manuscript to PDF with reportlab, styled after the Springer
Nature journal template (sn-jnl): Times-like serif text, run-in abstract, numbered
bold headings, table captions above and figure captions below, booktabs rules."""

import re
from pathlib import Path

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
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .common import WIDTH_CM, Manuscript, Op

MPL_FONTS = Path(
    "/srv/pedago_ml/.venv/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf"
)
FONTSETS = {
    # STIX: a Times-compatible face with full Greek and math symbols (English)
    "stix": {
        "Serif": "STIXGeneral.ttf",
        "Serif-Bold": "STIXGeneralBol.ttf",
        "Serif-Italic": "STIXGeneralItalic.ttf",
        "Serif-BoldItalic": "STIXGeneralBolIta.ttf",
    },
    # DejaVu Serif: STIX lacks Vietnamese letters such as ạ, ế, ồ
    "dejavu": {
        "Serif": "DejaVuSerif.ttf",
        "Serif-Bold": "DejaVuSerif-Bold.ttf",
        "Serif-Italic": "DejaVuSerif-Italic.ttf",
        "Serif-BoldItalic": "DejaVuSerif-BoldItalic.ttf",
    },
}
COMBINING = re.compile("(.[\u0302\u0303\u0304])")  # STIX lacks these combining marks
TEXT = colors.black
MARGIN = (A4[0] / cm - WIDTH_CM) / 2


def accent(text: str) -> str:
    """Typeset letters with combining accents (p-hat, p-tilde, p-bar) in DejaVu."""
    return COMBINING.sub(r'<font name="Accent-Italic" size="-0.8">\1</font>', text)


def register_fonts(fontset: str) -> None:
    for name, file in FONTSETS[fontset].items():
        pdfmetrics.registerFont(TTFont(name, str(MPL_FONTS / file)))
    pdfmetrics.registerFont(
        TTFont("Accent-Italic", str(MPL_FONTS / "DejaVuSerif-Italic.ttf"))
    )
    pdfmetrics.registerFontFamily(
        "Serif",
        normal="Serif",
        bold="Serif-Bold",
        italic="Serif-Italic",
        boldItalic="Serif-BoldItalic",
    )


def styles() -> dict[str, ParagraphStyle]:
    body = ParagraphStyle(
        "body",
        fontName="Serif",
        fontSize=11,
        leading=15,
        alignment=TA_JUSTIFY,
        textColor=TEXT,
        spaceAfter=6,
    )
    cell = ParagraphStyle(
        "cell", fontName="Serif", fontSize=8.6, leading=10.4, alignment=TA_CENTER
    )
    small = ParagraphStyle("small", parent=body, fontSize=9.5, leading=12.5)
    return {
        "body": body,
        "bullet": ParagraphStyle(
            "bullet", parent=body, leftIndent=16, bulletIndent=4, spaceAfter=3
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=body,
            fontName="Serif-Bold",
            fontSize=13,
            leading=17,
            spaceBefore=14,
            spaceAfter=6,
            alignment=TA_LEFT,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=body,
            fontName="Serif-Bold",
            fontSize=11.5,
            leading=15,
            spaceBefore=9,
            spaceAfter=4,
            alignment=TA_LEFT,
        ),
        "title": ParagraphStyle(
            "title",
            parent=body,
            fontName="Serif-Bold",
            fontSize=17,
            leading=21,
            alignment=TA_LEFT,
            spaceAfter=12,
        ),
        "author": ParagraphStyle(
            "author", parent=body, fontSize=11.5, alignment=TA_LEFT
        ),
        "affil": ParagraphStyle("affil", parent=small, alignment=TA_LEFT, spaceAfter=2),
        "abstract": ParagraphStyle("abstract", parent=small, spaceAfter=5),
        "eq": ParagraphStyle("eq", parent=body, alignment=TA_CENTER, spaceAfter=0),
        "caption": ParagraphStyle(
            "caption", parent=small, alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=12
        ),
        "tcaption": ParagraphStyle(
            "tcaption", parent=small, alignment=TA_LEFT, spaceBefore=6, spaceAfter=4
        ),
        "cell": cell,
        "cell_l": ParagraphStyle("cell_l", parent=cell, alignment=TA_LEFT),
        "cell_h": ParagraphStyle("cell_h", parent=cell, fontName="Serif-Bold"),
        "ref": ParagraphStyle(
            "ref",
            parent=small,
            leftIndent=16,
            firstLineIndent=-16,
            alignment=TA_LEFT,
            spaceAfter=3,
        ),
    }


class PdfRenderer:
    def __init__(self, fontset: str = "stix") -> None:
        register_fonts(fontset)
        self.s = styles()
        if fontset == "dejavu":  # DejaVu is wider than STIX: smaller text and cells
            for name, st in self.s.items():
                f = 0.82 if name.startswith("cell") else 0.92
                st.fontSize, st.leading = st.fontSize * f, st.leading * f
        self.story: list = []

    def para(self, text: str, style: str = "body", **kw) -> None:
        text = accent(text)
        self.story.append(Paragraph(text, self.s[style], **kw))

    def front(self, a: Op) -> None:
        g = a.args
        self.story.append(Spacer(1, 6))
        self.para(g["title"], "title")
        names = []
        for au in g["authors"]:
            mark = ",".join(str(i) for i in au["affil"]) + (
                "*" if au["corresponding"] else ""
            )
            names.append(f"{au['first']} {au['last']}<super>{mark}</super>")
        self.para(", ".join(names), "author")
        for i, af in enumerate(g["affils"], 1):
            self.para(f"<super>{i}</super>{af}", "affil")
        self.story.append(Spacer(1, 10))

    def abstract(self, a: Op) -> None:
        self.para(
            f"<b>{self.labels['abstract']}</b>&nbsp;&nbsp;{a.args['text']}", "abstract"
        )
        kws = ", ".join(a.args["keywords"])
        self.para(f"<b>{self.labels['keywords']}</b>&nbsp;&nbsp;{kws}", "abstract")
        self.story.append(Spacer(1, 8))

    def h(self, a: Op) -> None:
        self.story.append(CondPageBreak(3.2 * cm))
        self.para(a.args["text"], "h1" if a.args["level"] == 1 else "h2")

    def eq(self, a: Op) -> None:
        t = Table(
            [
                [
                    Paragraph(accent(a.args["text"]), self.s["eq"]),
                    Paragraph(f"({a.args['number']})", self.s["body"]),
                ]
            ],
            colWidths=[(WIDTH_CM - 1.4) * cm, 1.4 * cm],
        )
        t.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        self.story.append(t)

    def table(self, a: Op) -> None:
        g, s = a.args, self.s
        data = [[Paragraph(accent(h), s["cell_h"]) for h in g["header"]]]
        for r in g["rows"]:
            data.append(
                [
                    Paragraph(
                        accent(c), s["cell_l"] if j < g["left_cols"] else s["cell"]
                    )
                    for j, c in enumerate(r)
                ]
            )
        t = Table(data, colWidths=[w * cm for w in g["widths"]], repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("LINEABOVE", (0, 0), (-1, 0), 0.8, TEXT),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.5, TEXT),
                    ("LINEBELOW", (0, -1), (-1, -1), 0.8, TEXT),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        cap = Paragraph(f"<b>{g['label']}</b>&nbsp;&nbsp;{g['caption']}", s["tcaption"])
        self.story.append(KeepTogether([cap, t, Spacer(1, 12)]))

    def figure(self, a: Op) -> None:
        g = a.args
        img = Image(str(g["path"]))
        ratio = img.imageHeight / img.imageWidth  # read first: loads the image lazily
        img.drawWidth, img.drawHeight = g["width_cm"] * cm, g["width_cm"] * cm * ratio
        cap = Paragraph(
            f"<b>{g['label']}</b>&nbsp;&nbsp;{g['caption']}", self.s["caption"]
        )
        self.story.append(KeepTogether([img, cap]))

    def render(self, m: Manuscript, out: Path, title: str, author: str) -> None:
        m.check()
        self.labels = m.labels
        for op in m.ops:
            k = op.kind
            if k == "p":
                self.para(op.args["text"])
            elif k == "bullets":
                for it in op.args["items"]:
                    self.para(it, "bullet", bulletText="•")
            elif k == "ref":
                self.para(op.args["text"], "ref")
            elif k == "appendix":
                self.story.append(PageBreak())
            else:
                getattr(self, k)(op)

        def deco(canvas, doc):
            canvas.saveState()
            canvas.setFont("Serif", 9)
            canvas.drawCentredString(A4[0] / 2, 1.2 * cm, str(doc.page))
            canvas.restoreState()

        doc = SimpleDocTemplate(
            str(out),
            pagesize=A4,
            leftMargin=MARGIN * cm,
            rightMargin=MARGIN * cm,
            topMargin=2.2 * cm,
            bottomMargin=2.2 * cm,
            title=title,
            author=author,
        )
        doc.build(self.story, onFirstPage=deco, onLaterPages=deco)

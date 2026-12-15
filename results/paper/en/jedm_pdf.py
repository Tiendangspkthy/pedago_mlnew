"""Render a recorded Manuscript to PDF in the layout of the Journal of Educational Data
Mining (JEDM) submission template: letter paper, 2.75 cm side and 2.25 cm top/bottom
margins, Times 12 pt body, sans-serif title, authors and small-capital numbered
headings, abstract between rules followed by "Keywords:", "Table N:" captions above
tables and "Figure N:" captions below figures, ACM-style references, page numbers.

STIX stands in for Times and DejaVu Sans for Helvetica (the fonts available here).
"""

import re
from itertools import groupby
from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak,
    HRFlowable,
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .common import WIDTH_CM, Manuscript, Op
from .pdf import MPL_FONTS, TEXT, PdfRenderer, accent

SIDE, TOP = 2.75, 2.25  # cm, from the JEDM instructions
TEXT_CM = letter[0] / cm - 2 * SIDE  # 16.09 cm
SCALE = TEXT_CM / WIDTH_CM  # table and figure widths are given for WIDTH_CM
SC = re.compile(r"<sc>(.*?)</sc>")
NUMBERED = re.compile(r"^((?:\d+|[A-Z])(?:\.\d+)*)\s+(.*)$")


def small_caps(text: str, size: float) -> str:
    """Typeset text in small capitals: lower-case letters (Vietnamese included) become
    smaller upper case; markup tags and entities are left alone."""
    small = f'<font size="{size * 0.78:.1f}">'
    out = []
    for tok in re.split(r"(<[^>]+>|&\w+;)", text):
        if tok.startswith(("<", "&")):
            out.append(tok)
            continue
        for low, run in groupby(tok, key=str.islower):
            run_s = "".join(run)
            out.append(small + run_s.upper() + "</font>" if low else run_s)
    return "".join(out)


def scripts(text: str, size: float) -> str:
    """Set script offsets relative to the font size (the reportlab default drops
    subscripts too far at 12 pt); for <sub>, a positive rise lowers the text."""
    text = text.replace("<sub>", f'<sub rise="{0.2 * size:.1f}">')
    return text.replace("<super>", f'<super rise="{0.36 * size:.1f}">')


def fmt(text: str, size: float) -> str:
    """Small capitals, script positions and accented letters for one paragraph."""
    text = SC.sub(lambda m: small_caps(m.group(1), size), text)
    return accent(scripts(text, size))


def register_sans() -> None:
    pdfmetrics.registerFont(TTFont("Sans", str(MPL_FONTS / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("Sans-Bold", str(MPL_FONTS / "DejaVuSans-Bold.ttf")))


def jedm_styles() -> dict[str, ParagraphStyle]:
    body = ParagraphStyle(
        "body",
        fontName="Serif",
        fontSize=12,
        leading=14.4,
        alignment=TA_JUSTIFY,
        textColor=TEXT,
        firstLineIndent=0.5 * cm,
    )
    sans = ParagraphStyle("sans", parent=body, fontName="Sans", firstLineIndent=0)
    small = ParagraphStyle("small", parent=body, fontSize=11, leading=13.2)
    cell = ParagraphStyle(
        "cell", fontName="Serif", fontSize=9.6, leading=11.2, alignment=TA_CENTER
    )
    return {
        "body": body,
        "noindent": ParagraphStyle("noindent", parent=body, firstLineIndent=0),
        "bullet": ParagraphStyle(
            "bullet",
            parent=body,
            firstLineIndent=0,
            leftIndent=18,
            bulletIndent=6,
            spaceBefore=2,
        ),
        "title": ParagraphStyle(
            "title", parent=sans, fontSize=17.5, leading=22, alignment=TA_LEFT
        ),
        "author": ParagraphStyle("author", parent=sans, fontSize=12.5, leading=16),
        "affil": ParagraphStyle("affil", parent=sans, fontSize=10, leading=12.5),
        "abstract": ParagraphStyle(
            "abstract", parent=small, firstLineIndent=0, spaceAfter=6
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=sans,
            fontSize=13,
            leading=16,
            alignment=TA_LEFT,
            spaceBefore=16,
            spaceAfter=8,
            keepWithNext=1,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=sans,
            fontSize=11.5,
            leading=14,
            alignment=TA_LEFT,
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=1,
        ),
        "eq": ParagraphStyle("eq", parent=body, alignment=TA_CENTER, firstLineIndent=0),
        "eqno": ParagraphStyle("eqno", parent=body, firstLineIndent=0),
        "caption": ParagraphStyle(
            "caption",
            parent=small,
            firstLineIndent=0,
            leftIndent=0.6 * cm,
            rightIndent=0.6 * cm,
            spaceBefore=4,
            spaceAfter=14,
        ),
        "tcaption": ParagraphStyle(
            "tcaption",
            parent=small,
            firstLineIndent=0,
            leftIndent=0.6 * cm,
            rightIndent=0.6 * cm,
            spaceBefore=8,
            spaceAfter=6,
        ),
        "cell": cell,
        "cell_l": ParagraphStyle("cell_l", parent=cell, alignment=TA_LEFT),
        "cell_h": ParagraphStyle("cell_h", parent=cell, fontName="Serif-Bold"),
        "ref": ParagraphStyle(
            "ref",
            parent=small,
            fontSize=10.5,
            leading=12.6,
            firstLineIndent=-0.5 * cm,
            leftIndent=0.5 * cm,
            alignment=TA_LEFT,
            spaceAfter=4,
        ),
    }


def jedm_text(s: str) -> str:
    """JEDM spells out "Figure" in labels and cross-references."""
    return re.sub(r"\bFig\. ", "Figure ", s)


def _map_strings(x):
    if isinstance(x, str):
        return jedm_text(x)
    if isinstance(x, list):
        return [_map_strings(v) for v in x]
    return x


class JedmPdfRenderer(PdfRenderer):
    def __init__(self, fontset: str = "stix") -> None:
        super().__init__(fontset=fontset)
        register_sans()
        self.s = jedm_styles()
        if fontset == "dejavu":  # DejaVu (Vietnamese) is wider than STIX
            for name, st in self.s.items():
                f = 0.85 if name.startswith("cell") else 0.92
                st.fontSize *= f  # leading kept: room for stacked diacritics
        self.indent = False  # no first-line indent right after a heading or float

    def para(self, text: str, style: str = "body", **kw) -> None:
        if style == "body":
            style = "body" if self.indent else "noindent"
            self.indent = True
        self.story.append(
            Paragraph(fmt(text, self.s[style].fontSize), self.s[style], **kw)
        )

    def front(self, a: Op) -> None:
        g = a.args
        self.story.append(Spacer(1, 1.2 * cm))
        self.para(g["title"], "title")
        self.story.append(Spacer(1, 14))
        cells = []
        for au in g["authors"]:
            lines = [Paragraph(f"{au['first']} {au['last']}", self.s["author"])]
            for i in au["affil"]:
                lines.append(Paragraph(g["affils"][i - 1], self.s["affil"]))
            if au.get("email"):
                lines.append(Paragraph(au["email"], self.s["affil"]))
            cells.append(lines)
        if cells:
            ncol = min(len(cells), 3)
            rows = [cells[i : i + ncol] for i in range(0, len(cells), ncol)]
            rows[-1] += [""] * (ncol - len(rows[-1]))
            t = Table(rows, colWidths=[TEXT_CM / ncol * cm] * ncol)
            t.setStyle(
                TableStyle(
                    [
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 0.2 * cm),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ]
                )
            )
            self.story.append(t)
        self.story.append(Spacer(1, 18))

    def abstract(self, a: Op) -> None:
        rule = HRFlowable(width="100%", thickness=0.7, color=TEXT)
        self.story.append(rule)
        self.story.append(Spacer(1, 6))
        self.para(a.args["text"], "abstract")
        kws = ", ".join(a.args["keywords"])
        self.para(f"<b>{self.labels['keywords']}:</b> {kws}", "abstract")
        self.story.append(HRFlowable(width="100%", thickness=0.7, color=TEXT))
        self.story.append(Spacer(1, 4))

    def h(self, a: Op) -> None:
        text, level = a.args["text"], a.args["level"]
        style = "h1" if level == 1 else "h2"
        size = self.s[style].fontSize
        text = re.sub(r"^Appendix ([A-Z]) ", r"\1 ", text)
        num = NUMBERED.match(text)
        title = num.group(2) if num else text
        title = small_caps(title, size)  # JEDM levels 1-2; level 3 is not used
        label = f"{num.group(1)}.&nbsp;&nbsp;&nbsp;" if num else ""
        self.story.append(CondPageBreak(3.5 * cm))
        self.story.append(Paragraph(label + fmt(title, size), self.s[style]))
        self.indent = False

    def _headings(self) -> list:
        """Pop the headings that directly precede a float, to keep them with it
        (reportlab's keepWithNext does not apply when the next item is KeepTogether)."""
        out: list = []
        while (
            self.story
            and isinstance(self.story[-1], Paragraph)
            and self.story[-1].style.name in ("h1", "h2")
        ):
            out.insert(0, self.story.pop())
        return out

    def eq(self, a: Op) -> None:
        t = Table(
            [
                [
                    Paragraph(fmt(a.args["text"], 12), self.s["eq"]),
                    Paragraph(f"({a.args['number']})", self.s["eqno"]),
                ]
            ],
            colWidths=[(TEXT_CM - 1.4) * cm, 1.4 * cm],
        )
        t.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        self.story.append(t)
        self.indent = False

    def table(self, a: Op) -> None:
        g, s = a.args, self.s
        size = s["cell"].fontSize
        data = [[Paragraph(fmt(h, size), s["cell_h"]) for h in g["header"]]]
        for r in g["rows"]:
            data.append(
                [
                    Paragraph(
                        fmt(c, size), s["cell_l"] if j < g["left_cols"] else s["cell"]
                    )
                    for j, c in enumerate(r)
                ]
            )
        widths = [w * SCALE * cm for w in g["widths"]]
        t = Table(data, colWidths=widths, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("LINEABOVE", (0, 0), (-1, 0), 0.8, TEXT),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.5, TEXT),
                    ("LINEBELOW", (0, -1), (-1, -1), 0.8, TEXT),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        cap = Paragraph(fmt(f"{g['label']}: {g['caption']}", 11), s["tcaption"])
        # long tables may break across pages (header row repeated); short ones may not
        _, height = t.wrap(TEXT_CM * cm, letter[1])
        if height < 12 * cm:
            self.story.append(KeepTogether(self._headings() + [cap, t, Spacer(1, 14)]))
        else:
            self.story += [CondPageBreak(6 * cm), cap, t, Spacer(1, 14)]

    def figure(self, a: Op) -> None:
        g = dict(a.args)
        g["width_cm"] = g["width_cm"] * SCALE
        img = Image(str(g["path"]))
        ratio = img.imageHeight / img.imageWidth  # read first: loads the image lazily
        img.drawWidth, img.drawHeight = g["width_cm"] * cm, g["width_cm"] * cm * ratio
        cap = Paragraph(fmt(f"{g['label']}: {g['caption']}", 11), self.s["caption"])
        self.story.append(KeepTogether(self._headings() + [img, cap]))

    def render(self, m: Manuscript, out: Path, title: str, author: str) -> None:
        m.check()
        self.labels = m.labels
        for op in m.ops:
            op.args = {k: _map_strings(v) for k, v in op.args.items()}
            k = op.kind
            if k == "p":
                self.para(op.args["text"])
            elif k == "bullets":
                for it in op.args["items"]:
                    self.para(it, "bullet", bulletText="•")
                self.story.append(Spacer(1, 4))
                self.indent = False
            elif k == "ref":
                self.para(op.args["text"], "ref")
            elif k == "appendix":
                continue  # JEDM: appendices follow the conclusion without a page break
            else:
                getattr(self, k)(op)
                if k in ("table", "figure"):
                    self.indent = False

        def deco(canvas, doc):
            canvas.saveState()
            canvas.setFont("Serif", 11)
            canvas.drawCentredString(letter[0] / 2, 1.2 * cm, str(doc.page))
            canvas.restoreState()

        doc = SimpleDocTemplate(
            str(out),
            pagesize=letter,
            leftMargin=SIDE * cm,
            rightMargin=SIDE * cm,
            topMargin=TOP * cm,
            bottomMargin=TOP * cm,
            title=title,
            author=author,
        )
        doc.build(self.story, onFirstPage=deco, onLaterPages=deco)

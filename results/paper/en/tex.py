"""Render a recorded Manuscript as LaTeX for the Springer Nature template (sn-jnl,
APA option). The output is pure ASCII, so it compiles with pdfLaTeX on Overleaf.

Usage on Overleaf: open the official "Springer Nature LaTeX Template", upload
main.tex and the figures/ folder from the zip, and compile with pdfLaTeX.
"""

import re
import shutil
import zipfile
from pathlib import Path

from .common import WIDTH_CM, Manuscript, Op

TAGS = {
    "i": "\\textit{",
    "b": "\\textbf{",
    "sub": "\\textsubscript{",
    "super": "\\textsuperscript{",
    "sc": "\\textsc{",
}
SPECIAL = {
    "\\": "\\textbackslash{}",
    "{": "\\{",
    "}": "\\}",
    "$": "\\$",
    "&": "\\&",
    "%": "\\%",
    "#": "\\#",
    "_": "\\_",
    "^": "\\^{}",
    "~": "\\~{}",
    "<": "$<$",
    ">": "$>$",
    "|": "$|$",
}
COMBINING = {"̂": "hat", "̃": "tilde", "̄": "bar"}
UNICODE = {
    "±": "$\\pm$",
    "·": "$\\cdot$",
    "×": "$\\times$",
    "š": "\\v{s}",
    "á": "\\'a",
    "ö": '\\"o',
    "é": "\\'e",
    "Ī": "$\\bar{I}$",
    "ȳ": "$\\bar{y}$",
    "Δ": "$\\Delta$",
    "Σ": "$\\Sigma$",
    "α": "$\\alpha$",
    "β": "$\\beta$",
    "θ": "$\\theta$",
    "λ": "$\\lambda$",
    "π": "$\\pi$",
    "σ": "$\\sigma$",
    "τ": "$\\tau$",
    "–": "--",
    "—": "---",
    "“": "``",
    "”": "''",
    "‘": "`",
    "’": "'",
    "†": "$^{\\dagger}$",
    "→": "$\\rightarrow$",
    "∈": "$\\in$",
    "−": "$-$",
    "≈": "$\\approx$",
    "≤": "$\\le$",
    "≥": "$\\ge$",
    "•": "$\\bullet$",
}
TOKEN = re.compile(r"<(/?)(i|b|sub|super|sc)>|<br\s*/>")


def _text(s: str) -> str:
    s = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    s = s.replace("&nbsp;", "\x00")
    s = "".join(SPECIAL.get(c, c) for c in s)
    s = re.sub(
        ".([̂̃̄])", lambda m: f"$\\{COMBINING[m.group(1)]}{{{m.group(0)[0]}}}$", s
    )
    s = "".join(UNICODE.get(c, c) for c in s)
    s = s.replace("\x00", "~").replace("$$", "")  # merge adjacent math runs
    bad = sorted({c for c in s if ord(c) > 127})
    assert not bad, f"no LaTeX mapping for {bad}"
    return s


def tex(markup: str) -> str:
    """Convert reportlab paragraph markup to LaTeX."""
    out, pos = [], 0
    for m in TOKEN.finditer(markup):
        out.append(_text(markup[pos : m.start()]))
        if m.group(2) is None:
            out.append("\\newline ")
        else:
            out.append("}" if m.group(1) else TAGS[m.group(2)])
        pos = m.end()
    out.append(_text(markup[pos:]))
    s = "".join(out)
    assert s.count("{") - s.count("\\{") == s.count("}") - s.count("\\}"), markup
    return s


def bib_label(ref: str) -> str:
    """natbib author-year label, e.g. "Chen et~al.(2005)"."""
    head, year = ref.split(" (")[0], re.search(r"\((\d{4})", ref).group(1)
    names = re.findall(r"(?:^|, |&amp; )([^,&]+?), (?:[A-Z]\.)", head)
    surname = [tex(n.strip()) for n in names] or [tex(head.split(",")[0])]
    if len(surname) == 1:
        who = surname[0]
    elif len(surname) == 2:
        who = f"{surname[0]} and {surname[1]}"
    else:
        who = f"{surname[0]} et~al."
    return f"{who}({year})"


class TexRenderer:
    def __init__(self, fig_out: str = "figures") -> None:
        self.lines: list[str] = []
        self.figs: list[Path] = []
        self.fig_out = fig_out
        self.in_appendix = False
        self.refs: list[str] = []

    def w(self, *s: str) -> None:
        self.lines.extend(s)

    def front(self, a: Op) -> None:
        g = a.args
        self.w(f"\\title[{tex(g['short_title'])}]{{{tex(g['title'])}}}", "")
        for au in g["authors"]:
            star = "*" if au["corresponding"] else ""
            ids = ",".join(str(i) for i in au["affil"])
            line = f"\\author{star}[{ids}]{{\\fnm{{{tex(au['first'])}}} \\sur{{{tex(au['last'])}}}}}"
            if au.get("email"):
                line += f"\\email{{{tex(au['email'])}}}"
            self.w(line)
        self.w("")
        for i, af in enumerate(g["affils"], 1):
            star = "*" if i == 1 else ""
            self.w(f"\\affil{star}[{i}]{{{tex(af)}}}")
        self.w("")

    def abstract(self, a: Op) -> None:
        self.w(
            f"\\abstract{{{tex(a.args['text'])}}}",
            "",
            f"\\keywords{{{', '.join(tex(k) for k in a.args['keywords'])}}}",
            "",
            "\\maketitle",
            "",
        )

    def h(self, a: Op) -> None:
        text, level = a.args["text"], a.args["level"]
        if text in ("Abstract", "References"):
            return
        text = re.sub(r"^Appendix [A-Z] ", "", text)
        numbered = re.match(r"^\d+(\.\d+)?\s+", text)
        title = tex(text[numbered.end() :] if numbered else text)
        cmd = "section" if level == 1 else "subsection"
        star = "" if (numbered or self.in_appendix) else "*"
        self.w(f"\\{cmd}{star}{{{title}}}", "")

    def p(self, a: Op) -> None:
        self.w(tex(a.args["text"]), "")

    def bullets(self, a: Op) -> None:
        self.w("\\begin{itemize}")
        self.w(*[f"\\item {tex(it)}" for it in a.args["items"]])
        self.w("\\end{itemize}", "")

    def eq(self, a: Op) -> None:
        self.w(
            "\\begin{equation}",
            a.args["tex"] + f" \\tag{{{a.args['number']}}}",
            "\\end{equation}",
            "",
        )

    def table(self, a: Op) -> None:
        g = a.args
        spec = []
        for j, wd in enumerate(g["widths"]):
            align = "\\raggedright" if j < g["left_cols"] else "\\centering"
            spec.append(
                f">{{{align}\\arraybackslash}}"
                f"p{{\\dimexpr {wd / WIDTH_CM:.3f}\\linewidth-2\\tabcolsep\\relax}}"
            )
        header = " & ".join(f"\\textbf{{{tex(h)}}}" for h in g["header"])
        self.w(
            "\\begin{table}[htbp]",
            f"\\caption{{{tex(g['caption'])}}}",
            "\\footnotesize",
            f"\\begin{{tabular}}{{@{{}}{''.join(spec)}@{{}}}}",
            "\\toprule",
            header + " \\\\",
            "\\midrule",
        )
        # "{}" stops a row that starts with "[" being read as the optional arg of \\
        self.w(*["{}" + " & ".join(tex(c) for c in r) + " \\\\" for r in g["rows"]])
        self.w("\\bottomrule", "\\end{tabular}", "\\end{table}", "")

    def figure(self, a: Op) -> None:
        g = a.args
        src = g["path"].with_suffix(".pdf")
        src = src if src.exists() else g["path"]
        self.figs.append(src)
        width = min(g["width_cm"] / WIDTH_CM, 1.0)
        self.w(
            "\\begin{figure}[htbp]",
            "\\centering",
            f"\\includegraphics[width={width:.2f}\\textwidth]{{{self.fig_out}/{src.name}}}",
            f"\\caption{{{tex(g['caption'])}}}",
            "\\end{figure}",
            "",
        )

    def ref(self, a: Op) -> None:
        self.refs.append(a.args["text"])

    def flush_refs(self) -> None:
        if not self.refs:
            return
        self.w("\\begin{thebibliography}{}")
        for i, r in enumerate(self.refs, 1):
            self.w(f"\\bibitem[{{{bib_label(r)}}}]{{ref{i}}} {tex(r)}")
        self.w("\\end{thebibliography}", "")
        self.refs = []

    def appendix(self, a: Op) -> None:
        self.flush_refs()
        self.in_appendix = True
        self.w("\\begin{appendices}", "")

    def render(self, m: Manuscript, out_dir: Path, title: str) -> Path:
        m.check()
        self.w(
            "% Generated by results/paper/en/build.py -- edit the Python sources instead.",
            "% Compile with pdfLaTeX inside the Springer Nature LaTeX template (sn-jnl.cls).",
            "\\documentclass[pdflatex,sn-apa]{sn-jnl}",
            "",
            "\\usepackage{graphicx}",
            "\\usepackage{amsmath,amssymb}",
            "\\usepackage{booktabs}",
            "\\usepackage{array}",
            "",
            "\\raggedbottom",
            "",
            "\\begin{document}",
            "",
        )
        for op in m.ops:
            getattr(self, op.kind)(op)
        self.flush_refs()
        if self.in_appendix:
            self.w("\\end{appendices}", "")
        self.w("\\end{document}")
        return self._write(out_dir)

    def _write(self, out_dir: Path) -> Path:
        body = "\n".join(self.lines) + "\n"
        assert body.isascii()
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / self.fig_out).mkdir(exist_ok=True)
        (out_dir / "main.tex").write_text(body)
        for f in self.figs:
            shutil.copy(f, out_dir / self.fig_out / f.name)
        zpath = out_dir.with_suffix(".zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(out_dir.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(out_dir.parent))
        return zpath

"""Number formatting, the manuscript recorder and result access (English manuscript).

The manuscript is recorded as a list of operations; pdf.py renders it with reportlab
and tex.py renders it as LaTeX for the Springer Nature template (sn-jnl).
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

WIDTH_CM = 16.6  # text width used for table column widths and figure sizes


# ------------------------------------------------------------ number format
# "en": 0.655, p < .001, [a, b]; "vi" (TCVN): 0,655, p < 0,001, [a; b]
LOCALE = {"lang": "en"}
LABELS = {
    "en": {
        "table": "Table",
        "fig": "Fig.",
        "abstract": "Abstract",
        "keywords": "Keywords",
    },
    "vi": {
        "table": "Bảng",
        "fig": "Hình",
        "abstract": "Tóm tắt",
        "keywords": "Từ khóa",
    },
}


def set_locale(lang: str) -> None:
    assert lang in LABELS, lang
    LOCALE["lang"] = lang


def num(x: float, d: int = 3) -> str:
    s = f"{x:.{d}f}".replace("-", "−")
    return s.replace(".", ",") if LOCALE["lang"] == "vi" else s


def pm(m: float, s: float, d: int = 3) -> str:
    return f"{num(m, d)} ± {num(s, d)}"


def sgn(x: float, d: int = 3) -> str:
    return ("+" if x >= 0 else "") + num(x, d)


def pval(p: float) -> str:
    if LOCALE["lang"] == "vi":
        return "&lt; 0,001" if p < 0.001 else num(p, 3)
    return "&lt; .001" if p < 0.001 else num(p, 3).lstrip("0")


def ci(r: pd.Series) -> str:
    sep = "; " if LOCALE["lang"] == "vi" else ", "
    return f"[{num(r['ci_low'])}{sep}{num(r['ci_high'])}]"


def mpm(x: pd.Series) -> str:
    return pm(x.mean(), x.std(ddof=1))


# ------------------------------------------------------------------ layout
@dataclass
class Op:
    kind: str
    args: dict[str, Any] = field(default_factory=dict)


class Manuscript:
    """Records the manuscript; numbers tables/figures from fixed keys."""

    def __init__(
        self,
        tables: list[str],
        figures: list[str],
        app_tables: dict[str, str] | None = None,
    ):
        self.ops: list[Op] = []
        self.tables, self.figures = tables, figures
        self.app_tables = app_tables or {}  # appendix tables: key -> "B1", ...
        self.count = {"table": 0, "fig": 0}
        self.labels = LABELS[LOCALE["lang"]]

    def _add(self, kind: str, **args: Any) -> None:
        self.ops.append(Op(kind, args))

    def tn(self, key: str) -> str:
        if key in self.app_tables:
            return f"{self.labels['table']} {self.app_tables[key]}"
        return f"{self.labels['table']} {self.tables.index(key) + 1}"

    def fn(self, key: str) -> str:
        return f"{self.labels['fig']} {self.figures.index(key) + 1}"

    def front(
        self, title: str, short_title: str, authors: list[dict], affils: list[str]
    ):
        """authors: [{"first", "last", "affil": [1-based ids], "corresponding": bool}]."""
        self._add(
            "front",
            title=title,
            short_title=short_title,
            authors=authors,
            affils=affils,
        )

    def abstract(self, text: str, keywords: list[str]) -> None:
        self._add("abstract", text=" ".join(text.split()), keywords=keywords)

    def p(self, text: str) -> None:
        self._add("p", text=" ".join(text.split()))

    def h(self, text: str, level: int = 1) -> None:
        self._add("h", text=text, level=level)

    def bullets(self, items: list[str]) -> None:
        self._add("bullets", items=[" ".join(it.split()) for it in items])

    def eq(self, text: str, number, tex: str) -> None:
        self._add("eq", text=" ".join(text.split()), number=str(number), tex=tex)

    def table(self, key, caption, header, rows, widths, left_cols: int = 1) -> None:
        if key not in self.app_tables:
            self.count["table"] += 1
            assert self.count["table"] == self.tables.index(key) + 1, key
        assert abs(sum(widths) - WIDTH_CM) < 0.05, (key, sum(widths))
        self._add(
            "table",
            label=self.tn(key),
            caption=" ".join(caption.split()),
            header=header,
            rows=rows,
            widths=widths,
            left_cols=left_cols,
        )

    def figure(self, key, path: Path, caption: str, width_cm: float = WIDTH_CM) -> None:
        self.count["fig"] += 1
        assert self.count["fig"] == self.figures.index(key) + 1, key
        self.image(path, self.fn(key), caption, width_cm)

    def image(self, path: Path, label: str, caption: str, width_cm: float = WIDTH_CM):
        self._add(
            "figure",
            path=Path(path),
            label=label,
            caption=" ".join(caption.split()),
            width_cm=width_cm,
        )

    def ref(self, text: str) -> None:
        self._add("ref", text=text)

    def appendix(self) -> None:
        self._add("appendix")

    def check(self) -> None:
        assert self.count == {"table": len(self.tables), "fig": len(self.figures)}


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
        self.wcmp = pd.read_csv(res / "stats" / "w_comparison.csv")
        self.seedvar = pd.read_csv(res / "stats" / "model_seed_variability.csv")
        self.sim = pd.read_csv(res / "stats" / "sim_summary.csv").set_index("policy")
        self.simt = pd.read_csv(res / "stats" / "sim_tests.csv")
        self.h2 = pd.read_csv(res / "stats" / "second_dataset_history.csv")
        self.c2 = pd.read_csv(res / "stats" / "second_dataset_cold.csv")
        self.t2 = pd.read_csv(res / "stats" / "elo_ecpe_tests.csv")

    def wtest(self, model: str, metric: str) -> pd.Series:
        w = self.wcmp
        r = w[
            (w["comparison"] == f"ZPD w=1 vs w=0.6 ({model}, Platt)")
            & (w["metric"] == metric)
        ]
        assert len(r) == 1, (model, metric)
        return r.iloc[0]

    def sim_test(self, policy: str, metric: str) -> pd.Series:
        t = self.simt
        r = t[(t["comparison"] == f"{policy} vs cat") & (t["metric"] == metric)]
        assert len(r) == 1, (policy, metric)
        return r.iloc[0]

    def hist2(self, ds: str, model: str) -> pd.Series:
        r = self.h2[(self.h2["dataset"] == ds) & (self.h2["model"] == model)]
        assert len(r) == 1, (ds, model)
        return r.iloc[0]

    def cold2(self, ds: str, policy: str) -> pd.Series:
        r = self.c2[(self.c2["dataset"] == ds) & (self.c2["policy"] == policy)]
        assert len(r) == 1, (ds, policy)
        return r.iloc[0]

    def test2(self, comparison: str, metric: str) -> pd.Series:
        t = self.t2
        r = t[(t["comparison"] == comparison) & (t["metric"] == metric)]
        assert len(r) == 1, (comparison, metric)
        return r.iloc[0]

    def sv(self, model: str, metric: str) -> pd.Series:
        s = self.seedvar
        r = s[(s["model"] == model) & (s["metric"] == metric)]
        assert len(r) == 1, (model, metric)
        return r.iloc[0]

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
        # stats.csv still names the mastery model "KT" (its display name is Mastery-LR)
        comparison = comparison.replace("Mastery-LR", "KT")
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

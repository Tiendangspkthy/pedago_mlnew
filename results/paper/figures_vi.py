"""Vietnamese versions of the paper figures (Hình 2-5, A1).

    PYTHONPATH=. .venv/bin/python results/paper/figures_vi.py results

Re-runs the original plotting functions of make_step5/6/7/8 on the committed
CSVs, then translates every text in the figure (titles, labels, legends) and
switches tick labels to the Vietnamese decimal comma before saving. The data
and the plotting code are unchanged, only the text.
Writes results/paper/figures/vi_hinh*.png/.pdf.
"""

import importlib
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.figure as mfig  # noqa: E402
import matplotlib.text as mtext  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FixedFormatter, FixedLocator  # noqa: E402

RES = Path(sys.argv[1])
sys.path.insert(0, str(RES))

# the results/ scripts are loaded by name (local modules, not packages)
make_step5, make_step6, make_step7, make_step8 = (
    importlib.import_module(f"make_step{i}") for i in (5, 6, 7, 8)
)

VI = {
    "ZPD band": "Vùng ZPD",
    "Mean predicted P(correct)": "Xác suất dự đoán trung bình",
    "Observed correct rate": "Tỉ lệ trả lời đúng quan sát",
    "Uncalibrated": "Không hiệu chuẩn",
    "Isotonic": "Hồi quy đơn điệu",
    "random": "ngẫu nhiên",
    "ZPD in-band rate (oracle)": "Tỉ lệ thuộc vùng ZPD",
    "target": "mục tiêu",
    "ZPD weight w": "Trọng số sư phạm w",
    "Realized accuracy": "Tỉ lệ trả lời đúng thực tế",
    "default max = 10": "mặc định: tối đa 10 câu",
    "Questions answered": "Số câu hỏi đã trả lời",
    "θ RMSE vs oracle": "RMSE của θ",
    "Random": "Ngẫu nhiên",
    "Fixed order": "Bộ câu hỏi cố định",
    "CAT (max info)": "CAT (thông tin cực đại)",
    "ZPD weighted": "ZPD – chế độ trọng số",
    "ZPD filter": "ZPD – chế độ lọc",
    "Average questions asked (max 20)": "Số câu hỏi trung bình (tối đa 20)",
    "In-band rate (oracle)": "Tỉ lệ thuộc vùng",
    "History-based: ZPD rerank (Platt, top-2)": "Có dữ liệu lịch sử: xếp hạng lại ZPD (Platt, top-2)",
    "ceiling": "cận trên",
    "Cold-start: question selection (10 questions)": "Khởi đầu lạnh: lựa chọn câu hỏi (10 câu)",
    "target p*": "mục tiêu p*",
}
BANDS = {
    "hard": "khó",
    "narrow": "hẹp",
    "default": "mặc định",
    "wide": "rộng",
    "easy": "dễ",
}
NUM = re.compile(r"^[−\-]?\d+(\.\d+)?$")


def translate(s: str) -> str:
    if s in VI:
        return VI[s]
    if NUM.match(s):
        return s.replace(".", ",")
    first, *rest = s.split("\n")
    if first in BANDS and rest:  # "hard\n[0.45, 0.65]\np*=0.55"
        body = "\n".join(rest)
        body = re.sub(r"\[([\d.]+), ([\d.]+)\]", r"[\1; \2]", body)
        body = body.replace("p*=", "p* = ").replace(".", ",")
        return BANDS[first] + "\n" + body
    return s


def _ticks(ax) -> None:
    for axis in (ax.xaxis, ax.yaxis):
        locs = axis.get_majorticklocs()
        labels = [translate(t.get_text()) for t in axis.get_majorticklabels()]
        if len(labels) == len(locs) and any(labels):
            lim = axis.get_view_interval()
            axis.set_major_locator(FixedLocator(locs))
            axis.set_major_formatter(FixedFormatter(labels))
            axis.set_view_interval(*sorted(lim), ignore=True)


def save_vi(fig, name: str) -> None:
    fig.canvas.draw()
    for ax in fig.axes:
        _ticks(ax)
    for t in fig.findobj(mtext.Text):
        s = t.get_text()
        if s:
            t.set_text(translate(s))
    out = RES / "paper" / "figures" / name
    ORIG_SAVE(fig, out.with_suffix(".png"), dpi=200, bbox_inches="tight")
    ORIG_SAVE(fig, out.with_suffix(".pdf"), bbox_inches="tight")


ORIG_SAVE = mfig.Figure.savefig
TARGET: list[str] = []


def _patched(self, path, *args, **kwargs):  # called twice per figure (.png, .pdf)
    if str(path).endswith(".png"):
        save_vi(self, TARGET[0])


def main() -> None:
    mfig.Figure.savefig = _patched
    tmp = Path("/dev/null/unused.png")  # never written: savefig is patched
    s8 = pd.read_csv(RES / "step8" / "summary_step8.csv")
    jobs = [
        (
            "vi_hinh2_do_tin_cay",
            lambda: make_step5.reliability_figure(
                pd.read_csv(RES / "step5" / "reliability_step5.csv"), tmp
            ),
        ),
        (
            "vi_hinh3_rmse_khoi_dau_lanh",
            lambda: make_step7.curve_figure(
                pd.read_csv(RES / "step7" / "curve_step7.csv"), tmp
            ),
        ),
        (
            "vi_hinh4_trong_so_w",
            lambda: make_step6.figure(
                pd.read_csv(RES / "step6" / "summary_step6.csv"), tmp
            ),
        ),
        (
            "vi_hinh5_vung_muc_tieu",
            lambda: make_step8.figure(
                s8[s8["part"] == "history"].reset_index(drop=True),
                s8[s8["part"] == "cold_start"].reset_index(drop=True),
                tmp,
            ),
        ),
        (
            "vi_hinhA1_quy_tac_dung",
            lambda: make_step7.stopping_figure(
                pd.read_csv(RES / "step7" / "stopping_step7.csv"), tmp
            ),
        ),
    ]
    for name, job in jobs:
        TARGET[:] = [name]
        job()
        print("wrote", name)


if __name__ == "__main__":
    main()

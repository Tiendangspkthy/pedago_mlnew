"""Figure 1: framework diagram.

    python fig1_framework.py OUT.png [vi|en]

Labels are written in Vietnamese; with "en" each one is replaced from EN.
"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

TEXT, MUTED = "#191919", "#666666"
FILL, EDGE = "#e8f1fc", "#257de0"  # framework components
KEY_FILL = "#cce3fd"  # the pedagogical layer (contribution)
EVAL_FILL, EVAL_EDGE = "#f4f4f4", "#9c9c9c"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)
ax.axis("off")
LANG = sys.argv[2] if len(sys.argv) > 2 else "vi"
EN = {
    "Giai đoạn 1 – Chẩn đoán năng lực khi khởi đầu lạnh (người học mới)": "Phase 1 – Cold-start ability diagnosis (new learner)",
    "Ngân hàng câu hỏi\n+ độ khó Rasch β\n(ước lượng từ dữ\nliệu học sinh trước)": "Item bank\n+ Rasch difficulty β\n(estimated from\nprevious students)",
    "Phân phối\nhậu nghiệm của θ\n(lưới 81 điểm, tiên\nnghiệm N(0, 1))": "Posterior\ndistribution of θ\n(81-point grid,\nprior N(0, 1))",
    "Chọn câu hỏi tiếp theo\nI(θ) − λ·D\n+ ràng buộc ZPD\n(chế độ lọc / trọng số)": "Next-item selection\nI(θ) − λ·D\n+ ZPD constraint\n(filter / weighted)",
    "Quy tắc dừng\nVar(θ) < ngưỡng\nhoặc đạt số câu\ntối đa": "Stopping rule\nVar(θ) < threshold\nor maximum test\nlength reached",
    "người học trả lời → cập nhật phân phối hậu nghiệm": "learner responds → posterior update",
    "Giai đoạn 2 – Đề xuất câu hỏi khi có dữ liệu lịch sử": "Phase 2 – History-based question recommendation",
    "Dữ liệu\nlịch sử\n(người học ×\ncâu hỏi)": "Interaction\nhistory\n(learner × item)",
    "Mô hình dự đoán\nbất kỳ: P(đúng)\n(Rasch, XGBoost,\nKT, NCF)": "Any predictive\nmodel: P(correct)\n(Rasch, XGBoost,\nKT, NCF)",
    "Hiệu chuẩn\nxác suất\n(Platt)": "Probability\ncalibration\n(Platt)",
    "Xếp hạng lại\n(1 − w)·p + w·s(p)\ns: điểm phù hợp\nvùng ZPD / Flow": "Re-ranking\n(1 − w)·p + w·s(p)\ns: ZPD / Flow\nband score",
    "Đề xuất\ntop-k": "Top-k\nitems",
    "θ ước lượng + dữ liệu lịch sử tích lũy": "estimated θ + accumulated history",
    "Đánh giá độc lập\n\n• Mô hình tham chiếu\n  (oracle) Rasch ước lượng\n  trên toàn bộ dữ liệu\n\n"
    "• Tỉ lệ trả lời đúng\n  thực tế (không phụ\n  thuộc mô hình)\n\n• Cận trên top-k và mức\n  cải thiện chuẩn hóa\n\n"
    "• RMSE và độ chệch\n  của θ\n\n• Kiểm định ghép cặp\n  theo học sinh (Holm)": "Independent evaluation\n\n• Oracle Rasch model\n  fitted on all responses\n  (evaluation only)\n\n"
    "• Realized accuracy\n  (model-free)\n\n• Top-k upper bound and\n  normalized gain\n\n"
    "• RMSE and bias of θ\n\n• Paired tests with the\n  student as unit (Holm)",
}


def tr(text: str) -> str:
    return EN[text] if LANG == "en" else text


def box(x, y, w, h, text, fill=FILL, edge=EDGE, bold=False, dashed=False, size=8):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.4,rounding_size=1.2",
            facecolor=fill,
            edgecolor=edge,
            linewidth=1.3,
            linestyle=(0, (4, 2)) if dashed else "-",
        )
    )
    ax.text(
        x + w / 2,
        y + h / 2,
        tr(text),
        ha="center",
        va="center",
        color=TEXT,
        fontsize=size,
        fontweight="bold" if bold else "normal",
        linespacing=1.35,
    )


def arrow(x1, y1, x2, y2, color=MUTED, dashed=False, rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=11,
            color=color,
            linewidth=1.2,
            linestyle=(0, (3, 2)) if dashed else "-",
            connectionstyle=f"arc3,rad={rad}",
        )
    )


def lane(y, h, title):
    ax.add_patch(
        FancyBboxPatch(
            (0.5, y),
            73,
            h,
            boxstyle="round,pad=0.3,rounding_size=1.5",
            facecolor="white",
            edgecolor="#d0d0d0",
            linewidth=1,
        )
    )
    ax.text(
        1.8,
        y + h - 1.6,
        tr(title),
        ha="left",
        va="top",
        color=TEXT,
        fontsize=9.5,
        fontweight="bold",
    )


# ---- lane 1: cold-start
lane(31, 28, "Giai đoạn 1 – Chẩn đoán năng lực khi khởi đầu lạnh (người học mới)")
box(
    2.5,
    35,
    14,
    12,
    "Ngân hàng câu hỏi\n+ độ khó Rasch β\n(ước lượng từ dữ\nliệu học sinh trước)",
)
box(
    20,
    35,
    13.5,
    12,
    "Phân phối\nhậu nghiệm của θ\n(lưới 81 điểm, tiên\nnghiệm N(0, 1))",
)
box(
    37,
    33,
    18,
    16,
    "Chọn câu hỏi tiếp theo\nI(θ) − λ·D\n+ ràng buộc ZPD\n(chế độ lọc / trọng số)",
    fill=KEY_FILL,
    bold=False,
)
box(58.5, 35, 13.5, 12, "Quy tắc dừng\nVar(θ) < ngưỡng\nhoặc đạt số câu\ntối đa")
arrow(16.9, 41, 19.6, 41)
arrow(33.9, 41, 36.6, 41)
arrow(55.4, 41, 58.1, 41)
arrow(46, 49.4, 26.75, 47.4, rad=0.25)
ax.text(
    36.5,
    53.4,
    tr("người học trả lời → cập nhật phân phối hậu nghiệm"),
    ha="center",
    color=MUTED,
    fontsize=7.5,
)

# ---- lane 2: history-based
lane(2, 26, "Giai đoạn 2 – Đề xuất câu hỏi khi có dữ liệu lịch sử")
box(2.5, 6, 14, 12, "Dữ liệu\nlịch sử\n(người học ×\ncâu hỏi)")
box(20, 6, 13.5, 12, "Mô hình dự đoán\nbất kỳ: P(đúng)\n(Rasch, XGBoost,\nKT, NCF)")
box(37, 6, 9, 12, "Hiệu chuẩn\nxác suất\n(Platt)")
box(
    49,
    4,
    13.5,
    16,
    "Xếp hạng lại\n(1 − w)·p + w·s(p)\ns: điểm phù hợp\nvùng ZPD / Flow",
    fill=KEY_FILL,
)
box(65.5, 6, 6.5, 12, "Đề xuất\ntop-k")
arrow(16.9, 12, 19.6, 12)
arrow(33.9, 12, 36.6, 12)
arrow(46.4, 12, 48.6, 12)
arrow(62.9, 12, 65.1, 12)
arrow(65, 34.6, 58, 20.6, rad=-0.15)
ax.text(
    57.5,
    29.4,
    tr("θ ước lượng + dữ liệu lịch sử tích lũy"),
    ha="right",
    va="center",
    color=MUTED,
    fontsize=7.5,
)

# ---- evaluation
box(
    77.5,
    8,
    21,
    44,
    "Đánh giá độc lập\n\n• Mô hình tham chiếu\n  (oracle) Rasch ước lượng\n  trên toàn bộ dữ liệu\n\n"
    "• Tỉ lệ trả lời đúng\n  thực tế (không phụ\n  thuộc mô hình)\n\n• Cận trên top-k và mức\n  cải thiện chuẩn hóa\n\n"
    "• RMSE và độ chệch\n  của θ\n\n• Kiểm định ghép cặp\n  theo học sinh (Holm)",
    fill=EVAL_FILL,
    edge=EVAL_EDGE,
    dashed=True,
    size=8,
)
arrow(72.4, 41, 77.1, 41, color=EVAL_EDGE, dashed=True)
arrow(72.4, 12, 77.1, 14, color=EVAL_EDGE, dashed=True)

fig.savefig(sys.argv[1], dpi=220, bbox_inches="tight")
fig.savefig(sys.argv[1].replace(".png", ".pdf"), bbox_inches="tight")

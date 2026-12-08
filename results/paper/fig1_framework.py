"""Figure 1: framework diagram (Vietnamese labels)."""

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
        text,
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
        title,
        ha="left",
        va="top",
        color=TEXT,
        fontsize=9.5,
        fontweight="bold",
    )


# ---- lane 1: cold-start
lane(31, 28, "Giai đoạn 1 – Chẩn đoán cold-start (học sinh mới, chưa có lịch sử)")
box(
    2.5,
    35,
    14,
    12,
    "Ngân hàng\ncâu hỏi + độ khó\nRasch β (hiệu chuẩn\ntrên học sinh cũ)",
)
box(20, 35, 13.5, 12, "Phân phối\nhậu nghiệm của θ\n(lưới 81 điểm,\nprior N(0, 1))")
box(
    37,
    33,
    18,
    16,
    "Chọn câu tiếp theo\nI(θ) − λ·tương đồng\n+ ràng buộc ZPD\n(filter / weighted)",
    fill=KEY_FILL,
    bold=False,
)
box(58.5, 35, 13.5, 12, "Quy tắc dừng\nVar(θ) < ngưỡng\nhoặc đủ số câu")
arrow(16.9, 41, 19.6, 41)
arrow(33.9, 41, 36.6, 41)
arrow(55.4, 41, 58.1, 41)
arrow(46, 49.4, 26.75, 47.4, rad=0.25)
ax.text(
    36.5,
    53.4,
    "học sinh trả lời → cập nhật hậu nghiệm",
    ha="center",
    color=MUTED,
    fontsize=7.5,
)

# ---- lane 2: history-based
lane(2, 26, "Giai đoạn 2 – Gợi ý khi đã có lịch sử làm bài")
box(2.5, 6, 14, 12, "Lịch sử\ntương tác\n(học sinh × câu)")
box(20, 6, 13.5, 12, "Mô hình dự đoán\nbất kỳ: P(đúng)\nRasch, XGBoost,\nKT, NCF")
box(37, 6, 9, 12, "Hiệu chỉnh\nxác suất\n(Platt)")
box(
    49,
    4,
    13.5,
    16,
    "Rerank sư phạm\n(1 − w)·p + w·s(p)\ns: điểm vùng\nZPD / Flow",
    fill=KEY_FILL,
)
box(65.5, 6, 6.5, 12, "Top-k\ngợi ý")
arrow(16.9, 12, 19.6, 12)
arrow(33.9, 12, 36.6, 12)
arrow(46.4, 12, 48.6, 12)
arrow(62.9, 12, 65.1, 12)
arrow(65, 34.6, 58, 20.6, rad=-0.15)
ax.text(
    57.5,
    29.4,
    "θ ước lượng + lịch sử tích lũy dần",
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
    "Đánh giá độc lập\n\n• Oracle Rasch fit trên\n  toàn bộ câu trả lời\n  (chỉ để đánh giá)\n\n"
    "• Tỉ lệ làm đúng thực tế\n  (không cần mô hình)\n\n• Mức trần top-k và\n  mức lợi chuẩn hóa\n\n"
    "• θ RMSE / độ lệch\n\n• Kiểm định ghép cặp\n  theo học sinh (Holm)",
    fill=EVAL_FILL,
    edge=EVAL_EDGE,
    dashed=True,
    size=8,
)
arrow(72.4, 41, 77.1, 41, color=EVAL_EDGE, dashed=True)
arrow(72.4, 12, 77.1, 14, color=EVAL_EDGE, dashed=True)

fig.savefig(sys.argv[1], dpi=220, bbox_inches="tight")
fig.savefig(sys.argv[1].replace(".png", ".pdf"), bbox_inches="tight")

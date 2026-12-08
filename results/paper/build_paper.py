"""Build the Vietnamese manuscript (PDF) from the committed results.

    uv run --no-project --with reportlab --with pandas python \
        results/paper/build_paper.py results results/paper/draft_vi.pdf

RESULTS_DIR is results/ of branch paper_results. Every number in the tables is
read from its CSV files; numbers quoted in the text were checked against them.
Figures: results/paper/figures/fig1_framework.png (fig1_framework.py) and
vi_hinh*.png (figures_vi.py). Table and figure numbers are assigned from the
keys in TABLES / FIGURES, so cross-references cannot drift.
"""

import sys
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
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

RES, OUT = Path(sys.argv[1]), Path(sys.argv[2])
FIGDIR = RES / "paper" / "figures"
FONT_DIRS = [
    Path("/usr/share/fonts/truetype/dejavu"),
    Path(
        "/srv/pedago_ml/.venv/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf"
    ),
]
NB = " "  # non-breaking space (thousands separator)

# ------------------------------------------------------------------ fonts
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

TEXT = colors.HexColor("#191919")
MUTED = colors.HexColor("#555555")
RULE = colors.HexColor("#999999")
HEAD_BG = colors.HexColor("#eef3fa")

BODY = ParagraphStyle(
    "body",
    fontName="Serif",
    fontSize=10,
    leading=14.2,
    alignment=TA_JUSTIFY,
    textColor=TEXT,
    spaceAfter=6,
)
BULLET = ParagraphStyle(
    "bullet", parent=BODY, leftIndent=14, bulletIndent=4, spaceAfter=3
)
H1 = ParagraphStyle(
    "h1",
    fontName="Sans-Bold",
    fontSize=12.5,
    leading=16,
    spaceBefore=12,
    spaceAfter=6,
    textColor=TEXT,
)
H2 = ParagraphStyle(
    "h2",
    fontName="Sans-Bold",
    fontSize=10.5,
    leading=14,
    spaceBefore=8,
    spaceAfter=4,
    textColor=TEXT,
)
TITLE = ParagraphStyle(
    "title",
    fontName="Sans-Bold",
    fontSize=15.5,
    leading=20.5,
    alignment=TA_CENTER,
    spaceAfter=6,
    textColor=TEXT,
)
SUBTITLE = ParagraphStyle(
    "subtitle",
    fontName="Serif-Italic",
    fontSize=10.5,
    leading=14,
    alignment=TA_CENTER,
    spaceAfter=10,
    textColor=MUTED,
)
CENTER = ParagraphStyle("center", parent=BODY, alignment=TA_CENTER)
ABSTRACT = ParagraphStyle(
    "abstract", parent=BODY, fontSize=9.5, leading=13.4, leftIndent=18, rightIndent=18
)
EQ = ParagraphStyle("eq", parent=BODY, alignment=TA_CENTER, spaceBefore=2, spaceAfter=6)
CAPTION = ParagraphStyle(
    "caption",
    fontName="Serif",
    fontSize=8.6,
    leading=11.4,
    alignment=TA_JUSTIFY,
    textColor=TEXT,
    spaceBefore=3,
    spaceAfter=10,
)
CELL = ParagraphStyle(
    "cell", fontName="Sans", fontSize=7.2, leading=9.2, alignment=TA_CENTER
)
CELL_L = ParagraphStyle("cell_l", parent=CELL, alignment=TA_LEFT)
CELL_H = ParagraphStyle("cell_h", parent=CELL, fontName="Sans-Bold")
REF = ParagraphStyle(
    "ref",
    parent=BODY,
    fontSize=8.8,
    leading=12,
    leftIndent=18,
    firstLineIndent=-18,
    alignment=TA_LEFT,
    spaceAfter=2,
)

# Table and figure numbers come from these keys (in order of appearance).
TABLES = ["notation", "setup", "pred", "hist", "cold", "sens", "selfref", "stats"]
FIGURES = ["framework", "reliability", "curve", "weight", "band"]


def tn(key: str) -> str:
    return f"Bảng {TABLES.index(key) + 1}"


def fn(key: str) -> str:
    return f"Hình {FIGURES.index(key) + 1}"


story: list = []
counters = {"table": 0, "fig": 0}


def P(text: str, style=BODY) -> None:
    story.append(Paragraph(text, style))


def H(text: str, level: int = 1) -> None:
    story.append(CondPageBreak(3.2 * cm))  # no heading stranded at a page foot
    story.append(Paragraph(text, H1 if level == 1 else H2))


def bullets(items: list[str]) -> None:
    for it in items:
        story.append(Paragraph(it, BULLET, bulletText="•"))


def eq(text: str, number) -> None:
    t = Table(
        [[Paragraph(text, EQ), Paragraph(f"({number})", BODY)]],
        colWidths=[15.2 * cm, 1.4 * cm],
    )
    t.setStyle(
        TableStyle(
            [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (1, 0), (1, 0), "RIGHT")]
        )
    )
    story.append(t)


# ------------------------------------------------------------- number fmt
def vn(x: float, d: int = 3) -> str:
    """Vietnamese decimal comma and proper minus sign."""
    return f"{x:.{d}f}".replace("-", "−").replace(".", ",")


def pm(m: float, s: float, d: int = 3) -> str:
    return f"{vn(m, d)} ± {vn(s, d)}"


def sgn(x: float, d: int = 3) -> str:
    return ("+" if x >= 0 else "") + vn(x, d)


def pval(p: float) -> str:
    return "&lt; 0,001" if p < 0.001 else vn(p, 3)


def ci(r: pd.Series) -> str:
    return f"[{vn(r['ci_low'])}; {vn(r['ci_high'])}]"


def table(
    key: str,
    caption: str,
    header: list[str],
    rows: list[list[str]],
    widths: list[float],
    left_cols: int = 1,
) -> None:
    counters["table"] += 1
    assert counters["table"] == TABLES.index(key) + 1, key
    data = [[Paragraph(h, CELL_H) for h in header]]
    for r in rows:
        data.append(
            [Paragraph(c, CELL_L if j < left_cols else CELL) for j, c in enumerate(r)]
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
    cap = Paragraph(f"<b>{tn(key)}.</b> {caption}", CAPTION)
    story.append(KeepTogether([cap, t, Spacer(1, 10)]))


def figure(key: str, path: Path, caption: str, width_cm: float = 16.4) -> None:
    counters["fig"] += 1
    assert counters["fig"] == FIGURES.index(key) + 1, key
    img = Image(str(path))
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth, img.drawHeight = width_cm * cm, width_cm * cm * ratio
    story.append(
        KeepTogether([img, Paragraph(f"<b>{fn(key)}.</b> {caption}", CAPTION)])
    )


# ------------------------------------------------------------------ data
s5 = pd.read_csv(RES / "step5" / "summary_step5.csv")
runs = pd.read_csv(RES / "split" / "runs_split.csv")
ceil = pd.read_csv(RES / "split" / "ceiling_split.csv")
stats = pd.read_csv(RES / "stats" / "stats.csv")
cs4 = pd.read_csv(RES / "step4" / "summary_cold_start.csv")
s6 = pd.read_csv(RES / "step6" / "summary_step6.csv")
s8 = pd.read_csv(RES / "step8" / "summary_step8.csv")
curve = pd.read_csv(RES / "step7" / "curve_step7.csv")
stop = pd.read_csv(RES / "step7" / "stopping_step7.csv")
MODELS = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "KT",
    "ncf": "NCF",
}


def s5v(model: str, cal: str, metric: str) -> pd.Series:
    r = s5[
        (s5["label"] == model) & (s5["calibration"] == cal) & (s5["metric"] == metric)
    ]
    assert len(r) == 1, (model, cal, metric)
    return r.iloc[0]


def r50(model: str, cal: str, metric: str) -> pd.Series:
    x = runs[
        (runs["split"] == "50/20/30")
        & (runs["model"] == model)
        & (runs["calibration"] == cal)
    ][metric]
    assert len(x) == 5
    return x


def st(comparison: str, metric: str) -> pd.Series:
    r = stats[(stats["comparison"] == comparison) & (stats["metric"] == metric)]
    assert len(r) == 1, (comparison, metric)
    return r.iloc[0]


def cs(policy: str, metric: str) -> pd.Series:
    r = cs4[(cs4["label"] == policy) & (cs4["metric"] == metric)]
    assert len(r) == 1
    return r.iloc[0]


def mpm(x: pd.Series) -> str:
    return pm(x.mean(), x.std(ddof=1))


CEIL50 = ceil[ceil["split"] == "50/20/30"]["ceiling_in_band"]
CEIL70 = ceil[ceil["split"] == "70/20/10"]["ceiling_in_band"]
NO_IN70 = ceil[ceil["split"] == "70/20/10"]["students_without_in_band"].mean()

# ================================================================ title
story.append(Spacer(1, 6))
P(
    "Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm: khung phương pháp kết hợp học máy, "
    "vùng phát triển gần nhất, lý thuyết dòng chảy và chẩn đoán khởi đầu lạnh dựa trên "
    "mô hình Rasch",
    TITLE,
)
P(
    "Pedagogically Constrained Adaptive Question Selection using Machine Learning, ZPD, "
    "Flow Theory, and Rasch-based Cold-Start Diagnosis",
    SUBTITLE,
)
P("Nguyễn Hải Yến và cộng sự", CENTER)
story.append(Spacer(1, 8))

H("Tóm tắt")
P(
    "Các hệ thống luyện tập thích ứng thường lựa chọn câu hỏi dựa trên xác suất trả lời đúng do "
    "một mô hình học máy dự đoán. Nghiên cứu này chỉ ra rằng chiến lược xếp hạng thuần dự đoán, "
    "khi được đánh giá bằng một mô hình tham chiếu độc lập, ưu tiên các câu hỏi quá dễ: 92–94% "
    "câu hỏi được đề xuất có xác suất trả lời đúng vượt cận trên của vùng phát triển gần nhất "
    "(ZPD), và mức độ phù hợp sư phạm thấp hơn cả chiến lược chọn ngẫu nhiên. Chúng tôi đề xuất "
    "một khung phương pháp (framework) hai giai đoạn, độc lập với mô hình dự đoán. Ở giai đoạn "
    "khởi đầu lạnh (cold-start), năng lực của người học mới được chẩn đoán bằng mô hình Rasch kết "
    "hợp suy luận Bayes, trong đó câu hỏi được lựa chọn theo lượng thông tin Fisher có ràng buộc "
    "ZPD. Ở giai đoạn có dữ liệu lịch sử, bước xếp hạng lại (re-ranking) theo vùng ZPD hoặc vùng "
    "Flow được áp dụng lên xác suất đã hiệu chuẩn của một mô hình dự đoán bất kỳ. Khung phương "
    "pháp đi kèm một quy trình đánh giá độc lập, gồm mô hình tham chiếu (oracle), tỉ lệ trả lời "
    "đúng thực tế, cận trên top-k, mức cải thiện chuẩn hóa và kiểm định thống kê ghép cặp theo "
    f"học sinh. Thực nghiệm trên dữ liệu của 3{NB}850 học sinh với 30 câu hỏi và bốn mô hình dự "
    "đoán (Rasch, XGBoost, một mô hình theo vết tri thức và NCF) cho thấy bước xếp hạng lại nâng "
    "tỉ lệ câu hỏi thuộc vùng ZPD từ 0,05–0,06 lên 0,38–0,48, tương ứng 50–74% khoảng cách giữa "
    "chọn ngẫu nhiên và cận trên (p &lt; 0,001), với điều kiện xác suất dự đoán được hiệu chuẩn. "
    "Ở giai đoạn khởi đầu lạnh, chiến lược lựa chọn có trọng số ZPD đưa tỉ lệ trả lời đúng về "
    "0,655 (mục tiêu 0,65), trong khi sai số ước lượng năng lực không khác biệt có ý nghĩa thống "
    "kê so với kiểm tra thích ứng trên máy tính (CAT). Kết quả cũng cho thấy chỉ số đánh giá tự "
    "tham chiếu có thể đảo ngược thứ hạng giữa các mô hình. Trên cơ sở đó, bài báo đưa ra các "
    "khuyến nghị cấu hình cho khung phương pháp.",
    ABSTRACT,
)
P(
    "<b>Từ khóa:</b> học tập thích ứng; vùng phát triển gần nhất; lý thuyết dòng chảy; lý thuyết "
    "ứng đáp câu hỏi; mô hình Rasch; kiểm tra thích ứng trên máy tính; hiệu chuẩn xác suất; đánh "
    "giá ngoại tuyến.",
    ABSTRACT,
)

# ================================================================ 1
H("1. Giới thiệu")
P(
    "Trong các hệ thống luyện tập thích ứng, câu hỏi tiếp theo thường được lựa chọn dựa trên ước "
    "lượng xác suất người học trả lời đúng câu hỏi đó. Cách tiếp cận phổ biến kế thừa từ hệ khuyến "
    "nghị: huấn luyện một mô hình dự đoán xác suất trả lời đúng, từ các mô hình thuộc lý thuyết "
    "ứng đáp câu hỏi (Item Response Theory – IRT) [3, 4], mô hình theo vết tri thức (knowledge "
    "tracing) [7, 8] đến các mô hình học sâu như lọc cộng tác dựa trên mạng nơ-ron (Neural "
    "Collaborative Filtering – NCF) [11], sau đó xếp hạng câu hỏi theo xác suất dự đoán [9, 10]. "
    "Tuy nhiên, câu hỏi có xác suất trả lời đúng cao nhất cũng là câu hỏi dễ nhất đối với người "
    "học. Theo lý thuyết vùng phát triển gần nhất (Zone of Proximal Development – ZPD) [1] và lý "
    "thuyết dòng chảy (Flow) [2], hoạt động học tập đạt hiệu quả cao khi mức độ thử thách tương "
    "xứng với năng lực: nhiệm vụ không quá dễ để gây nhàm chán và không quá khó để gây nản lòng. "
    "Như vậy, mục tiêu tối ưu của bài toán dự đoán (độ chính xác) và mục tiêu sư phạm (độ khó phù "
    "hợp) không trùng nhau."
)
P(
    "Bài toán còn hai thách thức khác. Thứ nhất, người học mới chưa có dữ liệu lịch sử (vấn đề "
    "khởi đầu lạnh – cold-start [18]), do đó các mô hình dựa trên lịch sử tương tác không áp dụng "
    "được. Thứ hai, và ít được quan tâm hơn, là phương pháp đánh giá. Khi mức độ phù hợp với ZPD "
    "được tính bằng chính xác suất dự đoán của mô hình dùng để lựa chọn câu hỏi, kết quả đánh giá "
    "mang tính tự tham chiếu (self-referential) và không phản ánh mức độ phù hợp thực tế. Trong "
    "thực nghiệm của chúng tôi, chỉ số tự tham chiếu xếp mô hình KT ở vị trí cao nhất (0,93), "
    "trong khi đánh giá độc lập xếp mô hình này ở vị trí thấp nhất (0,29)."
)
P(
    "Nghiên cứu này không đề xuất một mô hình dự đoán mới. Đóng góp của bài báo thuộc về phương "
    "pháp luận, gồm một khung phương pháp và một quy trình đánh giá cho bài toán lựa chọn câu hỏi "
    "có ràng buộc sư phạm. Cụ thể:"
)
bullets(
    [
        "<b>(C1) Khung phương pháp hai giai đoạn, độc lập với mô hình dự đoán.</b> Độ khó của câu "
        "hỏi được định nghĩa tương đối theo từng người học thông qua xác suất trả lời đúng. Giai "
        "đoạn khởi đầu lạnh chẩn đoán năng lực bằng mô hình Rasch và suy luận Bayes, lựa chọn câu "
        "hỏi theo lượng thông tin Fisher có ràng buộc ZPD. Giai đoạn có dữ liệu lịch sử bổ sung "
        "bước xếp hạng lại theo vùng ZPD/Flow, áp dụng được cho mọi mô hình dự đoán (Mục 3).",
        "<b>(C2) Quy trình đánh giá độc lập với mô hình được đánh giá,</b> gồm mô hình tham chiếu "
        "chỉ dùng cho đánh giá, tỉ lệ trả lời đúng thực tế (không phụ thuộc mô hình), cận trên "
        "top-k và mức cải thiện chuẩn hóa, cùng kiểm định thống kê ghép cặp với đơn vị phân tích "
        "là học sinh (Mục 4).",
        "<b>(C3) Bằng chứng thực nghiệm có kiểm định thống kê:</b> (i) xếp hạng thuần dự đoán cho "
        "mức độ phù hợp sư phạm thấp hơn chọn ngẫu nhiên; (ii) bước xếp hạng lại thu hẹp phần lớn "
        "khoảng cách tới cận trên khi xác suất được hiệu chuẩn; (iii) ở giai đoạn khởi đầu lạnh, "
        "ràng buộc ZPD không làm giảm độ chính xác ước lượng năng lực so với CAT (Mục 5).",
        "<b>(C4) Khuyến nghị cấu hình,</b> rút ra từ phân tích độ nhạy theo trọng số sư phạm, vùng "
        "mục tiêu, độ dài bài kiểm tra và cách phân chia dữ liệu (Mục 5.4 và Mục 6).",
    ]
)
P(
    "Phần còn lại của bài báo được tổ chức như sau. Mục 2 tổng quan các nghiên cứu liên quan. "
    "Mục 3 trình bày khung phương pháp đề xuất. Mục 4 mô tả dữ liệu, các phương pháp đối sánh và "
    "chỉ số đánh giá. Mục 5 trình bày kết quả thực nghiệm; Mục 6 thảo luận; Mục 7 nêu các hạn chế "
    "và Mục 8 kết luận."
)

# ================================================================ 2
H("2. Tổng quan nghiên cứu")
H("2.1. Mô hình hóa người học và hệ khuyến nghị trong giáo dục", 2)
P(
    "Dự đoán khả năng trả lời đúng là bài toán trung tâm của mô hình hóa người học (learner "
    "modeling) [9]. Trong lý thuyết ứng đáp câu hỏi, mô hình Rasch (mô hình một tham số, 1PL) "
    "[3, 4] biểu diễn xác suất trả lời đúng như một hàm logistic của hiệu giữa năng lực người học "
    "và độ khó câu hỏi. Các mô hình theo vết tri thức ước lượng mức độ thành thạo theo từng kỹ năng "
    "và cập nhật theo thời gian, từ dạng Bayes (BKT) [7] đến dạng học sâu (DKT) [8]. Các kỹ thuật "
    "của hệ khuyến nghị như NCF [11] và các mô hình cây tăng cường độ dốc như XGBoost [12] cũng "
    "được áp dụng cho dữ liệu tương tác giữa người học và câu hỏi; tổng quan về hệ khuyến nghị "
    "trong học tập có hỗ trợ công nghệ được trình bày trong [10]. Điểm chung của các hướng tiếp "
    "cận này là tối ưu độ chính xác dự đoán, trong khi độ khó phù hợp không phải là mục tiêu tối "
    "ưu trực tiếp."
)
H("2.2. Vùng phát triển gần nhất và lý thuyết dòng chảy trong hệ thống thích ứng", 2)
P(
    "ZPD [1] mô tả vùng nhiệm vụ mà người học chưa thể tự hoàn thành nhưng có thể đạt được với sự "
    "hỗ trợ phù hợp; lý thuyết dòng chảy [2] nhấn mạnh sự cân bằng giữa mức độ thử thách và kỹ "
    "năng của người học. Trong các hệ thống học tập thích ứng dựa trên IRT, một cách vận hành hóa "
    "phổ biến là lựa chọn câu hỏi có xác suất trả lời đúng thuộc một khoảng mục tiêu [19, 20]. "
    "Nghiên cứu này kế thừa cách vận hành hóa đó, đồng thời tách nó thành một thành phần độc lập "
    "với mô hình dự đoán và đánh giá thành phần này bằng các chỉ số không phụ thuộc vào mô hình "
    "được đánh giá."
)
H("2.3. Kiểm tra thích ứng trên máy tính và vấn đề khởi đầu lạnh", 2)
P(
    "Kiểm tra thích ứng trên máy tính (Computerized Adaptive Testing – CAT) lựa chọn câu hỏi có "
    "lượng thông tin Fisher lớn nhất tại năng lực ước lượng hiện thời nhằm ước lượng năng lực với "
    "số câu hỏi ít nhất [5, 6]. Với mô hình Rasch, lượng thông tin đạt cực đại khi xác suất trả "
    "lời đúng bằng 0,5, thấp hơn đáng kể so với mức độ khó được các lý thuyết sư phạm khuyến nghị "
    "cho hoạt động luyện tập. Điều này tạo ra một sự đánh đổi tiềm tàng giữa độ chính xác đo lường "
    "và độ khó phù hợp; sự đánh đổi này được lượng hóa trong Mục 5.3–5.4. Vấn đề khởi đầu lạnh "
    "trong hệ khuyến nghị nói chung được phân tích trong [18]."
)
H("2.4. Hiệu chuẩn xác suất", 2)
P(
    "Một mô hình có thể có khả năng phân biệt tốt (AUC cao) nhưng xác suất dự đoán vẫn lệch có hệ "
    "thống so với tần suất thực tế. Các phương pháp hiệu chuẩn sau huấn luyện (post-hoc "
    "calibration) gồm phương pháp Platt (Platt scaling) [13] và hồi quy đơn điệu (isotonic "
    "regression) [14]; các so sánh thực nghiệm được trình bày trong [15, 16]. Sai số hiệu chuẩn kỳ "
    "vọng (Expected Calibration Error – ECE) [16, 24] là thước đo được sử dụng phổ biến. Hiệu "
    "chuẩn có vai trò đặc biệt trong bài toán này vì bước xếp hạng lại theo vùng ZPD sử dụng giá "
    "trị tuyệt đối của xác suất, không chỉ thứ tự tương đối giữa các câu hỏi."
)

# ================================================================ 3
H("3. Khung phương pháp đề xuất")
P(
    f"{fn('framework')} trình bày tổng quan khung phương pháp. Hai giai đoạn sử dụng chung một "
    "định nghĩa độ khó (Mục 3.1); giai đoạn có dữ liệu lịch sử gồm mô hình dự đoán, bước hiệu "
    "chuẩn và bước xếp hạng lại (Mục 3.2–3.3); giai đoạn khởi đầu lạnh gồm ước lượng độ khó, cập "
    "nhật năng lực, lựa chọn câu hỏi và quy tắc dừng (Mục 3.4)."
)
figure(
    "framework",
    FIGDIR / "fig1_framework.png",
    "Tổng quan khung phương pháp đề xuất. Hai giai đoạn sử dụng chung định nghĩa độ khó dựa "
    "trên xác suất trả lời đúng. Các khối tô đậm là thành phần ràng buộc sư phạm. Khối đánh "
    "giá độc lập (viền nét đứt) chỉ phục vụ đánh giá và không tham gia vào quá trình lựa chọn "
    "câu hỏi.",
)
H("3.1. Định nghĩa bài toán và độ khó tương đối", 2)
P(
    "Gọi <i>u</i> là học sinh, <i>i</i> là câu hỏi và <i>y<sub>ui</sub></i> ∈ {0, 1} là kết quả "
    "trả lời. Mô hình dự đoán cung cấp xác suất <i>p̂<sub>ui</sub></i> = P(<i>y<sub>ui</sub></i> "
    "= 1). Thay vì gán cho mỗi câu hỏi một độ khó cố định, chúng tôi định nghĩa độ khó tương đối "
    "theo từng học sinh thông qua <i>p<sub>ui</sub></i>. Cho trước vùng mục tiêu [<i>l</i>, "
    "<i>h</i>] và xác suất mục tiêu <i>p</i>* ∈ [<i>l</i>, <i>h</i>], câu hỏi <i>i</i> được xem "
    "là <i>quá dễ</i> đối với học sinh <i>u</i> nếu <i>p<sub>ui</sub></i> &gt; <i>h</i>, <i>quá "
    "khó</i> nếu <i>p<sub>ui</sub></i> &lt; <i>l</i>, và <i>thuộc vùng mục tiêu</i> nếu <i>l</i> ≤ "
    "<i>p<sub>ui</sub></i> ≤ <i>h</i>. Trong nghiên cứu này, vùng ZPD được đặt là [0,55; 0,75] "
    "với <i>p</i>* = 0,65, và vùng Flow là [0,45; 0,75] với <i>p</i>* = 0,60. Bài toán đặt ra là "
    "lựa chọn <i>k</i> câu hỏi (mặc định <i>k</i> = 2) cho mỗi học sinh sao cho các câu hỏi này "
    f"thuộc vùng mục tiêu. {tn('notation')} tóm tắt các ký hiệu chính."
)
table(
    "notation",
    "Các ký hiệu chính.",
    ["Ký hiệu", "Ý nghĩa"],
    [
        ["<i>u</i>, <i>i</i>", "Học sinh, câu hỏi"],
        [
            "<i>y<sub>ui</sub></i>",
            "Kết quả trả lời của học sinh <i>u</i> cho câu hỏi <i>i</i> "
            "(1: đúng, 0: sai)",
        ],
        [
            "<i>p̂<sub>ui</sub></i>, <i>p̃<sub>ui</sub></i>",
            "Xác suất trả lời đúng do mô hình dự đoán, trước và sau hiệu chuẩn",
        ],
        ["[<i>l</i>, <i>h</i>], <i>p</i>*", "Vùng mục tiêu và xác suất mục tiêu"],
        ["<i>s</i>(<i>p</i>)", "Điểm phù hợp với vùng mục tiêu, công thức (2a)–(2b)"],
        ["<i>w</i>", "Trọng số sư phạm trong bước xếp hạng lại, công thức (3)"],
        [
            "<i>θ<sub>u</sub></i>, <i>β<sub>i</sub></i>",
            "Năng lực của học sinh và độ khó của câu hỏi trong mô hình Rasch",
        ],
        [
            "<i>p̄<sub>i</sub></i>, <i>Ī<sub>i</sub></i>",
            "Xác suất trả lời đúng kỳ vọng và lượng thông tin Fisher kỳ vọng theo phân phối hậu "
            "nghiệm của <i>θ</i>, công thức (4)",
        ],
        ["<i>k</i>", "Số câu hỏi được đề xuất cho mỗi học sinh"],
        [
            "<i>R</i>, <i>C</i>, <i>G</i>",
            "Tỉ lệ thuộc vùng mục tiêu, cận trên và mức cải thiện chuẩn hóa, công thức (5)",
        ],
    ],
    [3.4, 13.2],
    left_cols=2,
)
H("3.2. Mô hình dự đoán và hiệu chuẩn xác suất", 2)
P(
    "Khung phương pháp chấp nhận bất kỳ mô hình nào cung cấp xác suất <i>p̂<sub>ui</sub></i>. Do "
    "bước xếp hạng lại sử dụng giá trị xác suất, chúng tôi bổ sung bước hiệu chuẩn theo phương "
    "pháp Platt [13], với các tham số <i>a</i>, <i>b</i> được ước lượng trên tập xác thực "
    "(validation):"
)
eq(
    "<i>p̃<sub>ui</sub></i> = σ( <i>a</i> · logit(<i>p̂<sub>ui</sub></i>) + <i>b</i> ),",
    1,
)
P(
    "trong đó σ là hàm logistic. Do phép biến đổi Platt đơn điệu tăng chặt (với <i>a</i> &gt; 0), "
    "thứ tự xếp hạng, và do đó giá trị AUC của mô hình gốc, được bảo toàn."
)
H("3.3. Xếp hạng lại theo vùng ZPD/Flow", 2)
P(
    "Mỗi câu hỏi ứng viên được gán một điểm phù hợp <i>s</i>(<i>p</i>) ∈ [0, 1], là hàm tuyến "
    "tính từng khúc của xác suất: <i>s</i> đạt giá trị 1 tại <i>p</i>*, giảm tuyến tính về "
    "<i>m</i> tại biên của vùng mục tiêu và tiếp tục giảm về 0 trong khoảng dung sai <i>τ</i> bên "
    "ngoài vùng:"
)
eq(
    "<i>s</i>(<i>p</i>) = 1 − (1 − <i>m</i>) · |<i>p</i> − <i>p</i>*| / <i>d</i>(<i>p</i>), "
    "  nếu <i>l</i> ≤ <i>p</i> ≤ <i>h</i>;",
    "2a",
)
eq(
    "<i>s</i>(<i>p</i>) = <i>m</i> · max(0, 1 − dist(<i>p</i>, [<i>l</i>, <i>h</i>]) / "
    "<i>τ</i>),   trong trường hợp ngược lại,",
    "2b",
)
P(
    "trong đó <i>d</i>(<i>p</i>) = <i>p</i>* − <i>l</i> nếu <i>p</i> ≤ <i>p</i>* và <i>d</i>(<i>p"
    "</i>) = <i>h</i> − <i>p</i>* nếu <i>p</i> &gt; <i>p</i>*; dist(<i>p</i>, [<i>l</i>, <i>h</i>]) "
    "là khoảng cách từ <i>p</i> đến vùng mục tiêu; <i>m</i> = 0,7 và <i>τ</i> = 0,25. Điểm xếp hạng "
    "cuối cùng là tổ hợp lồi giữa xác suất dự đoán và điểm phù hợp, với trọng số sư phạm <i>w</i> "
    "∈ [0, 1]:"
)
eq(
    "score<sub><i>ui</i></sub> = (1 − <i>w</i>) · <i>p̃<sub>ui</sub></i> + <i>w</i> · "
    "<i>s</i>(<i>p̃<sub>ui</sub></i>).",
    3,
)
P(
    "<i>k</i> câu hỏi có điểm cao nhất được đề xuất. Khi <i>w</i> = 0, phương pháp trở về xếp hạng "
    "thuần dự đoán; giá trị mặc định là <i>w</i> = 0,6 cho vùng ZPD và <i>w</i> = 0,5 cho vùng Flow."
)
H("3.4. Chẩn đoán năng lực ở giai đoạn khởi đầu lạnh", 2)
P(
    "<b>Ước lượng độ khó câu hỏi.</b> Trên tập học sinh dùng để ước lượng tham số, độ khó Rasch "
    "của câu hỏi <i>i</i> được tính từ tỉ lệ trả lời đúng đã làm trơn: <i>β<sub>i</sub></i> = "
    "−logit((<i>c<sub>i</sub></i> + <i>α</i>) / (<i>n<sub>i</sub></i> + 2<i>α</i>)), trong đó "
    "<i>c<sub>i</sub></i> và <i>n<sub>i</sub></i> lần lượt là số lượt trả lời đúng và tổng số lượt "
    "trả lời, <i>α</i> = 2 là hệ số làm trơn; giá trị <i>β<sub>i</sub></i> được giới hạn trong "
    "đoạn [−6, 6]."
)
P(
    "<b>Cập nhật năng lực.</b> Năng lực <i>θ</i> của học sinh mới có phân phối tiên nghiệm "
    "N(0, 1), được rời rạc hóa trên lưới 81 điểm cách đều trong đoạn [−4, 4]. Sau mỗi câu trả lời, "
    "phân phối hậu nghiệm được cập nhật theo hàm hợp lý của mô hình Rasch, P(<i>y</i> = 1 | "
    "<i>θ</i>) = σ(<i>θ</i> − <i>β<sub>i</sub></i>); năng lực được ước lượng bằng kỳ vọng hậu "
    "nghiệm (Expected A Posteriori – EAP)."
)
P(
    "<b>Lựa chọn câu hỏi.</b> Với phân phối hậu nghiệm hiện thời <i>π</i>(<i>θ</i>), mỗi câu hỏi "
    "chưa được sử dụng có xác suất trả lời đúng kỳ vọng <i>p̄<sub>i</sub></i> = "
    "Σ<sub><i>θ</i></sub> <i>π</i>(<i>θ</i>) σ(<i>θ</i> − <i>β<sub>i</sub></i>) và lượng thông "
    "tin Fisher kỳ vọng <i>Ī<sub>i</sub></i> = Σ<sub><i>θ</i></sub> <i>π</i>(<i>θ</i>) "
    "σ(<i>θ</i> − <i>β<sub>i</sub></i>)[1 − σ(<i>θ</i> − <i>β<sub>i</sub></i>)]. Điểm lựa chọn "
    "của câu hỏi <i>i</i> là"
)
eq(
    "<i>S<sub>i</sub></i> = <i>Ī<sub>i</sub></i> − <i>λ</i> · <i>D<sub>i</sub></i> + "
    "<i>w<sub>z</sub></i> · max(0, 1 − |<i>p̄<sub>i</sub></i> − <i>p</i>*| / "
    "<i>τ<sub>z</sub></i>),",
    4,
)
P(
    "trong đó <i>D<sub>i</sub></i> là số hạng phạt trùng lặp nội dung, tính theo chủ đề và nhóm "
    "phân loại của ba câu hỏi được sử dụng gần nhất (trọng số 0,5 cho mỗi thành phần), và <i>λ</i> "
    "= 0,3. Số hạng cuối, với <i>w<sub>z</sub></i> = 1 và <i>τ<sub>z</sub></i> = 0,25, chỉ được "
    "sử dụng ở <i>chế độ trọng số</i> (weighted). Ở <i>chế độ lọc</i> (filter), số hạng này được "
    "thay bằng việc giới hạn tập ứng viên vào các câu hỏi có <i>p̄<sub>i</sub></i> thuộc vùng mục "
    "tiêu (nếu tồn tại ít nhất một câu hỏi như vậy). Khi bỏ ràng buộc ZPD và đặt <i>λ</i> = 0, quy "
    "tắc lựa chọn trở về CAT cổ điển."
)
P(
    "<b>Quy tắc dừng.</b> Quá trình chẩn đoán kết thúc khi phương sai hậu nghiệm của <i>θ</i> nhỏ "
    "hơn một ngưỡng cho trước (sau tối thiểu ba câu hỏi) hoặc khi đạt số câu hỏi tối đa (mặc định "
    "10 câu)."
)

# ================================================================ 4
H("4. Thiết kế thực nghiệm")
H("4.1. Dữ liệu và thiết lập", 2)
P(
    f"Dữ liệu gồm kết quả trả lời của 3{NB}850 học sinh trên cùng một bộ 30 câu hỏi môn Toán, "
    "không có giá trị khuyết. Tỉ lệ trả lời đúng chung là 0,590; tỉ lệ trả lời đúng của từng câu "
    "hỏi dao động từ 0,12 đến 0,94. Mỗi câu hỏi được gắn với một chủ đề (số học: 15 câu; hình học: "
    "8 câu; thống kê: 7 câu), một mức độ (M1: 12 câu; M2: 13 câu; M3: 5 câu) và một hoặc nhiều "
    "nhãn phân loại A–E. Do ma trận kết quả đầy đủ, mọi câu hỏi được đề xuất đều có kết quả quan "
    "sát thực tế, cho phép đánh giá ngoại tuyến (offline) mà không cần giả định về các cặp học "
    f"sinh–câu hỏi chưa quan sát. Thiết lập thực nghiệm được tóm tắt trong {tn('setup')}."
)
table(
    "setup",
    "Thiết lập thực nghiệm.",
    ["Thành phần", "Thiết lập"],
    [
        [
            "Phân chia dữ liệu (giai đoạn có lịch sử)",
            "Phân chia theo từng học sinh với tỉ lệ 50/20/30: 15 câu hỏi cho tập huấn luyện, 6 câu "
            "cho tập xác thực và 9 câu cho tập kiểm tra; 2 câu hỏi được đề xuất trong số 9 câu của tập "
            "kiểm tra. Phân tích độ nhạy với tỉ lệ 70/20/10 (tương ứng 21/5/4 câu sau làm tròn).",
        ],
        [
            "Mô hình dự đoán",
            "Rasch 1PL (ước lượng MAP đồng thời <i>θ</i> và <i>β</i>); XGBoost (đặc trưng: tỉ lệ trả "
            "lời đúng đã làm trơn của học sinh và của câu hỏi, chủ đề, mức độ, nhãn phân loại); KT "
            "(mức thành thạo theo nhãn phân loại, làm trơn bằng phân phối Beta, kết hợp hồi quy "
            "logistic); NCF (vectơ nhúng 16 chiều cho học sinh và câu hỏi, mạng MLP với các lớp ẩn "
            "64 và 32 nơ-ron).",
        ],
        [
            "Tối ưu siêu tham số",
            "Optuna [17], 40 lượt thử cho mỗi mô hình, cực tiểu hóa log loss trên tập xác thực.",
        ],
        [
            "Hiệu chuẩn xác suất",
            "Không hiệu chuẩn; phương pháp Platt; hồi quy đơn điệu. Tham số được ước lượng trên tập "
            "xác thực.",
        ],
        [
            "Xếp hạng lại",
            "Vùng ZPD [0,55; 0,75], <i>p</i>* = 0,65, <i>w</i> = 0,6; vùng Flow "
            "[0,45; 0,75], <i>p</i>* = 0,60, <i>w</i> = 0,5.",
        ],
        [
            "Giai đoạn khởi đầu lạnh",
            "80% học sinh dùng để ước lượng độ khó câu hỏi, 20% (770 học sinh) dùng để đánh giá; tối "
            "đa 10 câu hỏi.",
        ],
        [
            "Mô hình tham chiếu",
            f"Rasch 1PL ước lượng trên toàn bộ 3{NB}850 × 30 câu trả lời; chỉ "
            "dùng để đánh giá.",
        ],
        [
            "Số lần lặp",
            "5 lần lặp với các seed 12–16 (khác nhau về phân chia dữ liệu và tối ưu siêu "
            "tham số); kết quả được báo cáo dưới dạng trung bình ± độ lệch chuẩn.",
        ],
    ],
    [3.6, 13.0],
)
H("4.2. Các phương pháp đối sánh", 2)
P(
    "Khung phương pháp được so sánh với các chiến lược đã được sử dụng trong các nghiên cứu trước "
    "cho từng giai đoạn của bài toán, cùng một cận trên lý thuyết:"
)
bullets(
    [
        "<b>Giai đoạn có dữ liệu lịch sử:</b> (a) <i>xếp hạng thuần dự đoán</i> (ML-only), tức lựa "
        "chọn các câu hỏi có xác suất trả lời đúng dự đoán cao nhất, là chiến lược chuẩn của hệ "
        "khuyến nghị; (b) <i>chọn ngẫu nhiên</i>, tính bằng giá trị kỳ vọng của việc chọn ngẫu nhiên "
        "2 câu hỏi; (c) bốn mô hình dự đoán đại diện cho các họ IRT, theo vết tri thức, cây tăng "
        "cường độ dốc và học sâu, được tối ưu siêu tham số với cùng ngân sách; (d) các biến thể "
        "không hiệu chuẩn và hiệu chuẩn bằng hồi quy đơn điệu.",
        "<b>Giai đoạn khởi đầu lạnh:</b> (a) <i>chọn ngẫu nhiên</i>; (b) <i>bộ câu hỏi cố định</i> "
        "(fixed-form), trong đó mọi học sinh nhận cùng một trình tự câu hỏi, sắp xếp theo lượng "
        "thông tin kỳ vọng dưới phân phối tiên nghiệm; (c) <i>CAT</i>, lựa chọn câu hỏi có lượng "
        "thông tin Fisher lớn nhất [5, 6].",
        "<b>Cận trên:</b> tỉ lệ thuộc vùng mục tiêu cao nhất mà một chiến lược chọn top-2 lý tưởng "
        "có thể đạt được trên tập câu hỏi ứng viên, xác định theo mô hình tham chiếu.",
    ]
)
H("4.3. Chỉ số đánh giá", 2)
P(
    "<b>Chỉ số dự đoán và hiệu chuẩn.</b> AUC, log loss, điểm Brier và ECE với 10 khoảng chia "
    "đều: ECE = Σ<sub><i>b</i></sub> (<i>n<sub>b</sub></i>/<i>N</i>) · |<i>p̄<sub>b</sub></i> − "
    "<i>ȳ<sub>b</sub></i>|, trong đó <i>n<sub>b</sub></i>, <i>p̄<sub>b</sub></i> và "
    "<i>ȳ<sub>b</sub></i> lần lượt là số mẫu, xác suất dự đoán trung bình và tỉ lệ trả lời đúng "
    "quan sát trong khoảng <i>b</i>, và <i>N</i> là tổng số mẫu."
)
P(
    "<b>Chỉ số phù hợp sư phạm.</b> Để tránh đánh giá tự tham chiếu, chúng tôi sử dụng một mô hình "
    "Rasch tham chiếu (oracle) được ước lượng trên toàn bộ dữ liệu trả lời; mô hình này chỉ dùng "
    "cho đánh giá và không được phương pháp nào sử dụng khi lựa chọn câu hỏi. Với mỗi câu hỏi được "
    "đề xuất, mô hình tham chiếu cho xác suất <i>p</i><super>ref</super><sub><i>ui</i></sub> = "
    "σ(<i>θ<sub>u</sub></i> − <i>β<sub>i</sub></i>). <i>Tỉ lệ thuộc vùng</i> (in-band rate) "
    "<i>R</i> là tỉ lệ câu hỏi được đề xuất có <i>p</i><super>ref</super> ∈ [<i>l</i>, <i>h</i>]; "
    "<i>tỉ lệ quá dễ</i> và <i>tỉ lệ quá khó</i> được định nghĩa tương tự. <i>Tỉ lệ trả lời đúng "
    "thực tế</i> (realized accuracy) là tỉ lệ câu trả lời đúng quan sát được trên các câu hỏi được "
    "đề xuất; chỉ số này không phụ thuộc vào bất kỳ mô hình nào và có giá trị lý tưởng bằng "
    "<i>p</i>*. Mọi phương pháp được đánh giá trên cùng một vùng mục tiêu."
)
P(
    "<b>Cận trên và mức cải thiện chuẩn hóa.</b> Gọi <i>n<sub>u</sub></i> là số câu hỏi ứng viên "
    "của học sinh <i>u</i> và <i>n</i><super>in</super><sub><i>u</i></sub> là số câu hỏi ứng viên "
    "thuộc vùng mục tiêu theo mô hình tham chiếu. Cận trên <i>C</i> và mức cải thiện chuẩn hóa "
    "<i>G</i> của một phương pháp có tỉ lệ thuộc vùng <i>R</i> được định nghĩa như sau:"
)
eq(
    "<i>C</i> = Σ<sub><i>u</i></sub> min(<i>k</i>, <i>n</i><super>in</super><sub><i>u</i></sub>) / "
    "Σ<sub><i>u</i></sub> min(<i>k</i>, <i>n<sub>u</sub></i>),     <i>G</i> = (<i>R</i> − "
    "<i>R</i><sub>rand</sub>) / (<i>C</i> − <i>R</i><sub>rand</sub>),",
    5,
)
P(
    "trong đó <i>R</i><sub>rand</sub> là tỉ lệ thuộc vùng kỳ vọng khi chọn ngẫu nhiên. <i>G</i> = "
    "0 tương ứng với chọn ngẫu nhiên và <i>G</i> = 1 tương ứng với đạt cận trên; <i>G</i> cho phép "
    "so sánh giữa các thiết lập có tập câu hỏi ứng viên khác nhau."
)
P(
    "<b>Chỉ số cho giai đoạn khởi đầu lạnh.</b> Sai số căn quân phương (RMSE) và độ chệch (bias) "
    "của năng lực ước lượng so với năng lực tham chiếu <i>θ</i><super>ref</super>, là ước lượng EAP "
    "từ toàn bộ 30 câu trả lời của học sinh với cùng phân phối tiên nghiệm và cùng tham số độ khó; "
    "số câu hỏi trung bình; tỉ lệ thuộc vùng và tỉ lệ trả lời đúng thực tế của các câu hỏi đã sử "
    "dụng."
)
P(
    "<b>Kiểm định thống kê.</b> Đơn vị phân tích là học sinh. Với mỗi cặp phương pháp A và B, đại "
    "lượng ước lượng là hiệu trung bình A − B (lấy trung bình qua các lần lặp). Khoảng tin cậy 95% "
    f"được xác định bằng bootstrap theo cụm (cluster bootstrap) với 2{NB}000 lần lấy mẫu lại theo "
    "học sinh [23]; ở giai đoạn có dữ liệu lịch sử, mỗi học sinh xuất hiện trong cả 5 lần lặp, do "
    "đó mỗi lần lấy mẫu sử dụng chung một tập học sinh cho mọi lần lặp. Giá trị p được tính bằng "
    "kiểm định hạng có dấu Wilcoxon [22] trên hiệu theo từng học sinh (riêng AUC và RMSE, giá trị "
    "p được tính bằng bootstrap) và được hiệu chỉnh đa so sánh theo phương pháp Holm [21] trên "
    "toàn bộ 66 phép so sánh. Ảnh hưởng của việc sử dụng chỉ số tự tham chiếu thay cho đánh giá "
    "độc lập được phân tích ở Mục 5.5."
)

# ================================================================ 5
H("5. Kết quả thực nghiệm")
H("5.1. Khả năng dự đoán và mức độ hiệu chuẩn", 2)
rows = []
for m, name in MODELS.items():
    auc = s5v(m, "none", "test_ml_auc")
    rows.append(
        [
            name,
            pm(auc["mean"], auc["std"]),
            f"{vn(s5v(m, 'none', 'test_ml_log_loss')['mean'])} → "
            f"{vn(s5v(m, 'platt', 'test_ml_log_loss')['mean'])}",
            vn(s5v(m, "none", "test_cal_ece")["mean"]),
            vn(s5v(m, "platt", "test_cal_ece")["mean"]),
            vn(s5v(m, "isotonic", "test_cal_ece")["mean"]),
            pm(
                s5v(m, "platt", "test_cal_brier")["mean"],
                s5v(m, "platt", "test_cal_brier")["std"],
            ),
        ]
    )
table(
    "pred",
    "Khả năng dự đoán và mức độ hiệu chuẩn trên tập kiểm tra (phân chia 50/20/30, "
    "5 lần lặp). Các mô hình được tối ưu siêu tham số với 40 lượt thử theo log loss trên tập "
    "xác thực.",
    [
        "Mô hình",
        "AUC",
        "Log loss (gốc → Platt)",
        "ECE (gốc)",
        "ECE (Platt)",
        "ECE (hồi quy đơn điệu)",
        "Điểm Brier (Platt)",
    ],
    rows,
    [2.2, 2.4, 3.0, 1.9, 1.9, 2.4, 2.8],
)
ra = runs[runs["split"] == "50/20/30"].pivot_table(
    index=["model", "seed"], columns="calibration", values="test_ml_auc"
)
max_auc_diff = (ra["platt"] - ra["none"]).abs().max()
exp = f"{max_auc_diff:.1e}".split("e")
P(
    f"{tn('pred')} cho thấy bốn mô hình có khả năng phân biệt tương đương: AUC dao động từ "
    f"{vn(s5v('knowledge_tracing', 'none', 'test_ml_auc')['mean'])} (KT) đến "
    f"{vn(s5v('ncf', 'none', 'test_ml_auc')['mean'])} (NCF); chênh lệch giữa các mô hình có ý "
    f"nghĩa thống kê nhưng nhỏ (0,006–0,020; {tn('stats')}). Khác biệt chủ yếu nằm ở mức độ hiệu "
    f"chuẩn: mô hình KT có ECE bằng {vn(s5v('knowledge_tracing', 'none', 'test_cal_ece')['mean'])} "
    "với đường cong độ tin cậy dạng chữ S, cho thấy xác suất dự đoán bị co về vùng giữa "
    f"({fn('reliability')}), trong khi Rasch và NCF đã được hiệu chuẩn tốt. Phương pháp Platt giảm "
    f"ECE của KT xuống {vn(s5v('knowledge_tracing', 'platt', 'test_cal_ece')['mean'])} và log loss "
    f"từ {vn(s5v('knowledge_tracing', 'none', 'test_ml_log_loss')['mean'])} xuống "
    f"{vn(s5v('knowledge_tracing', 'platt', 'test_ml_log_loss')['mean'])} mà không làm thay đổi "
    f"AUC (chênh lệch AUC lớn nhất trước và sau hiệu chuẩn trên 20 lần chạy là "
    f"{exp[0].replace('.', ',')}·10<super>{int(exp[1])}</super>), phù hợp với tính chất bảo toàn "
    "thứ tự của phép biến đổi.".replace("<super>-", "<super>−")
)
figure(
    "reliability",
    FIGDIR / "vi_hinh2_do_tin_cay.png",
    "Biểu đồ độ tin cậy (reliability diagram) trên tập kiểm tra, gộp 5 lần lặp. Trục hoành: "
    "xác suất dự đoán trung bình trong mỗi khoảng; trục tung: tỉ lệ trả lời đúng quan sát được. "
    "Đường chéo biểu diễn hiệu chuẩn hoàn hảo; dải màu xám là vùng ZPD. Phương pháp Platt khắc "
    "phục dạng chữ S của mô hình KT.",
)

H("5.2. Đề xuất câu hỏi ở giai đoạn có dữ liệu lịch sử", 2)
rows = []
for m, name in MODELS.items():
    sig = st(f"Platt vs uncalibrated, ZPD ({name})", "in_band")["p_holm"] < 0.05
    rows.append(
        [
            name,
            mpm(r50(m, "none", "ped_ml_oracle_in_band_rate")),
            mpm(r50(m, "none", "ped_random_oracle_in_band_rate")),
            mpm(r50(m, "none", "ped_zpd_oracle_in_band_rate")),
            mpm(r50(m, "platt", "ped_zpd_oracle_in_band_rate")) + ("†" if sig else ""),
            mpm(r50(m, "platt", "ped_flow_oracle_in_band_rate")),
            mpm(r50(m, "platt", "ped_zpd_normalized_gain")),
            mpm(r50(m, "platt", "ped_zpd_realized_accuracy")),
        ]
    )
table(
    "hist",
    "Tỉ lệ thuộc vùng ZPD [0,55; 0,75] của hai câu hỏi được đề xuất, xác định theo mô "
    f"hình tham chiếu (phân chia 50/20/30, <i>w</i> = 0,6). Cận trên <i>C</i> = "
    f"{mpm(CEIL50)}. Ký hiệu †: khác biệt giữa hiệu chuẩn Platt và không hiệu chuẩn có ý nghĩa "
    "thống kê (kiểm định Wilcoxon, <i>p</i><sub>Holm</sub> &lt; 0,05). Xếp hạng lại ZPD khác "
    "biệt có ý nghĩa so với xếp hạng thuần dự đoán và so với chọn ngẫu nhiên ở cả bốn mô hình "
    "(<i>p</i><sub>Holm</sub> &lt; 0,001).",
    [
        "Mô hình",
        "Thuần dự đoán",
        "Chọn ngẫu nhiên",
        "ZPD (gốc)",
        "ZPD (Platt)",
        "Flow (Platt)",
        "Cải thiện chuẩn hóa <i>G</i>, ZPD (Platt)",
        "Tỉ lệ trả lời đúng, ZPD (Platt)",
    ],
    rows,
    [1.55, 2.15, 2.15, 2.15, 2.25, 2.15, 2.1, 2.1],
)
ml_gain = r50("rasch", "none", "ped_ml_normalized_gain").mean()
P(
    "<b>Xếp hạng thuần dự đoán cho kết quả thấp hơn chọn ngẫu nhiên.</b> Khi xếp hạng chỉ theo xác "
    "suất dự đoán, chỉ 4,7–6,0% câu hỏi được đề xuất thuộc vùng ZPD, so với 14,7% khi chọn ngẫu "
    f"nhiên; mức cải thiện chuẩn hóa mang giá trị âm ({vn(ml_gain, 2)} đối với Rasch). Có 92–94% "
    "câu hỏi được đề xuất thuộc loại quá dễ, và tỉ lệ trả lời đúng thực tế trên các câu hỏi này "
    f"xấp xỉ 0,90 ({tn('hist')}; {tn('sens')}, dòng <i>w</i> = 0)."
)
z = st("ZPD vs ML-only (Rasch 1PL, Platt)", "in_band")
P(
    "<b>Bước xếp hạng lại thu hẹp phần lớn khoảng cách tới cận trên.</b> Với hiệu chuẩn Platt, "
    "bước xếp hạng lại theo ZPD nâng tỉ lệ thuộc vùng lên 0,375–0,481. Đối với Rasch, hiệu so với "
    f"xếp hạng thuần dự đoán là {sgn(z['estimate'])} (khoảng tin cậy 95%: {ci(z)}). Mức cải thiện "
    "chuẩn hóa dao động từ 0,505 (KT) đến 0,739 (Rasch), nghĩa là bước xếp hạng lại thu hẹp "
    "50–74% khoảng cách giữa chọn ngẫu nhiên và cận trên. Tỉ lệ trả lời đúng thực tế giảm từ "
    "khoảng 0,90 xuống 0,69–0,71, gần hơn đáng kể với giá trị mục tiêu 0,65."
)
k = st("Platt vs uncalibrated, ZPD (KT)", "in_band")
x = st("Platt vs uncalibrated, ZPD (XGBoost)", "in_band")
n = st("Platt vs uncalibrated, ZPD (NCF)", "in_band")
kt_sd = (
    r50("knowledge_tracing", "none", "ped_zpd_oracle_in_band_rate").std(ddof=1),
    r50("knowledge_tracing", "platt", "ped_zpd_oracle_in_band_rate").std(ddof=1),
)
P(
    "<b>Hiệu chuẩn xác suất là điều kiện cần.</b> Phương pháp Platt cải thiện hiệu quả xếp hạng "
    f"lại đối với các mô hình hiệu chuẩn kém: {sgn(k['estimate'])} (khoảng tin cậy 95%: {ci(k)}) "
    f"đối với KT và {sgn(x['estimate'])} đối với XGBoost; đồng thời độ lệch chuẩn giữa các lần lặp "
    f"của KT giảm khoảng mười lần (từ {vn(kt_sd[0])} xuống {vn(kt_sd[1])}). Đối với các mô hình đã "
    "được hiệu chuẩn tốt, phương pháp Platt không mang lại cải thiện: kết quả của Rasch không thay "
    f"đổi và của NCF giảm nhẹ ({sgn(n['estimate'])}). Hồi quy đơn điệu đạt ECE thấp nhất "
    f"({tn('pred')}) nhưng cho kết quả xếp hạng lại kém hơn Platt (Rasch: 0,450 so với 0,481). "
    "Nguyên nhân là hồi quy đơn điệu tạo ra một hàm bậc thang: với mô hình Rasch (seed 12), phép "
    f"biến đổi này chỉ sinh ra 114 giá trị xác suất phân biệt trên 34{NB}650 cặp học sinh–câu hỏi, "
    "khiến trung bình 21,7% câu hỏi ứng viên của mỗi học sinh có điểm bằng nhau và thứ tự giữa "
    "chúng không còn mang thông tin. Như vậy, ECE thấp là chưa đủ; phép hiệu chuẩn cần đồng thời "
    "chính xác và bảo toàn thứ tự chặt."
)
r_n = st("Rasch 1PL vs NCF, ZPD + Platt", "in_band")
r_k = st("Rasch 1PL vs KT, ZPD + Platt", "in_band")
P(
    "<b>So sánh giữa các mô hình.</b> Mô hình Rasch cho kết quả xếp hạng lại tốt nhất, cao hơn NCF "
    f"{sgn(r_n['estimate'])} và cao hơn KT {sgn(r_k['estimate'])} (<i>p</i><sub>Holm</sub> &lt; "
    "0,001), mặc dù AUC của NCF cao hơn. Kết quả này cho thấy hiệu quả của bước xếp hạng lại phụ "
    "thuộc vào độ chính xác của giá trị xác suất trong khoảng 0,55–0,75 nhiều hơn là vào khả năng "
    "phân biệt tổng thể. Cần lưu ý rằng mô hình tham chiếu cũng là mô hình Rasch (xem Mục 7); tuy "
    "nhiên, tỉ lệ trả lời đúng thực tế, vốn không phụ thuộc mô hình, cho cùng xu hướng."
)

H("5.3. Chẩn đoán năng lực ở giai đoạn khởi đầu lạnh", 2)
POL = {
    "random": "Chọn ngẫu nhiên",
    "fixed": "Bộ câu hỏi cố định",
    "cat": "CAT",
    "weighted": "ZPD – chế độ trọng số",
    "filter": "ZPD – chế độ lọc",
}
STATS_POL = {"weighted": "ZPD weighted", "filter": "ZPD filter"}
rows = []
for p, name in POL.items():

    def v(metric):
        r = cs(p, metric)
        return pm(r["mean"], r["std"])

    delta = ""
    if p in STATS_POL:
        r = st(f"{STATS_POL[p]} vs CAT", "theta_rmse")
        delta = f"{sgn(r['estimate'])} {ci(r)}; <i>p</i> = {pval(r['p_holm'])}"
    rows.append(
        [
            name,
            v("theta_rmse"),
            v("theta_bias"),
            v("oracle_in_band_rate"),
            v("realized_accuracy"),
            delta,
        ]
    )
table(
    "cold",
    "Kết quả chẩn đoán ở giai đoạn khởi đầu lạnh với 10 câu hỏi (770 học sinh đánh giá "
    "trong mỗi lần lặp, 5 lần lặp). Sai số được tính so với năng lực tham chiếu "
    "<i>θ</i><super>ref</super>. Cột cuối: hiệu RMSE so với CAT, kèm khoảng tin cậy 95% "
    "(bootstrap theo học sinh) và giá trị <i>p</i> đã hiệu chỉnh Holm.",
    [
        "Chiến lược",
        "RMSE của <i>θ</i>",
        "Độ chệch của <i>θ</i>",
        "Tỉ lệ thuộc vùng",
        "Tỉ lệ trả lời đúng (mục tiêu 0,65)",
        "ΔRMSE so với CAT",
    ],
    rows,
    [3.0, 2.3, 2.4, 2.3, 2.4, 4.2],
)
cf = st("CAT vs Fixed", "theta_rmse")
cr = st("CAT vs Random", "theta_rmse")
w_in = st("ZPD weighted vs CAT", "in_band")
w_re = st("ZPD weighted vs CAT", "realized")
w_rm = st("ZPD weighted vs CAT", "theta_rmse")
f_rm = st("ZPD filter vs CAT", "theta_rmse")
P(
    f"Theo {tn('cold')}, các chiến lược thích ứng ước lượng năng lực chính xác hơn các chiến lược "
    f"không thích ứng (CAT so với bộ câu hỏi cố định: ΔRMSE = {sgn(cf['estimate'])}; so với chọn "
    f"ngẫu nhiên: {sgn(cr['estimate'])}; <i>p</i><sub>Holm</sub> &lt; 0,05). Do CAT lựa chọn các "
    "câu hỏi có xác suất trả lời đúng xấp xỉ 0,5, tỉ lệ trả lời đúng thực tế chỉ đạt 0,49 và ước "
    "lượng năng lực có độ chệch âm (−0,089). Việc bổ sung ràng buộc ZPD làm thay đổi rõ rệt độ "
    "khó của các câu hỏi được sử dụng: so với CAT, chế độ trọng số tăng tỉ lệ thuộc vùng thêm "
    f"{sgn(w_in['estimate'])} và tỉ lệ trả lời đúng thêm {sgn(w_re['estimate'])}, đưa tỉ lệ trả lời "
    "đúng về 0,655, sát giá trị mục tiêu 0,65. Đáng lưu ý, ràng buộc này không làm giảm độ chính "
    "xác đo lường: RMSE của chế độ trọng số không khác biệt có ý nghĩa thống kê so với CAT "
    f"(<i>p</i><sub>Holm</sub> = {vn(w_rm['p_holm'], 2)}), còn chế độ lọc có RMSE thấp hơn CAT "
    f"({sgn(f_rm['estimate'])}; <i>p</i><sub>Holm</sub> = {vn(f_rm['p_holm'])}). Độ chệch của cả "
    "hai chế độ ZPD xấp xỉ bằng 0."
)
c5 = curve[curve["n"] == 5].set_index("policy")["rmse_mean"]
c20 = curve[curve["n"] == 20].set_index("policy")["rmse_mean"]
P(
    f"{fn('curve')} mở rộng phân tích tới 20 câu hỏi. Với bài kiểm tra ngắn, các chiến lược ZPD "
    f"ước lượng <i>θ</i> chính xác hơn CAT (tại 5 câu hỏi, RMSE của chế độ lọc là {vn(c5['filter'])}, "
    f"chế độ trọng số {vn(c5['weighted'])}, CAT {vn(c5['cat'])}, bộ câu hỏi cố định "
    f"{vn(c5['fixed'])} và chọn ngẫu nhiên {vn(c5['random'])}). Các chiến lược thích ứng hội tụ từ "
    f"khoảng 16 câu hỏi; tại 20 câu hỏi, CAT đạt RMSE thấp hơn một chút ({vn(c20['cat'])} so với "
    f"{vn(c20['weighted'])}–{vn(c20['filter'])}), khi cả ba chiến lược đã sử dụng hai phần ba ngân "
    "hàng câu hỏi."
)
figure(
    "curve",
    FIGDIR / "vi_hinh3_rmse_khoi_dau_lanh.png",
    "RMSE của <i>θ</i> theo số câu hỏi đã trả lời (1–20), trung bình ± độ lệch chuẩn qua 5 lần "
    "lặp, tính từ nhật ký từng bước của các lần chạy không áp dụng quy tắc dừng sớm.",
    13.5,
)
w40 = stop[
    (stop["policy"] == "weighted")
    & (stop["max_questions"] == 10)
    & (stop["threshold"].round(2) == 0.40)
].iloc[0]
fewer = 1 - w40["avg_questions_to_stop_mean"] / 10
P(
    "<b>Quy tắc dừng.</b> Với ngân hàng câu hỏi hiện có, phương sai hậu nghiệm sau <i>n</i> câu "
    "hỏi xấp xỉ 1/(1 + 0,2<i>n</i>), tức khoảng 0,33 sau 10 câu hỏi; do đó ngưỡng mặc định 0,25 "
    "không bao giờ được kích hoạt trong giới hạn 10 câu hỏi. Kết quả khảo sát các ngưỡng (Hình A1, "
    "Phụ lục A) cho thấy ngưỡng 0,35–0,40 tạo ra sự cân bằng hợp lý: với chế độ trọng số và ngưỡng "
    f"0,40, số câu hỏi trung bình là {vn(w40['avg_questions_to_stop_mean'], 1)} (giảm "
    f"{fewer * 100:.0f}%), RMSE bằng {vn(w40['theta_rmse_mean'])} (so với "
    f"{vn(cs('weighted', 'theta_rmse')['mean'])} khi sử dụng đủ 10 câu hỏi), tỉ lệ thuộc vùng bằng "
    f"{vn(w40['oracle_in_band_rate_mean'])} và tỉ lệ trả lời đúng bằng "
    f"{vn(w40['realized_accuracy_mean'])}."
)

H("5.4. Phân tích độ nhạy", 2)
rows = []
for w in (0.0, 0.25, 0.30, 0.6, 1.0):

    def v6(metric):
        r = s6[
            (s6["calibration"] == "platt")
            & (s6["w"] == w)
            & (s6["model"] == "rasch")
            & (s6["metric"] == metric)
        ].iloc[0]
        return pm(r["mean"], r["std"])

    rows.append(
        [
            "Trọng số sư phạm <i>w</i>",
            vn(w, 2) + (" (mặc định)" if w == 0.6 else ""),
            v6("ped_zpd_oracle_in_band_rate"),
            v6("ped_zpd_realized_accuracy"),
            "",
            "",
        ]
    )
BANDS = {
    "hard": ("Khó", "[0,45; 0,65], <i>p</i>* = 0,55"),
    "narrow": ("Hẹp", "[0,60; 0,70], <i>p</i>* = 0,65"),
    "default": ("Mặc định", "[0,55; 0,75], <i>p</i>* = 0,65"),
    "wide": ("Rộng", "[0,50; 0,80], <i>p</i>* = 0,65"),
    "easy": ("Dễ", "[0,65; 0,85], <i>p</i>* = 0,75"),
}
for b, (name, rng) in BANDS.items():
    h = s8[
        (s8["part"] == "history")
        & (s8["band"] == b)
        & (s8["calibration"] == "platt")
        & (s8["label"] == "rasch")
    ]
    c = s8[
        (s8["part"] == "cold_start") & (s8["band"] == b) & (s8["label"] == "weighted")
    ]
    rows.append(
        [
            "Vùng mục tiêu",
            f"{name}: {rng}",
            mpm(h["ped_zpd_oracle_in_band_rate"]),
            mpm(h["ped_zpd_realized_accuracy"]),
            mpm(h["ped_zpd_normalized_gain"]),
            mpm(c["realized_accuracy"]),
        ]
    )
for split, items, cl in (
    ("50/20/30", "15/6/9", CEIL50),
    ("70/20/10", "21/5/4", CEIL70),
):
    r = runs[
        (runs["split"] == split)
        & (runs["model"] == "rasch")
        & (runs["calibration"] == "platt")
    ]
    rows.append(
        [
            "Phân chia dữ liệu",
            f"{split} ({items} câu)",
            mpm(r["ped_zpd_oracle_in_band_rate"]),
            mpm(r["ped_zpd_realized_accuracy"]),
            f"{vn(r['ped_zpd_normalized_gain'].mean())} (<i>C</i> = {vn(cl.mean())})",
            "",
        ]
    )
table(
    "sens",
    "Phân tích độ nhạy. Giai đoạn có dữ liệu lịch sử: Rasch 1PL, hiệu chuẩn Platt, "
    "top-2. Giai đoạn khởi đầu lạnh: ZPD – chế độ trọng số, 10 câu hỏi. Kết quả đầy đủ cho các "
    "mô hình còn lại được trình bày trong tài liệu bổ sung.",
    [
        "Yếu tố",
        "Giá trị",
        "Tỉ lệ thuộc vùng (có lịch sử)",
        "Tỉ lệ trả lời đúng (có lịch sử)",
        "Cải thiện chuẩn hóa <i>G</i> (có lịch sử)",
        "Tỉ lệ trả lời đúng (khởi đầu lạnh)",
    ],
    rows,
    [3.1, 3.9, 2.4, 2.4, 2.4, 2.4],
    left_cols=2,
)
P(
    f"<b>Trọng số sư phạm <i>w</i>.</b> Hiệu quả của bước xếp hạng lại xuất hiện sau một ngưỡng "
    f"chuyển tiếp rõ rệt giữa <i>w</i> = 0,25 và <i>w</i> = 0,30 ({tn('sens')}, {fn('weight')}). "
    "Dưới ngưỡng này, kết quả trùng với xếp hạng thuần dự đoán; trên ngưỡng, tỉ lệ thuộc vùng "
    "tăng mạnh. Nguyên nhân là điểm phù hợp của các câu hỏi dễ không bằng 0 mà giảm dần trong "
    "khoảng dung sai <i>τ</i>, do đó một câu hỏi dễ (<i>p</i> ≈ 0,95) vẫn có điểm tổng hợp cao hơn "
    "câu hỏi nằm tại tâm vùng mục tiêu cho đến khi <i>w</i> đủ lớn. Trên ngưỡng, việc tăng <i>w</i> "
    "cải thiện đơn điệu cả tỉ lệ thuộc vùng lẫn mức độ sát mục tiêu; với <i>w</i> = 1, tỉ lệ trả "
    "lời đúng của Rasch đạt 0,646, gần như trùng với giá trị mục tiêu. Do các chỉ số dự đoán không "
    "phụ thuộc vào <i>w</i>, trong đánh giá ngoại tuyến không ghi nhận sự đánh đổi nào khi tăng "
    "<i>w</i>."
)
figure(
    "weight",
    FIGDIR / "vi_hinh4_trong_so_w.png",
    "Tỉ lệ thuộc vùng ZPD (hàng trên) và tỉ lệ trả lời đúng thực tế (hàng dưới) theo trọng số "
    "sư phạm <i>w</i> đối với bốn mô hình, không hiệu chuẩn và hiệu chuẩn Platt (dải màu: ± một "
    "độ lệch chuẩn qua 5 lần lặp).",
)
P(
    "<b>Vùng mục tiêu.</b> Khi thay đổi vùng mục tiêu, mức cải thiện chuẩn hóa gần như không đổi "
    "(Rasch: 0,72–0,79 trên cả năm vùng) và thứ hạng giữa các mô hình được giữ nguyên "
    f"({fn('band')}), cho thấy khung phương pháp điều chỉnh theo đúng vùng mục tiêu được cấu hình. "
    "Ở giai đoạn khởi đầu lạnh, chế độ trọng số cho tỉ lệ trả lời đúng gần như trùng với mục tiêu "
    "(0,542 / 0,655 / 0,757 tương ứng với mục tiêu 0,55 / 0,65 / 0,75), trong khi CAT duy trì ở "
    "mức 0,49 bất kể mục tiêu. Ở giai đoạn có dữ liệu lịch sử với <i>w</i> = 0,6, tỉ lệ trả lời "
    "đúng thay đổi theo mục tiêu nhưng cao hơn mục tiêu khoảng 0,03–0,05 do thành phần (1 − "
    "<i>w</i>)·<i>p</i> ưu tiên các câu hỏi dễ hơn. Sự đánh đổi giữa mục tiêu sư phạm và độ chính "
    "xác đo lường chỉ xuất hiện rõ khi mục tiêu cách xa 0,5: với vùng dễ (<i>p</i>* = 0,75), RMSE "
    "của <i>θ</i> là 0,389–0,406, cao hơn CAT (0,360), do các câu hỏi dễ mang ít thông tin Fisher "
    "hơn."
)
figure(
    "band",
    FIGDIR / "vi_hinh5_vung_muc_tieu.png",
    "Phân tích độ nhạy theo vùng mục tiêu. Bên trái: xếp hạng lại ở giai đoạn có dữ liệu lịch "
    "sử (hiệu chuẩn Platt, top-2) so với cận trên. Bên phải: lựa chọn câu hỏi ở giai đoạn khởi "
    "đầu lạnh (10 câu hỏi). Hàng dưới: tỉ lệ trả lời đúng thực tế so với xác suất mục tiêu "
    "<i>p</i>* (vạch đen).",
)
P(
    "<b>Phân chia dữ liệu.</b> Với tỉ lệ 70/20/10 (tương ứng 21/5/4 câu hỏi sau làm tròn), mỗi học "
    f"sinh chỉ còn 4 câu hỏi ứng viên: {NO_IN70 * 100:.0f}% học sinh không có câu hỏi nào thuộc vùng "
    f"mục tiêu và cận trên giảm xuống {vn(CEIL70.mean())}, so với {vn(CEIL50.mean())} ở tỉ lệ "
    "50/20/30. Trong thiết lập này, xếp hạng thuần dự đoán cho kết quả tương đương chọn ngẫu nhiên "
    "và các mô hình không còn phân biệt được với nhau. Thứ hạng về khả năng dự đoán và thứ hạng về "
    "mức cải thiện chuẩn hóa giống nhau ở cả hai cách phân chia, do đó các kết luận chính không "
    "thay đổi. Tuy nhiên, kết quả này cho thấy việc đánh giá bài toán lựa chọn câu hỏi đòi hỏi số "
    "câu hỏi ứng viên đủ lớn, và cận trên cần được báo cáo cùng với kết quả."
)

H("5.5. Đánh giá tự tham chiếu so với đánh giá độc lập", 2)
selfrep = []
for m, name in MODELS.items():
    a = s5v(m, "none", "zpd_top2_zpd_alignment_rate")
    selfrep.append(
        [
            f"Có lịch sử – {name} + ZPD",
            pm(a["mean"], a["std"]),
            mpm(r50(m, "none", "ped_zpd_oracle_in_band_rate")),
        ]
    )
for p in ("filter", "weighted", "cat"):
    a, b = cs(p, "zpd_alignment_rate"), cs(p, "oracle_in_band_rate")
    selfrep.append(
        [f"Khởi đầu lạnh – {POL[p]}", pm(a["mean"], a["std"]), pm(b["mean"], b["std"])]
    )
kt_self = s5v("knowledge_tracing", "none", "zpd_top2_zpd_alignment_rate")["mean"]
kt_ind = r50("knowledge_tracing", "none", "ped_zpd_oracle_in_band_rate").mean()
P(
    f"{tn('selfref')} so sánh tỉ lệ thuộc vùng ZPD tính bằng xác suất dự đoán của chính mô hình "
    "được dùng để lựa chọn câu hỏi (đánh giá tự tham chiếu) với tỉ lệ tính bằng mô hình tham chiếu "
    "độc lập. Đánh giá tự tham chiếu đảo ngược hoàn toàn thứ hạng giữa các mô hình: KT xếp cao "
    f"nhất ({vn(kt_self)}) theo đánh giá tự tham chiếu nhưng thấp nhất ({vn(kt_ind)}) theo đánh "
    "giá độc lập. Ở giai đoạn khởi đầu lạnh, đánh giá tự tham chiếu cho các chiến lược ZPD giá trị "
    "cao gần gấp đôi so với đánh giá độc lập, trong khi với CAT xu hướng ngược lại "
    f"({vn(cs('cat', 'zpd_alignment_rate')['mean'])} so với "
    f"{vn(cs('cat', 'oracle_in_band_rate')['mean'])}). Do đó, toàn bộ kết quả trong bài báo được "
    "báo cáo theo đánh giá độc lập."
)
table(
    "selfref",
    "Tỉ lệ câu hỏi thuộc vùng ZPD theo đánh giá tự tham chiếu (dùng xác suất dự đoán "
    "của chính mô hình) và theo đánh giá độc lập (mô hình tham chiếu). Giai đoạn có dữ liệu lịch "
    "sử: phân chia 50/20/30, không hiệu chuẩn; giai đoạn khởi đầu lạnh: 10 câu hỏi.",
    ["Phương pháp", "Đánh giá tự tham chiếu", "Đánh giá độc lập"],
    selfrep,
    [7.0, 4.4, 4.4],
)

H("5.6. Tổng hợp kết quả kiểm định thống kê", 2)
SEL = [
    (
        "ZPD vs ML-only (Rasch 1PL, Platt)",
        "in_band",
        "Rasch + Platt: xếp hạng lại ZPD so với thuần dự đoán",
    ),
    (
        "ZPD vs random (Rasch 1PL, Platt)",
        "in_band",
        "Rasch + Platt: xếp hạng lại ZPD so với chọn ngẫu nhiên",
    ),
    (
        "ZPD vs ML-only (KT, Platt)",
        "in_band",
        "KT + Platt: xếp hạng lại ZPD so với thuần dự đoán",
    ),
    ("Platt vs uncalibrated, ZPD (KT)", "in_band", "KT: Platt so với không hiệu chuẩn"),
    (
        "Platt vs uncalibrated, ZPD (XGBoost)",
        "in_band",
        "XGBoost: Platt so với không hiệu chuẩn",
    ),
    (
        "Platt vs uncalibrated, ZPD (Rasch 1PL)",
        "in_band",
        "Rasch: Platt so với không hiệu chuẩn",
    ),
    (
        "Platt vs uncalibrated, ZPD (NCF)",
        "in_band",
        "NCF: Platt so với không hiệu chuẩn",
    ),
    (
        "Rasch 1PL vs NCF, ZPD + Platt",
        "in_band",
        "Rasch so với NCF (xếp hạng lại ZPD + Platt)",
    ),
    ("Rasch 1PL vs NCF", "auc", "Rasch so với NCF"),
    ("ZPD filter vs CAT", "theta_rmse", "Khởi đầu lạnh: chế độ lọc so với CAT"),
    ("ZPD weighted vs CAT", "theta_rmse", "Khởi đầu lạnh: chế độ trọng số so với CAT"),
    ("ZPD weighted vs CAT", "in_band", "Khởi đầu lạnh: chế độ trọng số so với CAT"),
    ("ZPD weighted vs CAT", "realized", "Khởi đầu lạnh: chế độ trọng số so với CAT"),
    ("CAT vs Random", "theta_rmse", "Khởi đầu lạnh: CAT so với chọn ngẫu nhiên"),
]
MET = {
    "in_band": "Tỉ lệ thuộc vùng",
    "auc": "AUC",
    "theta_rmse": "RMSE của <i>θ</i>",
    "realized": "Tỉ lệ trả lời đúng",
}
rows = []
for comp, metric, label in SEL:
    r = st(comp, metric)
    rows.append([label, MET[metric], sgn(r["estimate"]), ci(r), pval(r["p_holm"])])
table(
    "stats",
    "Kết quả kiểm định cho các phép so sánh chính (A so với B). Đơn vị phân tích là học "
    "sinh; khoảng tin cậy 95% được xác định bằng bootstrap theo cụm; giá trị <i>p</i> được hiệu "
    "chỉnh Holm trên toàn bộ 66 phép so sánh (kết quả đầy đủ trong tài liệu bổ sung). Giá trị "
    f"<i>p</i> tính bằng bootstrap có cận dưới 1/<i>B</i> (<i>B</i> = 2{NB}000), do đó các giá "
    "trị <i>p</i> đã hiệu chỉnh tương ứng là ước lượng bảo thủ.",
    [
        "So sánh (A so với B)",
        "Chỉ số",
        "A − B",
        "Khoảng tin cậy 95%",
        "<i>p</i> (Holm)",
    ],
    rows,
    [7.0, 2.7, 1.8, 3.2, 1.9],
)

# ================================================================ 6
H("6. Thảo luận")
P(
    "<b>Mục tiêu dự đoán và mục tiêu sư phạm.</b> Kết quả quan trọng nhất của nghiên cứu là xếp "
    "hạng thuần dự đoán không chỉ chưa tối ưu mà còn cho mức độ phù hợp sư phạm thấp hơn chọn ngẫu "
    "nhiên. Hiện tượng này xuất hiện ở cả bốn họ mô hình, cho thấy nó bắt nguồn từ mục tiêu xếp "
    "hạng chứ không phải từ một mô hình cụ thể. Vì vậy, ràng buộc sư phạm cần được thiết kế thành "
    "một thành phần riêng, độc lập với mô hình dự đoán, như trong khung phương pháp đề xuất."
)
P(
    "<b>Khuyến nghị cấu hình.</b> Từ các kết quả ở Mục 5, chúng tôi đề xuất các khuyến nghị sau:"
)
bullets(
    [
        "Đánh giá mức độ hiệu chuẩn (ECE, biểu đồ độ tin cậy) trước khi áp dụng bước xếp hạng lại; "
        "sử dụng phương pháp Platt cho các mô hình hiệu chuẩn kém; không cần hiệu chuẩn bổ sung cho "
        "các mô hình đã hiệu chuẩn tốt; tránh sử dụng hồi quy đơn điệu khi xác suất sau hiệu chuẩn "
        "được dùng để xếp hạng.",
        "Chọn trọng số sư phạm <i>w</i> ≥ 0,3, vì dưới ngưỡng này bước xếp hạng lại không có tác "
        "dụng; <i>w</i> trong khoảng 0,6–1 cho tỉ lệ trả lời đúng gần mục tiêu nhất.",
        "Ở giai đoạn khởi đầu lạnh, ưu tiên chế độ trọng số khi mục tiêu là độ khó phù hợp, do chế "
        "độ này đạt tỉ lệ trả lời đúng sát mục tiêu nhất mà không kém CAT về độ chính xác; sử dụng "
        "chế độ lọc khi ưu tiên độ chính xác của ước lượng năng lực.",
        "Xác định ngưỡng dừng theo đặc điểm của ngân hàng câu hỏi; với ngân hàng câu hỏi trong "
        "nghiên cứu này, ngưỡng phù hợp là 0,35–0,40.",
        "Trong đánh giá ngoại tuyến, bảo đảm mỗi học sinh có đủ số câu hỏi ứng viên và luôn báo cáo "
        "cận trên cùng với kết quả.",
    ]
)
P(
    "<b>Hạn chế của đánh giá tự tham chiếu.</b> Chỉ số tự tham chiếu không chỉ đánh giá quá cao kết "
    f"quả mà còn có thể đảo ngược kết luận ({tn('selfref')}): mô hình hiệu chuẩn kém (KT) tập "
    "trung nhiều xác suất dự đoán vào vùng mục tiêu nên có vẻ phù hợp với ZPD nhất, trong khi thực "
    "tế là kém nhất. Chúng tôi khuyến nghị các nghiên cứu về đề xuất câu hỏi có ràng buộc sư phạm "
    "báo cáo ít nhất một chỉ số không phụ thuộc mô hình, chẳng hạn tỉ lệ trả lời đúng thực tế."
)
P(
    "<b>Đánh đổi giữa mục tiêu sư phạm và độ chính xác đo lường.</b> Khi xác suất mục tiêu nằm "
    "trong khoảng 0,55–0,65, ràng buộc ZPD hầu như không làm giảm độ chính xác ước lượng năng lực, "
    "và với bài kiểm tra ngắn còn cải thiện độ chính xác (do CAT có độ chệch âm). Khi xác suất mục "
    "tiêu cao hơn (câu hỏi dễ hơn), sự đánh đổi trở nên rõ rệt. Do đó, xác suất mục tiêu là một "
    "tham số thiết kế cần được lựa chọn tùy theo mục đích của từng giai đoạn (chẩn đoán hay luyện "
    "tập)."
)

# ================================================================ 7
H("7. Hạn chế của nghiên cứu")
bullets(
    [
        "Nghiên cứu sử dụng một bộ dữ liệu với ngân hàng 30 câu hỏi và không có thông tin về trình "
        "tự thời gian. Quy mô ngân hàng câu hỏi nhỏ giới hạn cận trên và làm giảm lợi ích của ràng "
        "buộc ZPD khi bài kiểm tra dài (Hình A1).",
        "Đánh giá ngoại tuyến đo lường mức độ phù hợp về độ khó, không đo lường kết quả học tập; tác "
        "động đối với kết quả học tập cần được kiểm chứng bằng thực nghiệm trực tuyến với người học.",
        "Mô hình tham chiếu là mô hình Rasch nên có thể thiên lệch có lợi cho mô hình Rasch. Tuy "
        "nhiên, tỉ lệ trả lời đúng thực tế (không phụ thuộc mô hình) cho cùng xu hướng, và NCF, một "
        "mô hình không thuộc họ Rasch, xếp ngay sau Rasch.",
        "Năng lực tham chiếu ở giai đoạn khởi đầu lạnh được ước lượng từ toàn bộ bài làm, bao gồm cả "
        "các câu hỏi đã sử dụng trong quá trình chẩn đoán; do đó RMSE phản ánh mức độ nhất quán với "
        "ước lượng từ toàn bộ bài và có xu hướng lạc quan. Khoảng tin cậy 95% của <i>θ</i> mang tính "
        "bảo thủ (tỉ lệ bao phủ xấp xỉ 0,99).",
        "Mô hình KT trong nghiên cứu là một mô hình mức thành thạo đơn giản theo nhãn phân loại câu "
        "hỏi, không phải BKT hay DKT; các kết luận về KT chỉ áp dụng cho dạng mô hình này.",
    ]
)

# ================================================================ 8
H("8. Kết luận")
P(
    "Bài báo đề xuất một khung phương pháp độc lập với mô hình dự đoán cho bài toán lựa chọn câu "
    "hỏi có ràng buộc sư phạm, gồm thành phần chẩn đoán năng lực ở giai đoạn khởi đầu lạnh dựa trên "
    "mô hình Rasch và thành phần xếp hạng lại theo vùng ZPD/Flow ở giai đoạn có dữ liệu lịch sử, "
    "cùng một quy trình đánh giá độc lập với mô hình được đánh giá. Kết quả thực nghiệm có kiểm "
    "định thống kê cho thấy: (i) xếp hạng thuần dự đoán cho mức độ phù hợp sư phạm thấp hơn chọn "
    "ngẫu nhiên; (ii) bước xếp hạng lại thu hẹp 50–74% khoảng cách tới cận trên khi xác suất dự "
    "đoán được hiệu chuẩn; (iii) ở giai đoạn khởi đầu lạnh, ràng buộc ZPD đưa độ khó về đúng mức "
    "mục tiêu mà không làm giảm độ chính xác đo lường so với CAT. Hướng nghiên cứu tiếp theo gồm "
    "kiểm chứng trên nhiều bộ dữ liệu với ngân hàng câu hỏi lớn hơn và có trình tự thời gian, và "
    "thực nghiệm trực tuyến nhằm đánh giá tác động đối với kết quả học tập."
)
P(
    "<b>Tính sẵn có của dữ liệu và mã nguồn.</b> Mã nguồn, cấu hình thực nghiệm, kịch bản tái lập "
    "và số liệu tổng hợp được lưu trữ trong kho mã nguồn của nghiên cứu; mọi bảng và hình trong bài "
    "báo được sinh tự động từ kết quả thực nghiệm (Phụ lục B)."
)

# ================================================================ refs
H("Tài liệu tham khảo")
REFS = [
    "L. S. Vygotsky. <i>Mind in Society: The Development of Higher Psychological Processes</i>. "
    "Harvard University Press, 1978.",
    "M. Csikszentmihalyi. <i>Flow: The Psychology of Optimal Experience</i>. Harper &amp; Row, "
    "1990.",
    "G. Rasch. <i>Probabilistic Models for Some Intelligence and Attainment Tests</i>. Danish "
    "Institute for Educational Research, 1960.",
    "F. M. Lord. <i>Applications of Item Response Theory to Practical Testing Problems</i>. "
    "Lawrence Erlbaum, 1980.",
    "W. J. van der Linden, C. A. W. Glas (Eds.). <i>Elements of Adaptive Testing</i>. Springer, "
    "2010.",
    "H. Wainer (Ed.). <i>Computerized Adaptive Testing: A Primer</i> (2nd ed.). Lawrence "
    "Erlbaum, 2000.",
    "A. T. Corbett, J. R. Anderson. Knowledge tracing: Modeling the acquisition of procedural "
    "knowledge. <i>User Modeling and User-Adapted Interaction</i>, 4(4):253–278, 1994.",
    "C. Piech et al. Deep knowledge tracing. <i>Advances in Neural Information Processing "
    "Systems 28</i>, 2015.",
    "R. Pelánek. Bayesian knowledge tracing, logistic models, and beyond: an overview of learner "
    "modeling techniques. <i>User Modeling and User-Adapted Interaction</i>, 27:313–350, 2017.",
    "N. Manouselis, H. Drachsler, R. Vuorikari, H. Hummel, R. Koper. Recommender systems in "
    "technology enhanced learning. In <i>Recommender Systems Handbook</i>, 387–415. Springer, "
    "2011.",
    "X. He, L. Liao, H. Zhang, L. Nie, X. Hu, T.-S. Chua. Neural collaborative filtering. "
    "<i>Proceedings of WWW</i>, 2017.",
    "T. Chen, C. Guestrin. XGBoost: A scalable tree boosting system. <i>Proceedings of KDD</i>, "
    "2016.",
    "J. Platt. Probabilistic outputs for support vector machines and comparisons to regularized "
    "likelihood methods. In <i>Advances in Large Margin Classifiers</i>. MIT Press, 1999.",
    "B. Zadrozny, C. Elkan. Transforming classifier scores into accurate multiclass probability "
    "estimates. <i>Proceedings of KDD</i>, 2002.",
    "A. Niculescu-Mizil, R. Caruana. Predicting good probabilities with supervised learning. "
    "<i>Proceedings of ICML</i>, 2005.",
    "C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger. On calibration of modern neural networks. "
    "<i>Proceedings of ICML</i>, 2017.",
    "T. Akiba, S. Sano, T. Yanase, T. Ohta, M. Koyama. Optuna: A next-generation hyperparameter "
    "optimization framework. <i>Proceedings of KDD</i>, 2019.",
    "A. I. Schein, A. Popescul, L. H. Ungar, D. M. Pennock. Methods and metrics for cold-start "
    "recommendations. <i>Proceedings of SIGIR</i>, 2002.",
    "K. Wauters, P. Desmet, W. Van den Noortgate. Adaptive item-based learning environments "
    "based on the item response theory: possibilities and challenges. <i>Journal of Computer "
    "Assisted Learning</i>, 26(6):549–562, 2010.",
    "C.-M. Chen, H.-M. Lee, Y.-H. Chen. Personalized e-learning system using item response "
    "theory. <i>Computers &amp; Education</i>, 44(3):237–255, 2005.",
    "S. Holm. A simple sequentially rejective multiple test procedure. <i>Scandinavian Journal "
    "of Statistics</i>, 6(2):65–70, 1979.",
    "F. Wilcoxon. Individual comparisons by ranking methods. <i>Biometrics Bulletin</i>, "
    "1(6):80–83, 1945.",
    "B. Efron, R. J. Tibshirani. <i>An Introduction to the Bootstrap</i>. Chapman &amp; Hall, "
    "1993.",
    "M. P. Naeini, G. F. Cooper, M. Hauskrecht. Obtaining well calibrated probabilities using "
    "Bayesian binning. <i>Proceedings of AAAI</i>, 2015.",
]
for i, r in enumerate(REFS, 1):
    story.append(Paragraph(f"[{i}] {r}", REF))

# ================================================================ appendix
story.append(PageBreak())
H("Phụ lục A. Quy tắc dừng ở giai đoạn khởi đầu lạnh")
img = Image(str(FIGDIR / "vi_hinhA1_quy_tac_dung.png"))
img.drawWidth, img.drawHeight = 16.4 * cm, 16.4 * cm * img.imageHeight / img.imageWidth
story.append(
    KeepTogether(
        [
            img,
            Paragraph(
                "<b>Hình A1.</b> Ảnh hưởng của ngưỡng dừng ở giai đoạn khởi đầu lạnh (tối đa 20 câu hỏi): "
                "số câu hỏi trung bình so với RMSE của <i>θ</i> (trái) và tỉ lệ thuộc vùng (phải) khi thay đổi "
                "ngưỡng phương sai hậu nghiệm (giá trị ngưỡng được ghi trên đường CAT). Tỉ lệ thuộc vùng giảm "
                "khi bài kiểm tra dài hơn do ngân hàng 30 câu hỏi cạn dần các câu hỏi phù hợp.",
                CAPTION,
            ),
        ]
    )
)
H("Phụ lục B. Tái lập kết quả")
P(
    "Các kịch bản <i>results/reproduce_step4.sh</i>, <i>reproduce_step5.sh</i>, "
    "<i>reproduce_followups.sh</i> và <i>reproduce_step8.sh</i> thực hiện lại toàn bộ thực nghiệm; "
    "các tệp <i>make_*.py</i> sinh toàn bộ bảng và hình từ kết quả. Nguồn gốc dữ liệu (kèm mã băm "
    "SHA-256) và phiên bản mã nguồn của từng bước thực nghiệm được ghi trong "
    "<i>results/README.md</i>."
)


# ------------------------------------------------------------- page deco
def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Sans", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(
        2.2 * cm, 1.2 * cm, "Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm"
    )
    canvas.drawRightString(A4[0] - 2.2 * cm, 1.2 * cm, str(doc.page))
    canvas.restoreState()


assert counters == {"table": len(TABLES), "fig": len(FIGURES)}, counters
doc = SimpleDocTemplate(
    str(OUT),
    pagesize=A4,
    leftMargin=2.2 * cm,
    rightMargin=2.2 * cm,
    topMargin=2.0 * cm,
    bottomMargin=2.0 * cm,
    title="Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm",
    author="Nguyễn Hải Yến và cộng sự",
)
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("wrote", OUT)

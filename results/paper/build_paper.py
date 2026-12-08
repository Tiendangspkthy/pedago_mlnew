"""Build the Vietnamese draft paper (PDF) from the committed results.

    uv run --no-project --with reportlab --with pandas python results/paper/build_paper.py \
        results results/paper/figures/fig1_framework.png results/paper/draft_vi.pdf

RESULTS_DIR is results/ of branch paper_results. Every number in the tables is
read from its CSV files; numbers quoted in the text were checked against them.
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
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

RES, FIG1, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

# ------------------------------------------------------------------ fonts
for name, file in {
    "Serif": "DejaVuSerif.ttf",
    "Serif-Bold": "DejaVuSerif-Bold.ttf",
    "Serif-Italic": "DejaVuSerif-Italic.ttf",
    "Serif-BoldItalic": "DejaVuSerif-BoldItalic.ttf",
    "Sans": "DejaVuSans.ttf",
    "Sans-Bold": "DejaVuSans-Bold.ttf",
    "Sans-Italic": "DejaVuSans-Oblique.ttf",
    "Sans-BoldItalic": "DejaVuSans-BoldOblique.ttf",
}.items():
    path = FONT_DIR / file
    if not path.exists():  # fall back to matplotlib's bundled copy
        path = (
            Path(
                "/srv/pedago_ml/.venv/lib/python3.11/site-packages/matplotlib/mpl-data/"
                "fonts/ttf"
            )
            / file
        )
    pdfmetrics.registerFont(TTFont(name, str(path)))
pdfmetrics.registerFontFamily(
    "Serif",
    normal="Serif",
    bold="Serif-Bold",
    italic="Serif-Italic",
    boldItalic="Serif-BoldItalic",
)
pdfmetrics.registerFontFamily(
    "Sans",
    normal="Sans",
    bold="Sans-Bold",
    italic="Sans-Italic",
    boldItalic="Sans-BoldItalic",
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
    fontSize=16,
    leading=21,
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
EQ = ParagraphStyle("eq", parent=BODY, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8)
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
    "cell", fontName="Sans", fontSize=7.3, leading=9.2, alignment=TA_CENTER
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
NOTE = ParagraphStyle(
    "note",
    parent=BODY,
    fontSize=8.5,
    leading=11.5,
    textColor=MUTED,
    alignment=TA_CENTER,
)

story: list = []
counters = {"table": 0, "fig": 0}


def P(text: str, style=BODY) -> None:
    story.append(Paragraph(text, style))


def H(text: str, level: int = 1) -> None:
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
    """Vietnamese decimal comma."""
    s = f"{x:.{d}f}"
    return s.replace("-", "−").replace(".", ",")


def pm(m: float, s: float, d: int = 3) -> str:
    return f"{vn(m, d)} ± {vn(s, d)}"


def sgn(x: float, d: int = 3) -> str:
    return ("+" if x >= 0 else "") + vn(x, d)


def pval(p: float) -> str:
    return "&lt; 0,001" if p < 0.001 else vn(p, 3)


def table(
    caption: str,
    header: list[str],
    rows: list[list[str]],
    widths: list[float],
    left_cols: int = 1,
) -> None:
    counters["table"] += 1
    n = counters["table"]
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
    cap = Paragraph(f"<b>Bảng {n}.</b> {caption}", CAPTION)
    story.append(KeepTogether([cap, t, Spacer(1, 10)]))


def figure(path: Path, caption: str, width_cm: float = 16.4) -> None:
    counters["fig"] += 1
    n = counters["fig"]
    img = Image(str(path))
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth, img.drawHeight = width_cm * cm, width_cm * cm * ratio
    story.append(KeepTogether([img, Paragraph(f"<b>Hình {n}.</b> {caption}", CAPTION)]))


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
STATS_NAME = MODELS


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


CEIL50 = ceil[ceil["split"] == "50/20/30"]["ceiling_in_band"]
CEIL70 = ceil[ceil["split"] == "70/20/10"]["ceiling_in_band"]

# ================================================================ title
story.append(Spacer(1, 6))
P(
    "Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm: một framework kết hợp học máy, "
    "vùng phát triển gần (ZPD), lý thuyết Flow và chẩn đoán cold-start dựa trên mô hình Rasch",
    TITLE,
)
P(
    "Pedagogically Constrained Adaptive Question Selection using Machine Learning, ZPD, "
    "Flow Theory, and Rasch-based Cold-Start Diagnosis",
    SUBTITLE,
)
P("Nguyễn Hải Yến và các cộng sự (danh sách tác giả cần thống nhất)", CENTER)
P(
    "Bản thảo – tháng 12/2026. Mọi số liệu được sinh tự động từ nhánh <i>paper_results</i> "
    "(commit 646a36a) của kho mã nguồn.",
    NOTE,
)
story.append(Spacer(1, 8))

H("Tóm tắt")
P(
    "Các hệ thống luyện tập thích ứng thường chọn câu hỏi dựa trên xác suất làm đúng do một mô "
    "hình học máy dự đoán. Bài báo chỉ ra rằng cách làm này, khi được đánh giá độc lập, cho ra "
    "các câu hỏi <i>quá dễ</i>: 92–94% câu được gợi ý nằm trên vùng phát triển gần (ZPD), và "
    "mức phù hợp sư phạm còn kém cả chọn ngẫu nhiên. Chúng tôi đề xuất một framework hai giai "
    "đoạn, không phụ thuộc vào mô hình dự đoán. (i) Khi học sinh mới chưa có lịch sử, một quy "
    "trình chẩn đoán dựa trên mô hình Rasch và hậu nghiệm Bayes chọn câu hỏi theo thông tin "
    "Fisher có ràng buộc ZPD. (ii) Khi đã có lịch sử, một lớp xếp hạng lại (rerank) theo vùng ZPD "
    "hoặc Flow được đặt lên trên bất kỳ mô hình dự đoán nào, sau bước hiệu chỉnh xác suất. Đi kèm "
    "là một quy trình đánh giá độc lập gồm mô hình oracle, tỉ lệ làm đúng thực tế, mức trần top-k, "
    "mức lợi chuẩn hóa và kiểm định ghép cặp theo học sinh. Trên bộ dữ liệu 3850 học sinh × 30 "
    "câu, với bốn mô hình dự đoán (Rasch, XGBoost, một mô hình kiểu knowledge tracing và NCF) "
    "được tinh chỉnh với cùng ngân sách, lớp rerank nâng tỉ lệ câu nằm trong vùng ZPD từ "
    "0,05–0,06 lên 0,38–0,48 (đạt 50–74% khoảng cách tới mức trần; p &lt; 0,001), với điều kiện "
    "xác suất được hiệu chỉnh. Ở giai đoạn cold-start, lựa chọn ZPD có trọng số đưa tỉ lệ làm đúng "
    "về sát mục tiêu (0,655 so với 0,65) mà sai số ước lượng năng lực không khác CAT có ý nghĩa "
    "thống kê. Chúng tôi cũng cho thấy chỉ số đánh giá do chính mô hình tự báo có thể đảo ngược "
    "hoàn toàn thứ hạng giữa các mô hình, và đưa ra hướng dẫn cấu hình cụ thể cho framework.",
    ABSTRACT,
)
P(
    "<b>Từ khóa:</b> học tập thích ứng, vùng phát triển gần, lý thuyết Flow, lý thuyết ứng đáp "
    "câu hỏi, mô hình Rasch, kiểm tra thích ứng trên máy tính, hiệu chỉnh xác suất, đánh giá "
    "offline.",
    ABSTRACT,
)

# ================================================================ 1
H("1. Giới thiệu")
P(
    "Trong các hệ thống luyện tập thích ứng, câu hỏi tiếp theo được chọn dựa trên một ước lượng "
    "về khả năng học sinh làm đúng câu đó. Cách tiếp cận phổ biến mượn từ hệ gợi ý: huấn luyện "
    "một mô hình dự đoán xác suất làm đúng (từ các mô hình IRT [3, 4], knowledge tracing [7, 8] "
    "đến các mô hình học sâu như NCF [11]), rồi xếp hạng câu hỏi theo xác suất đó [9, 10]. Tuy "
    "nhiên, câu hỏi có xác suất làm đúng cao nhất cũng là câu dễ nhất. Theo lý thuyết vùng phát "
    "triển gần (Zone of Proximal Development, ZPD) [1] và lý thuyết Flow [2], việc học hiệu quả "
    "nhất xảy ra khi thử thách vừa sức: không quá dễ để gây nhàm chán, không quá khó để gây nản. "
    "Như vậy, mục tiêu tối ưu của bài toán dự đoán (độ chính xác) và mục tiêu sư phạm (độ khó "
    "phù hợp) không trùng nhau."
)
P(
    "Bài toán còn có hai khó khăn thực tế. Thứ nhất, học sinh mới chưa có lịch sử làm bài "
    "(<i>cold-start</i> [18]), nên các mô hình dựa trên lịch sử không dùng được. Thứ hai, và ít "
    'được chú ý hơn, là <i>cách đánh giá</i>. Nếu mức "phù hợp với ZPD" được tính bằng chính xác '
    "suất của mô hình vừa dùng để chọn câu, thì kết quả đúng một phần là do cách đo (vòng tròn). "
    "Trong thí nghiệm của chúng tôi, chỉ số tự báo này xếp mô hình KT cao nhất (0,93) trong khi "
    "đánh giá độc lập xếp nó thấp nhất (0,29)."
)
P(
    "Bài báo này không đề xuất một mô hình dự đoán mới. Đóng góp của chúng tôi nằm ở "
    "<i>phương pháp luận</i>: một framework và một quy trình đánh giá cho bài toán chọn câu hỏi "
    "có ràng buộc sư phạm. Cụ thể:"
)
bullets(
    [
        "<b>C1 – Framework hai giai đoạn, không phụ thuộc mô hình.</b> Độ khó của câu hỏi được "
        "định nghĩa <i>tương đối với từng học sinh</i> qua xác suất làm đúng. Giai đoạn cold-start "
        "chẩn đoán năng lực bằng mô hình Rasch và hậu nghiệm Bayes, chọn câu theo thông tin Fisher "
        "có ràng buộc ZPD. Giai đoạn có lịch sử thêm một lớp rerank ZPD/Flow lên trên bất kỳ mô "
        "hình dự đoán nào (Mục 3).",
        "<b>C2 – Quy trình đánh giá độc lập.</b> Gồm mô hình oracle chỉ dùng để đánh giá, tỉ lệ làm "
        "đúng thực tế (không cần mô hình), mức trần top-k và mức lợi chuẩn hóa, cùng kiểm định ghép "
        "cặp lấy học sinh làm đơn vị (Mục 4).",
        "<b>C3 – Bằng chứng thực nghiệm có kiểm định.</b> Gợi ý chỉ theo độ chính xác kém hơn chọn "
        "ngẫu nhiên về sư phạm; rerank thu hẹp phần lớn khoảng cách tới mức trần khi xác suất được "
        "hiệu chỉnh; ở cold-start, ràng buộc ZPD không làm giảm độ chính xác đo lường so với CAT "
        "(Mục 5).",
        "<b>C4 – Hướng dẫn cấu hình</b> rút ra từ phân tích độ nhạy theo trọng số, vùng ZPD, độ dài "
        "bài và cách chia dữ liệu (Mục 5.4 và 6).",
    ]
)

# ================================================================ 2
H("2. Tổng quan")
H("2.1. Mô hình hóa người học và gợi ý trong giáo dục", 2)
P(
    "Dự đoán khả năng làm đúng là bài toán trung tâm của mô hình hóa người học [9]. Họ mô hình "
    "IRT, mà đơn giản nhất là mô hình Rasch (1PL) [3, 4], biểu diễn xác suất làm đúng qua hiệu "
    "giữa năng lực học sinh và độ khó câu hỏi. Knowledge tracing theo dõi mức thành thạo theo kỹ "
    "năng qua thời gian, từ dạng Bayes [7] đến dạng học sâu [8]. Các kỹ thuật hệ gợi ý như "
    "neural collaborative filtering [11] và các mô hình cây tăng cường như XGBoost [12] cũng được "
    "dùng cho dữ liệu tương tác học sinh–câu hỏi. Tổng quan về hệ gợi ý trong học tập có hỗ trợ "
    "công nghệ được trình bày trong [10]. Điểm chung của các hướng này là tối ưu độ chính xác dự "
    "đoán; độ khó phù hợp không phải là mục tiêu tối ưu trực tiếp."
)
H("2.2. ZPD và Flow trong hệ thống thích ứng", 2)
P(
    "ZPD [1] mô tả vùng nhiệm vụ mà người học chưa tự làm được hoàn toàn nhưng có thể đạt được "
    "với hỗ trợ; lý thuyết Flow [2] nhấn mạnh sự cân bằng giữa thử thách và kỹ năng. Trong các "
    "hệ thống dựa trên IRT, một cách hiện thực hóa tự nhiên là chọn câu có xác suất làm đúng nằm "
    "trong một khoảng mục tiêu [19, 20]. Chúng tôi dùng cách hiện thực hóa này, nhưng tách nó "
    "thành một lớp độc lập với mô hình dự đoán và đánh giá nó bằng thước đo không phụ thuộc vào "
    "mô hình được đánh giá."
)
H("2.3. Kiểm tra thích ứng và cold-start", 2)
P(
    "Kiểm tra thích ứng trên máy tính (CAT) chọn câu có thông tin Fisher lớn nhất tại năng lực "
    "ước lượng hiện tại để ước lượng năng lực với ít câu nhất [5, 6]. Với mô hình Rasch, thông "
    "tin cực đại khi xác suất làm đúng bằng 0,5, tức thấp hơn đáng kể so với mức mà các lý "
    "thuyết sư phạm khuyến nghị cho luyện tập. Đây là một đánh đổi tiềm năng giữa độ chính xác "
    "đo lường và độ khó phù hợp mà chúng tôi lượng hóa ở Mục 5.3–5.4. Bài toán cold-start trong "
    "hệ gợi ý nói chung được phân tích trong [18]."
)
H("2.4. Hiệu chỉnh xác suất", 2)
P(
    "Một mô hình có thể xếp hạng tốt (AUC cao) nhưng xác suất bị lệch có hệ thống. Các phương "
    "pháp hiệu chỉnh sau huấn luyện gồm Platt scaling [13] và hồi quy isotonic [14]; so sánh "
    "thực nghiệm có trong [15, 16]. Sai số hiệu chỉnh kỳ vọng (ECE) [16, 24] là thước đo phổ biến. "
    "Hiệu chỉnh đặc biệt quan trọng ở đây vì rerank theo vùng ZPD đọc <i>giá trị</i> xác suất chứ "
    "không chỉ thứ tự của nó."
)

# ================================================================ 3
H("3. Framework đề xuất")
figure(
    FIG1,
    "Tổng quan framework. Hai giai đoạn dùng chung định nghĩa độ khó theo xác suất "
    "làm đúng. Các khối tô đậm là lớp ràng buộc sư phạm. Khối đánh giá độc lập (nét đứt) chỉ "
    "dùng để đánh giá, không tham gia vào việc chọn câu.",
)
H("3.1. Bài toán và định nghĩa độ khó", 2)
P(
    "Gọi <i>u</i> là học sinh, <i>i</i> là câu hỏi, <i>y<sub>ui</sub></i> ∈ {0, 1} là kết quả "
    "làm bài. Một mô hình dự đoán cho xác suất <i>p̂<sub>ui</sub></i> = P(<i>y<sub>ui</sub></i> = 1). "
    "Thay vì gán cho mỗi câu một độ khó cố định, chúng tôi định nghĩa độ khó <i>tương đối với "
    "học sinh</i> qua <i>p<sub>ui</sub></i>. Với một vùng mục tiêu [<i>l</i>, <i>h</i>] và giá trị "
    "mục tiêu <i>p</i>* ∈ [<i>l</i>, <i>h</i>], câu <i>i</i> là <i>quá dễ</i> với <i>u</i> nếu "
    "<i>p<sub>ui</sub></i> &gt; <i>h</i>, <i>quá khó</i> nếu <i>p<sub>ui</sub></i> &lt; <i>l</i>, và "
    "<i>trong vùng</i> nếu ngược lại. Mặc định ZPD = [0,55; 0,75] với <i>p</i>* = 0,65 và Flow = "
    "[0,45; 0,75] với <i>p</i>* = 0,60. Nhiệm vụ là chọn <i>k</i> câu (mặc định <i>k</i> = 2) cho "
    "mỗi học sinh sao cho chúng nằm trong vùng mục tiêu."
)
H("3.2. Mô hình dự đoán và hiệu chỉnh xác suất", 2)
P(
    "Framework nhận bất kỳ mô hình nào cho ra <i>p̂<sub>ui</sub></i>. Do lớp rerank dùng giá trị "
    "xác suất, chúng tôi thêm bước hiệu chỉnh Platt [13], fit trên dự đoán của tập validation:"
)
eq(
    "<i>p̃<sub>ui</sub></i> = σ( <i>a</i> · logit(<i>p̂<sub>ui</sub></i>) + <i>b</i> ),",
    1,
)
P(
    "với σ là hàm logistic. Platt đơn điệu chặt nên giữ nguyên thứ tự (và AUC) của mô hình gốc."
)
H("3.3. Lớp rerank ZPD/Flow", 2)
P(
    "Mỗi câu ứng viên nhận một điểm vùng <i>s</i>(<i>p</i>) ∈ [0, 1], tuyến tính từng đoạn: đạt "
    "1 tại <i>p</i>*, giảm tuyến tính về <i>m</i> tại biên vùng, rồi giảm tiếp về 0 trong khoảng "
    "dung sai <i>τ</i> bên ngoài vùng:"
)
eq(
    "<i>s</i>(<i>p</i>) = 1 − (1 − <i>m</i>) · |<i>p</i> − <i>p</i>*| / <i>d</i>(<i>p</i>)"
    "   nếu <i>l</i> ≤ <i>p</i> ≤ <i>h</i>,",
    "2a",
)
eq(
    "<i>s</i>(<i>p</i>) = <i>m</i> · max(0, 1 − dist(<i>p</i>, [<i>l</i>, <i>h</i>]) / "
    "<i>τ</i>)   nếu ngược lại,",
    "2b",
)
P(
    "trong đó <i>d</i>(<i>p</i>) = <i>p</i>* − <i>l</i> nếu <i>p</i> ≤ <i>p</i>* và <i>h</i> − "
    "<i>p</i>* nếu <i>p</i> &gt; <i>p</i>*; mặc định <i>m</i> = 0,7 và <i>τ</i> = 0,25. Điểm cuối "
    "cùng kết hợp xác suất và điểm vùng với trọng số <i>w</i>:"
)
eq(
    "score<sub><i>ui</i></sub> = (1 − <i>w</i>) · <i>p̃<sub>ui</sub></i> + <i>w</i> · "
    "<i>s</i>(<i>p̃<sub>ui</sub></i>),",
    3,
)
P(
    "và <i>k</i> câu có điểm cao nhất được gợi ý. Với <i>w</i> = 0, framework trở về xếp hạng "
    "chỉ theo mô hình; mặc định <i>w</i> = 0,6 cho ZPD và 0,5 cho Flow."
)
H("3.4. Chẩn đoán cold-start", 2)
P(
    "<b>Hiệu chuẩn độ khó.</b> Trên tập học sinh hiệu chuẩn, độ khó Rasch của câu <i>i</i> được "
    "ước lượng từ tỉ lệ đúng có làm trơn: <i>β<sub>i</sub></i> = −logit((<i>c<sub>i</sub></i> + "
    "<i>α</i>) / (<i>n<sub>i</sub></i> + 2<i>α</i>)), với <i>c<sub>i</sub></i>, <i>n<sub>i</sub></i> "
    "là số lần đúng và số lần làm, <i>α</i> = 2, cắt trong [−6, 6]."
)
P(
    "<b>Hậu nghiệm năng lực.</b> Năng lực <i>θ</i> của học sinh mới có prior N(0, 1) trên lưới 81 "
    "điểm trong [−4, 4]. Sau mỗi câu trả lời, hậu nghiệm được cập nhật theo mô hình Rasch "
    "P(<i>y</i> = 1 | <i>θ</i>) = σ(<i>θ</i> − <i>β<sub>i</sub></i>); năng lực được ước lượng bằng "
    "kỳ vọng hậu nghiệm (EAP)."
)
P(
    "<b>Chọn câu.</b> Với hậu nghiệm hiện tại <i>π</i>(<i>θ</i>), mỗi câu chưa hỏi có xác suất "
    "làm đúng kỳ vọng <i>p̄<sub>i</sub></i> = Σ<sub><i>θ</i></sub> <i>π</i>(<i>θ</i>) σ(<i>θ</i> − "
    "<i>β<sub>i</sub></i>) và thông tin kỳ vọng <i>Ī<sub>i</sub></i> = Σ<sub><i>θ</i></sub> "
    "<i>π</i>(<i>θ</i>) σ(·)(1 − σ(·)). Điểm chọn câu là"
)
eq(
    "<i>S<sub>i</sub></i> = <i>Ī<sub>i</sub></i> − <i>λ</i> · <i>D<sub>i</sub></i> + "
    "[chế độ weighted] <i>w<sub>z</sub></i> · max(0, 1 − |<i>p̄<sub>i</sub></i> − <i>p</i>*| / "
    "<i>τ<sub>z</sub></i>),",
    4,
)
P(
    "trong đó <i>D<sub>i</sub></i> phạt việc lặp lại chủ đề và nhóm câu hỏi của 3 câu gần nhất "
    "(trọng số 0,5 cho mỗi loại), <i>λ</i> = 0,3, <i>w<sub>z</sub></i> = 1, <i>τ<sub>z</sub></i> = "
    "0,25. Chế độ <i>filter</i> chỉ xét các câu có <i>p̄<sub>i</sub></i> trong vùng (nếu có ít nhất "
    "một câu như vậy). Khi bỏ ràng buộc ZPD và đặt <i>λ</i> = 0, ta được CAT cổ điển."
)
P(
    "<b>Quy tắc dừng.</b> Dừng khi phương sai hậu nghiệm nhỏ hơn một ngưỡng (sau tối thiểu 3 "
    "câu) hoặc khi đạt số câu tối đa (mặc định 10)."
)

# ================================================================ 4
H("4. Quy trình đánh giá")
H("4.1. Dữ liệu và thiết lập", 2)
P(
    "Dữ liệu gồm kết quả của 3850 học sinh trên cùng 30 câu hỏi toán, không có ô thiếu, tỉ lệ "
    "làm đúng chung 0,590; tỉ lệ đúng của từng câu từ 0,12 đến 0,94. Mỗi câu có chủ đề (số học "
    "15, hình học 8, thống kê 7), mức (M1 12, M2 13, M3 5) và một hoặc nhiều nhãn phân loại A–E. "
    "Vì ma trận kết quả đầy đủ, mọi câu được gợi ý đều có kết quả thật, nên có thể đánh giá offline "
    "mà không phải giả định gì về các câu chưa quan sát. Thiết lập được tóm tắt trong Bảng 1."
)
table(
    "Thiết lập thực nghiệm.",
    ["Thành phần", "Thiết lập"],
    [
        [
            "Chia dữ liệu (có lịch sử)",
            "Theo từng học sinh: 50/20/30 (15 câu train, 6 validation, "
            "9 test); top-2 được chọn trong 9 câu test. Phân tích độ nhạy với 70/20/10 (thực tế "
            "21/5/4 câu).",
        ],
        [
            "Mô hình dự đoán",
            "Rasch 1PL ước lượng MAP đồng thời θ, β; XGBoost trên đặc trưng tỉ lệ "
            "đúng đã làm trơn của học sinh và câu, chủ đề, mức, nhãn; KT: mức thành thạo theo nhãn "
            "(làm trơn Beta) + hồi quy logistic; NCF: embedding học sinh/câu (16 chiều) + MLP [64, 32].",
        ],
        [
            "Tinh chỉnh",
            "Optuna [17], 40 lượt cho mọi mô hình, tối thiểu hóa LogLoss trên validation.",
        ],
        ["Hiệu chỉnh", "Không hiệu chỉnh / Platt / isotonic, fit trên validation."],
        [
            "Lớp rerank",
            "ZPD [0,55; 0,75], p* = 0,65, w = 0,6; Flow [0,45; 0,75], p* = 0,60, w = 0,5.",
        ],
        [
            "Cold-start",
            "80% học sinh để hiệu chuẩn độ khó, 20% (770) để đánh giá; tối đa 10 câu.",
        ],
        [
            "Oracle",
            "Rasch 1PL fit trên toàn bộ 3850 × 30 câu trả lời; chỉ dùng để đánh giá.",
        ],
        [
            "Lặp lại",
            "5 seed (12–16) cho cách chia và tinh chỉnh; báo cáo trung bình ± độ lệch chuẩn.",
        ],
    ],
    [3.6, 13.0],
)
H("4.2. Baseline", 2)
P(
    "Theo góp ý của phản biện, baseline là các phương pháp đã được dùng trước đây cho từng phần "
    "của bài toán:"
)
bullets(
    [
        "<b>Có lịch sử:</b> (a) <i>chỉ theo mô hình</i> (chọn câu có xác suất làm đúng cao nhất, "
        "cách làm chuẩn của hệ gợi ý); (b) <i>ngẫu nhiên</i> (kỳ vọng của top-2 ngẫu nhiên); "
        "(c) bốn mô hình dự đoán đại diện cho IRT, knowledge tracing, cây tăng cường và học sâu, "
        "với cùng ngân sách tinh chỉnh; (d) không hiệu chỉnh và hiệu chỉnh isotonic.",
        "<b>Cold-start:</b> (a) <i>ngẫu nhiên</i>; (b) <i>đề cố định</i> (mọi học sinh làm cùng một "
        "chuỗi câu, xếp theo thông tin kỳ vọng dưới prior); (c) <i>CAT</i> chọn câu có thông tin "
        "Fisher lớn nhất [5, 6].",
        "<b>Cận trên:</b> <i>mức trần oracle</i> – tỉ lệ trong vùng tốt nhất mà một cách chọn "
        "top-2 hoàn hảo có thể đạt được trên tập câu ứng viên.",
    ]
)
H("4.3. Chỉ số", 2)
P(
    "<b>Dự đoán và hiệu chỉnh.</b> AUC, LogLoss, điểm Brier và ECE với 10 khoảng đều: "
    "ECE = Σ<sub><i>b</i></sub> (<i>n<sub>b</sub></i>/<i>N</i>) · |<i>p̄<sub>b</sub></i> − "
    "<i>ȳ<sub>b</sub></i>|."
)
P(
    '<b>Mức phù hợp sư phạm (độc lập).</b> Một mô hình Rasch "oracle" được fit trên toàn bộ '
    "câu trả lời và chỉ dùng để đánh giá. Với mỗi câu được chọn, oracle cho "
    "<i>p</i><super>orc</super><sub><i>ui</i></sub> = σ(<i>θ<sub>u</sub></i> − "
    "<i>β<sub>i</sub></i>). <i>Tỉ lệ trong vùng</i> là tỉ lệ câu được chọn có "
    "<i>p</i><super>orc</super> ∈ [<i>l</i>, <i>h</i>]; tương tự cho <i>tỉ lệ quá dễ</i> và "
    "<i>quá khó</i>. <i>Tỉ lệ làm đúng thực tế</i> là tỉ lệ đúng quan sát được trên các câu được "
    "chọn; chỉ số này không cần bất kỳ mô hình nào và nên gần <i>p</i>*. Mọi cách xếp hạng được "
    "chấm theo cùng một vùng."
)
P(
    "<b>Mức trần và mức lợi chuẩn hóa.</b> Với <i>n<sub>u</sub></i> câu ứng viên của học sinh "
    "<i>u</i>, trong đó <i>n</i><super>in</super><sub><i>u</i></sub> câu nằm trong vùng theo "
    "oracle, mức trần và mức lợi chuẩn hóa của một cách xếp hạng có tỉ lệ trong vùng <i>R</i> là"
)
eq(
    "<i>C</i> = Σ<sub><i>u</i></sub> min(<i>k</i>, <i>n</i><super>in</super><sub><i>u</i></sub>) / "
    "Σ<sub><i>u</i></sub> min(<i>k</i>, <i>n<sub>u</sub></i>),     <i>G</i> = (<i>R</i> − "
    "<i>R</i><sub>rand</sub>) / (<i>C</i> − <i>R</i><sub>rand</sub>).",
    5,
)
P(
    "<i>G</i> = 0 tương ứng chọn ngẫu nhiên, <i>G</i> = 1 là chạm trần; <i>G</i> cho phép so sánh "
    "giữa các thiết lập có tập ứng viên khác nhau."
)
P(
    "<b>Cold-start.</b> RMSE và độ lệch của <i>θ</i> ước lượng so với <i>θ</i> oracle (EAP từ cả "
    "30 câu trả lời của học sinh đó, cùng prior và độ khó); số câu trung bình; tỉ lệ trong vùng và "
    "tỉ lệ làm đúng của các câu đã hỏi."
)
P(
    "<b>Kiểm định thống kê.</b> Đơn vị là học sinh. Với mỗi cặp phương pháp A, B, ước lượng là "
    "hiệu trung bình A − B (trung bình qua seed). Khoảng tin cậy 95% lấy từ cluster bootstrap theo "
    "học sinh (2000 lần) [23]; với dữ liệu có lịch sử, mỗi học sinh xuất hiện ở cả 5 seed nên mỗi "
    "lần lấy mẫu dùng chung một bộ học sinh cho mọi seed. Giá trị p từ kiểm định Wilcoxon "
    "signed-rank [22] trên hiệu của từng học sinh (với AUC và RMSE: p từ bootstrap), hiệu chỉnh "
    "Holm [21] cho toàn bộ 66 phép so sánh."
)
P(
    '<b>Vì sao không dùng chỉ số tự báo.</b> Bảng 2 so sánh tỉ lệ "trong vùng" tính bằng xác '
    "suất của chính mô hình (cách đánh giá trong bản thảo trước) với đánh giá độc lập. Chỉ số tự "
    "báo đảo ngược hoàn toàn thứ hạng giữa các mô hình và thổi phồng kết quả cold-start gần gấp "
    "đôi; vì vậy nó không được dùng làm kết quả."
)
selfrep = []
for m, name in MODELS.items():
    a = s5v(m, "none", "zpd_top2_zpd_alignment_rate")
    selfrep.append(
        [
            f"Có lịch sử – {name} + ZPD",
            pm(a["mean"], a["std"]),
            pm(
                r50(m, "none", "ped_zpd_oracle_in_band_rate").mean(),
                r50(m, "none", "ped_zpd_oracle_in_band_rate").std(ddof=1),
            ),
        ]
    )
for p, name in (("filter", "ZPD filter"), ("weighted", "ZPD weighted"), ("cat", "CAT")):
    a, b = cs(p, "zpd_alignment_rate"), cs(p, "oracle_in_band_rate")
    selfrep.append(
        [f"Cold-start – {name}", pm(a["mean"], a["std"]), pm(b["mean"], b["std"])]
    )
table(
    'Tỉ lệ câu "trong vùng ZPD" theo chỉ số tự báo (dùng xác suất của chính mô hình) và '
    "theo đánh giá độc lập (oracle). Có lịch sử: chia 50/20/30, chưa hiệu chỉnh; cold-start: "
    "10 câu.",
    ["Phương pháp", "Tự báo", "Độc lập (oracle)"],
    selfrep,
    [7.0, 4.4, 4.4],
)

# ================================================================ 5
H("5. Kết quả")
H("5.1. Dự đoán và hiệu chỉnh xác suất", 2)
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
    "Dự đoán và hiệu chỉnh trên tập test (chia 50/20/30, 5 seed). Mọi mô hình được tinh "
    "chỉnh 40 lượt theo LogLoss trên validation.",
    [
        "Mô hình",
        "AUC",
        "LogLoss (gốc → Platt)",
        "ECE gốc",
        "ECE Platt",
        "ECE isotonic",
        "Brier (Platt)",
    ],
    rows,
    [2.4, 2.4, 3.0, 1.9, 1.9, 2.1, 2.9],
)
P(
    f"Bảng 3 cho thấy bốn mô hình có khả năng xếp hạng gần nhau: AUC từ "
    f"{vn(s5v('knowledge_tracing', 'none', 'test_ml_auc')['mean'])} (KT) đến "
    f"{vn(s5v('ncf', 'none', 'test_ml_auc')['mean'])} (NCF). Các chênh lệch có ý nghĩa thống kê "
    "nhưng nhỏ (0,006–0,020; Bảng 7). Khác biệt lớn nằm ở <i>hiệu chỉnh</i>: mô hình KT có ECE "
    f"{vn(s5v('knowledge_tracing', 'none', 'test_cal_ece')['mean'])}, với đường độ tin cậy hình "
    "chữ S (dự đoán bị nén về giữa, Hình 2), trong khi Rasch và NCF đã hiệu chỉnh tốt. Platt đưa "
    f"ECE của KT về {vn(s5v('knowledge_tracing', 'platt', 'test_cal_ece')['mean'])} và LogLoss từ "
    f"{vn(s5v('knowledge_tracing', 'none', 'test_ml_log_loss')['mean'])} về "
    f"{vn(s5v('knowledge_tracing', 'platt', 'test_ml_log_loss')['mean'])}, trong khi AUC không đổi "
    "(chênh lệch tối đa giữa AUC gốc và AUC sau Platt qua 20 lần chạy là 1,7·10<super>−9</super>, "
    "xác nhận Platt chỉ thay đổi giá trị, không thay đổi thứ tự)."
)
figure(
    RES / "step5" / "reliability_step5.png",
    "Biểu đồ độ tin cậy trên tập test (gộp 5 seed): trục hoành là xác suất dự đoán trung "
    "bình trong mỗi khoảng, trục tung là tỉ lệ đúng quan sát được; đường chéo là hiệu chỉnh "
    "hoàn hảo, dải xám là vùng ZPD. Platt sửa được dạng chữ S của KT.",
)

H("5.2. Gợi ý khi đã có lịch sử", 2)
rows = []
for m, name in MODELS.items():
    mark = (
        "†"
        if st(f"Platt vs uncalibrated, ZPD ({STATS_NAME[m]})", "in_band")["p_holm"]
        < 0.05
        else ""
    )

    def c(metric, cal):
        x = r50(m, cal, metric)
        return pm(x.mean(), x.std(ddof=1))

    rows.append(
        [
            name,
            c("ped_ml_oracle_in_band_rate", "none"),
            c("ped_random_oracle_in_band_rate", "none"),
            c("ped_zpd_oracle_in_band_rate", "none"),
            c("ped_zpd_oracle_in_band_rate", "platt") + mark,
            c("ped_flow_oracle_in_band_rate", "platt"),
            c("ped_zpd_normalized_gain", "platt"),
            c("ped_zpd_realized_accuracy", "platt"),
        ]
    )
table(
    f"Tỉ lệ hai câu được gợi ý nằm trong vùng ZPD [0,55; 0,75] theo oracle (chia 50/20/30, "
    f"w = 0,6). Mức trần = {pm(CEIL50.mean(), CEIL50.std(ddof=1))}. † Platt khác không hiệu "
    "chỉnh có ý nghĩa (Wilcoxon, Holm p &lt; 0,05). ZPD so với chỉ theo mô hình và so với ngẫu "
    "nhiên: Holm p &lt; 0,001 cho cả bốn mô hình.",
    [
        "Mô hình",
        "Chỉ theo mô hình",
        "Ngẫu nhiên",
        "ZPD (gốc)",
        "ZPD (Platt)",
        "Flow (Platt)",
        "Mức lợi chuẩn hóa ZPD (Platt)",
        "Tỉ lệ làm đúng ZPD (Platt)",
    ],
    rows,
    [1.55, 2.15, 2.15, 2.15, 2.25, 2.15, 2.1, 2.1],
)
ml_gain = r50("rasch", "none", "ped_ml_normalized_gain").mean()
P(
    "<b>Gợi ý chỉ theo mô hình kém hơn ngẫu nhiên.</b> Khi xếp hạng chỉ theo xác suất làm đúng, "
    "chỉ 4,7–6,0% câu được gợi ý nằm trong vùng ZPD, so với 14,7% nếu chọn ngẫu nhiên; mức lợi "
    f"chuẩn hóa âm ({vn(ml_gain, 2)} với Rasch). 92–94% câu được gợi ý là quá dễ và học sinh làm "
    "đúng khoảng 90% số câu đó (Bảng 4; Bảng 6, dòng w = 0)."
)
z = st("ZPD vs ML-only (Rasch 1PL, Platt)", "in_band")
P(
    "<b>Rerank thu hẹp phần lớn khoảng cách tới mức trần.</b> Lớp rerank ZPD nâng tỉ lệ trong "
    f"vùng lên 0,375–0,481 khi có Platt. Với Rasch, hiệu so với chỉ theo mô hình là "
    f"{sgn(z['estimate'])} [{vn(z['ci_low'])}; {vn(z['ci_high'])}]. Mức lợi chuẩn hóa từ 0,505 "
    "(KT) đến 0,739 (Rasch), tức rerank đạt 50–74% khoảng cách từ ngẫu nhiên tới mức trần. Tỉ lệ "
    "làm đúng giảm từ khoảng 0,90 về 0,69–0,71, gần mục tiêu 0,65 hơn nhiều."
)
k = st("Platt vs uncalibrated, ZPD (KT)", "in_band")
x = st("Platt vs uncalibrated, ZPD (XGBoost)", "in_band")
n = st("Platt vs uncalibrated, ZPD (NCF)", "in_band")
P(
    "<b>Hiệu chỉnh là điều kiện cần.</b> Platt cải thiện rerank cho mô hình hiệu chỉnh kém: KT "
    f"{sgn(k['estimate'])} [{vn(k['ci_low'])}; {vn(k['ci_high'])}] và XGBoost "
    f"{sgn(x['estimate'])}, đồng thời giảm độ lệch chuẩn giữa các seed của KT khoảng mười lần "
    "(0,111 → 0,011). Với mô hình đã hiệu chỉnh tốt, Platt không giúp: Rasch không đổi và NCF "
    f"giảm nhẹ ({sgn(n['estimate'])}). Đáng chú ý, isotonic có ECE thấp nhất (Bảng 3) nhưng rerank "
    "kém hơn Platt (Rasch: 0,481 → 0,450). Nguyên nhân là isotonic là hàm bậc thang: với Rasch "
    "(seed 12), nó chỉ cho ra 114 giá trị xác suất khác nhau trên 34 650 cặp học sinh–câu, khiến "
    "trung bình 21,7% số câu ứng viên của một học sinh bị hòa điểm và thứ tự giữa chúng trở nên "
    "tùy ý. Như vậy ECE thấp là chưa đủ; cần một phép hiệu chỉnh vừa chính xác vừa giữ được thứ "
    "tự chặt."
)
r_n = st("Rasch 1PL vs NCF, ZPD + Platt", "in_band")
P(
    "<b>Thứ hạng giữa các mô hình.</b> Rasch cho rerank tốt nhất, hơn NCF "
    f"{sgn(r_n['estimate'])} và hơn KT {sgn(st('Rasch 1PL vs KT, ZPD + Platt', 'in_band')['estimate'])} "
    "(Holm p &lt; 0,001), dù AUC của NCF cao hơn. Điều này nhất quán với nhận định rằng chất lượng "
    "rerank phụ thuộc vào độ chính xác của <i>giá trị</i> xác suất ở vùng 0,55–0,75 hơn là khả năng "
    "xếp hạng tổng thể. Cần lưu ý oracle cũng là một mô hình Rasch (Mục 7); tuy vậy tỉ lệ làm đúng "
    "thực tế, vốn không phụ thuộc mô hình, cho cùng xu hướng."
)

H("5.3. Chẩn đoán cold-start", 2)
rows = []
POL = {
    "random": "Ngẫu nhiên",
    "fixed": "Đề cố định",
    "cat": "CAT",
    "weighted": "ZPD weighted",
    "filter": "ZPD filter",
}
for p, name in POL.items():

    def v(metric):
        r = cs(p, metric)
        return pm(r["mean"], r["std"])

    delta = ""
    if p in ("weighted", "filter"):
        r = st(
            f"{'ZPD weighted' if p == 'weighted' else 'ZPD filter'} vs CAT",
            "theta_rmse",
        )
        delta = (
            f"{sgn(r['estimate'])} [{vn(r['ci_low'])}; {vn(r['ci_high'])}], "
            f"p = {pval(r['p_holm'])}"
        )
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
    "Chẩn đoán cold-start với 10 câu (770 học sinh đánh giá mỗi seed, 5 seed). Sai số của θ "
    "so với θ oracle. Cột cuối: hiệu RMSE so với CAT, khoảng tin cậy 95% bootstrap theo học "
    "sinh, p đã hiệu chỉnh Holm.",
    [
        "Chính sách",
        "RMSE của θ",
        "Độ lệch của θ",
        "Tỉ lệ trong vùng",
        "Tỉ lệ làm đúng (→ 0,65)",
        "Δ RMSE so với CAT",
    ],
    rows,
    [2.5, 2.4, 2.4, 2.4, 2.6, 4.3],
)
w_in = st("ZPD weighted vs CAT", "in_band")
w_re = st("ZPD weighted vs CAT", "realized")
P(
    "Bảng 5 cho thấy các chính sách thích ứng ước lượng năng lực tốt hơn các baseline không thích "
    "ứng (CAT so với đề cố định: −0,044; so với ngẫu nhiên: −0,078; đều có ý nghĩa). CAT chọn câu "
    "có xác suất đúng quanh 0,5 nên học sinh chỉ làm đúng 49% số câu và ước lượng bị lệch âm "
    "(−0,089). Thêm ràng buộc ZPD thay đổi rõ trải nghiệm: chế độ weighted tăng tỉ lệ trong vùng "
    f"thêm {sgn(w_in['estimate'])} và tỉ lệ làm đúng thêm {sgn(w_re['estimate'])} so với CAT, đưa "
    "tỉ lệ làm đúng về 0,655, sát mục tiêu 0,65. Điều quan trọng là cái giá về đo lường không đáng "
    "kể: RMSE của weighted không khác CAT có ý nghĩa (Holm p = 0,12), còn filter thậm chí tốt hơn "
    "CAT (−0,027). Độ lệch gần như bằng 0 với cả hai chế độ ZPD."
)
c5 = curve[curve["n"] == 5].set_index("policy")["rmse_mean"]
c20 = curve[curve["n"] == 20].set_index("policy")["rmse_mean"]
P(
    "Hình 3 mở rộng kết quả tới 20 câu. Với bài ngắn, ZPD cho θ chính xác hơn CAT (5 câu: filter "
    f"{vn(c5['filter'])}, weighted {vn(c5['weighted'])}, CAT {vn(c5['cat'])}, đề cố định "
    f"{vn(c5['fixed'])}, ngẫu nhiên {vn(c5['random'])}). Các chính sách thích ứng hội tụ từ khoảng "
    f"16 câu; ở 20 câu CAT nhỉnh hơn ({vn(c20['cat'])} so với {vn(c20['weighted'])}–"
    f"{vn(c20['filter'])}), khi cả ba đã dùng hai phần ba ngân hàng câu hỏi."
)
figure(
    RES / "step7" / "curve_step7.png",
    "RMSE của θ theo số câu đã trả lời (1–20), trung bình ± độ lệch chuẩn qua 5 seed, dựng "
    "lại chính xác từ nhật ký từng bước của các lần chạy không dừng sớm.",
    13.5,
)
w40 = stop[
    (stop["policy"] == "weighted")
    & (stop["max_questions"] == 10)
    & (stop["threshold"].round(2) == 0.40)
].iloc[0]
P(
    "<b>Quy tắc dừng.</b> Với ngân hàng câu Rasch, phương sai hậu nghiệm sau <i>n</i> câu xấp xỉ "
    "1/(1 + 0,2<i>n</i>), tức khoảng 0,33 sau 10 câu, nên ngưỡng mặc định 0,25 không bao giờ được "
    "kích hoạt trong 10 câu. Quét ngưỡng (Hình A1, Phụ lục) cho thấy ngưỡng 0,35–0,40 tạo đánh đổi "
    f"hợp lý: với weighted và ngưỡng 0,40, trung bình chỉ cần {vn(w40['avg_questions_to_stop_mean'], 1)} "
    f"câu (ít hơn 19%), RMSE {vn(w40['theta_rmse_mean'])} (so với 0,348 khi hỏi đủ 10 câu), tỉ lệ "
    f"trong vùng {vn(w40['oracle_in_band_rate_mean'])} và tỉ lệ làm đúng "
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
            "Trọng số w",
            vn(w, 2) + (" (mặc định)" if w == 0.6 else ""),
            v6("ped_zpd_oracle_in_band_rate"),
            v6("ped_zpd_realized_accuracy"),
            "",
            "",
        ]
    )
BANDS = {
    "hard": ("khó", "[0,45; 0,65], p* = 0,55"),
    "narrow": ("hẹp", "[0,60; 0,70], p* = 0,65"),
    "default": ("mặc định", "[0,55; 0,75], p* = 0,65"),
    "wide": ("rộng", "[0,50; 0,80], p* = 0,65"),
    "easy": ("dễ", "[0,65; 0,85], p* = 0,75"),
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

    def f(x):
        return pm(x.mean(), x.std(ddof=1))

    rows.append(
        [
            "Vùng",
            f"{name} {rng}",
            f(h["ped_zpd_oracle_in_band_rate"]),
            f(h["ped_zpd_realized_accuracy"]),
            f(h["ped_zpd_normalized_gain"]),
            f(c["realized_accuracy"]),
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
            "Cách chia",
            f"{split} ({items} câu)",
            pm(
                r["ped_zpd_oracle_in_band_rate"].mean(),
                r["ped_zpd_oracle_in_band_rate"].std(ddof=1),
            ),
            pm(
                r["ped_zpd_realized_accuracy"].mean(),
                r["ped_zpd_realized_accuracy"].std(ddof=1),
            ),
            f"{vn(r['ped_zpd_normalized_gain'].mean())} (trần {vn(cl.mean())})",
            "",
        ]
    )
table(
    "Độ nhạy của framework. Có lịch sử: Rasch 1PL + Platt, top-2; cold-start: ZPD weighted, "
    "10 câu. Lưới đầy đủ cho mọi mô hình có trong phụ lục kho mã nguồn.",
    [
        "Yếu tố",
        "Giá trị",
        "Tỉ lệ trong vùng (có lịch sử)",
        "Tỉ lệ làm đúng (có lịch sử)",
        "Mức lợi chuẩn hóa",
        "Tỉ lệ làm đúng (cold-start)",
    ],
    rows,
    [1.9, 4.2, 2.7, 2.6, 2.7, 2.5],
    left_cols=2,
)
P(
    "<b>Trọng số w.</b> Hiệu ứng rerank có một ngưỡng chuyển pha sắc nét giữa <i>w</i> = 0,25 và "
    "0,30 (Bảng 6, Hình 4): dưới ngưỡng, kết quả trùng với xếp hạng chỉ theo mô hình; trên ngưỡng, "
    "tỉ lệ trong vùng tăng vọt. Lý do là điểm vùng của câu dễ không bằng 0 mà giảm dần trong khoảng "
    "dung sai, nên một câu dễ (<i>p</i> ≈ 0,95) vẫn thắng câu đúng tâm vùng cho đến khi <i>w</i> đủ "
    "lớn. Phía trên ngưỡng, tăng <i>w</i> cải thiện đơn điệu cả tỉ lệ trong vùng lẫn độ sát mục tiêu; "
    "với <i>w</i> = 1, tỉ lệ làm đúng của Rasch là 0,646, gần như đúng mục tiêu. Do chỉ số dự đoán "
    "không phụ thuộc <i>w</i>, trong đánh giá offline không có đánh đổi nào khi tăng <i>w</i>."
)
figure(
    RES / "step6" / "tradeoff_step6.png",
    "Tỉ lệ trong vùng (hàng trên) và tỉ lệ làm đúng (hàng dưới) theo trọng số ZPD w, cho bốn "
    "mô hình, không hiệu chỉnh và Platt (dải: ± độ lệch chuẩn qua 5 seed).",
)
P(
    "<b>Vùng mục tiêu.</b> Khi thay đổi vùng mà giáo viên đặt, mức lợi chuẩn hóa gần như không đổi "
    "(Rasch 0,72–0,79 ở cả năm vùng, thứ tự các mô hình giữ nguyên; Hình 5), tức framework bám được "
    "vùng được cấu hình. Ở cold-start, chế độ weighted bám mục tiêu gần như chính xác (tỉ lệ làm "
    "đúng 0,542 / 0,655 / 0,757 với mục tiêu 0,55 / 0,65 / 0,75), trong khi CAT luôn ở 0,49. Với "
    "dữ liệu có lịch sử và <i>w</i> = 0,6, tỉ lệ làm đúng đi theo mục tiêu nhưng lệch lên khoảng "
    "0,03–0,05 do thành phần (1 − <i>w</i>)·<i>p</i> kéo về phía câu dễ. Đánh đổi thật giữa sư phạm "
    "và đo lường xuất hiện khi mục tiêu xa 0,5: với vùng dễ (<i>p</i>* = 0,75), RMSE của θ là "
    "0,389–0,406, kém CAT (0,360), vì câu dễ mang ít thông tin Fisher."
)
figure(
    RES / "step8" / "band_step8.png",
    "Độ nhạy theo vùng ZPD. Trái: rerank khi có lịch sử (Platt, top-2) so với mức trần; phải: "
    "chọn câu cold-start (10 câu). Hàng dưới: tỉ lệ làm đúng so với mục tiêu p* (vạch đen).",
)
P(
    f"<b>Cách chia dữ liệu.</b> Thiết lập 70/20/10 ban đầu (thực tế 21/5/4 câu, do làm tròn số "
    f"thực) chỉ để lại 4 câu ứng viên mỗi học sinh: 52% học sinh không có câu nào trong vùng và mức "
    f"trần chỉ còn {vn(CEIL70.mean())}, so với {vn(CEIL50.mean())} ở 50/20/30. Khi đó xếp hạng chỉ "
    "theo mô hình cho kết quả bằng ngẫu nhiên và các mô hình không còn phân biệt được. Thứ hạng dự "
    "đoán và thứ tự mức lợi chuẩn hóa vẫn giống nhau ở hai cách chia, nên kết luận vững; nhưng "
    "đánh giá chọn câu đòi hỏi đủ câu ứng viên, và mức trần phải được báo cáo cùng kết quả."
)

H("5.5. Tổng hợp kiểm định", 2)
SEL = [
    (
        "ZPD vs ML-only (Rasch 1PL, Platt)",
        "in_band",
        "Rasch + Platt: ZPD so với chỉ theo mô hình",
    ),
    (
        "ZPD vs random (Rasch 1PL, Platt)",
        "in_band",
        "Rasch + Platt: ZPD so với ngẫu nhiên",
    ),
    (
        "ZPD vs ML-only (KT, Platt)",
        "in_band",
        "KT + Platt: ZPD so với chỉ theo mô hình",
    ),
    ("Platt vs uncalibrated, ZPD (KT)", "in_band", "KT: Platt so với gốc (ZPD)"),
    (
        "Platt vs uncalibrated, ZPD (XGBoost)",
        "in_band",
        "XGBoost: Platt so với gốc (ZPD)",
    ),
    (
        "Platt vs uncalibrated, ZPD (Rasch 1PL)",
        "in_band",
        "Rasch: Platt so với gốc (ZPD)",
    ),
    ("Platt vs uncalibrated, ZPD (NCF)", "in_band", "NCF: Platt so với gốc (ZPD)"),
    ("Rasch 1PL vs NCF, ZPD + Platt", "in_band", "Rasch so với NCF (ZPD + Platt)"),
    ("Rasch 1PL vs NCF", "auc", "Rasch so với NCF (AUC)"),
    ("ZPD filter vs CAT", "theta_rmse", "Cold-start: filter so với CAT"),
    ("ZPD weighted vs CAT", "theta_rmse", "Cold-start: weighted so với CAT"),
    ("ZPD weighted vs CAT", "in_band", "Cold-start: weighted so với CAT"),
    ("ZPD weighted vs CAT", "realized", "Cold-start: weighted so với CAT"),
    ("CAT vs Random", "theta_rmse", "Cold-start: CAT so với ngẫu nhiên"),
]
MET = {
    "in_band": "tỉ lệ trong vùng",
    "auc": "AUC",
    "theta_rmse": "RMSE của θ",
    "realized": "tỉ lệ làm đúng",
}
rows = []
for comp, metric, label in SEL:
    r = st(comp, metric)
    rows.append(
        [
            label,
            MET[metric],
            sgn(r["estimate"]),
            f"[{vn(r['ci_low'])}; {vn(r['ci_high'])}]",
            pval(r["p_holm"]),
        ]
    )
table(
    "Các phép so sánh chính (A − B). Đơn vị là học sinh; khoảng tin cậy 95% từ cluster "
    "bootstrap; p đã hiệu chỉnh Holm trên toàn bộ 66 phép so sánh (bảng đầy đủ: "
    "<i>results/stats/</i>). Giá trị p từ bootstrap có sàn 1/B nên các p đã hiệu chỉnh tương "
    "ứng là cận trên.",
    ["So sánh", "Chỉ số", "A − B", "KTC 95%", "p (Holm)"],
    rows,
    [6.4, 2.9, 1.9, 3.3, 2.1],
)

# ================================================================ 6
H("6. Thảo luận")
P(
    "<b>Mục tiêu dự đoán và mục tiêu sư phạm khác nhau.</b> Kết quả quan trọng nhất là gợi ý chỉ "
    'theo độ chính xác không chỉ "chưa tối ưu" mà còn kém hơn chọn ngẫu nhiên về sư phạm. Điều '
    "này đúng với cả bốn họ mô hình, nên đây là hệ quả của <i>mục tiêu xếp hạng</i>, không phải của "
    "một mô hình cụ thể. Vì vậy ràng buộc sư phạm nên được thiết kế như một lớp riêng, độc lập với "
    "mô hình, như trong framework đề xuất."
)
P("<b>Hướng dẫn cấu hình.</b> Từ Mục 5 có thể rút ra các khuyến nghị cụ thể:")
bullets(
    [
        "Kiểm tra hiệu chỉnh (ECE, biểu đồ độ tin cậy) trước khi rerank; dùng Platt cho mô hình "
        "hiệu chỉnh kém, không cần cho mô hình đã hiệu chỉnh tốt; tránh isotonic khi cần xếp hạng.",
        "Đặt <i>w</i> ≥ 0,3 (dưới ngưỡng này lớp rerank không có tác dụng); <i>w</i> trong khoảng "
        "0,6–1 cho tỉ lệ làm đúng sát mục tiêu nhất.",
        "Ở cold-start, dùng chế độ weighted: bám mục tiêu tốt nhất mà không kém CAT về độ chính xác; "
        "dùng filter nếu ưu tiên độ chính xác của θ.",
        "Ngưỡng dừng nên được hiệu chỉnh theo ngân hàng câu: với ngân hàng này, 0,35–0,40.",
        "Khi đánh giá offline, cần đủ câu ứng viên cho mỗi học sinh và luôn báo cáo mức trần.",
    ]
)
P(
    "<b>Đánh giá vòng tròn.</b> Chỉ số tự báo không chỉ phóng đại kết quả mà còn có thể đảo ngược "
    "kết luận (Bảng 2): mô hình hiệu chỉnh kém (KT) đặt nhiều xác suất dự đoán vào vùng mục tiêu, "
    'nên trông như "hiểu ZPD" nhất, dù thực tế là kém nhất. Chúng tôi khuyến nghị các nghiên cứu '
    "về gợi ý sư phạm báo cáo ít nhất một chỉ số không phụ thuộc mô hình như tỉ lệ làm đúng thực tế."
)
P(
    "<b>Đánh đổi giữa sư phạm và đo lường.</b> Khi mục tiêu gần 0,5–0,65, ràng buộc ZPD gần như "
    "không làm giảm độ chính xác ước lượng năng lực, và với bài ngắn còn cải thiện nó (CAT có độ lệch "
    "âm). Khi mục tiêu cao (câu dễ hơn), đánh đổi trở nên rõ rệt. Đây là một tham số mà người thiết "
    "kế hệ thống phải chọn có chủ đích, tùy mục đích của giai đoạn (chẩn đoán hay luyện tập)."
)

# ================================================================ 7
H("7. Hạn chế")
bullets(
    [
        "Chỉ dùng một bộ dữ liệu với ngân hàng 30 câu và không có thứ tự thời gian thật. Ngân hàng "
        "nhỏ giới hạn mức trần và làm giảm lợi ích của ZPD khi bài dài (Hình A1).",
        "Đánh giá offline đo <i>mức phù hợp của độ khó</i>, không đo <i>kết quả học tập</i>; tác động "
        "lên việc học cần được kiểm chứng bằng thử nghiệm với học sinh thật.",
        "Oracle là một mô hình Rasch nên có thể thiên vị mô hình Rasch. Tỉ lệ làm đúng thực tế (không "
        "phụ thuộc mô hình) cho cùng xu hướng, và NCF (không phải Rasch) đứng ngay sau Rasch.",
        "θ oracle ở cold-start dùng cả các câu đã hỏi, nên RMSE phản ánh mức đồng thuận với ước lượng "
        "từ cả bài. Khoảng tin cậy 95% của θ quá bảo thủ (độ phủ khoảng 0,99).",
        'Mô hình "KT" là một mô hình mức thành thạo đơn giản theo nhãn câu hỏi, không phải BKT hay '
        "DKT; kết luận về KT chỉ áp dụng cho dạng mô hình này.",
    ]
)

# ================================================================ 8
H("8. Kết luận")
P(
    "Bài báo trình bày một framework không phụ thuộc mô hình cho bài toán chọn câu hỏi có ràng buộc "
    "sư phạm, bao gồm chẩn đoán cold-start dựa trên Rasch và lớp rerank ZPD/Flow, cùng một quy trình "
    "đánh giá độc lập với mô hình. Thực nghiệm có kiểm định thống kê cho thấy: gợi ý theo độ chính "
    "xác dự đoán kém hơn ngẫu nhiên về sư phạm; lớp rerank đạt 50–74% khoảng cách tới mức trần khi "
    "xác suất được hiệu chỉnh; và ở cold-start, ràng buộc ZPD bám đúng độ khó mục tiêu mà không làm "
    "giảm độ chính xác đo lường so với CAT. Hướng phát triển gồm kiểm chứng trên nhiều bộ dữ liệu "
    "với ngân hàng câu lớn hơn, dữ liệu có thứ tự thời gian, và thử nghiệm trực tiếp để đo tác động "
    "lên kết quả học tập."
)
P(
    "<b>Mã nguồn và tái lập.</b> Toàn bộ mã, cấu hình, kịch bản tái tạo và số liệu tổng hợp nằm ở "
    "nhánh <i>paper_results</i> của kho mã nguồn (thư mục <i>results/</i>); mỗi bảng và hình được "
    "sinh tự động từ kết quả thô."
)

# ================================================================ refs
H("Tài liệu tham khảo")
REFS = [
    "L. S. Vygotsky. <i>Mind in Society: The Development of Higher Psychological Processes</i>. "
    "Harvard University Press, 1978.",
    "M. Csikszentmihalyi. <i>Flow: The Psychology of Optimal Experience</i>. Harper &amp; Row, 1990.",
    "G. Rasch. <i>Probabilistic Models for Some Intelligence and Attainment Tests</i>. Danish "
    "Institute for Educational Research, 1960.",
    "F. M. Lord. <i>Applications of Item Response Theory to Practical Testing Problems</i>. "
    "Lawrence Erlbaum, 1980.",
    "W. J. van der Linden, C. A. W. Glas (Eds.). <i>Elements of Adaptive Testing</i>. Springer, 2010.",
    "H. Wainer (Ed.). <i>Computerized Adaptive Testing: A Primer</i> (2nd ed.). Lawrence Erlbaum, 2000.",
    "A. T. Corbett, J. R. Anderson. Knowledge tracing: Modeling the acquisition of procedural "
    "knowledge. <i>User Modeling and User-Adapted Interaction</i>, 4(4):253–278, 1994.",
    "C. Piech et al. Deep knowledge tracing. <i>Advances in Neural Information Processing "
    "Systems 28</i>, 2015.",
    "R. Pelánek. Bayesian knowledge tracing, logistic models, and beyond: an overview of learner "
    "modeling techniques. <i>User Modeling and User-Adapted Interaction</i>, 27:313–350, 2017.",
    "N. Manouselis, H. Drachsler, R. Vuorikari, H. Hummel, R. Koper. Recommender systems in "
    "technology enhanced learning. In <i>Recommender Systems Handbook</i>, 387–415. Springer, 2011.",
    "X. He, L. Liao, H. Zhang, L. Nie, X. Hu, T.-S. Chua. Neural collaborative filtering. "
    "<i>Proceedings of WWW</i>, 2017.",
    "T. Chen, C. Guestrin. XGBoost: A scalable tree boosting system. <i>Proceedings of KDD</i>, 2016.",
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
    "K. Wauters, P. Desmet, W. Van den Noortgate. Adaptive item-based learning environments based "
    "on the item response theory: possibilities and challenges. <i>Journal of Computer Assisted "
    "Learning</i>, 26(6):549–562, 2010.",
    "C.-M. Chen, H.-M. Lee, Y.-H. Chen. Personalized e-learning system using item response theory. "
    "<i>Computers &amp; Education</i>, 44(3):237–255, 2005.",
    "S. Holm. A simple sequentially rejective multiple test procedure. <i>Scandinavian Journal of "
    "Statistics</i>, 6(2):65–70, 1979.",
    "F. Wilcoxon. Individual comparisons by ranking methods. <i>Biometrics Bulletin</i>, "
    "1(6):80–83, 1945.",
    "B. Efron, R. J. Tibshirani. <i>An Introduction to the Bootstrap</i>. Chapman &amp; Hall, 1993.",
    "M. P. Naeini, G. F. Cooper, M. Hauskrecht. Obtaining well calibrated probabilities using "
    "Bayesian binning. <i>Proceedings of AAAI</i>, 2015.",
]
for i, r in enumerate(REFS, 1):
    story.append(Paragraph(f"[{i}] {r}", REF))

# ================================================================ appendix
story.append(PageBreak())
H("Phụ lục A. Quy tắc dừng")
counters["fig_saved"] = counters["fig"]
img = Image(str(RES / "step7" / "stopping_step7.png"))
ratio = img.imageHeight / img.imageWidth
img.drawWidth, img.drawHeight = 16.4 * cm, 16.4 * cm * ratio
story.append(
    KeepTogether(
        [
            img,
            Paragraph(
                "<b>Hình A1.</b> Quy tắc dừng ở cold-start (tối đa 20 câu): số câu trung bình so với RMSE của "
                "θ (trái) và tỉ lệ trong vùng (phải) khi thay đổi ngưỡng phương sai (nhãn trên đường CAT). "
                "Tỉ lệ trong vùng giảm khi bài dài ra vì ngân hàng 30 câu cạn dần câu phù hợp.",
                CAPTION,
            ),
        ]
    )
)
H("Phụ lục B. Tái lập", 1)
P(
    "Các kịch bản <i>results/reproduce_step4.sh</i>, <i>reproduce_step5.sh</i>, "
    "<i>reproduce_followups.sh</i> và <i>reproduce_step8.sh</i> chạy lại toàn bộ thực nghiệm; "
    "<i>make_*.py</i> sinh mọi bảng và hình. "
    "Nguồn gốc dữ liệu (kèm mã băm SHA-256) và commit mã nguồn của từng bước được ghi trong "
    "<i>results/README.md</i>."
)


# ------------------------------------------------------------- page deco
def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Sans", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(
        2.2 * cm, 1.2 * cm, "Bản thảo – Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm"
    )
    canvas.drawRightString(A4[0] - 2.2 * cm, 1.2 * cm, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT),
    pagesize=A4,
    leftMargin=2.2 * cm,
    rightMargin=2.2 * cm,
    topMargin=2.0 * cm,
    bottomMargin=2.0 * cm,
    title="Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm (bản thảo)",
    author="Nguyễn Hải Yến và cộng sự",
)
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("wrote", OUT)

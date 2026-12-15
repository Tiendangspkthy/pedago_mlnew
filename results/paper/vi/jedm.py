"""Dựng bản thảo tiếng Việt theo bố cục JEDM (cùng nội dung với en/jedm.py), để gửi
góp ý trước khi nộp bản tiếng Anh:

    PYTHONPATH=results/paper uv run --no-project --with reportlab --with pandas \\
        python -m vi.jedm results results/paper/manuscript_jedm_vi.pdf

Mục 1–7 và phụ lục dùng chung với bản tiếng Việt kiểu Springer (vi.build); mô-đun này
thay trang đầu, Mục 4.3 (thêm bảng các phương pháp được so sánh) và phần cuối (phụ lục,
lời cảm ơn, tuyên bố sử dụng AI tạo sinh, tài liệu tham khảo kiểu ACM).
"""

import importlib
import sys
from pathlib import Path

from . import back, front, results, robust, second

# en/ is loaded with importlib so seed-isort-config does not add it to .isort.cfg
_ej, _c = importlib.import_module("en.jedm"), importlib.import_module("en.common")
TABLES, FIGURES, APP_TABLES = _ej.TABLES, _ej.FIGURES, _ej.APP_TABLES
Manuscript, Results, set_locale = _c.Manuscript, _c.Results, _c.set_locale
acm = importlib.import_module("en.acm").acm
JedmPdfRenderer = importlib.import_module("en.jedm_pdf").JedmPdfRenderer

TITLE = (
    "Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm: xếp hạng lại theo ZPD độc lập với "
    "mô hình, chẩn đoán khởi đầu lạnh dựa trên mô hình Rasch và đánh giá ngoại tuyến độc "
    "lập"
)
AUTHORS = [
    {
        "first": "Nguyễn Hải",
        "last": "Yến",
        "affil": [1],
        "corresponding": True,
        "email": "[e-mail]",
    },
    {"first": "[Đồng tác", "last": "giả]", "affil": [2], "corresponding": False},
]
AFFILS = ["[Cơ quan, Thành phố, Quốc gia]", "[Cơ quan, Thành phố, Quốc gia]"]


def abstract(m: Manuscript) -> None:
    m.abstract(
        """Các hệ thống luyện tập thích ứng chọn câu hỏi tiếp theo bằng cách xếp hạng câu hỏi
        theo xác suất trả lời đúng dự đoán. Khi đánh giá bằng một mô hình tham chiếu độc lập,
        cách xếp hạng hướng độ chính xác này chọn các câu hỏi quá dễ và kém phù hợp sư phạm hơn
        cả chọn ngẫu nhiên. Chúng tôi đề xuất một khung phương pháp hai giai đoạn, độc lập với
        mô hình. Ở giai đoạn khởi đầu lạnh, năng lực được ước lượng bằng mô hình Rasch và phân
        phối hậu nghiệm Bayes trên lưới; câu hỏi được chọn theo lượng thông tin Fisher kỳ vọng
        dưới ràng buộc vùng phát triển gần nhất (zone of proximal development – ZPD). Ở giai
        đoạn có dữ liệu lịch sử, xác suất dự đoán đã hiệu chuẩn Platt của một mô hình bất kỳ
        được xếp hạng lại hướng tới một xác suất thành công mục tiêu. Quy trình đánh giá dùng
        một mô hình Rasch tham chiếu (oracle) không tham gia vào việc chọn câu hỏi, tỉ lệ trả
        lời đúng thực tế không phụ thuộc mô hình, cận trên top-k cùng mức cải thiện chuẩn hóa,
        và kiểm định ghép cặp theo từng học sinh. Trên dữ liệu trả lời của 3&nbsp;850 học sinh
        với 30 câu hỏi toán, khung phương pháp được so sánh với chọn ngẫu nhiên, xếp hạng thuần
        dự đoán và chọn câu theo mục tiêu dựa trên Elo cho bốn mô hình dự đoán (Rasch, XGBoost,
        hồi quy logistic dựa trên mức thành thạo, lọc cộng tác nơ-ron), và với chọn ngẫu nhiên,
        bộ câu hỏi cố định, trắc nghiệm thích ứng trên máy tính (CAT) theo thông tin cực đại và
        Elo ở giai đoạn khởi đầu lạnh. Với xác suất đã hiệu chuẩn, bước xếp hạng lại nâng tỉ lệ
        thuộc vùng từ 0,05–0,06 lên 0,38–0,48, thu hẹp 50–74% khoảng cách đến cận trên
        (p &lt; 0,001). Ở giai đoạn khởi đầu lạnh, chế độ trọng số ZPD đưa tỉ lệ trả lời đúng
        thực tế lên 0,655 (mục tiêu 0,65), với độ chính xác đo lường chỉ giảm nhẹ so với CAT.
        Các kết quả được lặp lại trên một bộ dữ liệu công khai về năng lực tiếng Anh
        (2&nbsp;922 thí sinh). Chọn câu theo mục tiêu dựa trên Elo, một trường hợp riêng của
        khung phương pháp, cho kết quả tương đương. Một chỉ số tự tham chiếu làm đảo ngược thứ
        hạng của các mô hình dự đoán.""",
        [
            "học tập thích ứng",
            "vùng phát triển gần nhất",
            "lý thuyết ứng đáp câu hỏi",
            "trắc nghiệm thích ứng trên máy tính",
            "hiệu chuẩn xác suất",
            "đánh giá ngoại tuyến",
        ],
    )


def baselines(m: Manuscript) -> None:
    m.h("4.3 Phương pháp đối chứng", 2)
    m.p(
        f"""{m.tn('methods')} liệt kê các chiến lược được so sánh. Ở giai đoạn có dữ liệu lịch
        sử, xếp hạng thuần dự đoán và khung phương pháp được áp dụng cho mọi mô hình dự đoán
        trong {m.tn('setup')}, tất cả được tối ưu với cùng ngân sách; phương pháp hiệu chuẩn và
        trọng số <i>w</i> được xét riêng trong các phân tích thành phần (ablation). Ở giai đoạn
        khởi đầu lạnh, mọi chiến lược dùng cùng độ khó câu hỏi và cùng độ dài bài kiểm tra; trừ
        Elo, tất cả ước lượng năng lực bằng phân phối hậu nghiệm trên lưới ở Mục 3.4.""",
    )
    hist, cold, same = "Có dữ liệu lịch sử", "Khởi đầu lạnh", ""
    m.table(
        "methods",
        """Các chiến lược chọn câu hỏi được so sánh. Giai đoạn có dữ liệu lịch sử đề xuất
        <i>k</i> = 2 trong 9 câu hỏi ứng viên của mỗi học sinh; giai đoạn khởi đầu lạnh dùng tối
        đa 10 câu hỏi.""",
        ["Giai đoạn", "Chiến lược", "Quy tắc chọn", "Vai trò"],
        [
            [
                hist,
                "Ngẫu nhiên",
                "Hai ứng viên ngẫu nhiên (kỳ vọng trên mọi cách chọn)",
                "Đối chứng",
            ],
            [
                same,
                "Xếp hạng thuần dự đoán",
                """<i>k</i> câu có xác suất dự đoán cao nhất (công thức (3) với <i>w</i> = 0); cách xếp
                hạng chuẩn của hệ gợi ý""",
                "Đối chứng",
            ],
            [
                same,
                "Chọn câu theo mục tiêu dựa trên Elo",
                """<i>k</i> câu có dự đoán Elo chưa hiệu chuẩn gần <i>p</i>* nhất, như trong
                các hệ thống luyện tập thích ứng (Pelánek, 2016); tương đương công thức (3) trên dự
                đoán Elo với <i>w</i> = 1""",
                "Đối chứng",
            ],
            [
                same,
                "Xếp hạng lại ZPD / Flow",
                """Công thức (3) trên xác suất đã hiệu chuẩn <i>p̃</i>; <i>w</i> = 0,6 (ZPD) hoặc
                0,5 (Flow)""",
                "Đề xuất",
            ],
            [
                same,
                "Cận trên",
                "Cách chọn top-<i>k</i> tốt nhất theo mô hình tham chiếu",
                "Tham chiếu",
            ],
            [cold, "Ngẫu nhiên", "Một câu chưa dùng, chọn ngẫu nhiên", "Đối chứng"],
            [
                same,
                "Bộ câu hỏi cố định",
                """Cùng một dãy câu cho mọi học sinh, sắp theo lượng thông tin kỳ vọng dưới
                phân phối tiên nghiệm""",
                "Đối chứng",
            ],
            [
                same,
                "CAT",
                """Thông tin Fisher kỳ vọng cực đại (công thức (4) với <i>λ</i> = 0, không có thành phần
                ZPD; van der Linden &amp; Glas, 2010)""",
                "Đối chứng",
            ],
            [
                same,
                "Chọn câu theo mục tiêu dựa trên Elo",
                """Câu có xác suất trả lời đúng dự đoán bởi Elo gần <i>p</i>* nhất; năng lực
                bắt đầu từ 0, <i>K</i>(<i>n</i>) được chọn trên nhóm học sinh định cỡ""",
                "Đối chứng",
            ],
            [
                same,
                "ZPD – chế độ trọng số / lọc",
                """Công thức (4): thành phần ZPD được cộng vào điểm (trọng số) hoặc ứng viên được
                giới hạn trong vùng (lọc)""",
                "Đề xuất",
            ],
        ],
        [2.6, 3.8, 8.2, 2.0],
        left_cols=4,
    )


def back_matter(m: Manuscript, figs: Path, d: Results) -> None:
    back.appendices(m, figs, d)
    m.p(
        """Mã nguồn, cấu hình, kịch bản tái lập và kết quả tổng hợp có tại [URL kho mã].
        [Nêu khả năng chia sẻ dữ liệu trả lời của bộ dữ liệu toán và điều kiện kèm theo.]""",
    )
    m.h("Lời cảm ơn")
    m.p("[Lời cảm ơn và mã số đề tài/tài trợ, do nhóm tác giả bổ sung.]")
    m.h("Tuyên bố về việc sử dụng công cụ AI tạo sinh trong quá trình viết")
    m.p(
        """[Nhóm tác giả cần xác nhận.] Trong quá trình chuẩn bị bản thảo, nhóm tác giả đã dùng
        Claude (Anthropic) ở tất cả các mục để soạn thảo và biên tập văn bản và viết các kịch
        bản sinh bảng, hình từ kết quả thực nghiệm. Sau khi dùng công cụ này, nhóm tác giả đã
        rà soát, chỉnh sửa nội dung khi cần và chịu hoàn toàn trách nhiệm về nội dung của bài
        báo.""",
    )
    m.h("Tài liệu tham khảo")
    for r in back.REFERENCES:  # giữ nguyên tiếng Anh, định dạng ACM như bản nộp JEDM
        m.ref(acm(r))


def manuscript(res: Path) -> Manuscript:
    set_locale("vi")
    figs = res / "paper" / "figures"
    d = Results(res)
    m = Manuscript(TABLES, FIGURES, APP_TABLES)
    m.front(TITLE, front.SHORT_TITLE, authors=AUTHORS, affils=AFFILS)
    abstract(m)
    front.introduction(m)
    front.related_work(m)
    front.framework(m, figs)
    front.data(m)
    front.setup(m)
    baselines(m)
    front.metrics(m)
    front.statistics(m)
    results.prediction(m, d, figs)
    results.history(m, d)
    results.cold_start(m, d, figs)
    results.sensitivity(m, d, figs)
    results.self_reference(m, d)
    results.tests(m, d)
    robust.robustness(m, d)
    second.ecpe_replication(m, d)
    second.elo_comparison(m, d)
    back.discussion(m)
    back.conclusion(m)
    back_matter(m, figs, d)
    return m


def main() -> None:
    res, out = Path(sys.argv[1]), Path(sys.argv[2])
    JedmPdfRenderer(fontset="dejavu").render(
        manuscript(res), out, TITLE, "Nguyễn Hải Yến và cs."
    )
    print("wrote", out)


if __name__ == "__main__":
    main()

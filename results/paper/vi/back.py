"""Mục 6–7, các tuyên bố, tài liệu tham khảo và phụ lục của bản thảo tiếng Việt."""

import importlib
from pathlib import Path

# en/ is loaded with importlib so seed-isort-config does not add it to .isort.cfg
REFERENCES = importlib.import_module("en.back").REFERENCES
Manuscript = importlib.import_module("en.common").Manuscript


def discussion(m: Manuscript) -> None:
    m.h("6 Thảo luận")
    m.h("6.1 Mục tiêu dự đoán và mục tiêu sư phạm", 2)
    m.p(
        """Phát hiện trung tâm của nghiên cứu là cách xếp hạng hướng độ chính xác không chỉ chưa
        tối ưu mà còn kém phù hợp về mặt sư phạm so với chọn ngẫu nhiên (CH1). Hiện tượng này
        xuất hiện ở cả bốn họ mô hình dự đoán, cho thấy nguyên nhân nằm ở mục tiêu xếp hạng chứ
        không phải ở một mô hình cụ thể. Vì vậy, ràng buộc sư phạm nên được thiết kế thành một
        thành phần riêng, độc lập với mô hình, như trong khung phương pháp đề xuất. Khi xác suất
        đã được hiệu chuẩn, thành phần này khôi phục phần lớn mức độ phù hợp sư phạm có thể đạt
        được (CH2), và ở giai đoạn khởi đầu lạnh, điều này đạt được mà không làm giảm độ chính
        xác đo lường (CH3).""",
    )
    m.h("6.2 Hướng dẫn cấu hình", 2)
    m.p("Các phân tích độ nhạy (CH4) dẫn đến những khuyến nghị sau:")
    m.bullets(
        [
            """Kiểm tra mức độ hiệu chuẩn (ECE và biểu đồ độ tin cậy) trước khi xếp hạng lại;
            áp dụng hiệu chuẩn Platt cho các mô hình hiệu chuẩn kém; không cần hiệu chuẩn thêm
            với các mô hình đã hiệu chuẩn tốt; tránh dùng hồi quy đơn điệu khi xác suất đã hiệu
            chuẩn được dùng để xếp hạng.""",
            """Dùng trọng số sư phạm <i>w</i> ≥ 0,3, vì bước xếp hạng lại không có tác dụng dưới
            giá trị này; <i>w</i> trong khoảng 0,6–1 cho tỉ lệ trả lời đúng thực tế gần mục tiêu
            nhất.""",
            """Ở giai đoạn khởi đầu lạnh, nên dùng chế độ trọng số khi ưu tiên độ khó phù hợp,
            vì chế độ này bám sát mục tiêu nhất mà không làm giảm độ chính xác so với CAT; dùng
            chế độ lọc khi ưu tiên độ chính xác của ước lượng năng lực.""",
            """Hiệu chỉnh ngưỡng dừng theo ngân hàng câu hỏi; với ngân hàng câu hỏi trong nghiên
            cứu này, ngưỡng 0,35–0,40 là phù hợp.""",
            """Trong đánh giá ngoại tuyến, cần bảo đảm mỗi học sinh có đủ số câu hỏi ứng viên và
            luôn báo cáo cận trên cùng với kết quả.""",
        ]
    )
    m.h("6.3 Đánh giá tự tham chiếu", 2)
    m.p(
        """Chỉ số tự tham chiếu không chỉ phóng đại kết quả mà còn có thể đảo ngược kết luận.
        Một mô hình hiệu chuẩn kém (KT) dồn xác suất dự đoán vào vùng mục tiêu, nên trông như mô
        hình phù hợp với ZPD nhất, trong khi thực tế lại kém phù hợp nhất. Chúng tôi khuyến nghị
        các nghiên cứu về gợi ý có ràng buộc sư phạm báo cáo ít nhất một chỉ số không phụ thuộc
        mô hình, chẳng hạn tỉ lệ trả lời đúng thực tế, cùng với một mô hình tham chiếu độc
        lập.""",
    )
    m.h("6.4 Mức độ phù hợp sư phạm và độ chính xác đo lường", 2)
    m.p(
        """Khi xác suất mục tiêu nằm trong khoảng 0,55–0,65, ràng buộc ZPD gần như không làm
        giảm độ chính xác ước lượng năng lực, và với bài kiểm tra ngắn còn cải thiện độ chính xác
        do CAT có độ chệch âm. Với mục tiêu cao hơn (câu hỏi dễ hơn), sự đánh đổi trở nên rõ
        rệt. Vì vậy, xác suất mục tiêu là một tham số thiết kế cần được lựa chọn theo mục đích
        của từng giai đoạn: chẩn đoán hay luyện tập.""",
    )
    m.h("6.5 Hạn chế và hướng nghiên cứu tiếp theo", 2)
    m.bullets(
        [
            """Nghiên cứu sử dụng một bộ dữ liệu duy nhất với ngân hàng 30 câu hỏi và không có
            thông tin về trình tự thời gian. Ngân hàng câu hỏi nhỏ làm hạn chế cận trên và giảm
            lợi ích của ràng buộc ZPD đối với bài kiểm tra dài (Hình A1).""",
            """Đánh giá ngoại tuyến đo mức độ phù hợp của độ khó, không đo kết quả học tập; tác
            động đến việc học cần được kiểm chứng bằng thực nghiệm trực tuyến với người học.""",
            """Mô hình tham chiếu là một mô hình Rasch và có thể thiên lệch có lợi cho mô hình
            dự đoán Rasch. Tuy nhiên, tỉ lệ trả lời đúng thực tế – chỉ số không phụ thuộc mô hình
            – cho thấy cùng một xu hướng, và NCF, vốn không thuộc dạng mô hình Rasch, đứng thứ
            hai.""",
            """Ở giai đoạn khởi đầu lạnh, năng lực tham chiếu được ước lượng từ toàn bộ câu trả
            lời, bao gồm cả các câu hỏi đã dùng, nên RMSE phản ánh mức độ phù hợp với ước lượng
            từ toàn bộ bài kiểm tra và mang tính lạc quan. Khoảng khả tín 95% (credible
            interval) của <i>θ</i> mang tính thận trọng (độ bao phủ khoảng 0,99).""",
            """Mô hình KT là một đặc tả đơn giản dựa trên mức thành thạo, không phải BKT hay
            truy vết tri thức sâu (DKT); các kết luận về KT chỉ áp dụng cho đặc tả này.""",
        ]
    )
    m.p(
        """Các hướng nghiên cứu tiếp theo gồm kiểm chứng trên ngân hàng câu hỏi và bộ dữ liệu
        lớn hơn, có trình tự thời gian; so sánh với các cách tiếp cận ra quyết định tuần tự như
        bài toán máy đánh bạc nhiều tay và học tăng cường; và thực nghiệm trực tuyến đo lường
        kết quả học tập.""",
    )


def conclusion(m: Manuscript) -> None:
    m.h("7 Kết luận")
    m.p(
        """Bài báo trình bày một khung phương pháp độc lập với mô hình cho bài toán lựa chọn câu
        hỏi có ràng buộc sư phạm, gồm chẩn đoán khởi đầu lạnh dựa trên mô hình Rasch và xếp hạng
        lại theo vùng ZPD/Flow ở giai đoạn có dữ liệu lịch sử, cùng một quy trình đánh giá độc
        lập với mô hình được đánh giá. Các thực nghiệm có kiểm định thống kê cho thấy: (i) xếp
        hạng hướng độ chính xác kém phù hợp về mặt sư phạm hơn chọn ngẫu nhiên; (ii) bước xếp
        hạng lại thu hẹp 50–74% khoảng cách đến cận trên khi xác suất dự đoán đã được hiệu chuẩn;
        và (iii) ở giai đoạn khởi đầu lạnh, ràng buộc ZPD đưa độ khó của câu hỏi về mức mục tiêu
        mà không làm giảm độ chính xác đo lường so với CAT. Khung phương pháp và quy trình đánh
        giá không phụ thuộc vào mô hình dự đoán và có thể kết hợp với các mô hình người học trong
        tương lai.""",
    )


def declarations(m: Manuscript) -> None:
    m.h("Các tuyên bố")
    items = [
        ("Tài trợ", "[Nhóm tác giả bổ sung.]"),
        (
            "Xung đột lợi ích",
            "[Nhóm tác giả xác nhận, ví dụ: “Các tác giả không có xung đột lợi ích nào "
            "liên quan đến nội dung bài báo.”]",
        ),
        (
            "Phê duyệt đạo đức nghiên cứu",
            "[Mô tả nguồn gốc dữ liệu trả lời và quyết định phê duyệt hoặc miễn phê duyệt "
            "đạo đức nghiên cứu, gồm cơ quan phê duyệt và số quyết định.]",
        ),
        (
            "Sự đồng ý tham gia",
            "[Nêu cách thức thu nhận sự đồng ý của học sinh hoặc người giám hộ, hoặc lý do "
            "được miễn; mô tả việc ẩn danh hóa dữ liệu.]",
        ),
        (
            "Sự đồng ý công bố",
            "Không áp dụng: bài báo không công bố dữ liệu có thể nhận diện cá nhân.",
        ),
        (
            "Tính sẵn có của dữ liệu",
            "[Nêu dữ liệu trả lời có thể chia sẻ hay không và theo điều kiện nào.]",
        ),
        (
            "Tính sẵn có của mã nguồn",
            "Mã nguồn, cấu hình, kịch bản tái lập và kết quả tổng hợp được công bố tại "
            "[đường dẫn kho mã nguồn]. Mọi bảng và hình trong bài báo được sinh trực tiếp từ "
            "kết quả thực nghiệm (Phụ lục B).",
        ),
        (
            "Đóng góp của tác giả",
            "[Bổ sung theo phân loại CRediT, ví dụ: Lên ý tưởng, Phương pháp luận, Phần mềm, "
            "Phân tích, Viết bản thảo, Rà soát và chỉnh sửa.]",
        ),
        (
            "Sử dụng AI tạo sinh",
            "[Nêu công cụ mô hình ngôn ngữ lớn đã sử dụng khi soạn bản thảo và cho những "
            "việc gì, ví dụ soạn nháp và biên tập ngôn ngữ, đồng thời xác nhận các tác giả đã "
            "kiểm tra toàn bộ nội dung và chịu hoàn toàn trách nhiệm về nội dung đó.]",
        ),
    ]
    for title, text in items:
        m.p(f"<b>{title}.</b> {text}")


def references(m: Manuscript) -> None:
    m.h("Tài liệu tham khảo")
    for r in REFERENCES:  # giữ nguyên định dạng APA 7 của bản tiếng Anh
        m.ref(r)


def appendices(m: Manuscript, fig_dir: Path) -> None:
    m.appendix()
    m.h("Phụ lục A. Quy tắc dừng")
    m.image(
        fig_dir / "vi_hinhA1_quy_tac_dung.png",
        "Hình A1",
        """Ảnh hưởng của ngưỡng dừng ở giai đoạn khởi đầu lạnh (tối đa 20 câu): độ dài trung bình
        của bài kiểm tra so với RMSE của <i>θ</i> (trái) và tỉ lệ thuộc vùng (phải) khi thay đổi
        ngưỡng phương sai hậu nghiệm (giá trị ngưỡng được ghi trên đường CAT). Tỉ lệ thuộc vùng
        giảm với bài kiểm tra dài hơn vì ngân hàng 30 câu hỏi cạn dần các câu hỏi phù hợp.""",
    )
    m.h("Phụ lục B. Khả năng tái lập")
    m.p(
        """Các kịch bản <i>results/reproduce_step4.sh</i>, <i>reproduce_step5.sh</i>,
        <i>reproduce_followups.sh</i> và <i>reproduce_step8.sh</i> chạy lại toàn bộ thực nghiệm;
        các kịch bản <i>make_*.py</i> sinh mọi bảng và hình từ kết quả. Nguồn gốc dữ liệu (kèm mã
        băm SHA-256) và phiên bản mã nguồn của từng bước thực nghiệm được ghi trong
        <i>results/README.md</i>.""",
    )

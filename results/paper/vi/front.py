"""Trang đầu, tóm tắt và Mục 1–4 của bản thảo tiếng Việt (dịch từ en/front.py).

Thuật ngữ thống nhất với bản tiếng Anh; thuật ngữ gốc tiếng Anh được ghi trong ngoặc
ở lần xuất hiện đầu tiên. Số thập phân dùng dấu phẩy, phân cách hàng nghìn bằng
khoảng trắng (TCVN).
"""

import importlib
from pathlib import Path

# en/ is loaded with importlib so seed-isort-config does not add it to .isort.cfg
Manuscript = importlib.import_module("en.common").Manuscript

TITLE = (
    "Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm: khung phương pháp độc lập với "
    "mô hình, kết hợp học máy, vùng phát triển gần nhất, lý thuyết dòng chảy và chẩn "
    "đoán khởi đầu lạnh dựa trên mô hình Rasch"
)
SHORT_TITLE = "Lựa chọn câu hỏi thích ứng có ràng buộc sư phạm"


def title_page(m: Manuscript) -> None:
    m.front(
        TITLE,
        SHORT_TITLE,
        authors=[
            {"first": "Nguyễn Hải", "last": "Yến", "affil": [1], "corresponding": True},
            {
                "first": "[Đồng tác",
                "last": "giả]",
                "affil": [2],
                "corresponding": False,
            },
        ],
        affils=[
            "[Khoa/Bộ môn], [Cơ quan], [Thành phố], [Quốc gia]; tác giả liên hệ: [e-mail]",
            "[Khoa/Bộ môn], [Cơ quan], [Thành phố], [Quốc gia]",
        ],
    )


def abstract(m: Manuscript) -> None:
    m.abstract(
        """Các hệ thống luyện tập thích ứng thường chọn câu hỏi tiếp theo bằng cách xếp hạng các
        câu hỏi theo xác suất trả lời đúng do mô hình học máy dự đoán. Chúng tôi chỉ ra rằng,
        khi được đánh giá bằng một mô hình tham chiếu độc lập, cách xếp hạng hướng độ chính xác
        này ưu tiên các câu hỏi quá dễ: 92–94% câu hỏi được đề xuất nằm trên cận trên của vùng
        phát triển gần nhất (zone of proximal development – ZPD), và mức độ phù hợp sư phạm còn
        thấp hơn chọn ngẫu nhiên. Chúng tôi đề xuất một khung phương pháp hai giai đoạn, độc lập
        với mô hình, cho bài toán lựa chọn câu hỏi có ràng buộc sư phạm. Ở giai đoạn khởi đầu
        lạnh, năng lực được chẩn đoán bằng mô hình Rasch và phân phối hậu nghiệm Bayes trên
        lưới; câu hỏi được chọn theo lượng thông tin Fisher dưới ràng buộc ZPD. Ở giai đoạn có
        dữ liệu lịch sử, một tầng xếp hạng lại theo vùng ZPD/Flow được áp dụng trên xác suất đã
        hiệu chuẩn của một mô hình dự đoán bất kỳ. Quy trình đánh giá độc lập gồm mô hình tham
        chiếu (oracle), tỉ lệ trả lời đúng thực tế không phụ thuộc mô hình, cận trên top-k, mức
        cải thiện chuẩn hóa và kiểm định ghép cặp theo từng học sinh. Trên dữ liệu trả lời của
        3&nbsp;850 học sinh với 30 câu hỏi toán, với bốn mô hình dự đoán (Rasch, XGBoost, hồi
        quy logistic dựa trên mức thành thạo, lọc cộng tác nơ-ron), bước xếp hạng lại nâng tỉ
        lệ thuộc vùng từ 0,05–0,06 lên 0,38–0,48, thu hẹp 50–74% khoảng cách đến cận trên
        (p &lt; 0,001), với điều kiện xác suất dự đoán đã được hiệu chuẩn. Ở giai đoạn khởi đầu
        lạnh, chế độ trọng số ZPD đưa tỉ lệ trả lời đúng thực tế lên 0,655 (mục tiêu 0,65), với
        độ chính xác đo lường chỉ giảm nhẹ so với trắc nghiệm thích ứng trên máy tính. Các kết
        quả được lặp lại trên một bộ dữ liệu công khai về năng lực tiếng Anh (2&nbsp;922 thí
        sinh), và khung phương pháp cho kết quả tương đương phương pháp chọn câu theo tỉ lệ
        thành công mục tiêu dựa trên Elo. Đánh giá tự tham chiếu làm đảo ngược thứ hạng của các
        mô hình dự đoán.""",
        [
            "học tập thích ứng",
            "vùng phát triển gần nhất",
            "lý thuyết ứng đáp câu hỏi",
            "trắc nghiệm thích ứng trên máy tính",
            "hiệu chuẩn xác suất",
            "đánh giá ngoại tuyến",
        ],
    )


def introduction(m: Manuscript) -> None:
    m.h("1 Mở đầu")
    m.p(
        """Hệ thống luyện tập thích ứng cần quyết định người học nên làm câu hỏi nào tiếp theo.
        Một cách tiếp cận phổ biến, kế thừa từ hệ gợi ý (recommender systems), là huấn luyện
        một mô hình dự đoán xác suất trả lời đúng, từ các mô hình thuộc lý thuyết ứng đáp câu
        hỏi (item response theory – IRT) (Lord, 1980; Rasch, 1960) và truy vết tri thức
        (knowledge tracing) (Corbett &amp; Anderson, 1994; Piech và cs., 2015) đến các mô hình
        gợi ý dùng mạng nơ-ron như lọc cộng tác nơ-ron (neural collaborative filtering – NCF;
        He và cs., 2017), rồi xếp hạng các câu hỏi ứng viên theo xác suất này (Manouselis và
        cs., 2011; Pelánek, 2017). Tuy nhiên, câu hỏi có xác suất trả lời đúng cao nhất cũng
        chính là câu hỏi dễ nhất đối với người học đó. Lý thuyết vùng phát triển gần nhất (ZPD;
        Vygotsky, 1978) và lý thuyết dòng chảy (Flow; Csikszentmihalyi, 1990) cho rằng việc học
        hiệu quả nhất khi mức độ thử thách tương xứng với năng lực của người học: nhiệm vụ không
        nên dễ đến mức gây nhàm chán, cũng không nên khó đến mức gây nản lòng. Do đó, mục tiêu
        của bài toán dự đoán (độ chính xác) và mục tiêu sư phạm (độ khó phù hợp) là khác
        nhau.""",
    )
    m.p(
        """Trong thực tế còn hai khó khăn khác. Thứ nhất, người học mới chưa có lịch sử tương
        tác (bài toán khởi đầu lạnh – cold start; Schein và cs., 2002), nên không thể áp dụng
        các mô hình dự đoán dựa trên dữ liệu lịch sử. Thứ hai, ít được bàn đến hơn, là vấn đề
        đánh giá. Khi mức độ phù hợp sư phạm được tính từ chính dự đoán của mô hình đã chọn câu
        hỏi, phép đánh giá mang tính <i>tự tham chiếu</i> (self-referential) và không nhất thiết
        phản ánh độ khó thực tế mà người học gặp phải. Trong thực nghiệm của chúng tôi, một chỉ
        số tự tham chiếu xếp mô hình hồi quy logistic dựa trên mức thành thạo đứng đầu trong bốn mô hình dự đoán
        (0,93), trong khi đánh giá độc lập xếp mô hình này đứng cuối (0,29).""",
    )
    m.p(
        """Nghiên cứu này không đề xuất mô hình dự đoán mới. Đóng góp của nghiên cứu mang tính
        phương pháp luận: một khung phương pháp và một quy trình đánh giá cho bài toán lựa chọn
        câu hỏi có ràng buộc sư phạm. Nghiên cứu được tổ chức quanh bốn câu hỏi nghiên cứu
        (CH):""",
    )
    m.bullets(
        [
            """<b>CH1.</b> Khi được đánh giá độc lập với mô hình dự đoán, các câu hỏi được chọn
            bằng cách xếp hạng hướng độ chính xác phù hợp về mặt sư phạm đến mức nào?""",
            """<b>CH2.</b> Một tầng xếp hạng lại theo vùng ZPD/Flow, độc lập với mô hình, thu hẹp
            được bao nhiêu khoảng cách đến cận trên có thể đạt được, và hiệu chuẩn xác suất đóng
            vai trò gì?""",
            """<b>CH3.</b> Trong chẩn đoán khởi đầu lạnh, ràng buộc ZPD có đưa được độ khó của
            câu hỏi về mức mục tiêu mà không làm giảm độ chính xác ước lượng năng lực so với
            trắc nghiệm thích ứng trên máy tính (computerized adaptive testing – CAT) hay
            không?""",
            """<b>CH4.</b> Các kết quả trên nhạy cảm đến mức nào với cấu hình của khung phương
            pháp (trọng số sư phạm, vùng mục tiêu, ngưỡng dừng và cách chia dữ liệu)?""",
        ]
    )
    m.p("Để trả lời các câu hỏi này, bài báo có bốn đóng góp:")
    m.bullets(
        [
            """<b>(i) Khung phương pháp hai giai đoạn, độc lập với mô hình</b>, trong đó độ khó
            của câu hỏi được định nghĩa tương đối theo từng người học thông qua xác suất trả lời
            đúng. Giai đoạn khởi đầu lạnh chẩn đoán năng lực bằng mô hình Rasch và cập nhật Bayes
            dưới ràng buộc ZPD; giai đoạn có dữ liệu lịch sử bổ sung một tầng xếp hạng lại theo
            vùng ZPD/Flow trên một mô hình dự đoán bất kỳ (Mục 3).""",
            """<b>(ii) Quy trình đánh giá độc lập với mô hình được đánh giá</b>, gồm một mô hình
            tham chiếu (oracle) chỉ dùng để đánh giá, tỉ lệ trả lời đúng thực tế không phụ thuộc
            mô hình, cận trên top-k cùng mức cải thiện chuẩn hóa, và các kiểm định ghép cặp với
            đơn vị phân tích là học sinh (Mục 4).""",
            """<b>(iii) Bằng chứng có kiểm định thống kê</b> trả lời CH1–CH3 cho năm mô hình dự
            đoán và bốn phương pháp đối chứng ở giai đoạn khởi đầu lạnh, trong đó có phương pháp
            chọn câu theo mục tiêu dựa trên Elo, được lặp lại trên một bộ dữ liệu công khai thứ
            hai (Mục 5).""",
            """<b>(iv) Hướng dẫn cấu hình</b> rút ra từ các phân tích độ nhạy (CH4; Mục 5.4 và
            Mục 6).""",
        ]
    )
    m.p(
        """Phần còn lại của bài báo được tổ chức như sau. Mục 2 tổng quan các nghiên cứu liên
        quan. Mục 3 trình bày khung phương pháp. Mục 4 mô tả dữ liệu, phương pháp đối chứng,
        chỉ số đánh giá và phân tích thống kê. Mục 5 trình bày kết quả, Mục 6 thảo luận ý nghĩa
        và hạn chế, Mục 7 là kết luận.""",
    )


def related_work(m: Manuscript) -> None:
    m.h("2 Tổng quan nghiên cứu")
    m.h("2.1 Mô hình hóa người học và hệ gợi ý trong giáo dục", 2)
    m.p(
        """Dự đoán người học có trả lời đúng một câu hỏi hay không là nhiệm vụ trung tâm của mô
        hình hóa người học (learner modelling) (Pelánek, 2017). Trong IRT, mô hình Rasch (mô hình
        logistic một tham số – 1PL) biểu diễn xác suất này bằng hàm logistic của hiệu giữa năng
        lực người học và độ khó câu hỏi (Lord, 1980; Rasch, 1960). Truy vết tri thức ước lượng
        mức độ thành thạo kỹ năng theo thời gian, từ truy vết tri thức Bayes (Bayesian knowledge
        tracing – BKT; Corbett &amp; Anderson, 1994) đến các biến thể học sâu và dựa trên cơ chế
        chú ý (Ghosh và cs., 2020; Pandey &amp; Karypis, 2019; Piech và cs., 2015) và các cách
        tiếp cận phân rã (factorization) (Vie &amp; Kashima, 2019); hệ thống xếp hạng kiểu Elo
        là một lựa chọn gọn nhẹ (Pelánek, 2016). Các kỹ thuật của hệ gợi ý như NCF (He và cs.,
        2017) và cây tăng cường gradient (gradient boosting) như XGBoost (Chen &amp; Guestrin,
        2016) cũng đã được áp dụng cho dữ liệu tương tác người học – câu hỏi; Manouselis và cs.
        (2011) tổng quan các hệ gợi ý trong học tập có hỗ trợ của công nghệ. Các cách tiếp cận
        này tối ưu độ chính xác dự đoán; độ khó phù hợp không phải là mục tiêu tường minh.""",
    )
    m.h("2.2 ZPD, lý thuyết dòng chảy và sắp xếp trình tự dạy học", 2)
    m.p(
        """ZPD (Vygotsky, 1978) mô tả những nhiệm vụ người học chưa thể tự hoàn thành nhưng có
        thể hoàn thành khi được hỗ trợ phù hợp; lý thuyết dòng chảy (Csikszentmihalyi, 1990)
        nhấn mạnh sự cân bằng giữa mức độ thử thách và kỹ năng. Trong các môi trường học tập
        thích ứng dựa trên IRT, một cách thao tác hóa phổ biến là chọn những câu hỏi có xác suất
        trả lời đúng nằm trong một khoảng mục tiêu (Chen và cs., 2005; Wauters và cs., 2010).
        Các bằng chứng thực nghiệm ủng hộ một tỉ lệ thành công vừa phải, thay vì cao nhất hay
        thấp nhất. Trong một môi trường luyện tập toán thích ứng, tỉ lệ thành công đặt trước cao
        hơn khiến người học luyện tập nhiều hơn, và điều này gắn với mức tiến bộ lớn hơn (Jansen
        và cs., 2013); trong một hệ thống luyện tập thích ứng, câu hỏi dễ hơn có lợi cho mức độ
        tham gia ngắn hạn, còn câu hỏi khó hơn có lợi cho mức độ tham gia dài hạn và việc học
        (Papoušek và cs., 2016); một phân tích lý thuyết về học dựa trên gradient cho thấy việc
        học nhanh nhất khi tỉ lệ sai khoảng 15% (Wilson và cs., 2019). Bài toán sắp xếp trình tự dạy học (instructional sequencing) cũng đã được mô hình hóa
        như bài toán máy đánh bạc nhiều tay (multi-armed bandit) (Clement và cs., 2015) hoặc bài
        toán học tăng cường (Doroudi và cs., 2019). Chúng tôi sử dụng cách thao tác hóa theo
        khoảng mục tiêu, nhưng tách nó thành một thành phần độc lập với mô hình dự đoán và đánh
        giá bằng các chỉ số không phụ thuộc vào mô hình được đánh giá.""",
    )
    m.h("2.3 Trắc nghiệm thích ứng trên máy tính và khởi đầu lạnh", 2)
    m.p(
        """CAT chọn câu hỏi có lượng thông tin Fisher lớn nhất tại ước lượng năng lực hiện tại,
        nhằm ước lượng năng lực với ít câu hỏi nhất (van der Linden &amp; Glas, 2010; Wainer,
        2000). Theo mô hình Rasch, lượng thông tin đạt cực đại khi xác suất trả lời đúng bằng
        0,5, thấp hơn đáng kể so với tỉ lệ thành công được khuyến nghị khi luyện tập. Điều này
        hàm ý khả năng tồn tại sự đánh đổi giữa độ chính xác đo lường và độ khó phù hợp; chúng
        tôi định lượng sự đánh đổi này ở Mục 5.3–5.4. Bài toán khởi đầu lạnh trong hệ gợi ý nói
        chung được phân tích bởi Schein và cs. (2002).""",
    )
    m.h("2.4 Hiệu chuẩn xác suất", 2)
    m.p(
        """Một mô hình có thể có khả năng phân biệt tốt (AUC cao) trong khi xác suất dự đoán lệch
        có hệ thống so với tần suất quan sát. Các phương pháp hiệu chuẩn sau huấn luyện gồm hiệu
        chuẩn Platt (Platt scaling; Platt, 1999) và hồi quy đơn điệu (isotonic regression;
        Zadrozny &amp; Elkan, 2002); các so sánh thực nghiệm được trình bày trong Niculescu-Mizil
        và Caruana (2005) và Guo và cs. (2017). Sai số hiệu chuẩn kỳ vọng (expected calibration
        error – ECE; Naeini và cs., 2015) là thước đo tóm tắt được dùng rộng rãi. Hiệu chuẩn đặc
        biệt quan trọng trong nghiên cứu này vì bước xếp hạng lại theo ZPD sử dụng giá trị xác
        suất, chứ không chỉ thứ tự của các câu hỏi ứng viên.""",
    )


def framework(m: Manuscript, fig_dir: Path) -> None:
    m.h("3 Khung phương pháp đề xuất")
    m.p(
        f"""{m.fn('framework')} trình bày tổng quan khung phương pháp. Hai giai đoạn dùng chung
        một định nghĩa độ khó tương đối theo người học (Mục 3.1). Giai đoạn có dữ liệu lịch sử
        gồm mô hình dự đoán, bước hiệu chuẩn và tầng xếp hạng lại (Mục 3.2–3.3); giai đoạn khởi
        đầu lạnh gồm định cỡ câu hỏi, cập nhật năng lực, chọn câu hỏi và quy tắc dừng
        (Mục 3.4).""",
    )
    m.figure(
        "framework",
        fig_dir / "fig1_framework.png",
        """Tổng quan khung phương pháp đề xuất. Hai giai đoạn dùng chung định nghĩa độ khó dựa
        trên xác suất trả lời đúng. Các khối được tô đậm là thành phần sư phạm. Khối đánh giá
        độc lập (nét đứt) chỉ dùng để đánh giá, không tham gia vào việc chọn câu hỏi.""",
    )
    m.h("3.1 Phát biểu bài toán và độ khó tương đối theo người học", 2)
    m.p(
        f"""Gọi <i>u</i> là học sinh, <i>i</i> là câu hỏi và <i>y<sub>ui</sub></i> ∈ {{0, 1}} là
        kết quả trả lời đã chấm điểm. Mô hình dự đoán cho <i>p̂<sub>ui</sub></i> =
        P(<i>y<sub>ui</sub></i> = 1). Thay vì gán cho mỗi câu hỏi một độ khó cố định, chúng tôi
        định nghĩa độ khó tương đối theo người học thông qua <i>p<sub>ui</sub></i>. Với vùng mục
        tiêu [<i>l</i>; <i>h</i>] và xác suất mục tiêu <i>p</i>* ∈ [<i>l</i>; <i>h</i>], câu hỏi
        <i>i</i> là <i>quá dễ</i> đối với học sinh <i>u</i> nếu <i>p<sub>ui</sub></i> &gt;
        <i>h</i>, <i>quá khó</i> nếu <i>p<sub>ui</sub></i> &lt; <i>l</i>, và <i>thuộc vùng</i>
        trong trường hợp còn lại. Chúng tôi dùng vùng ZPD [0,55; 0,75] với <i>p</i>* = 0,65 và
        vùng Flow [0,45; 0,75] với <i>p</i>* = 0,60. Các giá trị này nằm giữa xác suất 0,5
        mà CAT nhắm tới và các tỉ lệ thành công cao hơn được khuyến nghị cho luyện tập (Mục
        2.2); vì bằng chứng hiện có không xác định một giá trị tối ưu duy nhất, vùng mục tiêu
        được xem là một tham số thiết kế và ảnh hưởng của nó được phân tích ở Mục 5.4. Nhiệm vụ là chọn <i>k</i> câu hỏi cho mỗi
        học sinh (mặc định <i>k</i> = 2) sao cho các câu hỏi này thuộc vùng mục tiêu.
        {m.tn('notation')} tóm tắt các ký hiệu.""",
    )
    m.table(
        "notation",
        "Ký hiệu.",
        ["Ký hiệu", "Ý nghĩa"],
        [
            ["<i>u</i>, <i>i</i>", "Học sinh, câu hỏi"],
            [
                "<i>y<sub>ui</sub></i>",
                "Kết quả trả lời của học sinh <i>u</i> với câu hỏi <i>i</i> (1 = đúng)",
            ],
            [
                "<i>p̂<sub>ui</sub></i>, <i>p̃<sub>ui</sub></i>",
                "Xác suất trả lời đúng dự đoán, trước và sau hiệu chuẩn",
            ],
            ["[<i>l</i>; <i>h</i>], <i>p</i>*", "Vùng mục tiêu và xác suất mục tiêu"],
            ["<i>s</i>(<i>p</i>)", "Điểm phù hợp với vùng, công thức (2a)–(2b)"],
            ["<i>w</i>", "Trọng số sư phạm của tầng xếp hạng lại, công thức (3)"],
            [
                "<i>θ<sub>u</sub></i>, <i>β<sub>i</sub></i>",
                "Năng lực và độ khó câu hỏi theo mô hình Rasch",
            ],
            [
                "<i>p̄<sub>i</sub></i>, <i>Ī<sub>i</sub></i>",
                "Kỳ vọng hậu nghiệm của xác suất trả lời đúng và của lượng thông tin Fisher, "
                "công thức (4)",
            ],
            ["<i>k</i>", "Số câu hỏi được đề xuất cho mỗi học sinh"],
            [
                "<i>R</i>, <i>C</i>, <i>G</i>",
                "Tỉ lệ thuộc vùng, cận trên, mức cải thiện chuẩn hóa, công thức (5)",
            ],
        ],
        [3.4, 13.2],
        left_cols=2,
    )
    _framework_methods(m)


def _framework_methods(m: Manuscript) -> None:
    m.h("3.2 Mô hình dự đoán và hiệu chuẩn xác suất", 2)
    m.p(
        """Khung phương pháp chấp nhận mọi mô hình cho đầu ra <i>p̂<sub>ui</sub></i>. Vì tầng xếp
        hạng lại sử dụng giá trị xác suất, chúng tôi bổ sung bước hiệu chuẩn Platt (Platt, 1999)
        với các tham số <i>a</i> và <i>b</i> được ước lượng trên tập xác thực:""",
    )
    m.eq(
        "<i>p̃<sub>ui</sub></i> = σ(<i>a</i> · logit(<i>p̂<sub>ui</sub></i>) + <i>b</i>),",
        1,
        "",
    )
    m.p(
        """trong đó σ là hàm logistic. Do phép biến đổi này đồng biến chặt (với <i>a</i> &gt; 0),
        thứ tự xếp hạng của mô hình gốc, và do đó AUC, được bảo toàn.""",
    )
    m.h("3.3 Xếp hạng lại theo vùng ZPD/Flow", 2)
    m.p(
        """Mỗi câu hỏi ứng viên nhận một điểm phù hợp với vùng <i>s</i>(<i>p</i>) ∈ [0; 1], là
        hàm tuyến tính từng khúc của xác suất: bằng 1 tại <i>p</i>*, giảm tuyến tính về <i>m</i>
        tại biên của vùng, và tiếp tục giảm về 0 trong một biên dung sai <i>τ</i> bên ngoài
        vùng:""",
    )
    m.eq(
        """<i>s</i>(<i>p</i>) = 1 − (1 − <i>m</i>) · |<i>p</i> − <i>p</i>*| / <i>d</i>(<i>p</i>),
        &nbsp; nếu <i>l</i> ≤ <i>p</i> ≤ <i>h</i>,""",
        "2a",
        "",
    )
    m.eq(
        """<i>s</i>(<i>p</i>) = <i>m</i> · max(0, 1 − dist(<i>p</i>, [<i>l</i>; <i>h</i>]) /
        <i>τ</i>), &nbsp; trong trường hợp còn lại,""",
        "2b",
        "",
    )
    m.p(
        """trong đó <i>d</i>(<i>p</i>) = <i>p</i>* − <i>l</i> nếu <i>p</i> ≤ <i>p</i>* và bằng
        <i>h</i> − <i>p</i>* trong trường hợp ngược lại; dist(<i>p</i>, [<i>l</i>; <i>h</i>]) là
        khoảng cách từ <i>p</i> đến vùng; <i>m</i> = 0,7 và <i>τ</i> = 0,25. Điểm xếp hạng cuối
        cùng là tổ hợp lồi của xác suất dự đoán và điểm phù hợp với vùng, với trọng số sư phạm
        <i>w</i> ∈ [0; 1]:""",
    )
    m.eq(
        """score<sub><i>ui</i></sub> = (1 − <i>w</i>) · <i>p̃<sub>ui</sub></i> + <i>w</i> ·
        <i>s</i>(<i>p̃<sub>ui</sub></i>),""",
        3,
        "",
    )
    m.p(
        """và <i>k</i> câu hỏi có điểm cao nhất được đề xuất. Khi <i>w</i> = 0, phương pháp trở về
        cách xếp hạng hướng độ chính xác (xếp hạng thuần dự đoán, ML-only); giá trị mặc định là
        <i>w</i> = 0,6 với vùng ZPD và <i>w</i> = 0,5 với vùng Flow.""",
    )
    m.h("3.4 Chẩn đoán năng lực khi khởi đầu lạnh", 2)
    m.p(
        """<b>Định cỡ câu hỏi.</b> Trên một nhóm học sinh dùng để định cỡ (item calibration), độ
        khó Rasch của câu hỏi <i>i</i> được ước lượng từ tỉ lệ trả lời đúng đã làm trơn:
        <i>β<sub>i</sub></i> = −logit((<i>c<sub>i</sub></i> + <i>α</i>) / (<i>n<sub>i</sub></i> +
        2<i>α</i>)), trong đó <i>c<sub>i</sub></i> và <i>n<sub>i</sub></i> là số lượt trả lời
        đúng và tổng số lượt trả lời, <i>α</i> = 2; giá trị được giới hạn trong [−6; 6].""",
    )
    m.p(
        """<b>Cập nhật năng lực.</b> Năng lực <i>θ</i> của học sinh mới có phân phối tiên nghiệm
        N(0, 1), được rời rạc hóa trên lưới 81 điểm trong [−4; 4]. Sau mỗi câu trả lời, phân phối
        hậu nghiệm được cập nhật bằng hàm hợp lý Rasch P(<i>y</i> = 1 | <i>θ</i>) = σ(<i>θ</i> −
        <i>β<sub>i</sub></i>), và năng lực được ước lượng bằng kỳ vọng hậu nghiệm (expected a
        posteriori – EAP).""",
    )
    m.p(
        """<b>Chọn câu hỏi.</b> Với phân phối hậu nghiệm hiện tại <i>π</i>(<i>θ</i>), mỗi câu hỏi
        chưa dùng có kỳ vọng hậu nghiệm của xác suất trả lời đúng <i>p̄<sub>i</sub></i> =
        Σ<sub><i>θ</i></sub> <i>π</i>(<i>θ</i>) σ(<i>θ</i> − <i>β<sub>i</sub></i>) và kỳ vọng
        lượng thông tin Fisher <i>Ī<sub>i</sub></i> = Σ<sub><i>θ</i></sub> <i>π</i>(<i>θ</i>)
        σ(<i>θ</i> − <i>β<sub>i</sub></i>)[1 − σ(<i>θ</i> − <i>β<sub>i</sub></i>)]. Điểm lựa chọn
        của câu hỏi <i>i</i> là""",
    )
    m.eq(
        """<i>S<sub>i</sub></i> = <i>Ī<sub>i</sub></i> − <i>λ</i> · <i>D<sub>i</sub></i> +
        <i>w<sub>z</sub></i> · max(0, 1 − |<i>p̄<sub>i</sub></i> − <i>p</i>*| /
        <i>τ<sub>z</sub></i>),""",
        4,
        "",
    )
    m.p(
        """trong đó <i>D<sub>i</sub></i> phạt việc lặp lại chủ đề và nhóm nội dung của ba câu hỏi
        được dùng gần nhất (trọng số 0,5 cho mỗi yếu tố) và <i>λ</i> = 0,3. Số hạng cuối, với
        <i>w<sub>z</sub></i> = 1 và <i>τ<sub>z</sub></i> = 0,25, được dùng ở <i>chế độ trọng
        số</i>. Ở <i>chế độ lọc</i>, số hạng này được thay bằng việc giới hạn tập ứng viên vào
        những câu hỏi có <i>p̄<sub>i</sub></i> thuộc vùng mục tiêu, nếu tồn tại ít nhất một câu
        hỏi như vậy. Khi bỏ ràng buộc ZPD và đặt <i>λ</i> = 0, ta thu được CAT cổ điển theo
        nguyên tắc thông tin cực đại.""",
    )
    m.p(
        """<b>Quy tắc dừng.</b> Quá trình chẩn đoán dừng khi phương sai hậu nghiệm của <i>θ</i>
        nhỏ hơn một ngưỡng (sau ít nhất ba câu hỏi) hoặc khi đạt độ dài tối đa của bài kiểm tra
        (mặc định 10 câu).""",
    )


def design(m: Manuscript) -> None:
    m.h("4 Thiết kế thực nghiệm")
    m.h("4.1 Dữ liệu", 2)
    m.p(
        f"""Bộ dữ liệu gồm kết quả trả lời đã chấm điểm của 3&nbsp;850 học sinh với cùng 30 câu
        hỏi toán, không có giá trị khuyết. Tỉ lệ trả lời đúng chung là 0,590; tỉ lệ trả lời đúng
        của từng câu hỏi dao động từ 0,12 đến 0,94. Mỗi câu hỏi được gắn một chủ đề (số học:
        15 câu; hình học: 8; thống kê: 7), một cấp độ (M1: 12; M2: 13; M3: 5) và một hoặc nhiều
        nhãn phân loại (A–E). [Mô tả nguồn dữ liệu, đối tượng, bối cảnh kiểm tra và phê duyệt
        đạo đức nghiên cứu.] Vì ma trận trả lời đầy đủ, mọi câu hỏi được đề xuất đều có câu trả
        lời quan sát được, cho phép đánh giá ngoại tuyến (offline evaluation) mà không cần giả
        định về các cặp học sinh – câu hỏi không quan sát được. {m.tn('setup')} tóm tắt thiết
        lập thực nghiệm.""",
    )
    m.p(
        """<b>Bộ dữ liệu thứ hai.</b> Để kiểm tra khả năng tổng quát hóa, toàn bộ thực nghiệm
        được lặp lại trên dữ liệu của kỳ thi Examination for the Certificate of Proficiency in
        English (ECPE), một bộ dữ liệu công khai được dùng rộng rãi trong nghiên cứu đo lường
        (Templin &amp; Bradshaw, 2014; Templin &amp; Hoffman, 2013), phân phối kèm gói R
        <i>edmdata</i> theo giấy phép MIT. Bộ dữ liệu gồm kết quả đã chấm điểm của 2&nbsp;922
        thí sinh với 28 câu hỏi ngữ pháp tiếng Anh, không có giá trị khuyết (tỉ lệ trả lời đúng
        chung 0,715), cùng một ma trận Q do chuyên gia xác định với ba kỹ năng (quy tắc hình
        thái – cú pháp, quy tắc liên kết và quy tắc từ vựng), được dùng làm nhãn phân loại; tổ
        hợp kỹ năng được dùng làm chủ đề. Với 28 câu hỏi, cách chia theo từng học sinh là
        14/5/9, nên mỗi học sinh vẫn có 9 câu hỏi ứng viên như ở bộ dữ liệu chính (Phụ lục
        B).""",
    )
    m.h("4.2 Thiết lập thực nghiệm", 2)
    m.table(
        "setup",
        "Thiết lập thực nghiệm.",
        ["Thành phần", "Thiết lập"],
        [
            [
                "Chia dữ liệu (giai đoạn có dữ liệu lịch sử)",
                """Chia 30 câu hỏi của mỗi học sinh theo tỉ lệ 50/20/30: 15 câu để huấn luyện,
                6 câu để xác thực và 9 câu để kiểm tra; đề xuất 2 câu trong 9 câu kiểm tra.
                Phân tích độ nhạy với tỉ lệ 70/20/10 (21/5/4 câu sau khi làm tròn).""",
            ],
            [
                "Mô hình dự đoán",
                """Rasch 1PL (ước lượng đồng thời <i>θ</i> và <i>β</i> theo cực đại hậu nghiệm –
                MAP); XGBoost (đặc trưng: tỉ lệ trả lời đúng đã làm trơn của học sinh và câu hỏi,
                chủ đề, cấp độ, nhãn phân loại); Mastery-LR (mức thành thạo theo nhãn phân loại, làm trơn
                Beta, kết hợp trong hồi quy logistic); NCF (vectơ nhúng 16 chiều cho học sinh và
                câu hỏi, mạng perceptron nhiều tầng với các tầng ẩn 64 và 32 nơ-ron); Elo (Pelánek,
                2016; năng lực và độ khó được cập nhật sau mỗi câu trả lời huấn luyện với bước
                <i>K</i>(<i>n</i>) = <i>a</i>/(1 + <i>bn</i>), các câu trả lời được xử lý theo một
                thứ tự ngẫu nhiên cố định vì dữ liệu không có mốc thời gian).""",
            ],
            [
                "Tối ưu siêu tham số",
                "Optuna (Akiba và cs., 2019), 40 lượt thử cho mỗi mô hình, cực tiểu hóa log "
                "loss trên tập xác thực.",
            ],
            [
                "Hiệu chuẩn",
                "Không hiệu chuẩn; hiệu chuẩn Platt; hồi quy đơn điệu. Ước lượng trên tập xác "
                "thực.",
            ],
            [
                "Xếp hạng lại",
                "ZPD [0,55; 0,75], <i>p</i>* = 0,65, <i>w</i> = 0,6; Flow [0,45; 0,75], "
                "<i>p</i>* = 0,60, <i>w</i> = 0,5.",
            ],
            [
                "Khởi đầu lạnh",
                "80% học sinh để định cỡ câu hỏi, 20% (770 học sinh) để đánh giá; tối đa 10 "
                "câu.",
            ],
            [
                "Mô hình tham chiếu (oracle)",
                "Rasch 1PL ước lượng trên toàn bộ 3&nbsp;850 × 30 câu trả lời; chỉ dùng để đánh "
                "giá.",
            ],
            [
                "Số lần lặp",
                "Năm hạt giống ngẫu nhiên của lần lặp (12–16), quyết định cách chia dữ liệu; "
                "hạt giống của mô hình và của quá trình tìm siêu tham số được cố định (Bảng B1; "
                "biến thiên theo hạt giống mô hình ở Mục 5.7). Kết quả được báo cáo dưới dạng "
                "trung bình ± độ lệch chuẩn.",
            ],
        ],
        [3.8, 12.8],
    )
    m.p(
        """Mastery-LR (hồi quy logistic dựa trên mức thành thạo – mastery-based logistic
        regression) là một mô hình đơn giản có chủ đích, lấy cảm
        hứng từ truy vết tri thức: mức thành thạo theo từng nhãn phân loại được ước lượng từ các
        câu trả lời trong tập huấn luyện và được kết hợp với độ khó câu hỏi trong một mô hình
        hồi quy logistic. Đây không phải là mô hình truy vết tri thức Bayes hay truy vết tri thức
        sâu, và các kết luận về Mastery-LR chỉ áp dụng cho đặc tả này.""",
    )
    _baselines_metrics(m)


def _baselines_metrics(m: Manuscript) -> None:
    m.h("4.3 Phương pháp đối chứng", 2)
    m.p(
        """Khung phương pháp được so sánh với các chiến lược đã được sử dụng trong các nghiên
        cứu trước ở mỗi giai đoạn, và với một cận trên lý thuyết:""",
    )
    m.bullets(
        [
            """<b>Giai đoạn có dữ liệu lịch sử:</b> (a) <i>xếp hạng thuần dự đoán</i>, đề xuất
            các câu hỏi có xác suất trả lời đúng dự đoán cao nhất – chiến lược chuẩn của hệ gợi
            ý; (b) <i>chọn ngẫu nhiên</i>, tính bằng kỳ vọng trên các cách chọn ngẫu nhiên 2 câu
            hỏi; (c) bốn mô hình dự đoán đại diện cho các họ IRT, truy vết tri thức, tăng cường
            gradient và học sâu, được tối ưu với cùng ngân sách; (d) các biến thể không hiệu
            chuẩn và hiệu chuẩn bằng hồi quy đơn điệu; (e) <i>chọn câu theo mục tiêu dựa trên
            Elo</i>, cách làm của các hệ thống luyện tập thích ứng dùng Elo, xếp hạng câu hỏi theo
            mức độ gần <i>p</i>* của xác suất dự đoán Elo chưa hiệu chuẩn (tương đương xếp hạng
            lại ZPD trên dự đoán của Elo với <i>w</i> = 1).""",
            """<b>Giai đoạn khởi đầu lạnh:</b> (a) <i>chọn ngẫu nhiên</i>; (b) <i>bộ câu hỏi cố
            định</i>, trong đó mọi học sinh nhận cùng một dãy câu hỏi được sắp theo lượng thông
            tin kỳ vọng dưới phân phối tiên nghiệm; (c) <i>CAT</i> theo nguyên tắc thông tin
            Fisher cực đại (van der Linden &amp; Glas, 2010); (d) <i>chọn câu theo mục tiêu
            dựa trên Elo</i>: năng lực của học sinh bắt đầu từ 0, được cập nhật bằng Elo sau mỗi
            câu trả lời với độ khó câu hỏi đã định cỡ, và câu hỏi có xác suất trả lời đúng dự đoán
            gần <i>p</i>* nhất được hỏi tiếp; <i>K</i>(<i>n</i>) được chọn bằng tìm kiếm lưới trên
            nhóm học sinh định cỡ.""",
            """<b>Cận trên:</b> tỉ lệ thuộc vùng cao nhất mà một cách chọn top-2 lý tưởng có thể
            đạt được trên tập câu hỏi ứng viên, xác định theo mô hình tham chiếu.""",
        ]
    )
    m.h("4.4 Chỉ số đánh giá", 2)
    m.p(
        """<b>Dự đoán và hiệu chuẩn.</b> AUC, log loss, điểm Brier và ECE với 10 khoảng chia đều:
        ECE = Σ<sub><i>b</i></sub> (<i>n<sub>b</sub></i> / <i>N</i>) · |<i>p̄<sub>b</sub></i> −
        <i>ȳ<sub>b</sub></i>|, trong đó <i>n<sub>b</sub></i>, <i>p̄<sub>b</sub></i> và
        <i>ȳ<sub>b</sub></i> lần lượt là số dự đoán, giá trị dự đoán trung bình và tỉ lệ trả lời
        đúng quan sát trong khoảng <i>b</i>, và <i>N</i> là tổng số dự đoán.""",
    )
    m.p(
        """<b>Mức độ phù hợp sư phạm.</b> Để tránh đánh giá tự tham chiếu, một mô hình Rasch tham
        chiếu (oracle) được ước lượng trên toàn bộ câu trả lời và chỉ dùng để đánh giá; không
        phương pháp nào dùng mô hình này để chọn câu hỏi. Với mỗi câu hỏi được đề xuất, mô hình
        tham chiếu cho <i>p</i><super>ref</super><sub><i>ui</i></sub> = σ(<i>θ<sub>u</sub></i> −
        <i>β<sub>i</sub></i>). <i>Tỉ lệ thuộc vùng</i> <i>R</i> là tỉ lệ câu hỏi được đề xuất có
        <i>p</i><super>ref</super> ∈ [<i>l</i>; <i>h</i>]; tỉ lệ quá dễ và quá khó được định
        nghĩa tương tự. <i>Tỉ lệ trả lời đúng thực tế</i> (realized accuracy) là tỉ lệ câu trả
        lời đúng quan sát được trên các câu hỏi được đề xuất; chỉ số này không phụ thuộc vào bất
        kỳ mô hình nào và có giá trị lý tưởng bằng <i>p</i>*. Mọi phương pháp đều được đánh giá
        theo cùng một vùng.""",
    )
    m.p(
        """<b>Cận trên và mức cải thiện chuẩn hóa.</b> Gọi <i>n<sub>u</sub></i> là số câu hỏi ứng
        viên của học sinh <i>u</i> và <i>n</i><super>in</super><sub><i>u</i></sub> là số ứng viên
        thuộc vùng theo mô hình tham chiếu. Cận trên <i>C</i> và mức cải thiện chuẩn hóa
        <i>G</i> của một phương pháp có tỉ lệ thuộc vùng <i>R</i> là""",
    )
    m.eq(
        """<i>C</i> = Σ<sub><i>u</i></sub> min(<i>k</i>, <i>n</i><super>in</super><sub><i>u</i></sub>)
        / Σ<sub><i>u</i></sub> min(<i>k</i>, <i>n<sub>u</sub></i>), &nbsp;&nbsp; <i>G</i> = (<i>R</i>
        − <i>R</i><sub>rand</sub>) / (<i>C</i> − <i>R</i><sub>rand</sub>),""",
        5,
        "",
    )
    m.p(
        """trong đó <i>R</i><sub>rand</sub> là tỉ lệ thuộc vùng kỳ vọng khi chọn ngẫu nhiên.
        <i>G</i> = 0 tương ứng với chọn ngẫu nhiên và <i>G</i> = 1 tương ứng với cận trên, cho
        phép so sánh kết quả giữa các thiết lập có tập ứng viên khác nhau.""",
    )
    m.p(
        """<b>Chỉ số ở giai đoạn khởi đầu lạnh.</b> Căn bậc hai sai số bình phương trung bình
        (RMSE) và độ chệch của ước lượng năng lực so với năng lực tham chiếu
        <i>θ</i><super>ref</super> – ước lượng EAP từ toàn bộ 30 câu trả lời của học sinh với
        cùng phân phối tiên nghiệm và tham số câu hỏi; độ dài trung bình của bài kiểm tra; tỉ lệ
        thuộc vùng và tỉ lệ trả lời đúng thực tế của các câu hỏi đã dùng.""",
    )
    m.h("4.5 Phân tích thống kê", 2)
    m.p(
        """Đơn vị phân tích là học sinh. Với mỗi cặp phương pháp A và B, đại lượng cần ước lượng
        là hiệu trung bình A − B, lấy trung bình qua các lần lặp. Khoảng tin cậy 95% được xác
        định bằng bootstrap theo cụm (cluster bootstrap) trên học sinh với 2&nbsp;000 mẫu lặp lại
        (Efron &amp; Tibshirani, 1993); ở giai đoạn có dữ liệu lịch sử, mỗi học sinh xuất hiện
        trong cả năm lần lặp, nên mỗi mẫu bootstrap dùng cùng một tập học sinh cho mọi lần lặp.
        Giá trị p được tính bằng kiểm định hạng có dấu Wilcoxon trên hiệu theo từng học sinh
        (Wilcoxon, 1945), hoặc bằng bootstrap đối với AUC và RMSE, và được hiệu chỉnh đa so sánh
        theo thủ tục Holm (1979) trên toàn bộ 66 phép so sánh. Hệ quả của việc dùng chỉ số tự
        tham chiếu thay cho chỉ số độc lập được phân tích ở Mục 5.5.""",
    )

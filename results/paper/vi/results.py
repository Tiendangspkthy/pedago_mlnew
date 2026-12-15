"""Mục 5 (kết quả) của bản thảo tiếng Việt. Mọi bảng được đọc từ các tệp CSV kết quả;
khóa tra cứu trong stats.csv giữ nguyên tiếng Anh."""

import importlib
from pathlib import Path

# en/ is loaded with importlib so seed-isort-config does not add it to .isort.cfg
_c = importlib.import_module("en.common")
Manuscript, Results, ci, mpm = _c.Manuscript, _c.Results, _c.ci, _c.mpm
num, pm, pval, sgn = _c.num, _c.pm, _c.pval, _c.sgn

MODELS = {
    "rasch": "Rasch 1PL",
    "xgb": "XGBoost",
    "knowledge_tracing": "Mastery-LR",
    "ncf": "NCF",
}
POLICIES = {
    "random": "Ngẫu nhiên",
    "fixed": "Bộ câu hỏi cố định",
    "cat": "CAT",
    "weighted": "ZPD – chế độ trọng số",
    "filter": "ZPD – chế độ lọc",
}
STATS_POLICY = {"weighted": "ZPD weighted", "filter": "ZPD filter"}
KT = "knowledge_tracing"


def prediction(m: Manuscript, d: Results, fig_dir: Path) -> None:
    m.h("5 Kết quả")
    m.h("5.1 Khả năng dự đoán và hiệu chuẩn", 2)
    rows = []
    for k, name in MODELS.items():
        auc = d.s5v(k, "none", "test_ml_auc")
        brier = d.s5v(k, "platt", "test_cal_brier")
        rows.append(
            [
                name,
                pm(auc["mean"], auc["std"]),
                f"{num(d.s5v(k, 'none', 'test_ml_log_loss')['mean'])} → "
                f"{num(d.s5v(k, 'platt', 'test_ml_log_loss')['mean'])}",
                num(d.s5v(k, "none", "test_cal_ece")["mean"]),
                num(d.s5v(k, "platt", "test_cal_ece")["mean"]),
                num(d.s5v(k, "isotonic", "test_cal_ece")["mean"]),
                pm(brier["mean"], brier["std"]),
            ]
        )
    m.table(
        "pred",
        """Khả năng dự đoán và mức độ hiệu chuẩn trên tập kiểm tra (chia 50/20/30, năm lần
        lặp). Mọi mô hình được tối ưu với 40 lượt thử theo log loss trên tập xác thực.""",
        [
            "Mô hình",
            "AUC",
            "Log loss (chưa hiệu chuẩn → Platt)",
            "ECE (chưa hiệu chuẩn)",
            "ECE (Platt)",
            "ECE (hồi quy đơn điệu)",
            "Điểm Brier (Platt)",
        ],
        rows,
        [2.0, 2.4, 3.2, 2.2, 1.9, 2.2, 2.7],
    )
    v = d.s5v
    exp = d.max_auc_change()
    m.p(
        f"""{m.tn('pred')} cho thấy bốn mô hình dự đoán có khả năng phân biệt tương đương, với
        AUC từ {num(v(KT, 'none', 'test_ml_auc')['mean'])} (Mastery-LR) đến
        {num(v('ncf', 'none', 'test_ml_auc')['mean'])} (NCF); các khác biệt có ý nghĩa thống kê
        nhưng nhỏ (0,006–0,020; {m.tn('stats')}). Các mô hình khác nhau chủ yếu ở mức độ hiệu
        chuẩn. Mastery-LR có ECE bằng {num(v(KT, 'none', 'test_cal_ece')['mean'])} với đường cong độ tin
        cậy dạng chữ S, cho thấy xác suất dự đoán bị co về phía giữa ({m.fn('reliability')});
        trong khi đó Rasch và NCF vốn đã được hiệu chuẩn tốt. Hiệu chuẩn Platt giảm ECE của Mastery-LR
        xuống {num(v(KT, 'platt', 'test_cal_ece')['mean'])} và log loss từ
        {num(v(KT, 'none', 'test_ml_log_loss')['mean'])} xuống
        {num(v(KT, 'platt', 'test_ml_log_loss')['mean'])} mà không làm thay đổi AUC (thay đổi
        tuyệt đối lớn nhất qua 20 lần chạy: {num(exp * 1e9, 1)} × 10<super>−9</super>), đúng
        như kỳ vọng đối với một phép biến đổi bảo toàn thứ tự.""",
    )
    m.figure(
        "reliability",
        fig_dir / "vi_hinh2_do_tin_cay.png",
        """Biểu đồ độ tin cậy (reliability diagram) trên tập kiểm tra, gộp năm lần lặp. Trục
        hoành là xác suất dự đoán trung bình trong mỗi khoảng, trục tung là tỉ lệ trả lời đúng
        quan sát; đường chéo biểu thị hiệu chuẩn hoàn hảo, dải màu xám là vùng ZPD. Hiệu chuẩn
        Platt loại bỏ dạng chữ S của mô hình Mastery-LR.""",
    )


def history(m: Manuscript, d: Results) -> None:
    m.h("5.2 Xếp hạng hướng độ chính xác và xếp hạng lại theo ZPD (CH1, CH2)", 2)
    rows = []
    for k, name in MODELS.items():
        sig = d.st(f"Platt vs uncalibrated, ZPD ({name})", "in_band")["p_holm"] < 0.05
        rows.append(
            [
                name,
                mpm(d.r50(k, "none", "ped_ml_oracle_in_band_rate")),
                mpm(d.r50(k, "none", "ped_random_oracle_in_band_rate")),
                mpm(d.r50(k, "none", "ped_zpd_oracle_in_band_rate")),
                mpm(d.r50(k, "platt", "ped_zpd_oracle_in_band_rate"))
                + ("†" if sig else ""),
                mpm(d.r50(k, "platt", "ped_flow_oracle_in_band_rate")),
                mpm(d.r50(k, "platt", "ped_zpd_normalized_gain")),
                mpm(d.r50(k, "platt", "ped_zpd_realized_accuracy")),
            ]
        )
    m.table(
        "hist",
        f"""Tỉ lệ thuộc vùng ZPD [0,55; 0,75] của hai câu hỏi được đề xuất, theo mô hình tham
        chiếu (chia 50/20/30, <i>w</i> = 0,6). Cận trên <i>C</i> = {mpm(d.ceiling('50/20/30'))}.
        † Khác biệt giữa hiệu chuẩn Platt và không hiệu chuẩn có ý nghĩa thống kê (kiểm định
        Wilcoxon, <i>p</i><sub>Holm</sub> &lt; 0,05). Xếp hạng lại theo ZPD khác biệt có ý nghĩa
        so với xếp hạng thuần dự đoán và chọn ngẫu nhiên ở cả bốn mô hình
        (<i>p</i><sub>Holm</sub> &lt; 0,001).""",
        [
            "Mô hình",
            "Thuần dự đoán",
            "Ngẫu nhiên",
            "ZPD (chưa hiệu chuẩn)",
            "ZPD (Platt)",
            "Flow (Platt)",
            "Mức cải thiện chuẩn hóa <i>G</i>, ZPD (Platt)",
            "Tỉ lệ đúng thực tế, ZPD (Platt)",
        ],
        rows,
        [1.55, 2.15, 2.15, 2.15, 2.25, 2.15, 2.1, 2.1],
    )
    ml_gain = d.r50("rasch", "none", "ped_ml_normalized_gain").mean()
    m.p(
        f"""<b>CH1: Xếp hạng hướng độ chính xác kém phù hợp hơn cả chọn ngẫu nhiên.</b> Khi chỉ
        xếp hạng theo xác suất dự đoán, chỉ 4,7–6,0% câu hỏi được đề xuất thuộc vùng ZPD, so với
        14,7% khi chọn ngẫu nhiên, và mức cải thiện chuẩn hóa mang giá trị âm ({num(ml_gain, 2)}
        với Rasch). Từ 92% đến 94% câu hỏi được đề xuất là quá dễ, và tỉ lệ trả lời đúng thực tế
        trên các câu hỏi này xấp xỉ 0,90 ({m.tn('hist')}; {m.tn('sens')}, dòng <i>w</i> = 0).""",
    )
    z = d.st("ZPD vs ML-only (Rasch 1PL, Platt)", "in_band")
    m.p(
        f"""<b>CH2: Xếp hạng lại thu hẹp phần lớn khoảng cách đến cận trên.</b> Với hiệu chuẩn
        Platt, xếp hạng lại theo ZPD nâng tỉ lệ thuộc vùng lên 0,375–0,481. Với Rasch, chênh lệch
        so với xếp hạng thuần dự đoán là {sgn(z['estimate'])} (khoảng tin cậy 95%: {ci(z)}).
        Mức cải thiện chuẩn hóa dao động từ 0,505 (Mastery-LR) đến 0,739 (Rasch), nghĩa là bước xếp hạng
        lại thu hẹp được 50–74% khoảng cách giữa chọn ngẫu nhiên và cận trên. Tỉ lệ trả lời đúng
        thực tế giảm từ khoảng 0,90 xuống 0,69–0,71, gần hơn nhiều với mục tiêu 0,65.""",
    )
    k_, x_, n_ = (
        d.st(f"Platt vs uncalibrated, ZPD ({name})", "in_band")
        for name in ("KT", "XGBoost", "NCF")
    )
    sd = [
        d.r50(KT, c, "ped_zpd_oracle_in_band_rate").std(ddof=1)
        for c in ("none", "platt")
    ]
    iso = d.s5v("rasch", "isotonic", "ped_zpd_oracle_in_band_rate")["mean"]
    platt = d.s5v("rasch", "platt", "ped_zpd_oracle_in_band_rate")["mean"]
    m.p(
        f"""<b>CH2: Hiệu chuẩn là điều kiện tiên quyết.</b> Hiệu chuẩn Platt cải thiện kết quả
        xếp hạng lại đối với các mô hình hiệu chuẩn kém: {sgn(k_['estimate'])} (khoảng tin cậy
        95%: {ci(k_)}) với Mastery-LR và {sgn(x_['estimate'])} với XGBoost, đồng thời giảm độ lệch chuẩn
        giữa các lần lặp của Mastery-LR khoảng mười lần (từ {num(sd[0])} xuống {num(sd[1])}). Với các mô
        hình đã hiệu chuẩn tốt, bước này không mang lại lợi ích: Rasch không thay đổi và NCF giảm
        nhẹ ({sgn(n_['estimate'])}). Hồi quy đơn điệu đạt ECE thấp nhất ({m.tn('pred')}) nhưng
        cho kết quả xếp hạng lại kém hơn hiệu chuẩn Platt (Rasch: {num(iso)} so với
        {num(platt)}). Hồi quy đơn điệu là hàm bậc thang: với Rasch (hạt giống 12), phương pháp
        này chỉ tạo ra 114 giá trị xác suất khác nhau trên 34&nbsp;650 cặp học sinh – câu hỏi,
        nên trung bình 21,7% số ứng viên của một học sinh có giá trị trùng nhau và thứ tự giữa
        chúng không mang thông tin. Do đó, ECE thấp là chưa đủ; ánh xạ hiệu chuẩn còn phải bảo
        toàn thứ tự một cách chặt chẽ.""",
    )
    r_n, r_k = (
        d.st(f"Rasch 1PL vs {o}, ZPD + Platt", "in_band") for o in ("NCF", "KT")
    )
    m.p(
        f"""<b>So sánh các mô hình dự đoán.</b> Rasch cho kết quả xếp hạng lại tốt nhất, cao hơn
        NCF {sgn(r_n['estimate'])} và cao hơn Mastery-LR {sgn(r_k['estimate'])} (<i>p</i><sub>Holm</sub>
        &lt; 0,001), dù NCF có AUC cao hơn. Như vậy, chất lượng xếp hạng lại phụ thuộc vào độ
        chính xác của giá trị xác suất trong khoảng 0,55–0,75 nhiều hơn là vào khả năng phân
        biệt tổng thể. Vì mô hình tham chiếu cũng là một mô hình Rasch, phép so sánh này có thể
        thiên lệch có lợi cho Rasch (Mục 6.5); tuy nhiên, tỉ lệ trả lời đúng thực tế – chỉ số
        không phụ thuộc mô hình – cho thấy cùng một xu hướng.""",
    )


def cold_start(m: Manuscript, d: Results, fig_dir: Path) -> None:
    m.h("5.3 Chẩn đoán khi khởi đầu lạnh (CH3)", 2)
    rows = []
    for p, name in POLICIES.items():

        def v(metric, p=p):
            r = d.cs(p, metric)
            return pm(r["mean"], r["std"])

        delta = ""
        if p in STATS_POLICY:
            r = d.st(f"{STATS_POLICY[p]} vs CAT", "theta_rmse")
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
    m.table(
        "cold",
        """Chẩn đoán khi khởi đầu lạnh với 10 câu hỏi (770 học sinh đánh giá mỗi lần lặp, năm
        lần lặp). Sai số được tính so với năng lực tham chiếu <i>θ</i><super>ref</super>. Cột
        cuối: chênh lệch RMSE so với CAT, kèm khoảng tin cậy 95% theo bootstrap theo cụm và giá
        trị p đã hiệu chỉnh Holm.""",
        [
            "Chiến lược",
            "RMSE của <i>θ</i>",
            "Độ chệch của <i>θ</i>",
            "Tỉ lệ thuộc vùng",
            "Tỉ lệ đúng thực tế (mục tiêu 0,65)",
            "ΔRMSE so với CAT",
        ],
        rows,
        [2.8, 2.3, 2.4, 2.3, 2.2, 4.6],
    )
    st = d.st
    cf, cr = st("CAT vs Fixed", "theta_rmse"), st("CAT vs Random", "theta_rmse")
    w_in, w_re = st("ZPD weighted vs CAT", "in_band"), st(
        "ZPD weighted vs CAT", "realized"
    )
    w_rm, f_rm = st("ZPD weighted vs CAT", "theta_rmse"), st(
        "ZPD filter vs CAT", "theta_rmse"
    )
    m.p(
        f"""{m.tn('cold')} cho thấy các chiến lược thích ứng ước lượng năng lực chính xác hơn
        các chiến lược không thích ứng (CAT so với bộ câu hỏi cố định: ΔRMSE =
        {sgn(cf['estimate'])}; so với chọn ngẫu nhiên: {sgn(cr['estimate'])}; cả hai
        <i>p</i><sub>Holm</sub> &lt; 0,05). Vì CAT chọn các câu hỏi có xác suất trả lời đúng gần
        0,5, học sinh chỉ trả lời đúng 49% số câu, và ước lượng năng lực có độ chệch âm
        (−0,089). Việc bổ sung ràng buộc ZPD thay đổi đáng kể độ khó của các câu hỏi được dùng:
        so với CAT, chế độ trọng số tăng tỉ lệ thuộc vùng thêm {sgn(w_in['estimate'])} và tỉ lệ
        trả lời đúng thực tế thêm {sgn(w_re['estimate'])}, đưa chỉ số này lên 0,655, sát mục tiêu
        0,65. Trên dữ liệu này, độ chính xác đo lường không giảm đáng kể: RMSE của chế độ trọng số
        không khác biệt có ý nghĩa so với CAT (<i>p</i><sub>Holm</sub> =
        {num(w_rm['p_holm'], 2)}), và chế độ lọc có RMSE thấp hơn CAT ({sgn(f_rm['estimate'])};
        <i>p</i><sub>Holm</sub> = {pval(f_rm['p_holm'])}). Độ chệch của cả hai chế độ ZPD đều gần
        bằng 0. Vì năng lực tham chiếu dùng chung câu trả lời với quá trình chẩn đoán, các giá
        trị RMSE này mang tính lạc quan; mô phỏng với năng lực thật đã biết (Mục 5.7) cho thấy
        ràng buộc ZPD làm giảm nhẹ độ chính xác, khoảng 2–3%.""",
    )
    c5 = d.curve[d.curve["n"] == 5].set_index("policy")["rmse_mean"]
    c20 = d.curve[d.curve["n"] == 20].set_index("policy")["rmse_mean"]
    m.p(
        f"""{m.fn('curve')} mở rộng phân tích đến 20 câu hỏi. Với bài kiểm tra ngắn, các chiến
        lược ZPD ước lượng <i>θ</i> chính xác hơn CAT (RMSE sau 5 câu: chế độ lọc
        {num(c5['filter'])}, chế độ trọng số {num(c5['weighted'])}, CAT {num(c5['cat'])}, bộ
        câu hỏi cố định {num(c5['fixed'])}, ngẫu nhiên {num(c5['random'])}). Các chiến lược thích
        ứng hội tụ sau khoảng 16 câu; ở 20 câu, CAT chính xác hơn một chút ({num(c20['cat'])} so
        với {num(c20['weighted'])}–{num(c20['filter'])}), khi cả ba chiến lược đã dùng hai phần
        ba ngân hàng câu hỏi.""",
    )
    m.figure(
        "curve",
        fig_dir / "vi_hinh3_rmse_khoi_dau_lanh.png",
        """RMSE của <i>θ</i> theo số câu hỏi đã trả lời (1–20), trung bình ± độ lệch chuẩn qua
        năm lần lặp, tính từ nhật ký từng bước của các lần chạy không áp dụng quy tắc dừng
        sớm.""",
        13.5,
    )
    s = d.stop
    w40 = s[
        (s["policy"] == "weighted")
        & (s["max_questions"] == 10)
        & (s["threshold"].round(2) == 0.40)
    ].iloc[0]
    fewer = 1 - w40["avg_questions_to_stop_mean"] / 10
    m.p(
        f"""<b>Quy tắc dừng.</b> Với ngân hàng câu hỏi này, phương sai hậu nghiệm sau <i>n</i>
        câu xấp xỉ 1/(1 + 0,2<i>n</i>), tức khoảng 0,33 sau 10 câu, nên ngưỡng mặc định 0,25 không
        bao giờ đạt được trong phạm vi 10 câu. Khảo sát theo các mức ngưỡng (Phụ lục A, Hình A1)
        cho thấy ngưỡng 0,35–0,40 mang lại sự cân bằng hợp lý: với chế độ trọng số và ngưỡng
        0,40, độ dài trung bình của bài kiểm tra là {num(w40['avg_questions_to_stop_mean'], 1)}
        câu (ngắn hơn {fewer * 100:.0f}%), với RMSE bằng {num(w40['theta_rmse_mean'])} (so với
        {num(d.cs('weighted', 'theta_rmse')['mean'])} khi dùng 10 câu), tỉ lệ thuộc vùng
        {num(w40['oracle_in_band_rate_mean'])} và tỉ lệ trả lời đúng thực tế
        {num(w40['realized_accuracy_mean'])}.""",
    )


def sensitivity_table(m: Manuscript, d: Results) -> None:
    rows = []
    s6 = d.s6
    for w in (0.0, 0.25, 0.30, 0.6, 1.0):

        def v6(metric, w=w):
            r = s6[
                (s6["calibration"] == "platt")
                & (s6["w"] == w)
                & (s6["model"] == "rasch")
                & (s6["metric"] == metric)
            ].iloc[0]
            return pm(r["mean"], r["std"])

        rows.append(
            [
                "Trọng số <i>w</i>",
                num(w, 2) + (" (mặc định)" if w == 0.6 else ""),
                v6("ped_zpd_oracle_in_band_rate"),
                v6("ped_zpd_realized_accuracy"),
                "",
                "",
            ]
        )
    bands = {
        "hard": "Khó: [0,45; 0,65], <i>p</i>* = 0,55",
        "narrow": "Hẹp: [0,60; 0,70], <i>p</i>* = 0,65",
        "default": "Mặc định: [0,55; 0,75], <i>p</i>* = 0,65",
        "wide": "Rộng: [0,50; 0,80], <i>p</i>* = 0,65",
        "easy": "Dễ: [0,65; 0,85], <i>p</i>* = 0,75",
    }
    s8 = d.s8
    for b, label in bands.items():
        h = s8[
            (s8["part"] == "history")
            & (s8["band"] == b)
            & (s8["calibration"] == "platt")
            & (s8["label"] == "rasch")
        ]
        c = s8[
            (s8["part"] == "cold_start")
            & (s8["band"] == b)
            & (s8["label"] == "weighted")
        ]
        rows.append(
            [
                "Vùng mục tiêu",
                label,
                mpm(h["ped_zpd_oracle_in_band_rate"]),
                mpm(h["ped_zpd_realized_accuracy"]),
                mpm(h["ped_zpd_normalized_gain"]),
                mpm(c["realized_accuracy"]),
            ]
        )
    for split, items in (("50/20/30", "15/6/9"), ("70/20/10", "21/5/4")):
        r = d.runs[
            (d.runs["split"] == split)
            & (d.runs["model"] == "rasch")
            & (d.runs["calibration"] == "platt")
        ]
        rows.append(
            [
                "Chia dữ liệu",
                f"{split} ({items} câu)",
                mpm(r["ped_zpd_oracle_in_band_rate"]),
                mpm(r["ped_zpd_realized_accuracy"]),
                f"{num(r['ped_zpd_normalized_gain'].mean())} (<i>C</i> = "
                f"{num(d.ceiling(split).mean())})",
                "",
            ]
        )
    m.table(
        "sens",
        """Phân tích độ nhạy. Giai đoạn có dữ liệu lịch sử: Rasch 1PL, hiệu chuẩn Platt, top-2.
        Giai đoạn khởi đầu lạnh: ZPD – chế độ trọng số, 10 câu. Kết quả của các mô hình khác
        được trình bày trong tài liệu bổ sung.""",
        [
            "Yếu tố",
            "Giá trị",
            "Tỉ lệ thuộc vùng (lịch sử)",
            "Tỉ lệ đúng thực tế (lịch sử)",
            "Mức cải thiện chuẩn hóa <i>G</i> (lịch sử)",
            "Tỉ lệ đúng thực tế (khởi đầu lạnh)",
        ],
        rows,
        [2.2, 4.6, 2.4, 2.4, 2.5, 2.5],
        left_cols=2,
    )


def sensitivity(m: Manuscript, d: Results, fig_dir: Path) -> None:
    m.h("5.4 Phân tích độ nhạy (CH4)", 2)
    m.p(
        f"""<b>Trọng số sư phạm <i>w</i>.</b> Tác dụng của bước xếp hạng lại chỉ xuất hiện sau
        một bước chuyển đột ngột giữa <i>w</i> = 0,25 và <i>w</i> = 0,30 ({m.tn('sens')},
        {m.fn('weight')}). Dưới ngưỡng này, thứ hạng trùng với xếp hạng thuần dự đoán; trên
        ngưỡng, tỉ lệ thuộc vùng tăng mạnh. Nguyên nhân là điểm phù hợp với vùng của một câu hỏi
        dễ không bằng 0 mà giảm dần trong biên dung sai <i>τ</i>, nên một câu hỏi dễ (<i>p</i> ≈
        0,95) vẫn có điểm cao hơn câu hỏi ở tâm vùng cho đến khi <i>w</i> đủ lớn. Trên ngưỡng
        chuyển, việc tăng <i>w</i> cải thiện đơn điệu cả tỉ lệ thuộc vùng lẫn mức độ sát mục
        tiêu; khi <i>w</i> = 1, tỉ lệ trả lời đúng thực tế của Rasch là 0,646, gần như trùng
        mục tiêu. Vì các chỉ số dự đoán không phụ thuộc vào <i>w</i>, việc tăng <i>w</i> không
        tạo ra sự đánh đổi nào trong đánh giá ngoại tuyến.""",
    )
    wi = {k: d.wtest(k, "in_band") for k in ("Rasch 1PL", "XGBoost", "KT", "NCF")}
    wr = {k: d.wtest(k, "realized") for k in wi}
    est_i = [r["estimate"] for r in wi.values()]
    est_r = [r["estimate"] for r in wr.values()]
    acc = [r["mean_w1"] for r in wr.values()]
    p_max = max(r["p_holm"] for r in [*wi.values(), *wr.values()])
    m.p(
        f"""So sánh ghép cặp <i>w</i> = 1 với giá trị mặc định <i>w</i> = 0,6 (hiệu chuẩn
        Platt; bootstrap theo cụm và kiểm định Wilcoxon như ở Mục 4.5; hiệu chỉnh Holm trên tám
        phép so sánh) khẳng định điều này với cả bốn mô hình dự đoán: tỉ lệ thuộc vùng tăng thêm
        {sgn(min(est_i))} đến {sgn(max(est_i))} (Rasch: {sgn(wi['Rasch 1PL']['estimate'])},
        khoảng tin cậy 95%: {ci(wi['Rasch 1PL'])}), và tỉ lệ trả lời đúng thực tế giảm
        {num(-max(est_r))}–{num(-min(est_r))}, xuống còn {num(min(acc))}–{num(max(acc))}
        (tất cả <i>p</i><sub>Holm</sub> {'&lt; 0,001' if p_max < 0.001 else '= ' + pval(p_max)}).
        Giá trị mặc định <i>w</i> = 0,6 được cố định trước khi tiến hành thực nghiệm và được giữ
        cho các kết quả chính để tránh tinh chỉnh trên dữ liệu kiểm tra; do đó các kết quả chính
        đánh giá thấp khả năng của tầng xếp hạng lại. Khi <i>w</i> = 1, điểm số chỉ phụ thuộc
        vào xác suất dự đoán thông qua điểm phù hợp với vùng, nên việc hiệu chuẩn càng quan
        trọng, và mô hình dự đoán vẫn cần thiết để xác định vị trí của từng câu hỏi so với
        vùng.""",
    )
    sensitivity_table(m, d)  # sau đoạn đầu: tránh tiêu đề mục bị tách khỏi nội dung
    m.figure(
        "weight",
        fig_dir / "vi_hinh4_trong_so_w.png",
        """Tỉ lệ thuộc vùng ZPD (hàng trên) và tỉ lệ trả lời đúng thực tế (hàng dưới) theo trọng
        số sư phạm <i>w</i> của bốn mô hình, khi không hiệu chuẩn và khi hiệu chuẩn Platt (dải
        màu: ± một độ lệch chuẩn qua năm lần lặp).""",
    )
    m.p(
        f"""<b>Vùng mục tiêu.</b> Khi thay đổi vùng mục tiêu, mức cải thiện chuẩn hóa gần như
        không đổi (Rasch: 0,72–0,79 trên cả năm vùng) và thứ hạng của các mô hình được giữ
        nguyên ({m.fn('band')}), cho thấy khung phương pháp bám theo vùng được cấu hình. Ở giai
        đoạn khởi đầu lạnh, chế độ trọng số bám sát mục tiêu (tỉ lệ trả lời đúng thực tế 0,542 /
        0,655 / 0,757 với mục tiêu 0,55 / 0,65 / 0,75), trong khi CAT luôn ở mức 0,49 bất kể mục
        tiêu. Ở giai đoạn có dữ liệu lịch sử với <i>w</i> = 0,6, tỉ lệ trả lời đúng thực tế thay
        đổi theo mục tiêu nhưng cao hơn mục tiêu khoảng 0,03–0,05, do số hạng (1 − <i>w</i>) ·
        <i>p</i> ưu tiên các câu hỏi dễ hơn. Sự đánh đổi thực sự giữa mục tiêu sư phạm và mục
        tiêu đo lường chỉ xuất hiện khi mục tiêu cách xa 0,5: với vùng dễ (<i>p</i>* = 0,75),
        RMSE của <i>θ</i> là 0,389–0,406, cao hơn CAT (0,360), vì câu hỏi dễ mang ít thông tin
        Fisher hơn.""",
    )
    m.figure(
        "band",
        fig_dir / "vi_hinh5_vung_muc_tieu.png",
        """Độ nhạy theo vùng mục tiêu. Trái: xếp hạng lại ở giai đoạn có dữ liệu lịch sử (Platt,
        top-2) so với cận trên. Phải: chọn câu hỏi ở giai đoạn khởi đầu lạnh (10 câu). Hàng dưới:
        tỉ lệ trả lời đúng thực tế so với xác suất mục tiêu <i>p</i>* (vạch đen).""",
    )
    m.p(
        f"""<b>Cách chia dữ liệu.</b> Với cách chia 70/20/10 (21/5/4 câu sau khi làm tròn), mỗi
        học sinh chỉ có bốn câu hỏi ứng viên: {d.no_in_band('70/20/10') * 100:.0f}% học sinh
        không có ứng viên nào thuộc vùng, và cận trên giảm xuống
        {num(d.ceiling('70/20/10').mean())}, so với {num(d.ceiling('50/20/30').mean())} khi chia
        50/20/30. Khi đó, xếp hạng thuần dự đoán đạt mức tương đương chọn ngẫu nhiên và không
        còn phân biệt được các mô hình. Thứ hạng của các mô hình theo khả năng dự đoán và theo
        mức cải thiện chuẩn hóa là như nhau ở cả hai cách chia, nên các kết luận chính vẫn đúng.
        Tuy nhiên, việc đánh giá bài toán chọn câu hỏi đòi hỏi số câu hỏi ứng viên đủ lớn, và cận
        trên cần được báo cáo cùng với kết quả.""",
    )


def self_reference(m: Manuscript, d: Results) -> None:
    m.h("5.5 Đánh giá tự tham chiếu so với đánh giá độc lập", 2)
    rows = []
    for k, name in MODELS.items():
        a = d.s5v(k, "none", "zpd_top2_zpd_alignment_rate")
        rows.append(
            [
                f"Có dữ liệu lịch sử: {name} + ZPD",
                pm(a["mean"], a["std"]),
                mpm(d.r50(k, "none", "ped_zpd_oracle_in_band_rate")),
            ]
        )
    for p in ("filter", "weighted", "cat"):
        a, b = d.cs(p, "zpd_alignment_rate"), d.cs(p, "oracle_in_band_rate")
        rows.append(
            [
                f"Khởi đầu lạnh: {POLICIES[p]}",
                pm(a["mean"], a["std"]),
                pm(b["mean"], b["std"]),
            ]
        )
    kt_self = d.s5v(KT, "none", "zpd_top2_zpd_alignment_rate")["mean"]
    kt_ind = d.r50(KT, "none", "ped_zpd_oracle_in_band_rate").mean()
    m.p(
        f"""{m.tn('selfref')} so sánh tỉ lệ thuộc vùng ZPD tính từ dự đoán của chính mô hình đã
        chọn câu hỏi (đánh giá tự tham chiếu) với tỉ lệ tính bằng mô hình tham chiếu độc lập.
        Chỉ số tự tham chiếu đảo ngược thứ hạng của các mô hình dự đoán: Mastery-LR đứng đầu
        ({num(kt_self)}) theo đánh giá tự tham chiếu nhưng đứng cuối ({num(kt_ind)}) theo đánh
        giá độc lập. Ở giai đoạn khởi đầu lạnh, chỉ số tự tham chiếu làm tỉ lệ thuộc vùng của
        các chiến lược ZPD tăng gần gấp đôi, trong khi với CAT, sai lệch theo chiều ngược lại
        ({num(d.cs('cat', 'zpd_alignment_rate')['mean'])} so với
        {num(d.cs('cat', 'oracle_in_band_rate')['mean'])}). Vì vậy, mọi kết quả trong bài báo
        này đều được báo cáo theo đánh giá độc lập.""",
    )
    m.table(
        "selfref",
        """Tỉ lệ thuộc vùng ZPD theo đánh giá tự tham chiếu (tính từ dự đoán của mô hình chọn
        câu hỏi) và theo đánh giá độc lập (mô hình tham chiếu). Giai đoạn có dữ liệu lịch sử:
        chia 50/20/30, không hiệu chuẩn; giai đoạn khởi đầu lạnh: 10 câu.""",
        ["Phương pháp", "Tự tham chiếu", "Độc lập (mô hình tham chiếu)"],
        rows,
        [7.6, 4.5, 4.5],
    )


STATS_ROWS = [
    (
        "ZPD vs ML-only (Rasch 1PL, Platt)",
        "in_band",
        "Rasch + Platt: xếp hạng lại ZPD so với thuần dự đoán",
    ),
    (
        "ZPD vs random (Rasch 1PL, Platt)",
        "in_band",
        "Rasch + Platt: xếp hạng lại ZPD so với ngẫu nhiên",
    ),
    (
        "ZPD vs ML-only (KT, Platt)",
        "in_band",
        "Mastery-LR + Platt: xếp hạng lại ZPD so với thuần dự đoán",
    ),
    (
        "Platt vs uncalibrated, ZPD (KT)",
        "in_band",
        "Mastery-LR: Platt so với không hiệu chuẩn",
    ),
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
    ("Rasch 1PL vs NCF, ZPD + Platt", "in_band", "Rasch so với NCF (ZPD + Platt)"),
    ("Rasch 1PL vs NCF", "auc", "Rasch so với NCF"),
    ("ZPD filter vs CAT", "theta_rmse", "Khởi đầu lạnh: chế độ lọc so với CAT"),
    ("ZPD weighted vs CAT", "theta_rmse", "Khởi đầu lạnh: chế độ trọng số so với CAT"),
    ("ZPD weighted vs CAT", "in_band", "Khởi đầu lạnh: chế độ trọng số so với CAT"),
    ("ZPD weighted vs CAT", "realized", "Khởi đầu lạnh: chế độ trọng số so với CAT"),
    ("CAT vs Random", "theta_rmse", "Khởi đầu lạnh: CAT so với ngẫu nhiên"),
]
METRIC = {
    "in_band": "Tỉ lệ thuộc vùng",
    "auc": "AUC",
    "theta_rmse": "RMSE của <i>θ</i>",
    "realized": "Tỉ lệ đúng thực tế",
}


def tests(m: Manuscript, d: Results) -> None:
    m.h("5.6 Tổng hợp các kiểm định thống kê", 2)
    rows = []
    for comp, metric, label in STATS_ROWS:
        r = d.st(comp, metric)
        rows.append(
            [label, METRIC[metric], sgn(r["estimate"]), ci(r), pval(r["p_holm"])]
        )
    m.p(
        f"""{m.tn('stats')} liệt kê các phép so sánh chính. Toàn bộ 32 phép so sánh giữa xếp
        hạng lại theo ZPD với xếp hạng thuần dự đoán và với chọn ngẫu nhiên (tỉ lệ thuộc vùng và
        tỉ lệ trả lời đúng thực tế, bốn mô hình, có và không hiệu chuẩn) đều có ý nghĩa thống kê
        sau hiệu chỉnh Holm (<i>p</i><sub>Holm</sub> &lt; 0,001); toàn bộ 66 phép so sánh được
        trình bày trong tài liệu bổ sung.""",
    )
    m.table(
        "stats",
        """Các phép so sánh ghép cặp chính (A so với B). Đơn vị phân tích là học sinh; khoảng
        tin cậy 95% theo bootstrap theo cụm; giá trị p được hiệu chỉnh Holm trên toàn bộ 66 phép
        so sánh. Giá trị p theo bootstrap bị chặn dưới bởi 1/<i>B</i> (<i>B</i> = 2&nbsp;000),
        nên các giá trị đã hiệu chỉnh tương ứng mang tính thận trọng.""",
        [
            "Phép so sánh (A so với B)",
            "Chỉ số",
            "A − B",
            "Khoảng tin cậy 95%",
            "<i>p</i><sub>Holm</sub>",
        ],
        rows,
        [7.0, 2.7, 1.8, 3.2, 1.9],
    )

"""Mục 5.8 (bộ dữ liệu thứ hai, ECPE) và 5.9 (đối chứng Elo) của bản thảo tiếng Việt."""

import importlib

# en/ is loaded with importlib so seed-isort-config does not add it to .isort.cfg
_c = importlib.import_module("en.common")
_s = importlib.import_module("en.second")
Manuscript, Results = _c.Manuscript, _c.Results
ci, num, pm, pval, sgn = _c.ci, _c.num, _c.pm, _c.pval, _c.sgn
MODELS, ELO_CELLS = _s.MODELS, _s._elo_cells  # pylint: disable=protected-access
DATASETS = {"aeg": "Toán", "ecpe": "ECPE"}


def _range(values) -> str:
    return f"{num(min(values))}–{num(max(values))}"


def _pct(values) -> str:
    return f"{round(100 * min(values))}–{round(100 * max(values))}%"


def ecpe_replication(m: Manuscript, d: Results) -> None:
    m.h("5.8 Lặp lại trên bộ dữ liệu thứ hai", 2)
    rows = []
    for k, name in MODELS.items():
        h = d.hist2("ecpe", k)
        rows.append(
            [
                name,
                pm(h["auc"], h["auc_sd"]),
                f"{num(h['ece_none'])} → {num(h['ece_platt'])}",
                pm(h["ml_in_band"], h["ml_in_band_sd"]),
                pm(h["zpd_platt_in_band"], h["zpd_platt_in_band_sd"]),
                pm(h["zpd_platt_realized"], h["zpd_platt_realized_sd"]),
                num(h["gain_platt"]),
            ]
        )
    r = d.hist2("ecpe", "rasch")
    ml_rand = d.test2("ECPE: ML-only vs random (Rasch 1PL, Platt)", "in_band")
    zpd_ml = [
        d.test2(f"ECPE: ZPD vs ML-only ({n}, Platt)", "in_band")["estimate"]
        for n in MODELS.values()
    ]
    kt_cal = d.test2("ECPE: Platt vs uncalibrated, ZPD (Mastery-LR)", "in_band")
    r_n = d.test2("ECPE: Rasch 1PL vs NCF, ZPD + Platt", "in_band")
    m.p(
        f"""Để đánh giá khả năng tổng quát hóa của các phát hiện ra ngoài một ngân hàng câu hỏi
        và một lĩnh vực, toàn bộ thực nghiệm ở cả hai giai đoạn được lặp lại trên dữ liệu ECPE
        (Mục 4.1) với cùng cấu hình, năm mô hình dự đoán (bốn mô hình ở trên và Elo; Mục 4.3) và
        năm lần lặp. ECPE khác dữ liệu toán về lĩnh vực (ngữ pháp tiếng Anh), kích thước ngân
        hàng (28 câu) và nhất là về độ khó: tỉ lệ trả lời đúng chung là 0,715, nên phần lớn câu
        hỏi là dễ với phần lớn thí sinh. {m.tn('ecpe')} tóm tắt giai đoạn có dữ liệu lịch sử.
        Cách xếp hạng hướng độ chính xác một lần nữa chọn các câu hỏi quá dễ: tỉ lệ thuộc vùng
        ({_range([d.hist2('ecpe', k)['ml_in_band'] for k in MODELS])}) thấp hơn chọn ngẫu nhiên
        ({num(r['random_in_band'])}; với Rasch, chênh lệch {sgn(ml_rand['estimate'])}, khoảng
        tin cậy 95%: {ci(ml_rand)}), và tỉ lệ trả lời đúng thực tế là
        {_range([d.hist2('ecpe', k)['ml_realized'] for k in MODELS])}. Xếp hạng lại theo ZPD
        nâng tỉ lệ thuộc vùng thêm {_range(zpd_ml)} với cả năm mô hình dự đoán (tất cả
        <i>p</i><sub>Holm</sub> &lt; 0,001), thu hẹp
        {_pct([d.hist2('ecpe', k)['gain_platt'] for k in MODELS])} khoảng cách đến cận trên
        (<i>C</i> = {num(r['ceiling'])}). Phần lớn các mô hình đã được hiệu chuẩn tốt trên dữ
        liệu này; hiệu chuẩn Platt chỉ cải thiện bước xếp hạng lại với mô hình hiệu chuẩn kém
        nhất là Mastery-LR ({sgn(kt_cal['estimate'])}; <i>p</i><sub>Holm</sub> =
        {pval(kt_cal['p_holm'])}), và làm thay đổi tỉ lệ thuộc vùng của các mô hình còn lại dưới
        0,005. Rasch vẫn cho kết quả xếp hạng lại tốt nhất, cao hơn NCF {sgn(r_n['estimate'])}
        (khoảng tin cậy 95%: {ci(r_n)}).""",
    )
    m.table(
        "ecpe",
        f"""Giai đoạn có dữ liệu lịch sử trên dữ liệu ECPE (2&nbsp;922 thí sinh, 28 câu hỏi, chia
        14/5/9; trung bình ± độ lệch chuẩn qua năm lần lặp). Tỉ lệ thuộc vùng tính theo mô hình
        tham chiếu; chọn ngẫu nhiên: {num(r['random_in_band'])}; cận trên <i>C</i> =
        {num(r['ceiling'])}. Xếp hạng lại ZPD với <i>w</i> = 0,6.""",
        [
            "Mô hình dự đoán",
            "AUC",
            "ECE (không hiệu chuẩn → Platt)",
            "Tỉ lệ thuộc vùng, thuần dự đoán",
            "Tỉ lệ thuộc vùng, ZPD + Platt",
            "Tỉ lệ đúng thực tế, ZPD + Platt",
            "<i>G</i>",
        ],
        rows,
        [2.4, 2.1, 2.7, 2.3, 2.5, 2.6, 2.0],
    )
    w, f = d.cold2("ecpe", "weighted"), d.cold2("ecpe", "cat")
    w_rm = d.test2("ECPE cold start: weighted vs cat", "theta_rmse")
    w_ib = d.test2("ECPE cold start: weighted vs cat", "in_band")
    c_rd = d.test2("ECPE cold start: cat vs random", "theta_rmse")
    c_fx = d.test2("ECPE cold start: cat vs fixed", "theta_rmse")
    m.p(
        f"""Kết quả ở giai đoạn khởi đầu lạnh cũng được lặp lại (các dòng ECPE trong
        {m.tn('elo')}). CAT ước lượng năng lực chính xác hơn chọn ngẫu nhiên (ΔRMSE =
        {sgn(c_rd['estimate'])}) và bộ câu hỏi cố định ({sgn(c_fx['estimate'])}; cả hai
        <i>p</i><sub>Holm</sub> &lt; 0,05). Chế độ trọng số ZPD đạt cùng RMSE với CAT
        ({num(w['theta_rmse'])} so với {num(f['theta_rmse'])}; chênh lệch
        {sgn(w_rm['estimate'])}, khoảng tin cậy 95%: {ci(w_rm)}), đồng thời tăng tỉ lệ thuộc
        vùng thêm {sgn(w_ib['estimate'])} (<i>p</i><sub>Holm</sub> &lt; 0,001) và đưa tỉ lệ trả
        lời đúng thực tế lên {num(w['realized'])} (CAT: {num(f['realized'])}). Vì ECPE dễ, ngay
        cả CAT cũng cho tỉ lệ trả lời đúng thực tế trên 0,5, còn chọn ngẫu nhiên vượt xa mục
        tiêu ({num(d.cold2('ecpe', 'random')['realized'])}).""",
    )


ELO_ROWS = [
    (
        "history",
        "elo_target",
        "Elo, tỉ lệ thành công mục tiêu (không hiệu chuẩn, <i>w</i> = 1)",
    ),
    ("history", "zpd06", "Khung đề xuất: Rasch + Platt, ZPD <i>w</i> = 0,6"),
    ("history", "zpd1", "Khung đề xuất: Rasch + Platt, ZPD <i>w</i> = 1"),
    ("cold", "elo", "Elo, tỉ lệ thành công mục tiêu"),
    ("cold", "weighted", "Khung đề xuất: ZPD – chế độ trọng số"),
    ("cold", "filter", "Khung đề xuất: ZPD – chế độ lọc"),
    ("cold", "cat", "CAT"),
]


def elo_comparison(m: Manuscript, d: Results) -> None:
    m.h("5.9 So sánh với cách chọn câu theo mục tiêu dựa trên Elo", 2)
    t = d.test2
    a1, e1 = (
        t(f"{ds.upper()}: Rasch + Platt, ZPD w=1 vs Elo target", "in_band")
        for ds in ("aeg", "ecpe")
    )
    a6 = t("AEG: Rasch + Platt, ZPD w=0.6 vs Elo target", "in_band")
    ea, ee = d.hist2("aeg", "elo"), d.hist2("ecpe", "elo")
    m.p(
        f"""Các hệ thống luyện tập thích ứng thường mô hình hóa người học bằng hệ thống xếp hạng
        Elo và chọn câu hỏi có xác suất trả lời đúng dự đoán gần một giá trị mục tiêu nhất
        (Pelánek, 2016; Papoušek và cs., 2016). {m.tn('elo')} so sánh cách làm này với khung
        phương pháp trên cả hai bộ dữ liệu. Với vai trò mô hình dự đoán, Elo cho kết quả tương tự
        mô hình Rasch (AUC {num(ea['auc'])} và {num(ee['auc'])}; mức cải thiện chuẩn hóa khi xếp
        hạng lại ZPD {num(ea['gain_platt'])} và {num(ee['gain_platt'])}). Ở giai đoạn có dữ liệu
        lịch sử, cách chọn câu theo mục tiêu dựa trên Elo đạt tỉ lệ thuộc vùng
        {num(ea['target_none_w1_in_band'])} (toán) và {num(ee['target_none_w1_in_band'])} (ECPE),
        với tỉ lệ trả lời đúng thực tế gần mục tiêu. Khung phương pháp với trọng số mặc định
        <i>w</i> = 0,6 thấp hơn trên dữ liệu toán ({sgn(a6['estimate'])}), còn với <i>w</i> = 1
        thì cao hơn trên cả hai bộ dữ liệu, lần lượt {sgn(a1['estimate'])} (khoảng tin cậy 95%:
        {ci(a1)}) và {sgn(e1['estimate'])} (khoảng tin cậy 95%: {ci(e1)}; cả hai
        <i>p</i><sub>Holm</sub> &lt; 0,001). Các chênh lệch này nhỏ: với một mô hình dự đoán dạng
        IRT được hiệu chuẩn tốt và <i>w</i> = 1, khung phương pháp và cách chọn câu theo mục tiêu
        dựa trên Elo xếp hạng câu hỏi theo gần như cùng một tiêu chí. Khung phương pháp tổng quát
        hóa cách làm này cho mô hình dự đoán bất kỳ, và lợi ích của nó nằm ở bước hiệu chuẩn đối
        với các mô hình hiệu chuẩn chưa tốt ({m.tn('hist')}) và ở quy trình đánh giá.""",
    )
    rows = []
    for ds, ds_name in DATASETS.items():
        for phase, key, label in ELO_ROWS:
            phase_name = "Có dữ liệu lịch sử" if phase == "history" else "Khởi đầu lạnh"
            rows.append([ds_name, phase_name, label] + ELO_CELLS(d, ds, phase, key))
    m.table(
        "elo",
        """Cách chọn câu theo tỉ lệ thành công mục tiêu dựa trên Elo so với khung phương pháp đề
        xuất (trung bình ± độ lệch chuẩn qua năm lần lặp; mục tiêu <i>p</i>* = 0,65). Giai đoạn
        có dữ liệu lịch sử: top-2 trong 9 câu hỏi ứng viên; khởi đầu lạnh: 10 câu hỏi, RMSE so với
        năng lực tham chiếu <i>θ</i><super>ref</super>.""",
        [
            "Dữ liệu",
            "Giai đoạn",
            "Phương pháp",
            "Tỉ lệ thuộc vùng",
            "Tỉ lệ đúng thực tế",
            "RMSE của <i>θ</i>",
        ],
        rows,
        [1.6, 2.4, 5.8, 2.3, 2.3, 2.2],
        left_cols=3,
    )
    wa = t("AEG cold start: weighted vs elo", "theta_rmse")
    fa = t("AEG cold start: filter vs elo", "theta_rmse")
    we = t("ECPE cold start: weighted vs elo", "theta_rmse")
    wbe = t("ECPE cold start: weighted vs elo", "in_band")
    eb = d.cold2("ecpe", "elo")
    m.p(
        f"""Ở giai đoạn khởi đầu lạnh, kết quả so sánh phụ thuộc vào dữ liệu. Trên dữ liệu toán,
        cách chọn câu theo mục tiêu dựa trên Elo tương đương các chế độ ZPD về mức độ phù hợp sư
        phạm và ước lượng năng lực chính xác ngang chế độ lọc (khoảng tin cậy 95% của chênh
        lệch: {ci(fa)}), trong khi RMSE của chế độ trọng số cao hơn {num(wa['estimate'])}
        (khoảng tin cậy 95%: {ci(wa)}). Trên dữ liệu ECPE dễ hơn, Elo có tỉ lệ thuộc vùng cao hơn
        một chút (cao hơn chế độ trọng số {sgn(-wbe['estimate'])}) nhưng ước lượng năng lực kém
        chính xác hơn rõ rệt: RMSE của chế độ trọng số thấp hơn {num(-we['estimate'])} (khoảng
        tin cậy 95%: {ci(we)}; <i>p</i><sub>Holm</sub> = {pval(we['p_holm'])}), và ước lượng của
        Elo bị chệch âm ({num(eb['theta_bias'])}) vì ước lượng bắt đầu từ 0 cần nhiều lần cập nhật
        mới đạt tới mức năng lực cao thường gặp ở bài kiểm tra này. Chẩn đoán Bayes còn cung cấp
        phương sai hậu nghiệm, cho phép dùng quy tắc dừng và khoảng khả tín – điều mà Elo không
        có. Vì năng lực tham chiếu cũng là trung bình hậu nghiệm theo mô hình Rasch, phép so sánh
        RMSE này có thể thiên lệch có lợi cho các chiến lược dựa trên phân phối hậu nghiệm; phép
        so sánh mức độ phù hợp sư phạm không phụ thuộc vào cách ước lượng.""",
    )

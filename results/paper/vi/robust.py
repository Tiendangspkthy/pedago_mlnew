"""Mục 5.7 (kiểm tra độ vững) và các bảng hạt giống ngẫu nhiên ở Phụ lục B (tiếng Việt)."""

import importlib

from .results import POLICIES

# en/ is loaded with importlib so seed-isort-config does not add it to .isort.cfg
_c = importlib.import_module("en.common")
Manuscript, Results = _c.Manuscript, _c.Results
ci, num, pm, pval, sgn = _c.ci, _c.num, _c.pm, _c.pval, _c.sgn
SIM_POLICIES = importlib.import_module("en.robust").SIM_POLICIES


def _sim_table(m: Manuscript, d: Results) -> None:
    rows = []
    for p in SIM_POLICIES:
        s = d.sim.loc[p]
        delta, pv = "", ""
        if p != "cat":
            r = d.sim_test(p, "rmse_true")
            delta, pv = f"{sgn(r['estimate'])} {ci(r)}", pval(r["p_holm"])
        rows.append(
            [POLICIES[p]]
            + [
                num(s[f"{k}_mean"])
                for k in (
                    "rmse_true",
                    "bias_true",
                    "rmse_oracle",
                    "in_band_true",
                    "realized",
                )
            ]
            + [delta, pv]
        )
    sd_max = (
        d.sim[[c for c in d.sim.columns if c.endswith("_std")]]
        .drop(columns=["n_std", "n_items_std"])
        .to_numpy()
        .max()
    )
    m.table(
        "sim",
        f"""Chẩn đoán khi khởi đầu lạnh trên dữ liệu mô phỏng với năng lực thật đã biết (10 câu
        hỏi, 770 học sinh đánh giá mỗi lần lặp; trung bình trên năm bộ dữ liệu mô phỏng, độ lệch
        chuẩn ≤ {num(sd_max)}). Tỉ lệ thuộc vùng được tính theo xác suất trả lời đúng thật.
        ΔRMSE: chênh lệch RMSE (so với <i>θ</i> thật) so với CAT, kèm khoảng tin cậy (KTC) 95%
        theo bootstrap và giá trị p đã hiệu chỉnh Holm.""",
        [
            "Chiến lược",
            "RMSE (<i>θ</i> thật)",
            "Độ chệch (<i>θ</i> thật)",
            "RMSE (<i>θ</i><super>ref</super>)",
            "Tỉ lệ thuộc vùng",
            "Tỉ lệ đúng thực tế",
            "ΔRMSE so với CAT [KTC 95%]",
            "<i>p</i><sub>Holm</sub>",
        ],
        rows,
        [2.7, 1.8, 1.8, 1.8, 1.8, 1.8, 3.3, 1.6],
    )


def robustness(m: Manuscript, d: Results) -> None:
    m.h("5.7 Kiểm tra độ vững", 2)
    s = d.sim
    m.p(
        f"""<b>Mô phỏng với năng lực thật đã biết.</b> Trong phân tích khởi đầu lạnh (Mục 5.3),
        bản thân năng lực tham chiếu cũng được ước lượng từ chính các câu trả lời đó, nên RMSE
        mang tính lạc quan (Mục 6.5). Để đánh giá so với một giá trị thật đã biết, chúng tôi
        sinh năm bộ dữ liệu gồm 3&nbsp;850 × 30 câu trả lời từ mô hình Rasch, lấy năng lực và độ
        khó của mô hình tham chiếu làm tham số thật (<i>y<sub>ui</sub></i> ~
        Bernoulli(σ(<i>θ<sub>u</sub></i> − <i>β<sub>i</sub></i>))), rồi chạy lại toàn bộ quy
        trình khởi đầu lạnh (định cỡ câu hỏi trên nhóm học sinh định cỡ, chẩn đoán nhóm học sinh
        đánh giá) với cùng cấu hình như ở Mục 5.3. {m.tn('sim')} trình bày kết quả. Sai số so với
        năng lực thật lớn hơn đáng kể so với sai số so với năng lực tham chiếu ước lượng lại từ
        dữ liệu mô phỏng ({num(s.loc['cat', 'rmse_true_mean'])} so với
        {num(s.loc['cat', 'rmse_oracle_mean'])} đối với CAT), xác nhận rằng các giá trị RMSE
        trong {m.tn('cold')} thấp hơn sai số tuyệt đối thực sự. Thứ hạng của các chiến lược hầu
        như được giữ nguyên: chỉ chế độ trọng số và bộ câu hỏi cố định đổi chỗ cho nhau.""",
    )
    _sim_table(m, d)
    w_r, f_r = d.sim_test("weighted", "rmse_true"), d.sim_test("filter", "rmse_true")
    w_b, f_b = d.sim_test("weighted", "in_band_true"), d.sim_test(
        "filter", "in_band_true"
    )
    m.p(
        f"""So với năng lực thật, ràng buộc ZPD làm giảm nhẹ độ chính xác, điều mà phân tích
        trên dữ liệu thật không phát hiện được: RMSE của chế độ trọng số cao hơn CAT
        {sgn(w_r['estimate'])} (khoảng tin cậy 95%: {ci(w_r)}; <i>p</i><sub>Holm</sub> =
        {num(w_r['p_holm'], 3)}) và của chế độ lọc cao hơn {sgn(f_r['estimate'])} (khoảng tin
        cậy 95%: {ci(f_r)}), tức khoảng 2–3%. Cả hai mức này đều nhỏ hơn nhiều so với lợi thế
        của CAT so với bộ câu hỏi cố định hay chọn ngẫu nhiên. Lợi ích sư phạm được khẳng định
        khi dùng xác suất trả lời đúng thật: so với CAT, tỉ lệ thuộc vùng tăng thêm
        {sgn(w_b['estimate'])} (khoảng tin cậy 95%: {ci(w_b)}) ở chế độ trọng số và
        {sgn(f_b['estimate'])} ở chế độ lọc (cả hai <i>p</i><sub>Holm</sub> &lt; 0,001); tỉ lệ
        trả lời đúng thực tế của chế độ trọng số là {num(s.loc['weighted', 'realized_mean'])},
        so với {num(s.loc['cat', 'realized_mean'])} của CAT (mục tiêu 0,65).""",
    )
    x_auc, n_auc = d.sv("xgb", "test_ml_auc"), d.sv("ncf", "test_ml_auc")
    x_b, n_b = d.sv("xgb", "ped_zpd_oracle_in_band_rate"), d.sv(
        "ncf", "ped_zpd_oracle_in_band_rate"
    )
    rasch = d.s5v("rasch", "platt", "ped_zpd_oracle_in_band_rate")["mean"]
    m.p(
        f"""<b>Hạt giống ngẫu nhiên của mô hình.</b> Trong các thực nghiệm chính, năm lần lặp
        thay đổi cách chia dữ liệu, còn hạt giống ngẫu nhiên của các mô hình và của quá trình
        tìm siêu tham số được cố định ({m.tn('seeds')}). Để lượng hóa nguồn biến thiên còn lại,
        chúng tôi chạy lại hai mô hình dự đoán có tính ngẫu nhiên (XGBoost và NCF) với năm hạt
        giống mô hình (12–16) trên cách chia dữ liệu của lần lặp 12, dùng siêu tham số đã tối ưu
        và hiệu chuẩn Platt ({m.tn('seedvar')}). Hạt giống mô hình ảnh hưởng đến kết quả dự đoán
        ít hơn nhiều so với cách chia dữ liệu (độ lệch chuẩn của AUC:
        {num(x_auc['model_seed_sd'], 4)} so với {num(x_auc['split_seed_sd'], 4)} với XGBoost,
        {num(n_auc['model_seed_sd'], 4)} so với {num(n_auc['split_seed_sd'], 4)} với NCF). Với tỉ
        lệ thuộc vùng sau khi xếp hạng lại, hạt giống mô hình ít ảnh hưởng đối với XGBoost (độ
        lệch chuẩn {num(x_b['model_seed_sd'])}) nhưng tương đương với cách chia dữ liệu đối với
        NCF ({num(n_b['model_seed_sd'])} so với {num(n_b['split_seed_sd'])}; khoảng
        {num(n_b['model_seed_min'])}–{num(n_b['model_seed_max'])}). Ngay cả hạt giống tốt nhất
        của NCF vẫn thấp hơn Rasch ({num(rasch)}), nên phép so sánh các mô hình dự đoán ở Mục
        5.2 không thay đổi. Rasch và Mastery-LR được ước lượng tất định.""",
    )


SEED_ROWS = [
    [
        "Chia dữ liệu, giai đoạn có dữ liệu lịch sử",
        "Hạt giống của lần lặp 12–16; việc xáo trộn theo từng học sinh dùng hạt giống suy ra từ "
        "mã băm MD5 của (hạt giống lần lặp, mã học sinh)",
        "Có",
    ],
    [
        "Chia nhóm định cỡ/đánh giá, giai đoạn khởi đầu lạnh",
        "Hạt giống của lần lặp 12–16",
        "Có",
    ],
    [
        "Huấn luyện mô hình (<i>random_state</i> của XGBoost; hạt giống Python, NumPy và PyTorch "
        "của NCF)",
        "12",
        "Không (thay đổi riêng, Bảng B2)",
    ],
    ["Tìm siêu tham số (bộ lấy mẫu TPE của Optuna)", "12", "Không"],
    ["Thứ tự các câu trả lời huấn luyện của Elo", "12", "Không"],
    [
        "Nhóm học sinh định cỡ dùng để chọn <i>K</i>(<i>n</i>) cho phương pháp Elo ở giai "
        "đoạn khởi đầu lạnh (1&nbsp;000)",
        "Hạt giống của lần lặp 12–16",
        "Có",
    ],
    [
        "Rasch MAP, Mastery-LR, hiệu chuẩn Platt, hồi quy đơn điệu",
        "Tất định",
        "–",
    ],
    ["Bootstrap theo cụm cho khoảng tin cậy", "20261208", "–"],
    [
        "Câu trả lời mô phỏng (Mục 5.7)",
        "<i>default_rng</i>(1000 + hạt giống lần lặp) của NumPy",
        "Có",
    ],
]
METRICS = [
    ("test_ml_auc", "AUC"),
    ("test_cal_ece", "ECE (Platt)"),
    ("ped_zpd_oracle_in_band_rate", "Tỉ lệ thuộc vùng"),
    ("ped_zpd_realized_accuracy", "Tỉ lệ đúng thực tế"),
]
NAMES = {"xgb": "XGBoost", "ncf": "NCF"}


def seed_tables(m: Manuscript, d: Results) -> None:
    m.p(
        f"""{m.tn('seeds')} liệt kê mọi nguồn ngẫu nhiên và cho biết nguồn đó có thay đổi giữa
        năm lần lặp hay không; {m.tn('seedvar')} trình bày thực nghiệm về hạt giống mô hình ở
        Mục 5.7.""",
    )
    m.table(
        "seeds",
        "Các nguồn ngẫu nhiên.",
        ["Nguồn", "Hạt giống", "Thay đổi giữa các lần lặp"],
        SEED_ROWS,
        [6.0, 7.0, 3.6],
        left_cols=2,
    )
    rows = []
    for k, name in NAMES.items():
        for metric, label in METRICS:
            r = d.sv(k, metric)
            rows.append(
                [
                    name,
                    label,
                    pm(r["model_seed_mean"], r["model_seed_sd"], 4),
                    f"{num(r['model_seed_min'], 4)}–{num(r['model_seed_max'], 4)}",
                    pm(r["split_seed_mean"], r["split_seed_sd"], 4),
                ]
            )
    m.table(
        "seedvar",
        """Biến thiên do hạt giống mô hình (hạt giống 12–16, cách chia dữ liệu của lần lặp 12) so
        với biến thiên do cách chia dữ liệu (lần lặp 12–16, hạt giống mô hình 12); hiệu chuẩn
        Platt, xếp hạng lại ZPD với <i>w</i> = 0,6. TB: trung bình; ĐLC: độ lệch chuẩn.""",
        [
            "Mô hình",
            "Chỉ số",
            "Hạt giống mô hình: TB ± ĐLC",
            "Hạt giống mô hình: khoảng",
            "Cách chia dữ liệu: TB ± ĐLC",
        ],
        rows,
        [2.2, 3.2, 3.8, 3.6, 3.8],
        left_cols=2,
    )

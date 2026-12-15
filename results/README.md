# Kết quả thực nghiệm cho paper

Thư mục này lưu các **số liệu tổng hợp** dùng để viết paper. Mỗi số là trung bình ± độ lệch chuẩn qua 5 seed. Kết quả thô (`outputs/`, khoảng 250 MB) không được đưa lên git, nhưng có thể tái tạo lại bằng script bên dưới.

## Nguồn gốc

| Thành phần | Giá trị |
|---|---|
| Code tạo ra kết quả | Bước 4: commit `3529fea` (nhánh `independent_eval`). Bước 5: commit `9d433c3` (nhánh `calibration_tuning`; đã đối chiếu từng byte với code lúc chạy). Nhánh `paper_results` = các commit đó + thư mục này |
| Data | Thư mục Google Drive `AEGlobal` (https://drive.google.com/drive/folders/172F3tGx_HuNgChDQSFbPAwUMPR7xX7PU), tải về `data/AEGlobal/` |
| `full_data.csv` (3.850 học sinh × 30 câu) | sha256 `4dea7160255500682cd10d7f678c278fe2e97420cd930b2c6476f810aa9c5dcc` |
| `item_specification.csv` | sha256 `965c7041c45891b86d04cd1f23eb18b63baa0733bc2b6070db0cf77f663eb0df` |
| Bộ dữ liệu thứ hai (ECPE) | Gói R `edmdata` 1.3.0 trên CRAN (giấy phép MIT), `edmdata_1.3.0.tar.gz` sha256 `5c3bfdb78e216653acf55ac94537e0468f02bb03b739c3b34679a9e2464501a1`; chuyển định dạng bằng `extra/ecpe_prepare.py` → `full_data.csv` (2.922 thí sinh × 28 câu) sha256 `d3c09a1ddfa44cdb911b8e7967b40e57f34014353925d0adeaef357a6fac8969`, `item_specification.csv` sha256 `409390eddbd296785c10c31ecaf4f47ac001c4189adfec7a90b80c831abe6c4d` |
| Seed | 12, 13, 14, 15, 16 (`--seed`; 12 là mặc định cũ) |
| Ngày chạy | Bước 4: 2026-12-07. Bước 5: 2026-12-07 22:39 → 2026-12-08 00:12 (92 phút). Bước 7, bước 6, chia 70/20/10: 2026-12-08 00:12 → 02:36. Bước 8: 06:58 → 07:51. Elo + ECPE: 2026-12-15, khoảng 09:30 → 10:50. Server `/srv/pedago_ml`, GPU RTX 2080 Ti (chỉ NCF dùng GPU) |

## File

| File | Nội dung |
|---|---|
| `step4/tables.md` | **Các bảng chính để đưa vào paper** (T1–T4), sinh tự động từ CSV |
| `step4/summary_history_based.csv` | History-based, chia "70/20/10" (thực tế 21/5/4 câu mỗi học sinh, xem Lưu ý): 4 mô hình |
| `step4/summary_history_based_test30.csv` | History-based, chia 50/20/30 (9 câu test mỗi học sinh): 4 mô hình |
| `step4/summary_cold_start.csv` | Cold-start: 5 chính sách chọn câu |
| `reproduce_step4.sh` | Chạy lại toàn bộ (khoảng 15 phút) |
| `make_tables.py` | Sinh `tables.md` từ các CSV |
| `step5/tables.md` | **Bảng bước 5** (T5a–T6c): tune đều + hiệu chỉnh xác suất, chia 50/20/30 |
| `step5/summary_step5.csv` | 4 mô hình × 3 cách hiệu chỉnh (`calibration`: `none`, `platt`, `isotonic`) |
| `step5/reliability_step5.csv` | Bảng reliability (10 bin) gộp qua 5 seed, có trọng số theo số mẫu |
| `step5/reliability_step5.png`, `.pdf` | Reliability diagram (hình cho paper) |
| `reproduce_step5.sh` | Chạy lại bước 5 (khoảng 90 phút) và sinh bảng |
| `make_step5.py` | Sinh `step5/*` từ thư mục output |
| `step6/tables.md`, `tradeoff_step6.png` | **Bước 6**: quét trọng số ZPD/Flow w (T8a–T8e) |
| `step7/tables.md`, `curve_step7.png`, `stopping_step7.png` | **Bước 7**: cold-start, RMSE theo số câu và quy tắc dừng (T7a–T7b) |
| `split/tables.md`, `ceiling_split.csv`, `runs_split.csv` | **Độ nhạy theo cách chia** + mức trần oracle + mức lợi chuẩn hóa (S1–S6) |
| `reproduce_followups.sh` | Chạy lại bước 6, bước 7 và phần chia 70/20/10 (khoảng 2,5 giờ, cần kết quả bước 5) |
| `make_step6.py`, `make_step7.py`, `make_split.py` | Sinh các bảng và hình tương ứng |
| `step8/tables.md`, `band_step8.png` | **Bước 8**: độ nhạy theo vùng ZPD, history + cold-start (T9a–T9f) |
| `reproduce_step8.sh`, `make_step8.py` | Chạy lại bước 8 (khoảng 53 phút; gồm cả w ∈ {0,25; 0,30; 0,35} của bước 6) và sinh bảng |
| `stats/tables.md`, `stats/stats.csv` | **Kiểm định thống kê** có ghép cặp, đơn vị là học sinh (66 phép so sánh, hiệu chỉnh Holm) |
| `make_stats.py` | Sinh `stats/*` từ output của bước 5 và bước 4 (khoảng 4 phút) |
| `stats/w_comparison.csv` | Kiểm định ghép cặp *w* = 1 so với *w* = 0,6 (Platt, 4 mô hình, tỉ lệ thuộc vùng và tỉ lệ đúng thực tế, Holm trên 8 phép so sánh). Script: `extra/w_stats.py` (đọc `outputs/vantien/step6_tradeoff/platt/w{0.6,1.0}`) |
| `stats/model_seed_variability.csv` | Độ biến thiên theo seed mô hình (`random_state` 12–16, chia dữ liệu seed 12, XGBoost và NCF, Platt) so với theo seed chia dữ liệu. Script: `extra/seedvar.sh` |
| `stats/sim_runs.csv`, `sim_summary.csv`, `sim_tests.csv` | Mô phỏng khởi đầu lạnh với năng lực thật đã biết: 5 bộ dữ liệu sinh từ mô hình Rasch (θ, β của oracle làm tham số thật), chạy 5 chiến lược; RMSE so với θ thật và so với θ tham chiếu, tỉ lệ thuộc vùng theo xác suất thật, kiểm định so với CAT (bootstrap theo học sinh, Wilcoxon, Holm trên 6 phép so sánh). Script: `extra/sim_make.py` → `extra/sim_run.sh` → `extra/sim_analyze.py` |
| `stats/second_dataset_history.csv`, `second_dataset_cold.csv` | **Elo và bộ dữ liệu thứ hai (ECPE)**: tóm tắt history-based (5 mô hình gồm Elo, AUC, ECE, tỉ lệ thuộc vùng / tỉ lệ đúng thực tế theo ML-only, ZPD + Platt với w = 0,6 và w = 1, chọn câu theo mục tiêu bằng Elo, mức trần, mức lợi chuẩn hóa) và cold-start (6 chính sách gồm Elo) trên cả hai bộ dữ liệu |
| `stats/elo_ecpe_tests.csv` | 48 kiểm định ghép cặp cho phần ECPE và Elo (cùng phương pháp với `make_stats.py`, Holm trong phạm vi file này) |
| `extra/ecpe_prepare.py`, `extra/elo_ecpe_configs.py`, `extra/run_elo_ecpe.sh`, `extra/elo_ecpe_stats.py` | Chuyển dữ liệu ECPE → sinh config → chạy toàn bộ (khoảng 1,5–2 giờ, 270 lần chạy) → sinh 3 CSV ở trên. Output thô: `outputs/vantien/elo_aeg/`, `outputs/vantien/ecpe/` |
| **`paper/PLAN.md`** | **Kế hoạch paper: bảng và hình chốt, vị trí từng mục, đóng góp C1–C4, phản hồi góp ý reviewer** |
| `paper/tables.md`, `paper/tables.tex` | 4 bảng chính T2–T5 (Markdown + LaTeX booktabs) |
| `paper/figures/` | Các hình chính đặt tên theo paper (Hình 2–5, A1), dạng `.pdf` và `.png` |
| `make_paper.py` | Sinh `paper/tables.*` và `paper/figures/` chỉ từ các CSV trong `results/` |
| **`paper/manuscript_jedm.pdf`**, `paper/manuscript_jedm_anon.pdf` | **Bản thảo tiếng Anh để nộp *Journal of Educational Data Mining* (JEDM; Scopus, SJR Q3)**, trình bày theo template JEDM: giấy Letter, lề 2,75/2,25 cm, Times 12pt, tiêu đề mục sans chữ hoa nhỏ đánh số, tóm tắt ≤ 250 từ giữa hai đường kẻ + "Keywords:", chú thích "Table N:" trên bảng và "Figure N:" dưới hình, tài liệu tham khảo kiểu ACM, số trang; thứ tự cuối bài: phụ lục → Acknowledgments → Declaration of generative AI → References. Mục 4.3 có bảng các phương pháp được so sánh (Bảng 3). Bản `_anon` bỏ tên tác giả, lời cảm ơn và URL kho mã (cho bình duyệt ẩn danh). Các chỗ `[...]` cần nhóm tác giả điền |
| `paper/latex_jedm/`, `paper/latex_jedm.zip` | LaTeX tự chứa theo bố cục JEDM (lớp `article` + geometry, newtx, helvet, titlesec; biên dịch pdfLaTeX trên Overleaf, không cần tệp lớp). Muốn dùng `jedm.cls` chính thức: thay phần mở đầu và khối tiêu đề, giữ phần thân (chưa biên dịch thử trên máy trạm vì không có LaTeX) |
| `paper/en/jedm.py` | Sinh bản JEDM: `PYTHONPATH=results/paper uv run --no-project --with reportlab --with pandas python -m en.jedm results results/paper/manuscript_jedm.pdf`. Dùng chung các mục 1–7 và phụ lục với bản Springer; `jedm_pdf.py`, `jedm_tex.py` là bộ dựng, `acm.py` chuyển tài liệu tham khảo APA → ACM |
| **`paper/manuscript_jedm_vi.pdf`** | **Bản tiếng Việt của bản JEDM** (cùng bố cục, tóm tắt, Bảng 3 và Mục 6 đã rút gọn; phông DejaVu) để gửi góp ý trước khi nộp. Sinh bằng `python -m vi.jedm results results/paper/manuscript_jedm_vi.pdf` (cùng tiền tố lệnh như `en.jedm`); tài liệu tham khảo giữ nguyên tiếng Anh, kiểu ACM |
| `paper/manuscript_en.pdf` | Bản thảo tiếng Anh theo quy định Springer Nature (*Education and Information Technologies*, SJR Q1 — không phải Q3 như ghi trước đây): tóm tắt 150–250 từ, mục Declarations, tài liệu tham khảo APA 7. Nội dung mục 1–7 giống bản JEDM (trừ tóm tắt và mục 4.3) |
| `paper/latex/`, `paper/latex.zip` | Mã nguồn LaTeX theo template Springer Nature (`sn-jnl`, kiểu APA) + hình vector, sinh cùng lúc với PDF. Trên Overleaf: mở "Springer Nature LaTeX Template", tải `main.tex` và thư mục `figures/` lên, biên dịch bằng pdfLaTeX (chưa biên dịch thử trên máy trạm vì không có LaTeX) |
| `paper/en/` | Sinh `manuscript_en.pdf` (kiểu trình bày Springer Nature) và `latex/`: `PYTHONPATH=results/paper uv run --no-project --with reportlab --with pandas python -m en.build results results/paper/manuscript_en.pdf`. Mọi bảng đọc từ CSV; Hình 1 tiếng Anh: `fig1_framework.py <out.png> en` |
| **`paper/manuscript_vi.pdf`** | **Bản thảo tiếng Việt, cùng cấu trúc với `manuscript_en.pdf`** (thay thế `draft_vi.pdf`; đã cập nhật các chỗ rút gọn mục 6, chưa có bảng phương pháp của bản JEDM): thuật ngữ chuẩn kèm thuật ngữ gốc tiếng Anh ở lần xuất hiện đầu, số thập phân dùng dấu phẩy, hình tiếng Việt từ `figures_vi.py` |
| `paper/vi/` | Sinh `manuscript_vi.pdf`: `PYTHONPATH=results/paper uv run --no-project --with reportlab --with pandas python -m vi.build results results/paper/manuscript_vi.pdf`. Dùng chung bộ dựng `en/` (bảng đọc từ CSV, đánh số bảng/hình theo khóa) |
| **`paper/draft_vi.pdf`** | **Bản thảo paper tiếng Việt (16 trang)**, văn phong học thuật, thuật ngữ chuẩn (thuật ngữ tiếng Anh trong ngoặc ở lần đầu). Mọi bảng sinh từ CSV trong `results/` |
| `paper/build_paper.py` | Sinh `draft_vi.pdf` (reportlab); số bảng/hình gán tự động theo khóa nên tham chiếu chéo không lệch |
| `paper/fig1_framework.py`, `paper/figures_vi.py` | Sinh Hình 1 (sơ đồ khung phương pháp) và bản tiếng Việt của các hình kết quả `figures/vi_hinh*.png/.pdf` (chạy lại đúng hàm vẽ gốc trên CSV, chỉ dịch nhãn và dùng dấu phẩy thập phân). Thứ tự hình trong bản thảo: 1 khung phương pháp, 2 độ tin cậy, 3 RMSE khởi đầu lạnh, 4 trọng số w, 5 vùng mục tiêu, A1 quy tắc dừng |

Cột trong CSV: `metric, label, mean, std (ddof=1), min, max, n`. `label` là tên mô hình (`rasch`, `xgb`, `knowledge_tracing`, `ncf`, `elo`) hoặc tên chính sách (`random`, `fixed`, `cat`, `weighted`, `filter`).

## Thiết lập

**History-based.** Mặc định là `--params-source auto`, tức là:

| Mô hình | Cách tune |
|---|---|
| XGBoost | Optuna 5 lượt, tối ưu F1 |
| KT | Optuna 40 lượt, tối ưu LogLoss |
| Rasch | Optuna 30 lượt, tối ưu LogLoss |
| NCF | Không tune (dùng tham số trong YAML) |

Xếp hạng top-2. Vùng ZPD là [0,55; 0,75] với mục tiêu p\* = 0,65, và **mọi cách xếp hạng đều được chấm theo cùng một vùng này**.

**Cold-start.** 80% học sinh dùng để hiệu chuẩn, 20% (770 học sinh) để đánh giá. Hỏi tối đa 10 câu. Năm chính sách:

| Chính sách | Lệnh |
|---|---|
| Ngẫu nhiên | `--strategy random` |
| Đề cố định | `--strategy fixed` (xếp theo Fisher information tính trên prior) |
| CAT | `--zpd-mode off` + `lambda_penalty: 0` |
| ZPD weighted | `--zpd-mode weighted` |
| ZPD filter | mặc định |

## Định nghĩa chỉ số

- `test_ml_*`: chất lượng dự đoán trên tập test (AUC, LogLoss, F1…).
- `zpd_top2_zpd_alignment_rate` (history) và `zpd_alignment_rate` (cold-start): **chỉ số tự báo**, tức tính bằng xác suất của chính mô hình hoặc selector. Một phần là đúng do cách đo (vòng tròn), nên **không dùng làm kết quả chính**.
- `ped_<ranking>_*` (history) và `oracle_*`, `realized_*` (cold-start): **chỉ số độc lập**.
  - `realized_accuracy`: tỉ lệ làm đúng thực tế của các câu được gợi ý hoặc được hỏi. Không cần mô hình nào. Gần 0,65 là tốt.
  - `oracle_in_band_rate`, `oracle_too_easy_rate`, `oracle_too_hard_rate`: tính bằng p = σ(θ − β) từ một mô hình Rasch "oracle" fit trên **toàn bộ** câu trả lời của mỗi học sinh. Oracle chỉ dùng để đánh giá, các mô hình không bao giờ thấy.
  - `<ranking>`: `random` (kỳ vọng của top-K ngẫu nhiên), `ml` (chỉ dùng mô hình), `zpd`, `flow` (sau khi rerank).

## Kết luận chính

1. **Rasch 1PL dự đoán ngang các mô hình phức tạp:** AUC 0,855, so với XGBoost 0,841, KT 0,841 và NCF 0,861 (T1).
2. **Xếp hạng chỉ theo mô hình chọn câu quá dễ:** 94% câu quá dễ, học sinh làm đúng 90%. Rerank bằng ZPD hoặc Flow nâng tỉ lệ câu nằm trong vùng lên khoảng 10 lần và kéo tỉ lệ làm đúng về gần 0,65 (T2, chia 50/20/30).
3. **Chỉ số tự báo gây hiểu nhầm:** KT có alignment tự báo cao nhất (0,93) nhưng khi đo độc lập chỉ đạt 0,29 ± 0,11. Mô hình có xác suất được hiệu chuẩn tốt (Rasch, NCF; LogLoss khoảng 0,46) thì rerank tốt nhất (T3).
4. **Cold-start: chọn câu thích ứng hơn baseline.** RMSE của θ: ngẫu nhiên 0,437, đề cố định 0,403, CAT 0,360, ZPD filter 0,333. ZPD filter tự báo 85,5% câu trong vùng nhưng đo bằng oracle chỉ còn 45,6%. Weighted bám mục tiêu tốt nhất (tỉ lệ làm đúng 0,655), còn filter cho θ chính xác nhất (T4).

## Bước 5: tune đều ngân sách và hiệu chỉnh xác suất

**Thiết lập.** Cả 4 mô hình đều được tune bằng Optuna **40 lượt, tối ưu LogLoss trên tập validation** (`--params-source tune --n-trials 40`). Bộ tham số tốt nhất được dùng lại nguyên vẹn cho ba cách hiệu chỉnh, nên ba cách dùng chung một mô hình gốc:

- `none`: không hiệu chỉnh.
- `platt`: hồi quy logistic trên logit(p), 2 tham số.
- `isotonic`: hàm bậc thang không giảm.

Bộ hiệu chỉnh được fit trên dự đoán của tập validation và **không bao giờ thấy tập test**. Chia 50/20/30, seed 12–16, top-2. Chỉ số hiệu chỉnh tính trên tập test: ECE (10 bin đều), Brier.

**Kiểm tra tính đúng đắn.** Platt không đổi thứ tự dự đoán, nên AUC phải giữ nguyên. Chênh lệch AUC lớn nhất giữa `none` và `platt` qua 20 cặp (mô hình × seed) là 1,7e-9, nghĩa là mô hình gốc được dựng lại đúng từ checkpoint tune.

**Kết luận.**

5. **Tune đều thu hẹp khoảng cách, thứ hạng dự đoán gần như giữ nguyên (T5a, T5b).** XGBoost được lợi nhiều nhất: AUC 0,832 → 0,845, LogLoss 0,517 → 0,481. Rasch và KT không đổi (trước đó đã tune theo LogLoss). Thứ hạng AUC: NCF 0,857 > Rasch 0,851 > XGBoost 0,845 > KT 0,837, với các khoảng cách nhỏ (≤ 0,02).
6. **KT hiệu chỉnh kém, đúng hình chữ S** (ECE 0,120; dự đoán bị nén về giữa, xem hình). Platt sửa được: ECE 0,120 → 0,021, LogLoss 0,542 → 0,492. Kéo theo rerank ZPD tốt hơn và ổn định hơn hẳn: tỉ lệ câu trong vùng 0,288 ± 0,111 → 0,375 ± 0,011 (T6a). XGBoost cũng được lợi nhẹ (0,398 → 0,424). Rasch và NCF vốn đã hiệu chỉnh tốt (ECE ≤ 0,02) nên gần như không đổi.
7. **ECE thấp chưa đủ: isotonic có ECE thấp nhất nhưng rerank kém hơn Platt** (Rasch: tỉ lệ trong vùng 0,481 → 0,450). Nguyên nhân đã được kiểm tra: isotonic là hàm bậc thang, chỉ cho ra 114 giá trị xác suất khác nhau trên 34.650 cặp (học sinh, câu hỏi) (Rasch, seed 12). Trung bình 21,7% số câu ứng viên của một học sinh bị hòa xác suất với một câu khác, và thứ tự giữa chúng bị quyết định theo thứ tự dòng dữ liệu. Platt và `none` hầu như không có hòa. **Khuyến nghị cho framework: dùng Platt** (trơn, đơn điệu chặt) khi rerank theo giá trị xác suất.
8. **Rerank vẫn là đóng góp chính, hiệu chỉnh là điều kiện cần.** Xếp hạng chỉ theo mô hình: 4,7–6,0% câu trong vùng, tỉ lệ làm đúng khoảng 0,90 với mọi mô hình. ZPD rerank với Platt: 37,5–48,1% câu trong vùng (ngẫu nhiên là 14,7%). Sau rerank, tỉ lệ làm đúng vẫn khoảng 0,69–0,71, cao hơn mục tiêu 0,65 (lệch về phía quá dễ, tỉ lệ quá dễ 0,39–0,46), nên trọng số ZPD/Flow cần được quét (bước 6).

## Bước 6: quét trọng số ZPD/Flow (w)

**Thiết lập.** Điểm rerank = (1 − w)·P + w·điểm vùng, với w ∈ {0; 0,2; 0,25; 0,30; 0,35; 0,4; 0,6; 0,8; 1} (ba giá trị 0,25–0,35 được chạy thêm ở bước 8). Trong YAML, trọng số mặc định là ZPD 0,6 và Flow 0,5. Chia 50/20/30, dùng lại tham số đã tune ở bước 5 (không tune lại), chưa hiệu chỉnh và có Platt; 360 lần chạy.

**Kiểm tra.** Tại w = 0, ZPD rerank cho đúng kết quả của xếp hạng chỉ theo ML. Tại w = 0,6, kết quả trùng khớp với bước 5 (ví dụ Rasch 0,481, KT 0,288 và 0,375).

**Kết luận.**

9. **Có ngưỡng chuyển pha sắc nét giữa w = 0,25 và 0,30.** Tại w = 0,25, kết quả vẫn giống hệt chỉ theo ML; tại w = 0,30, tỉ lệ trong vùng nhảy lên 0,35 (Rasch). Lý do: điểm vùng của câu dễ không bằng 0 (giảm tuyến tính trong khoảng `outside_tolerance`), nên câu dễ (p ≈ 0,95) vẫn thắng câu đúng tâm vùng cho đến khi w đủ lớn. **Hệ quả cho framework:** cần w ≥ 0,3, nếu không ZPD không có tác dụng.
10. **ZPD: w càng lớn càng tốt, không có điểm đánh đổi trong đánh giá offline.** Rasch: tỉ lệ trong vùng 0,423 (w = 0,4) → 0,505 (w = 1); tỉ lệ làm đúng 0,736 → 0,646 (mục tiêu 0,65). Chỉ số dự đoán không phụ thuộc w. Trọng số mặc định 0,6 đã gần vùng bão hòa.
11. **Flow đạt đỉnh ở w ≈ 0,6–0,8** (Rasch 0,503 và 0,499). Tỉ lệ làm đúng chạm mục tiêu 0,60 của Flow ở w ≈ 0,8.
12. **Hiệu chỉnh xác suất chỉ tạo khác biệt cho KT** (ở mọi w ≥ 0,4) và cho XGBoost (nhẹ). Rasch và NCF gần như không đổi.

## Bước 7: cold-start, độ dài bài và quy tắc dừng

**Thiết lập.** Ngưỡng phương sai ∈ {0,01; 0,25; 0,30; 0,35; 0,40; 0,50} × số câu tối đa ∈ {10; 20}, cho CAT, ZPD filter và ZPD weighted. Thêm random và fixed ở cấu hình (0,01; 20). Tổng 190 lần chạy, 5 seed. Đường cong RMSE theo số câu được dựng lại từ `step_trace.csv` (prior N(0, 1), lưới 81 điểm). Kết quả dựng lại khớp với ước lượng cuối của pipeline với sai số < 1e-5 (script tự kiểm tra).

**Kết luận.**

13. **ZPD cho θ chính xác hơn CAT khi bài ngắn (T7a).** Ở 5 câu: filter 0,463, weighted 0,472, CAT 0,511, fixed 0,529, random 0,566. Các chiến lược hội tụ từ khoảng 16 câu trở đi. Ở 20 câu CAT nhỉnh hơn (0,182 so với 0,188–0,194), vì khi đó cả ba đã dùng 2/3 ngân hàng 30 câu. CAT lệch âm ổn định (bias ≈ −0,09).
14. **Quy tắc dừng mặc định (phương sai < 0,25, tối đa 10 câu) không bao giờ kích hoạt.** Phương sai hậu nghiệm sau n câu ≈ 1/(1 + 0,2n), tức 0,33 ở 10 câu. Để dừng sớm khi tối đa 10 câu, ngưỡng phải ≥ 0,35. Ví dụ ZPD weighted với ngưỡng 0,40: trung bình 8,1 câu (ít hơn 19%), RMSE 0,381 (so với 0,348), tỉ lệ trong vùng 0,515 (so với 0,466), tỉ lệ làm đúng 0,652.
15. **Lợi ích sư phạm giảm khi bài dài** (hình `stopping_step7.png`, bên phải). Tỉ lệ câu trong vùng khoảng 0,50 ở 5–8 câu nhưng chỉ còn 0,25 ở 20 câu, như nhau cho mọi chiến lược, vì ngân hàng nhỏ hết câu phù hợp.

## Độ nhạy theo cách chia (70/20/10 so với 50/20/30)

**Thiết lập.** Giống bước 5 (tune 40 lượt theo LogLoss; chưa hiệu chỉnh và Platt), nhưng chia theo cấu hình gốc 70/20/10. **Mức trần** là tỉ lệ trong vùng tốt nhất mà một cách chọn top-2 hoàn hảo có thể đạt, tính theo cùng oracle trên tập câu ứng viên của từng seed. **Mức lợi chuẩn hóa** = (đạt được − ngẫu nhiên) / (mức trần − ngẫu nhiên): 0 là bằng ngẫu nhiên, 1 là chạm trần.

**Kết luận.**

16. **Dự đoán: thứ hạng mô hình không đổi (S2).** 70/20/10 có nhiều dữ liệu train hơn nên AUC cao hơn 0,004–0,008 (NCF 0,862 > Rasch 0,855 > XGBoost 0,853 > KT 0,841). Độ lệch chuẩn gấp khoảng 2 lần do tập test nhỏ.
17. **Xếp hạng: 70/20/10 gần như không đánh giá được (S1).** Chỉ có 4 câu ứng viên mỗi học sinh, 52% học sinh không có câu nào trong vùng, mức trần chỉ còn 0,293, so với 0,599 ở 50/20/30. Xếp hạng chỉ theo ML cho kết quả bằng ngẫu nhiên, và 4 mô hình bị dồn vào khoảng 0,24–0,28.
18. **Mức lợi chuẩn hóa cho cùng thứ tự ở cả hai cách chia (S5):** Rasch (0,74 / 0,92) > NCF ≈ XGBoost + Platt > KT + Platt (0,50 / 0,64). Ở 50/20/30, **xếp hạng chỉ theo ML có mức lợi âm** (−0,19 đến −0,22), tức tệ hơn chọn ngẫu nhiên (S6). Ngoại lệ: ở 70/20/10, KT chưa hiệu chỉnh (0,70 ± 0,14) nhỉnh hơn KT + Platt (0,64 ± 0,02), nhưng phương sai lớn và chỉ có 4 câu ứng viên.
19. **Khuyến nghị:** dùng 50/20/30 cho kết quả chính, 70/20/10 làm phân tích độ nhạy, và báo cáo kèm mức trần cùng mức lợi chuẩn hóa.

## Bước 8: độ nhạy theo vùng ZPD

**Thiết lập.** Năm vùng [dưới, trên] với mục tiêu p\*:

| Vùng | Khoảng | p\* |
|---|---|---|
| khó | [0,45; 0,65] | 0,55 |
| hẹp | [0,60; 0,70] | 0,65 |
| mặc định | [0,55; 0,75] | 0,65 |
| rộng | [0,50; 0,80] | 0,65 |
| dễ | [0,65; 0,85] | 0,75 |

Vùng được dùng cho cả việc chọn câu lẫn việc chấm điểm. Câu hỏi được kiểm tra: giáo viên đặt vùng nào thì framework có bám được vùng đó không? History dùng w = 0,6, tham số bước 5, chưa hiệu chỉnh và Platt (160 lần chạy mới). Cold-start dùng filter, weighted, CAT, random, tối đa 10 câu (80 lần chạy mới). Vùng mặc định lấy từ bước 5 (history) và bước 4 (cold-start). Mỗi vùng có mức trần riêng.

**Kết luận.**

20. **Mức lợi chuẩn hóa ổn định theo vùng (T9b).** Rasch 0,72–0,79, NCF 0,60–0,73, XGBoost + Platt 0,60–0,67, KT + Platt 0,49–0,58 với cả 5 vùng. Thứ tự các mô hình không đổi. Kết quả không phụ thuộc vào việc chọn vùng.
21. **History: tỉ lệ làm đúng đi theo mục tiêu nhưng lệch lên khoảng +0,03–0,05 khi w = 0,6 (T9c).** Vùng khó: 0,58–0,61 (mục tiêu 0,55); vùng dễ: 0,80 (mục tiêu 0,75). Độ rộng vùng (hẹp, mặc định, rộng) gần như không ảnh hưởng, vì điểm vùng tập trung quanh p\*. Độ lệch đến từ thành phần (1 − w)·P, vốn kéo về phía câu dễ. Ở bước 6, w = 1 loại bỏ được độ lệch này.
22. **Cold-start: ZPD weighted bám mục tiêu gần như chính xác (T9e).** Tỉ lệ làm đúng 0,542 / 0,655 / 0,655 / 0,655 / 0,757 so với mục tiêu 0,55 / 0,65 / 0,65 / 0,65 / 0,75. Filter thấp hơn mục tiêu (câu hơi khó). CAT luôn ở 0,49 vì nhắm p ≈ 0,5 bất kể vùng, nên với vùng dễ CAT chỉ có 0,207 câu trong vùng, ngang ngẫu nhiên.
23. **Đánh đổi thật giữa mục tiêu sư phạm và độ chính xác đo lường xuất hiện khi p\* xa 0,5 (T9f).** Với vùng dễ (p\* = 0,75), RMSE của θ là 0,389–0,406, kém CAT (0,360). Lý do: câu dễ mang ít thông tin Fisher hơn. Với vùng khó (p\* = 0,55), ZPD weighted còn tốt hơn CAT (0,334). Đây là điểm nên đưa vào phần Discussion.

## Kiểm định thống kê

**Phương pháp** (`stats/tables.md`):
- Đơn vị là học sinh. Ước lượng = trung bình qua seed của hiệu A − B, bằng đúng hiệu của các giá trị trung bình đã báo cáo.
- Khoảng tin cậy 95% bằng cluster bootstrap theo học sinh, 2000 lần. History dùng chung một mẫu học sinh cho cả 5 seed; cold-start lấy mẫu riêng từng seed, vì học sinh đánh giá khác nhau giữa các seed.
- p-value bằng Wilcoxon signed-rank trên hiệu trung bình của từng học sinh. AUC và θ RMSE dùng p từ bootstrap, có mức sàn 1/B.
- Hiệu chỉnh Holm cho toàn bộ 66 phép so sánh.

**Kết luận.**

24. **Mọi hiệu ứng rerank đều có ý nghĩa thống kê** (H1, p_Holm < 0,001 cho cả 32 phép so sánh). Ví dụ Rasch: ZPD so với ML-only +0,434 [0,428; 0,441]; ZPD so với ngẫu nhiên +0,334.
25. **Hiệu chỉnh Platt (H2):** KT +0,088 [0,083; 0,092] và XGBoost +0,026 có ý nghĩa. Rasch không đổi (p = 0,44). NCF giảm nhẹ −0,012 nhưng có ý nghĩa, nên không khuyến nghị Platt cho mô hình vốn đã hiệu chỉnh tốt.
26. **So sánh mô hình (H3, H4):**
    - AUC: mọi cặp đều khác nhau có ý nghĩa (p_Holm ≈ 0,011), nhưng độ lớn chỉ 0,006–0,020.
    - Tỉ lệ trong vùng: Rasch tốt hơn các mô hình khác +0,049 đến +0,105. XGBoost và NCF gần như ngang nhau (−0,008, p_Holm = 0,042).
27. **Cold-start (C1):**
    - ZPD filter có θ chính xác hơn CAT (−0,027 [−0,037; −0,017], p_Holm = 0,007). ZPD weighted **không khác CAT có ý nghĩa** về RMSE (−0,011, p_Holm = 0,12).
    - Cả hai biến thể ZPD đều có nhiều câu trong vùng hơn CAT (+0,075 và +0,085) và tỉ lệ làm đúng cao hơn (+0,12 và +0,17).
    - Vậy weighted tăng lợi ích sư phạm mà không làm giảm độ chính xác đo lường so với CAT.

## Bộ dữ liệu thứ hai (ECPE) và baseline Elo

**Thay đổi trong thư viện.**
- `pedago_ml/ml_models/elo.py`: `EloModel` (mô hình dự đoán thứ năm, `--model elo`): P = σ(θ_u − d_i), cập nhật θ += K(n)(y − p), d −= K(n)(y − p), K(n) = α/(1 + βn) (Pelánek, 2016). Dữ liệu không có thứ tự thời gian, nên duyệt các câu trả lời train theo một thứ tự ngẫu nhiên cố định (`random_state`). α, β tune bằng Optuna 40 lượt theo LogLoss như các mô hình khác.
- `pedago_ml/psychometrics/elo.py` và `--strategy elo` ở cold-start: θ học sinh bắt đầu từ 0, cập nhật bằng Elo với β đã hiệu chuẩn, mỗi bước chọn câu có p gần 0,65 nhất. K được chọn bằng tìm kiếm lưới trên 1.000 học sinh hiệu chuẩn (LogLoss trên các câu chưa hỏi sau 10 câu).
- Config: `elo_config` (history), `selector_config.elo` (cold-start). Test: `tests/test_elo.py`.

**Baseline Elo ở history-based** là Elo chưa hiệu chỉnh + ZPD với w = 1. Vì vùng [0,55; 0,75] đối xứng quanh p\* = 0,65, cách này tương đương chọn câu có p gần mục tiêu nhất.

**ECPE** (Examination for the Certificate of Proficiency in English, phần ngữ pháp): 28 câu, Q-matrix 3 kỹ năng (A hình thái – cú pháp, B liên kết, C từ vựng), tỉ lệ đúng chung 0,715 (dễ hơn dữ liệu toán). Chia 14/5/9 câu mỗi học sinh, mọi thiết lập khác giữ nguyên.

**Kết luận.**

28. **Kết quả chính lặp lại trên ECPE.** Xếp hạng chỉ theo ML lại kém ngẫu nhiên (Rasch: −0,171). ZPD + Platt nâng tỉ lệ thuộc vùng thêm 0,346–0,526 với cả 5 mô hình (p_Holm < 0,001), mức lợi chuẩn hóa 0,37–0,70. Rasch vẫn đứng đầu (hơn NCF +0,017). Platt chỉ có ích rõ với Mastery-LR (+0,016, p_Holm = 0,006). Cold-start: CAT tốt hơn random và đề cố định; ZPD weighted có cùng RMSE với CAT (+0,000 [−0,011; 0,012]) nhưng tỉ lệ thuộc vùng cao hơn +0,092.
29. **Elo ở history-based ≈ trường hợp riêng của khung phương pháp.** Elo dự đoán ngang Rasch (AUC 0,851 / 0,743). Chọn câu theo mục tiêu bằng Elo đạt 0,499 (toán) và 0,641 (ECPE). Khung phương pháp với w = 0,6 thấp hơn trên dữ liệu toán (−0,018), với w = 1 cao hơn một chút trên cả hai bộ (+0,006 và +0,008, p_Holm < 0,001).
30. **Elo ở cold-start: tùy dữ liệu.** Dữ liệu toán: RMSE của Elo (0,333) bằng filter và tốt hơn weighted (+0,015 cho weighted). ECPE: Elo kém chính xác hơn rõ (weighted thấp hơn 0,033, p_Holm = 0,007) và lệch âm (−0,098), dù tỉ lệ thuộc vùng nhỉnh hơn (+0,016). Lưu ý: θ tham chiếu là trung bình hậu nghiệm Rasch, có thể thiên vị các chính sách dựa trên hậu nghiệm.

Bản thảo: mục 5.8 (Bảng 10) và 5.9 (Bảng 11) trong `manuscript_en.pdf` và `manuscript_vi.pdf` (Bảng 11 và 12 trong `manuscript_jedm.pdf`).

## Lưu ý khi viết paper

- **Ngân sách tune ở bước 4 chưa đều** (xem bảng Thiết lập). Bước 5 đã tune đều (40 lượt, LogLoss cho cả 4 mô hình); khi so sánh mô hình trong paper, hãy dùng số của bước 5.
- **Oracle là một mô hình Rasch**, nên có thể thiên vị predictor Rasch. Tuy vậy NCF (không phải Rasch) cũng đứng đầu, và `realized_accuracy` (không cần mô hình) cho cùng thứ tự. Nên ghi điểm này trong mục Limitations.
- **"70/20/10" thực chất là 21/5/4 câu mỗi học sinh** (70% / 16,7% / 13,3%), không phải 21/6/3. Nguyên nhân là lỗi số thực trong `pedago_ml/features/splitter.py`: hàm này lấy `floor(n·(train+val))`, mà 0,7 + 0,2 = 0,8999… nên 30 × 0,9 bị làm tròn xuống 26. Cách chia 50/20/30 không bị ảnh hưởng (đúng 15/6/9). Trong paper cần ghi tỉ lệ thực tế, hoặc sửa splitter (ví dụ làm tròn trước khi floor) rồi chạy lại phần 70/20/10. Với 4 câu ứng viên, "top-2" gần như không còn là bài toán xếp hạng (S1). Nên dùng chia 50/20/30 cho các kết quả xếp hạng.
- **Cold-start: quy tắc dừng mặc định không bao giờ kích hoạt** (đã quét ở bước 7). Trong paper, hãy chọn một trong hai cách: (a) mô tả là bài cố định 10 câu, hoặc (b) dùng ngưỡng 0,35–0,40 và báo cáo số câu trung bình.
- **Khoảng tin cậy 95% của θ quá bảo thủ** (độ phủ 0,99–1,00; độ lệch chuẩn hậu nghiệm khoảng 0,56 trong khi RMSE khoảng 0,35 ở 10 câu). Có hai nguyên nhân: θ oracle được ước lượng từ cả 30 câu, gồm cả những câu đã hỏi (nên RMSE đo được là "mức đồng thuận với ước lượng từ cả bài", lạc quan hơn sai số thật); và prior N(0, 1) rộng hơn phân phối θ oracle. Cần ghi vào phần Limitations.
- **Ngân hàng câu hỏi nhỏ (30 câu)** làm giới hạn cả cold-start (bước 7, kết luận 15) lẫn mức trần xếp hạng (S1).
- **Hai bộ dữ liệu** (toán 30 câu và ECPE 28 câu), đều nhỏ, không có thứ tự thời gian; toàn bộ là mô phỏng offline.

## Tái tạo

```bash
# từ thư mục gốc repo, ở nhánh paper_results (hoặc commit 3529fea), data ở data/AEGlobal/
bash results/reproduce_step4.sh outputs/$USER/step4
python results/make_tables.py outputs/$USER/step4 > /tmp/tables.md   # so với results/step4/tables.md

# bước 5 (commit 9d433c3 trở lên); bảng + hình ghi vào outputs/$USER/step5/tables/
bash results/reproduce_step5.sh outputs/$USER/step5

# bước 6, bước 7, chia 70/20/10 (cần bước 5); bảng và hình ghi vào outputs/$USER/step{6,7}_results, split_results
bash results/reproduce_followups.sh outputs/$USER outputs/$USER/step5

# bước 8 (cần bước 5 và cold-start của bước 4), rồi kiểm định thống kê
bash results/reproduce_step8.sh outputs/$USER outputs/$USER/step5
python results/make_stats.py outputs/$USER/step5 outputs/$USER/step4/cold_start outputs/$USER/stats_results

# Elo + ECPE (cần bước 4, 5, 6); dữ liệu ECPE theo hướng dẫn trong extra/ecpe_prepare.py
uv run --no-project --with rdata --with pandas python results/extra/ecpe_prepare.py edmdata/data outputs/$USER/ecpe/data
python results/extra/elo_ecpe_configs.py outputs/$USER/elo_aeg/configs outputs/$USER/ecpe/configs
OUT=outputs/$USER bash results/extra/run_elo_ecpe.sh
python results/extra/elo_ecpe_stats.py outputs/$USER results/stats
```

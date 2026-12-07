# Kết quả thực nghiệm cho paper

Thư mục này lưu các **số liệu tổng hợp** dùng để viết paper. Mỗi số là trung bình ± độ lệch chuẩn qua 5 seed. Kết quả thô (`outputs/`, khoảng 250 MB) không được đưa lên git, nhưng có thể tái tạo lại bằng script bên dưới.

## Nguồn gốc

| Thành phần | Giá trị |
|---|---|
| Code tạo ra kết quả | Bước 4: commit `3529fea` (nhánh `independent_eval`). Bước 5: commit `9d433c3` (nhánh `calibration_tuning`; đã đối chiếu từng byte với code lúc chạy). Nhánh `paper_results` = các commit đó + thư mục này |
| Data | Thư mục Google Drive `AEGlobal` (https://drive.google.com/drive/folders/172F3tGx_HuNgChDQSFbPAwUMPR7xX7PU), tải về `data/AEGlobal/` |
| `full_data.csv` (3.850 học sinh × 30 câu) | sha256 `4dea7160255500682cd10d7f678c278fe2e97420cd930b2c6476f810aa9c5dcc` |
| `item_specification.csv` | sha256 `965c7041c45891b86d04cd1f23eb18b63baa0733bc2b6070db0cf77f663eb0df` |
| Seed | 12, 13, 14, 15, 16 (`--seed`; 12 là mặc định cũ) |
| Ngày chạy | Bước 4: 2026-12-07. Bước 5: 2026-12-07 22:39 → 2026-12-08 00:12 (92 phút). Server `/srv/pedago_ml`, GPU RTX 2080 Ti (chỉ NCF dùng GPU) |

## File

| File | Nội dung |
|---|---|
| `step4/tables.md` | **Các bảng chính để đưa vào paper** (T1–T4), sinh tự động từ CSV |
| `step4/summary_history_based.csv` | History-based, chia 70/20/10 (3 câu test mỗi học sinh): 4 mô hình |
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

Cột trong CSV: `metric, label, mean, std (ddof=1), min, max, n`. `label` là tên mô hình (`rasch`, `xgb`, `knowledge_tracing`, `ncf`) hoặc tên chính sách (`random`, `fixed`, `cat`, `weighted`, `filter`).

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

## Lưu ý khi viết paper

- **Ngân sách tune ở bước 4 chưa đều** (xem bảng Thiết lập). Bước 5 đã tune đều (40 lượt, LogLoss cho cả 4 mô hình); khi so sánh mô hình trong paper, hãy dùng số của bước 5.
- **Oracle là một mô hình Rasch**, nên có thể thiên vị predictor Rasch. Tuy vậy NCF (không phải Rasch) cũng đứng đầu, và `realized_accuracy` (không cần mô hình) cho cùng thứ tự. Nên ghi điểm này trong mục Limitations.
- **Chia 70/20/10 chỉ để lại 3 câu test mỗi học sinh**, nên "top-2" gần như không còn là bài toán xếp hạng (T2d). Nên dùng chia 50/20/30 cho các kết quả xếp hạng.
- **Cold-start chưa bao giờ dừng sớm.** Số câu đã hỏi luôn bằng 10, vì ngưỡng phương sai 0,25 không đạt được. Cần quét lại ngưỡng này.
- **Chỉ có một bộ dữ liệu** (30 câu, không có thứ tự thời gian), và toàn bộ là mô phỏng offline.

## Tái tạo

```bash
# từ thư mục gốc repo, ở nhánh paper_results (hoặc commit 3529fea), data ở data/AEGlobal/
bash results/reproduce_step4.sh outputs/$USER/step4
python results/make_tables.py outputs/$USER/step4 > /tmp/tables.md   # so với results/step4/tables.md

# bước 5 (commit 9d433c3 trở lên); bảng + hình ghi vào outputs/$USER/step5/tables/
bash results/reproduce_step5.sh outputs/$USER/step5
```

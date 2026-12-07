# Kết quả thực nghiệm cho paper

Thư mục này lưu các **số liệu tổng hợp** dùng để viết paper. Mỗi số là trung bình ± độ lệch chuẩn qua 5 seed. Kết quả thô (`outputs/`, khoảng 250 MB) không được đưa lên git, nhưng có thể tái tạo lại bằng script bên dưới.

## Nguồn gốc

| Thành phần | Giá trị |
|---|---|
| Code tạo ra kết quả | commit `3529fea` (nhánh `independent_eval`). Nhánh `paper_results` = commit đó + thư mục này |
| Data | Thư mục Google Drive `AEGlobal` (https://drive.google.com/drive/folders/172F3tGx_HuNgChDQSFbPAwUMPR7xX7PU), tải về `data/AEGlobal/` |
| `full_data.csv` (3.850 học sinh × 30 câu) | sha256 `4dea7160255500682cd10d7f678c278fe2e97420cd930b2c6476f810aa9c5dcc` |
| `item_specification.csv` | sha256 `965c7041c45891b86d04cd1f23eb18b63baa0733bc2b6070db0cf77f663eb0df` |
| Seed | 12, 13, 14, 15, 16 (`--seed`; 12 là mặc định cũ) |
| Ngày chạy | 2026-12-07, server `/srv/pedago_ml`, GPU RTX 2080 Ti (chỉ NCF dùng GPU) |

## File

| File | Nội dung |
|---|---|
| `step4/tables.md` | **Các bảng chính để đưa vào paper** (T1–T4), sinh tự động từ CSV |
| `step4/summary_history_based.csv` | History-based, chia 70/20/10 (3 câu test mỗi học sinh): 4 mô hình |
| `step4/summary_history_based_test30.csv` | History-based, chia 50/20/30 (9 câu test mỗi học sinh): 4 mô hình |
| `step4/summary_cold_start.csv` | Cold-start: 5 chính sách chọn câu |
| `reproduce_step4.sh` | Chạy lại toàn bộ (khoảng 15 phút) |
| `make_tables.py` | Sinh `tables.md` từ các CSV |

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

## Lưu ý khi viết paper

- **Ngân sách tune chưa đều** (xem bảng Thiết lập), nên XGBoost có thể đang bị đánh giá thấp. Cần tune đều trước khi khẳng định thứ hạng giữa các mô hình.
- **Oracle là một mô hình Rasch**, nên có thể thiên vị predictor Rasch. Tuy vậy NCF (không phải Rasch) cũng đứng đầu, và `realized_accuracy` (không cần mô hình) cho cùng thứ tự. Nên ghi điểm này trong mục Limitations.
- **Chia 70/20/10 chỉ để lại 3 câu test mỗi học sinh**, nên "top-2" gần như không còn là bài toán xếp hạng (T2d). Nên dùng chia 50/20/30 cho các kết quả xếp hạng.
- **Cold-start chưa bao giờ dừng sớm.** Số câu đã hỏi luôn bằng 10, vì ngưỡng phương sai 0,25 không đạt được. Cần quét lại ngưỡng này.
- **Chỉ có một bộ dữ liệu** (30 câu, không có thứ tự thời gian), và toàn bộ là mô phỏng offline.

## Tái tạo

```bash
# từ thư mục gốc repo, ở nhánh paper_results (hoặc commit 3529fea), data ở data/AEGlobal/
bash results/reproduce_step4.sh outputs/$USER/step4
python results/make_tables.py outputs/$USER/step4 > /tmp/tables.md   # so với results/step4/tables.md
```

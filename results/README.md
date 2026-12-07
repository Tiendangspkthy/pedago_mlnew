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
| Ngày chạy | Bước 4: 2026-12-07. Bước 5: 2026-12-07 22:39 → 2026-12-08 00:12 (92 phút). Bước 7, bước 6, chia 70/20/10: 2026-12-08 00:12 → 02:36. Server `/srv/pedago_ml`, GPU RTX 2080 Ti (chỉ NCF dùng GPU) |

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

## Bước 6: quét trọng số ZPD/Flow (w)

**Thiết lập.** Điểm rerank = (1 − w)·P + w·điểm vùng, với w ∈ {0; 0,2; 0,4; 0,6; 0,8; 1}. Trong YAML, trọng số mặc định là ZPD 0,6 và Flow 0,5. Chia 50/20/30, dùng lại tham số đã tune ở bước 5 (không tune lại), chưa hiệu chỉnh và có Platt; 240 lần chạy.

**Kiểm tra.** Tại w = 0, ZPD rerank cho đúng kết quả của xếp hạng chỉ theo ML. Tại w = 0,6, kết quả trùng khớp với bước 5 (ví dụ Rasch 0,481, KT 0,288 và 0,375).

**Kết luận.**

9. **Có ngưỡng chuyển pha giữa w = 0,2 và 0,4.** Tại w = 0,2, kết quả giống hệt chỉ theo ML. Lý do: một câu dễ (p ≈ 0,95) vẫn thắng một câu đúng tâm vùng (p ≈ 0,65, điểm vùng 1) khi 0,3·(1 − w) > w, tức w < khoảng 0,23.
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

## Lưu ý khi viết paper

- **Ngân sách tune ở bước 4 chưa đều** (xem bảng Thiết lập). Bước 5 đã tune đều (40 lượt, LogLoss cho cả 4 mô hình); khi so sánh mô hình trong paper, hãy dùng số của bước 5.
- **Oracle là một mô hình Rasch**, nên có thể thiên vị predictor Rasch. Tuy vậy NCF (không phải Rasch) cũng đứng đầu, và `realized_accuracy` (không cần mô hình) cho cùng thứ tự. Nên ghi điểm này trong mục Limitations.
- **"70/20/10" thực chất là 21/5/4 câu mỗi học sinh** (70% / 16,7% / 13,3%), không phải 21/6/3. Nguyên nhân là lỗi số thực trong `pedago_ml/features/splitter.py`: hàm này lấy `floor(n·(train+val))`, mà 0,7 + 0,2 = 0,8999… nên 30 × 0,9 bị làm tròn xuống 26. Cách chia 50/20/30 không bị ảnh hưởng (đúng 15/6/9). Trong paper cần ghi tỉ lệ thực tế, hoặc sửa splitter (ví dụ làm tròn trước khi floor) rồi chạy lại phần 70/20/10. Với 4 câu ứng viên, "top-2" gần như không còn là bài toán xếp hạng (S1). Nên dùng chia 50/20/30 cho các kết quả xếp hạng.
- **Cold-start: quy tắc dừng mặc định không bao giờ kích hoạt** (đã quét ở bước 7). Trong paper, hãy chọn một trong hai cách: (a) mô tả là bài cố định 10 câu, hoặc (b) dùng ngưỡng 0,35–0,40 và báo cáo số câu trung bình.
- **Khoảng tin cậy 95% của θ quá bảo thủ** (độ phủ 0,99–1,00; độ lệch chuẩn hậu nghiệm khoảng 0,56 trong khi RMSE khoảng 0,35 ở 10 câu). Có hai nguyên nhân: θ oracle được ước lượng từ cả 30 câu, gồm cả những câu đã hỏi (nên RMSE đo được là "mức đồng thuận với ước lượng từ cả bài", lạc quan hơn sai số thật); và prior N(0, 1) rộng hơn phân phối θ oracle. Cần ghi vào phần Limitations.
- **Ngân hàng câu hỏi nhỏ (30 câu)** làm giới hạn cả cold-start (bước 7, kết luận 15) lẫn mức trần xếp hạng (S1).
- **Chỉ có một bộ dữ liệu** (30 câu, không có thứ tự thời gian), và toàn bộ là mô phỏng offline.

## Tái tạo

```bash
# từ thư mục gốc repo, ở nhánh paper_results (hoặc commit 3529fea), data ở data/AEGlobal/
bash results/reproduce_step4.sh outputs/$USER/step4
python results/make_tables.py outputs/$USER/step4 > /tmp/tables.md   # so với results/step4/tables.md

# bước 5 (commit 9d433c3 trở lên); bảng + hình ghi vào outputs/$USER/step5/tables/
bash results/reproduce_step5.sh outputs/$USER/step5

# bước 6, bước 7, chia 70/20/10 (cần bước 5); bảng và hình ghi vào outputs/$USER/step{6,7}_results, split_results
bash results/reproduce_followups.sh outputs/$USER outputs/$USER/step5
```

# Kế hoạch bảng, hình và cấu trúc paper

Tài liệu này chốt **bảng nào, hình nào đưa vào paper**, nằm ở mục nào, chứng minh đóng góp nào và trả lời góp ý nào của reviewer. Các số liệu được sinh tự động:

```bash
python results/make_paper.py results   # -> paper/tables.md, paper/tables.tex, paper/figures/
```

Mọi số là trung bình ± độ lệch chuẩn qua 5 seed (12–16). Code nằm ở nhánh `paper_results`; nguồn gốc và cách tái tạo xem `results/README.md`.

## 1. Thông điệp chính

> Gợi ý câu hỏi chỉ dựa trên độ chính xác dự đoán là **không phù hợp về sư phạm**: kém cả chọn ngẫu nhiên. Một lớp ràng buộc sư phạm (ZPD/Flow), đặt lên trên **bất kỳ** mô hình dự đoán nào và đi kèm hiệu chỉnh xác suất, thu hẹp phần lớn khoảng cách tới mức trần. Ở giai đoạn cold-start, chọn câu theo ZPD có trọng số bám đúng độ khó mục tiêu mà không làm giảm độ chính xác đo lường so với CAT. Muốn biết các kết luận này có đúng hay không, cần một quy trình đánh giá độc lập; cách "tự chấm" cũ cho kết quả sai lệch.

Paper được viết theo kiểu **framework / methodology**, không theo kiểu "mô hình X tốt hơn". Đây là đúng hướng reviewer yêu cầu.

## 2. Đóng góp và bằng chứng

| Đóng góp | Nội dung | Bằng chứng |
|---|---|---|
| **C1. Framework** | Lớp rerank ZPD/Flow không phụ thuộc mô hình (điểm = (1 − w)·P + w·điểm vùng) cho giai đoạn có lịch sử, kết hợp chẩn đoán cold-start: Rasch + hậu nghiệm Bayes + chọn câu có ràng buộc ZPD (filter/weighted) + quy tắc dừng | Hình 1 (sơ đồ), T3, T4 |
| **C2. Quy trình đánh giá độc lập** | Oracle Rasch fit trên toàn bộ câu trả lời; tỉ lệ làm đúng thực tế (không cần mô hình); mức trần top-k và mức lợi chuẩn hóa; kiểm định ghép cặp theo học sinh (bootstrap + Wilcoxon + Holm) | T3, T5, `stats/tables.md`. Chỉ số tự báo gây hiểu nhầm: KT tự báo 0,93 nhưng đo độc lập chỉ 0,29 (bước 4) |
| **C3. Phát hiện thực nghiệm** | (a) Chỉ theo ML kém hơn ngẫu nhiên; (b) rerank đạt 50–74% khoảng tới trần; (c) hiệu chỉnh là điều kiện cần, và ECE thấp chưa đủ (isotonic tạo điểm hòa); (d) ngưỡng w ≥ 0,3; (e) cold-start weighted bám mục tiêu mà không kém CAT về RMSE; (f) đánh đổi giữa sư phạm và đo lường khi p\* xa 0,5 | T2–T5, Hình 2–5 |
| **C4. Hướng dẫn cấu hình** | Platt cho mô hình chưa hiệu chỉnh tốt; w ∈ [0,6; 1]; cold-start dùng weighted; ngưỡng dừng 0,35–0,40; đánh giá với nhiều câu ứng viên (50/20/30) | T5, Hình 3, Hình A1 |

## 3. Cấu trúc paper và vị trí bảng/hình

| Mục | Nội dung | Bảng / hình |
|---|---|---|
| 1. Introduction | Vấn đề: gợi ý theo độ chính xác → câu quá dễ; danh sách đóng góp C1–C4 | – |
| 2. Related work | Gợi ý trong giáo dục và knowledge tracing; cách biểu diễn ZPD và Flow; IRT/CAT; hiệu chỉnh xác suất | – |
| 3. Framework | 3.1 Bài toán; 3.2 Mô hình dự đoán (không phụ thuộc mô hình) + hiệu chỉnh; 3.3 Rerank ZPD/Flow; 3.4 Chẩn đoán cold-start và quy tắc dừng | **Hình 1** (cần vẽ) |
| 4. Evaluation protocol | Dữ liệu, cách chia, oracle, chỉ số, mức trần, kiểm định | **T1** |
| 5.1 Dự đoán và hiệu chỉnh | Các mô hình gần nhau (chênh AUC ≤ 0,02); KT hiệu chỉnh kém | **T2**, **Hình 2** |
| 5.2 Mức phù hợp sư phạm khi có lịch sử | Chỉ theo ML so với ngẫu nhiên, ZPD, Flow; mức lợi chuẩn hóa | **T3** |
| 5.3 Cold-start | 5 chính sách; RMSE theo số câu | **T4**, **Hình 4** |
| 5.4 Độ nhạy | Trọng số w, vùng, cách chia | **T5**, **Hình 3**, **Hình 5** |
| 6. Discussion | Hướng dẫn C4; đánh đổi sư phạm và đo lường; vì sao không dùng chỉ số tự báo | Hình A1 |
| 7. Limitations | Xem mục 6 bên dưới | – |
| Phụ lục | Bảng đầy đủ: `step5/`, `step6/`, `step7/`, `step8/`, `split/`, `stats/`; Hình A1; tái tạo | Bảng A1–A6 |

### Bảng chính

| Bảng | Nội dung | File nguồn |
|---|---|---|
| **T1** | Dữ liệu và thiết lập (viết tay, nội dung ở mục 4 bên dưới) | – |
| **T2** | AUC, LogLoss, ECE (chưa hiệu chỉnh → Platt), Brier | `step5/summary_step5.csv` |
| **T3** | Tỉ lệ trong vùng: chỉ theo ML / ngẫu nhiên / ZPD / Flow, mức lợi chuẩn hóa, tỉ lệ làm đúng; ký hiệu † cho Platt có ý nghĩa | `split/runs_split.csv`, `stats/stats.csv` |
| **T4** | Cold-start: RMSE, độ lệch, tỉ lệ trong vùng, tỉ lệ làm đúng, Δ RMSE so với CAT có CI và p | `step4/summary_cold_start.csv`, `stats/stats.csv` |
| **T5** | Độ nhạy: w, vùng, cách chia (Rasch + Platt; cold-start weighted) | `step6`, `step8`, `split` |

T3 có 8 cột: trong LaTeX dùng `table*` (bản 2 cột) hoặc `\resizebox{\linewidth}{!}{...}`.

### Hình

| Hình | Nội dung | File |
|---|---|---|
| **Hình 1** | Sơ đồ framework: hai giai đoạn (cold-start → có lịch sử), các khối mô hình dự đoán → hiệu chỉnh → rerank ZPD/Flow → top-k, và vòng đánh giá độc lập bên cạnh | **cần vẽ** (giai đoạn 5) |
| **Hình 2** | Reliability diagram của 4 mô hình × {chưa hiệu chỉnh, Platt, isotonic} | `figures/fig2_reliability.pdf` |
| **Hình 3** | Tỉ lệ trong vùng và tỉ lệ làm đúng theo w | `figures/fig3_weight_tradeoff.pdf` |
| **Hình 4** | RMSE của θ theo số câu (1–20) cho 5 chính sách | `figures/fig4_coldstart_rmse_curve.pdf` |
| **Hình 5** | Độ nhạy theo vùng: history (trái) và cold-start (phải) | `figures/fig5_band_sensitivity.pdf` |
| Hình A1 | Quy tắc dừng: số câu trung bình so với RMSE và tỉ lệ trong vùng | `figures/figA1_stopping_rule.pdf` |

## 4. Nội dung T1 (dữ liệu và thiết lập)

| Mục | Giá trị |
|---|---|
| Dữ liệu | AEGlobal: 3850 học sinh × 30 câu, ma trận đầy đủ (không thiếu), tỉ lệ đúng 0,590; độ khó câu (tỉ lệ đúng) 0,12–0,94 |
| Đặc tả câu | Chủ đề: số 15, hình học 8, thống kê 7. Mức: M1 12, M2 13, M3 5. Năm nhóm năng lực A–E |
| History-based | Chia theo từng học sinh 50/20/30 (15/6/9 câu); top-2 trong 9 câu ứng viên |
| Mô hình | Rasch 1PL (MAP), XGBoost, KT, NCF; Optuna 40 lượt, tối ưu LogLoss trên validation |
| Hiệu chỉnh | Platt / isotonic, fit trên validation |
| Vùng ZPD | [0,55; 0,75], p\* = 0,65 (Flow [0,45; 0,75], p\* = 0,60); w = 0,6 |
| Cold-start | 80% học sinh để hiệu chuẩn Rasch, 20% (770) để đánh giá; hậu nghiệm lưới 81 điểm, prior N(0, 1); tối đa 10 câu |
| Oracle | Rasch 1PL fit trên toàn bộ câu trả lời; chỉ dùng để đánh giá |
| Lặp lại | 5 seed; kiểm định ghép cặp theo học sinh, hiệu chỉnh Holm |

## 5. Góp ý của reviewer và phản hồi

| Góp ý | Cách trả lời trong bản mới |
|---|---|
| **Chỉ số chưa rõ, chưa đủ** | Mục 4 định nghĩa rõ từng chỉ số; bỏ chỉ số tự báo khỏi kết quả chính (chỉ giữ một ví dụ minh họa vì sao nó sai); thêm oracle, tỉ lệ làm đúng thực tế, mức trần, mức lợi chuẩn hóa, ECE/Brier, θ RMSE/bias, CI và p-value (T2–T5) |
| **Thiếu baseline** | History: chỉ theo ML, ngẫu nhiên, mức trần, 4 mô hình dự đoán với ngân sách tune bằng nhau (T2, T3). Cold-start: ngẫu nhiên, đề cố định, CAT (T4) |
| **Nên trình bày như framework / phương pháp** | Đóng góp viết lại thành C1–C4; mô hình dự đoán là thành phần thay thế được; kết luận dựa trên mức lợi so với baseline và độ nhạy (T5), không dựa trên "mô hình nào thắng" |

## 6. Limitations (cần viết rõ)

1. Chỉ một bộ dữ liệu, ngân hàng 30 câu, không có thứ tự thời gian thật. Ngân hàng nhỏ làm giảm lợi ích ZPD khi bài dài (Hình A1) và giới hạn mức trần.
2. Mô phỏng offline: đo **mức phù hợp độ khó**, không đo **kết quả học tập**.
3. Oracle là một mô hình Rasch, nên có thể có lợi cho Rasch. Tỉ lệ làm đúng thực tế (không cần mô hình) cho cùng thứ tự, và NCF (không phải Rasch) đứng ngay sau.
4. θ oracle dùng cả những câu đã hỏi, nên RMSE của cold-start là mức đồng thuận với ước lượng từ cả bài. Khoảng tin cậy 95% quá bảo thủ (độ phủ khoảng 0,99).
5. "70/20/10" thực tế là 21/5/4 câu do lỗi làm tròn trong splitter (xem `results/README.md`).

## 7. Việc còn lại trước giai đoạn 5

- [ ] Vẽ Hình 1 (sơ đồ framework).
- [ ] Hình A1: nhãn ngưỡng (0,25 và 0,01) chồng lên điểm, cần chỉnh vị trí nhãn.
- [ ] Biên dịch thử `tables.tex` trên máy có LaTeX (server không có).
- [ ] Quyết định với Hải Yến: sửa lỗi làm tròn trong splitter hay chỉ ghi chú.
- [ ] Chọn tạp chí Q3, để định dạng (template, số trang, kiểu trích dẫn) trước khi viết.

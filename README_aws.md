# Hướng dẫn đọc Report — Lab 16: Cloud AI Environment Setup (AWS)

File này hướng dẫn cách đọc và hiểu report kết quả của bài lab. Report nằm tại:

```
ml-benchmark/report.txt
```

> **Bối cảnh:** Bài lab yêu cầu triển khai môi trường Cloud AI trên AWS bằng Terraform. Do tài khoản AWS mới thường bị giới hạn quota GPU (dòng G/VT), phương án thực tế trong report sử dụng instance CPU `r5.2xlarge` để chạy benchmark LightGBM thay vì GPU `g4dn.xlarge` chạy vLLM.

---

## 1. Cách mở file report

Bạn có thể mở file `ml-benchmark/report.txt` bằng một trong các cách sau:

- **Trên VS Code:** nhấn `Ctrl+O`, chọn file `ml-benchmark/report.txt`.
- **Trên terminal:**
  ```bash
  cat ml-benchmark/report.txt
  ```
- **Trên Windows PowerShell:**
  ```powershell
  Get-Content ml-benchmark/report.txt
  ```

---

## 2. Nội dung report

Dưới đây là toàn bộ nội dung report:

```text
Bao cao ngan: LightGBM benchmark tren AWS r5.2xlarge (CPU)

- Training time: 7.45 giay cho 1,000 cay tren 227,845 hang train (Credit Card Fraud).
- AUC-ROC: 0.893 — muc du tot cho bai toan phan loai fraud detection.
- Inference speed: ~1.32 ms/1 hang; ~82,241 hang/giay cho 1,000 hang.
- So sanh voi GPU: Tren g4dn.xlarge (T4), vLLM/google/gemma-4 co cold-start lau hon nhieu (tai model vai GB) va toi uu cho LLM inference; con LightGBM tren du lieu bang (tabular) chay rat hieu qua tren CPU.
- Ly do dung CPU thay GPU: Tai khoan AWS moi thuong bi quota 0 vCPU cho dong G/VT, yeu cau tang quota de bi tri hoan/tu choi. r5.2xlarge khong can quota dac biet, gia ~$0.504/gio tuong duong g4dn.xlarge, phu hop lam lab thay the.
```

---

## 3. Giải thích từng chỉ số trong report

### 3.1. Training time — Thời gian huấn luyện

> **Giá trị:** 7.45 giây cho 1,000 cây trên 227,845 hàng dữ liệu train.

- Đây là thời gian mô hình LightGBM học từ dữ liệu Credit Card Fraud Detection.
- Dataset gồm **284,807 giao dịch**, trong đó 227,845 hàng dùng để train.
- Thời gian **7.45 giây** cho thấy LightGBM rất nhanh trên dữ liệu dạng bảng (tabular data), ngay cả khi chạy trên CPU.

### 3.2. AUC-ROC — Độ chính xác của mô hình

> **Giá trị:** 0.893

- **AUC-ROC** là chỉ số đánh giá khả năng phân biệt lớp Positive/Negative của mô hình.
- Giá trị nằm trong khoảng **0.5–1.0**:
  - 0.5 = mô hình đoán ngẫu nhiên.
  - 1.0 = mô hình hoàn hảo.
- **0.893** là kết quả khá tốt cho bài toán phát hiện gian lận (fraud detection), vì dữ liệu này rất mất cân bằng (gian lận chiếm tỷ lệ rất nhỏ).

### 3.3. Inference speed — Tốc độ dự đoán

> **Giá trị:**
> - ~1.32 ms cho 1 hàng.
> - ~82,241 hàng/giây cho 1,000 hàng.

- **1.32 ms/hàng** là độ trễ trung bình khi dự đoán một giao dịch đơn lẻ.
- **82,241 hàng/giây** là thông lượng khi dự đoán batch 1,000 hàng.
- Điều này chứng tỏ mô hình LightGBM trên CPU có thể đáp ứng được yêu cầu real-time inference trong nhiều hệ thống thực tế.

---

## 4. So sánh CPU (r5.2xlarge) vs GPU (g4dn.xlarge)

| Tiêu chí | CPU `r5.2xlarge` | GPU `g4dn.xlarge` |
|---|---|---|
| Cấu hình | 8 vCPU, 32 GB RAM | 4 vCPU, 16 GB RAM, 1x NVIDIA T4 |
| Công việc phù hợp | Dữ liệu bảng, gradient boosting | Deep Learning, LLM inference |
| Quota AWS | Không cần quota đặc biệt | Cần xin quota dòng G/VT |
| Chi phí (us-east-1) | ~$0.504/giờ | ~$0.526/giờ |
| Cold-start | Nhanh (cài packages, train ngay) | Chậm (tải Docker image + model weights vài GB) |

### Ý nghĩa so sánh trong report

- GPU `g4dn.xlarge` với vLLM/google/gemma-4 phù hợp cho **LLM inference**, nhưng cold-start lâu vì phải tải model lớn.
- LightGBM trên dữ liệu bảng chạy **rất hiệu quả trên CPU**, không cần GPU.
- Vì thế, khi không xin được quota GPU, chuyển sang `r5.2xlarge` + LightGBM là phương án thay thế hợp lý và kinh tế.

---

## 5. Tại sao lại dùng CPU thay vì GPU?

Theo report, lý do chính là **quota GPU bị hạn chế trên tài khoản AWS mới**:

- Mặc định, tài khoản mới có quota **0 vCPU** cho dòng G/VT (bao gồm `g4dn.xlarge`).
- Yêu cầu tăng quota thường bị trì hoãn hoặc từ chối.
- `r5.2xlarge` không cần quota đặc biệt, có giá tương đương `g4dn.xlarge`, đủ mạnh để chạy benchmark ML.

> **Kết luận:** Phương án CPU thay thế vẫn đảm bảo đầy đủ quy trình: Terraform IaC → Cloud instance → Training → Inference → Billing check.

---

## 6. Các file liên quan

| File | Mô tả |
|---|---|
| `ml-benchmark/report.txt` | Báo cáo ngắn tổng hợp kết quả benchmark |
| `ml-benchmark/benchmark.py` | Script chạy benchmark LightGBM |
| `ml-benchmark/benchmark_result.json` | File JSON chứa metrics chi tiết |
| `terraform/main.tf` | File Terraform định nghĩa hạ tầng AWS |

---

## 7. Tóm tắt nhanh

Khi đọc `ml-benchmark/report.txt`, bạn cần chú ý 4 điểm chính:

1. **Training time = 7.45 giây** — LightGBM rất nhanh trên CPU.
2. **AUC-ROC = 0.893** — Mô hình phân loại tốt cho fraud detection.
3. **Inference ~1.32 ms/hàng** — Đủ nhanh cho real-time inference.
4. **CPU thay GPU là hợp lý** — Do quota GPU bị hạn chế, và chi phí tương đương.

---

> **Lưu ý cuối:** Sau khi đọc xong report và kiểm tra billing, nhớ chạy `terraform destroy` trong thư mục `terraform` để tránh phát sinh chi phí AWS không cần thiết.

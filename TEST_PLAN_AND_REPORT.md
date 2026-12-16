# KẾ HOẠCH & BÁO CÁO KIỂM THỬ TÍCH HỢP HỆ THỐNG (SYSTEM INTEGRATION & TESTING)
**Đề tài:** Xây dựng hệ thống Phân khúc khách hàng động dựa trên hành vi & Suy luận ngược nhân khẩu học bằng AI (Dynamic Behavioral Segmentation & Demographic Inference)  
**Người phụ trách:** Nguyễn Hoàng Anh (System Integration & Testing)  

---

## 1. Phạm vi & Mục tiêu Kiểm thử
- **Kết nối End-to-End (2 tầng xử lý):** Đảm bảo luồng dữ liệu thông suốt từ tính toán 4 chỉ số hành vi (30 ngày gần nhất) -> Backend API -> Mô hình Autoencoder + K-Means (3–5 cụm) / DBSCAN -> Gắn nhãn nghiệp vụ & Suy luận ngược nhân khẩu học (kết hợp phân phối tiên nghiệm COD-PS 2024) -> Frontend Dashboard.
- **Kiểm thử Cập nhật Động (Dynamic Re-clustering & Re-inference):** Kiểm tra tác vụ cập nhật định kỳ tính lại chỉ số, tự động chuyển nhãn cụm, hành động ưu đãi và xác suất nhân khẩu học khi hành vi khách hàng thay đổi.
- **Tính ổn định bản Demo:** Đảm bảo hệ thống xử lý tốt dữ liệu thiếu hoặc ngoại lai (`dbscan_cluster == -1`) và phản hồi chuẩn xác trên Dashboard.

---

## 2. Quy chuẩn API Contract (Bắt buộc giữa AI – Backend – Dashboard)
| Trường dữ liệu | Kiểu dữ liệu | Giá trị hợp lệ / Quy chuẩn | Mô tả |
| :--- | :--- | :--- | :--- |
| `access_freq` | `int` / `float` | `>= 0` | Tần suất truy cập trong 30 ngày gần nhất |
| `interaction_depth` | `float` | `>= 0` | Độ sâu tương tác của khách hàng |
| `spending_amplitude` | `float` | `>= 0` | Biên độ chi tiêu trong 30 ngày |
| `cart_abandon_rate` | `float` | `0.0` – `1.0` | Tỷ lệ bỏ quên giỏ hàng |
| `kmeans_cluster` | `int` | `0` – `4` (3 đến 5 cụm) | Nhãn cụm từ mô hình chính K-Means |
| `dbscan_cluster` | `int` | `>= -1` (`-1` là ngoại lai) | Nhãn cụm từ mô hình DBSCAN |
| `is_outlier` | `bool` | `true` / `false` | Cờ đánh dấu ngoại lai (`true` khi `dbscan_cluster == -1`) |
| `segment_label` | `string` | VD: `"Khách chi tiêu cao"`, `"Khách hay bỏ giỏ hàng"`, `"Khách ít tương tác"` | Tên phân khúc nghiệp vụ (Tầng 1) |
| `recommended_action` | `string` | VD: `"Gửi ưu đãi VIP..."`, `"Gửi thông báo nhắc mua..."` | Hành động ưu đãi / nhắc mua đề xuất (Tầng 1) |
| `age_group` | `string` | `"15_24"`, `"25_34"`, `"35_54"`, `"55_plus"` | Nhóm tuổi suy luận theo chuẩn COD-PS 2024 (Tầng 2) |
| `gender` | `string` | `"M"`, `"F"` | Giới tính suy luận (Tầng 2) |
| `region` | `string` | `"Major_City"`, `"Province"` | Khu vực địa lý suy luận (Tầng 2) |
| `probabilities` | `object` | Phân phối xác suất từng lớp, tổng mỗi nhóm = `1.0` | Xác suất hậu nghiệm sau hiệu chỉnh Bayesian |

---

## 3. Danh sách Kịch bản Kiểm thử (Test Cases)

| Mã TC | Tên kịch bản | Dữ liệu đầu vào (Input) | Kết quả kỳ vọng (Expected Output) | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | **Kiểm thử luồng phân cụm & suy luận chuẩn** | Dữ liệu 4 chỉ số hành vi 30 ngày (`USR_001_VIP`) | API trả về HTTP 200, gán đúng `kmeans_cluster` (0–4), `segment_label`, `recommended_action` và bộ nhãn `age_group`, `gender`, `region`. | Đã chạy trên Mock |
| **TC-02** | **Kiểm thử chuẩn định dạng dữ liệu (Schema Validation)** | Toàn bộ output JSON từ `tests/mock_api_responses.json` | Pass hàm `validate_full_pipeline_payload()` trong `tests/validate_integration.py` (đủ trường, đúng miền giá trị, tổng xác suất = 1.0). | **PASS (3/3 mẫu)** |
| **TC-03** | **Kiểm thử cập nhật cụm & suy luận lại** | Thay đổi hành vi của `USR_002_ABANDON`: tăng `cart_abandon_rate` lên `0.82` và kích hoạt cập nhật | Hệ thống tính lại chỉ số 30 ngày, tự động chuyển cụm sang `"Khách hay bỏ giỏ hàng"`, cập nhật gợi ý nhắc mua và xác suất nhân khẩu học. | Chờ API thật |
| **TC-04** | **Kiểm thử ngoại lệ & So sánh DBSCAN** | Hành vi ít tương tác / ngoại lai (`USR_003_LOW_ENGAGE`) | Hệ thống không crash, ghi nhận đúng `kmeans_cluster`, `dbscan_cluster = -1` và bật cờ `is_outlier = true`. | **PASS (Mock)** |
| **TC-05** | **Kiểm thử thiếu hoặc sai chỉ số đầu vào** | Gửi bản ghi thiếu `cart_abandon_rate` hoặc giá trị âm | Backend trả về mã lỗi HTTP 400 kèm thông báo rõ ràng, không sập server (HTTP 500). | Chờ API thật |

---

## 4. Nhật ký Lỗi Tích hợp & Khắc phục (Bug Log)
| ID Lỗi | Mô-đun liên quan | Mô tả lỗi | Mức độ | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BUG-01 | `demographic_enference.ipynb` (`DemographicInferenceAI`) | Hàm `update_behavior_and_reinfer` tham chiếu nhầm biến `new_behavior_row` thay vì tham số `new_behavior` (gây lỗi `NameError` khi gặp `user_id` mới). | Trung bình | Đã ghi nhận – chờ xuất file `.py` để vá |
| BUG-02 | API Contract (`tests/`) | Lệch tên biến đầu vào ban đầu (`visit_freq`, `spending_range`) so với mô hình AI (`access_freq`, `spending_amplitude`). | Cao | **Đã khắc phục** |

# KẾ HOẠCH & BÁO CÁO KIỂM THỬ TÍCH HỢP HỆ THỐNG (SYSTEM INTEGRATION & TESTING)
**Đề tài:** Xây dựng hệ thống phân khúc khách hàng động dựa trên hành vi bằng AI (Dynamic Behavioral Customer Segmentation)  
**Người phụ trách:** Nguyễn Hoàng Anh (Thành viên 6 – System Integration & Testing)  

---

## 1. Phạm vi & Mục tiêu Kiểm thử
- **Kết nối End-to-End:** Đảm bảo luồng dữ liệu thông suốt từ tính toán 4 chỉ số hành vi (30 ngày gần nhất) -> Backend API -> Mô hình phân cụm K-Means (3–5 cụm) & Gắn nhãn nghiệp vụ -> Frontend Dashboard.
- **Kiểm thử Cập nhật Định kỳ (Dynamic Re-clustering):** Kiểm tra tác vụ chạy lại hàng ngày cập nhật đúng nhãn cụm và tên phân khúc khi hành vi khách hàng thay đổi.
- **Tính ổn định bản Demo:** Đảm bảo hệ thống xử lý tốt dữ liệu thiếu/nhiễu (so sánh với DBSCAN/Autoencoder) và phản hồi nhanh trên Dashboard.

---

## 2. Quy chuẩn API Contract (Bắt buộc giữa AI – Backend – Dashboard)
| Trường dữ liệu | Kiểu dữ liệu | Giá trị hợp lệ / Quy chuẩn | Mô tả |
| :--- | :--- | :--- | :--- |
| `visit_freq` | `int` / `float` | `>= 0` | Tần suất truy cập trong 30 ngày gần nhất |
| `interaction_depth` | `float` | `>= 0` | Độ sâu tương tác của khách hàng |
| `spending_range` | `float` | `>= 0` | Biên độ chi tiêu trong 30 ngày |
| `cart_abandon_rate` | `float` | `0.0` – `1.0` | Tỷ lệ bỏ quên giỏ hàng |
| `kmeans_cluster` | `int` | `0` – `4` (3 đến 5 cụm) | Nhãn cụm từ mô hình chính K-Means |
| `segment_label` | `string` | VD: `"Khách chi tiêu cao"`, `"Khách hay bỏ giỏ hàng"`, `"Khách ít tương tác"` | Tên nghiệp vụ gắn cho từng cụm |
| `recommended_action` | `string` | VD: `"Tặng voucher VIP"`, `"Gửi thông báo nhắc giỏ hàng"` | Hành động ưu đãi / nhắc mua đề xuất |

---

## 3. Danh sách Kịch bản Kiểm thử (Test Cases)

| Mã TC | Tên kịch bản | Dữ liệu đầu vào (Input) | Kết quả kỳ vọng (Expected Output) | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | **Kiểm thử luồng phân cụm K-Means chuẩn** | Dữ liệu 4 chỉ số hành vi 30 ngày của khách hàng (`USR_001`) | API trả về HTTP 200, gán đúng `kmeans_cluster` (0–4), kèm `segment_label` và `recommended_action` hiển thị lên Dashboard. | Chờ API |
| **TC-02** | **Kiểm thử chuẩn định dạng dữ liệu (Schema Validation)** | Toàn bộ output JSON từ Backend API | Pass script `tests/validate_integration.py` (đủ 4 chỉ số hành vi, đúng khoảng giá trị và nhãn nghiệp vụ). | Đã chạy trên Mock |
| **TC-03** | **Kiểm thử cập nhật cụm định kỳ (Daily Batch Update)** | Thay đổi hành vi của `USR_002`: tăng `cart_abandon_rate` lên `0.85` và kích hoạt job chạy lại | Hệ thống tính lại chỉ số 30 ngày, tự động chuyển cụm sang nhóm `"Khách hay bỏ giỏ hàng"` và cập nhật gợi ý nhắc mua trên Dashboard. | Chờ API |
| **TC-04** | **Kiểm thử ngoại lệ & So sánh DBSCAN** | Hành vi bất thường (truy cập cao bất thường, chi tiêu 0) | Hệ thống không crash, ghi nhận đúng phân cụm K-Means và cờ cảnh báo nếu test bằng DBSCAN. | Đã chạy trên Mock |
| **TC-05** | **Kiểm thử thiếu chỉ số đầu vào** | Gửi bản ghi thiếu `cart_abandon_rate` hoặc giá trị âm | Backend trả về mã lỗi HTTP 400 kèm thông báo rõ ràng, không sập server (HTTP 500). | Chờ API |
| **TC-06** | **Kiểm thử tích hợp Frontend Dashboard** | Dashboard gọi API thật với dữ liệu của `USR_001_VIP` và `USR_003_LOW_ENGAGE` | Hiển thị đúng `segment_label`, `recommended_action`, cảnh báo ngoại lai (`is_outlier`), và biểu đồ phân phối xác suất nhân khẩu học không lỗi UI. | Chờ Frontend & API thật |
| **TC-07** | **Kiểm thử độ trễ phản hồi bản Demo** | Gửi yêu cầu phân cụm & suy luận liên tục (5–10 request) | Thời gian phản hồi API trung bình `< 2 giây`, không timeout hay treo giao diện khi trình diễn demo. | Chờ API thật |


---

## 4. Nhật ký Lỗi Tích hợp & Khắc phục (Bug Log)
| ID Lỗi | Mô-đun liên quan | Mô tả lỗi | Mức độ | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BUG-01 | *(Chưa phát sinh)* | - | - | - |

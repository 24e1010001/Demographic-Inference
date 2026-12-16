# KẾ HOẠCH & BÁO CÁO KIỂM THỬ TÍCH HỢP HỆ THỐNG (SYSTEM INTEGRATION & TESTING)
**Đề tài:** Suy luận ngược nhân khẩu học bằng AI (Demographic Inference)  
**Người phụ trách:** Nguyễn Hoàng Anh (Thành viên 6 – System Integration & Testing)  

---

## 1. Phạm vi & Mục tiêu Kiểm thử
- **Kết nối End-to-End:** Đảm bảo luồng dữ liệu thông suốt từ chuỗi hành vi người dùng -> Backend API -> Mô hình phân cụm (K-Means, DBSCAN) & Suy luận nhân khẩu học (Demographic Inference) -> Frontend Dashboard.
- **Chuẩn hóa Dữ liệu (Data Integrity):** Mọi kết quả suy luận địa lý, độ tuổi, giới tính phải khớp 100% với bộ dữ liệu chuẩn **COD-PS Việt Nam 2024** (`vnm_admpop_2024.xlsx` & `vnm_admgz.xlsx`, gồm 63 đơn vị ADM-1 và 17 nhóm tuổi 5 năm).
- **Tính ổn định bản Demo:** Đảm bảo hệ thống không treo/crash khi gặp dữ liệu nhiễu (outlier từ DBSCAN) hoặc thay đổi hành vi liên tục.

---

## 2. Quy chuẩn API Contract (Bắt buộc giữa AI – Backend – Dashboard)
| Trường dữ liệu | Kiểu dữ liệu | Giá trị hợp lệ / Quy chuẩn | Mô tả |
| :--- | :--- | :--- | :--- |
| `kmeans_cluster` | `int` | `>= 0` | Nhãn cụm từ thuật toán K-Means |
| `dbscan_cluster` | `int` | `>= -1` (`-1` là nhiễu) | Nhãn cụm từ thuật toán DBSCAN |
| `is_outlier` | `bool` | `true` nếu `dbscan_cluster == -1` | Cờ cảnh báo hành vi bất thường cho Dashboard |
| `inferred_gender` | `string` | `"F"` hoặc `"M"` | Khớp tiền tố cột trong `vnm_admpop_2024.xlsx` |
| `inferred_age_group` | `string` | `00_04`, `05_09`, ..., `80Plus` | Khớp 17 nhóm tuổi chuẩn COD-PS |
| `inferred_adm1_pcode` | `string` | `VN101` ... `VN823` (63 mã) | Mã tỉnh chuẩn `ADM1_PCODE` trong `vnm_admgz.xlsx` |

---

## 3. Danh sách Kịch bản Kiểm thử (Test Cases)

| Mã TC | Tên kịch bản | Dữ liệu đầu vào (Input) | Kết quả kỳ vọng (Expected Output) | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | **Kiểm thử luồng dữ liệu chuẩn (End-to-End)** | Log hành vi chuẩn (`USR_001_NORMAL`: tần suất 15, chi tiêu cao, bỏ giỏ 12%) | API trả về HTTP 200; đủ 3 khối `behavior_metrics`, `clustering`, `demographic_inference`; Dashboard vẽ đúng biểu đồ. | Chờ API |
| **TC-02** | **Kiểm thử tính hợp lệ chuẩn COD-PS** | Toàn bộ output JSON từ API suy luận | Pass script `validate_integration.py` (0 lỗi sai `ADM1_PCODE`, sai tên tỉnh `ADM1_VI` hoặc sai nhóm tuổi). | Đã chạy trên Mock |
| **TC-03** | **Kiểm thử cập nhật cụm động (Dynamic Re-clustering)** | Cập nhật hành vi của `USR_002`: tăng `cart_abandon_rate` từ `0.45` lên `0.85` và giảm `spending_range` | API tính toán lại theo thời gian thực, nhãn cụm `kmeans_cluster` / `dbscan_cluster` và xác suất nhân khẩu học tự động cập nhật trên Dashboard. | Chờ API |
| **TC-04** | **Kiểm thử điểm nhiễu DBSCAN (Outlier Handling)** | Hành vi bất thường (`USR_003`: truy cập 95 lần, độ sâu 0.4, bỏ giỏ 98%) | DBSCAN trả về `dbscan_cluster: -1` và `is_outlier: true`; Dashboard hiển thị nhãn "Hành vi ngoại lai" thay vì báo lỗi/trắng trang. | Đã chạy trên Mock |
| **TC-05** | **Kiểm thử thiếu dữ liệu đầu vào (Missing Fields)** | Gửi request thiếu trường `cart_abandon_rate` hoặc giá trị `null` | Backend trả về mã lỗi HTTP 400 kèm thông báo rõ ràng, không sập server (HTTP 500). | Chờ API |
| **TC-06** | **Kiểm thử hiệu năng phản hồi Demo** | Gửi liên tiếp 50 bản ghi hành vi từ Dashboard lên Backend | Thời gian phản hồi trung bình `< 500ms`/request, tỷ lệ thành công 100%. | Chờ API |

---

## 4. Nhật ký Lỗi Tích hợp & Khắc phục (Bug Log)
*(Cập nhật trong quá trình ghép nối code giữa AI, Backend và Frontend)*

| ID Lỗi | Mô-đun liên quan | Mô tả lỗi | Mức độ | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BUG-01 | *(Ví dụ: AI -> Backend)* | *(Chưa phát sinh)* | - | - |

# Quy Chuẩn 04: Thiết Kế API & Khả Năng Chống Chịu (API Resilience)

Tài liệu này định nghĩa các quy tắc thiết kế giao thức API RESTful và cơ chế tự phục hồi, chống nghẽn cho hệ thống, áp dụng cho mọi loại hình dự án.

---

## 1. NGUYÊN TẮC THIẾT KẾ RESTFUL CHUẨN MỰC

1. **Quy ước URI**:
   * Danh từ số nhiều, chữ thường, phân tách bằng dấu gạch ngang (kebab-case): `/api/v1/orders`, `/api/v1/user-profiles`, `/api/v1/payment-transactions`.
   * Cấm sử dụng động từ trong URI (Ví dụ: Cấm `/api/v1/create-order` $\rightarrow$ Chuẩn: `POST /api/v1/orders`).
2. **Sử dụng HTTP Methods đúng chuẩn ngữ nghĩa**:
   * `GET`: Truy xuất tài nguyên (Idempotent & Safe, không làm biến đổi dữ liệu).
   * `POST`: Tạo mới tài nguyên.
   * `PUT`: Thay thế toàn bộ bản ghi tài nguyên.
   * `PATCH`: Cập nhật một phần thuộc tính của tài nguyên.
   * `DELETE`: Xóa tài nguyên (Idempotent).

---

## 2. CHUẨN MÃ LỖI RFC 7807 (PROBLEM DETAILS FOR HTTP APIS)

Toàn bộ phản hồi lỗi từ Backend **BẮT BUỘC PHẢI TUÂN THEO ĐỊNH DẠNG JSON RFC 7807**:

```json
{
  "type": "https://api.domain.com/errors/RESOURCE_LOCKED",
  "title": "Resource Currently Unavailable",
  "status": 409,
  "code": "ERR_RESOURCE_LOCKED",
  "detail": "<Localized user-facing message per <PROJECT_LOCALE>>",
  "instance": "/api/v1/resources/res_123/actions",
  "timestamp": "<ISO8601_UTC_TIMESTAMP>",
  "invalid_params": []
}
```

* **`code`**: Mã lỗi nội bộ viết hoa gạch dưới (SCREAMING_SNAKE_CASE) để Client phân nhánh logic code.
* **`detail`**: Câu thông báo tự nhiên, lịch sự bằng **`<PROJECT_LOCALE>`** (khớp `environment.locale` / `Accept-Language`), hiển thị trực tiếp lên UI Toast/Alert cho người dùng mà không cần Client hardcode dịch.
* **`invalid_params`**: Danh sách chi tiết các trường bị lỗi validation (Field name, Reason, Rule violated).

---

## 3. QUY CHUẨN PHÂN TRANG (PAGINATION)

1. **Cursor-based / Keyset Pagination (Bắt buộc cho dữ liệu lớn hoặc luồng động)**:
   * Áp dụng cho: Bảng tin, Danh sách thông báo, Log lịch sử, Danh sách giao dịch/đơn hàng biến động nhanh.
   * Query: `GET /api/v1/resources?limit=20&cursor=eyJpZCI6MTA1LCJ0aW1lIjoxNz...`
   * Tránh hoàn toàn lỗi lệch dữ liệu (Off-by-one) khi có bản ghi mới chèn vào giữa hai lần tải trang.
2. **Offset-based Pagination (`page` & `limit`)**:
   * Chỉ dùng cho các bảng Admin quản trị có bộ lọc phức tạp và cần nhảy trang cụ thể (`Page 1, Page 2...`).
   * **Bắt buộc giới hạn Max Limit**: `limit` tối đa không vượt quá 100 bản ghi/trang để tránh tràn bộ nhớ server.

---

## 4. CƠ CHẾ CHỐNG NGHẼN & TỰ PHỤC HỒI (RESILIENCE PATTERNS)

1. **Circuit Breaker (Bộ ngắt mạch)**:
   * Áp dụng cho mọi lời gọi ra bên ngoài (Cổng thanh toán, Nhà mạng SMS/OTP, Webhook đối tác).
   * **3 Trạng thái**:
     * *Closed*: Hoạt động bình thường.
     * *Open*: Khi tỷ lệ lỗi vượt quá $50\%$ trong $10$ giây $\rightarrow$ Ngắt mạch ngay lập tức, trả về lỗi Fallback để bảo vệ hệ thống, không gửi thêm request vô ích.
     * *Half-Open*: Sau khoảng nghỉ cấu hình `<HALF_OPEN_COOLDOWN_SEC>` (vd: `30s–60s`), cho phép một vài request thăm dò. Nếu thành công $\rightarrow$ Đóng mạch trở lại; nếu thất bại $\rightarrow$ Tiếp tục mở mạch.
2. **Exponential Backoff kèm Jitter (Retry ngẫu nhiên lũy thừa)**:
   * Khi gọi dịch vụ ngoài bị lỗi tạm thời: Thời gian chờ retry $= \min(t_{\max}, 2^{\text{attempt}} \times \text{base\_delay}) \pm \text{jitter}$ (tránh Thundering Herd Problem; cấu hình nhất quán với Worker Spec).
3. **Budget Timeout (Hạn mức thời gian)**:
   * External HTTP Call Timeout: $\le 3000ms$.
   * Database Query Timeout: $\le 1500ms$.
   * Background Worker Job Timeout: cấu hình theo từng queue trong `template_worker_spec.md` (vd: `5s–30s` cho tác vụ nhẹ, tối đa `60s` cho tác vụ nặng).

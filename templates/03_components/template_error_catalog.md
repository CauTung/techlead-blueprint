# Mẫu Chuẩn: Danh Mục Mã Lỗi Toàn Hệ Thống (Error Codes Catalog Phi Dự Án)

---

# Danh Mục Mã Lỗi Toàn Hệ Thống (System Error Codes Catalog)
**Tiêu chuẩn**: Tuân thủ chuẩn quốc tế RFC 7807 (Problem Details for HTTP APIs)  
**Hạn mức bắt buộc**: Tối thiểu $\ge 15 - 20$ mã lỗi kỹ thuật chuẩn hóa, áp dụng cho mọi loại hình dự án.

---

| HTTP Status | Mã Lỗi Nội Bộ (`code`) | Mô Tả Ý Nghĩa Kỹ Thuật | Thông Báo Hiển Thị Cho Người Dùng (`detail` — theo `<PROJECT_LOCALE>`) | Hành Vi Xử Lý Tương Ứng Của Tầng Client |
|:---:|---|---|---|---|
| **400** | `ERR_VALIDATION_FAILED` | Payload request không vượt qua Schema validation | `"<Localized invalid input message>"` | Highlight viền đỏ các ô nhập sai và hiển thị text lỗi dưới chân input |
| **400** | `ERR_INVALID_PARAMETER` | Tham số trên Query hoặc Path không đúng định dạng | `"<Localized invalid parameter message>"` | Hiển thị Toast cảnh báo và giữ nguyên màn hình |
| **401** | `ERR_UNAUTHENTICATED` | Token xác thực không tồn tại, hết hạn hoặc sai chữ ký | `"<Localized session expired message>"` | Xóa Token trong client store và điều hướng người dùng về màn hình Đăng nhập |
| **401** | `ERR_AUTH_CODE_INVALID` | Mã xác thực (OTP / Verification Code) không chính xác | `"<Localized invalid code message>"` | Xóa ô nhập mã, tạo hiệu ứng rung lắc (Shake animation) và focus lại ô đầu |
| **401** | `ERR_AUTH_CODE_EXPIRED` | Mã xác thực đã vượt quá thời hạn hiệu lực | `"<Localized code expired message>"` | Vô hiệu hóa nút Xác nhận, hiển thị nút Gửi lại mã |
| **403** | `ERR_FORBIDDEN_ACCESS` | Người dùng không có quyền truy cập tài nguyên này | `"<Localized forbidden message>"` | Hiển thị thông báo từ chối truy cập hoặc ẩn các nút thao tác |
| **403** | `ERR_RESOURCE_ACCESS_DENIED`| Cố tình truy cập tài nguyên của tài khoản khác (IDOR) | `"<Localized access denied message>"` | Điều hướng người dùng về trang an toàn |
| **404** | `ERR_RESOURCE_NOT_FOUND` | Tài nguyên yêu cầu không tồn tại hoặc đã bị xóa | `"<Localized not found message>"` | Hiển thị Empty/Not Found state kèm nút quay lại danh sách |
| **409** | `ERR_RESOURCE_LOCKED` | Tài nguyên đang bị phiên làm việc khác tạm giữ | `"<Localized resource locked message>"` | Vô hiệu hóa lựa chọn (Disabled) và hiển thị thông báo popup |
| **409** | `ERR_RESOURCE_ALREADY_EXISTS`| Dữ liệu khởi tạo bị trùng lặp khóa duy nhất (Unique) | `"<Localized duplicate resource message>"` | Highlight trường bị trùng |
| **409** | `ERR_IDEMPOTENCY_CONFLICT` | Đang có một request cùng key đang được xử lý | `"<Localized request in-flight message>"` | Giữ nút bấm ở trạng thái Loading, không hiển thị thêm popup lỗi |
| **410** | `ERR_HOLD_EXPIRED` | Thời hạn giữ tài nguyên tạm thời đã trôi qua | `"<Localized hold expired message>"` | Hiển thị Modal thông báo hết hạn, bấm OK để tải lại trạng thái mới nhất |
| **422** | `ERR_BUSINESS_RULE_VIOLATED`| Vi phạm quy tắc logic nghiệp vụ không thể hoàn tất | `"<Localized business rule violation message>"` | Hiển thị giải thích chi tiết lý do từ chối |
| **429** | `ERR_RATE_LIMIT_EXCEEDED` | Vượt quá số lần gọi API cho phép trong khung giờ | `"<Localized rate limit message>"` | Khóa nút thao tác và kích hoạt bộ đếm thời gian chờ |
| **429** | `ERR_AUTH_RATE_LIMIT` | Gửi yêu cầu mã xác thực quá số lần quy định | `"<Localized auth rate limit message>"` | Khóa nút gửi mã và hiển thị thông báo thời gian mở lại |
| **500** | `ERR_INTERNAL_SERVER` | Lỗi sập hệ thống không mong muốn hoặc lỗi CSDL | `"<Localized internal error message>"` | Hiển thị Error State toàn trang kèm nút Retry |
| **500** | `ERR_DATABASE_DEADLOCK` | Xung đột giao dịch CSDL dẫn đến Deadlock | `"<Localized transient conflict retry message>"` | Tự động retry ngầm 1 lần trên client hoặc hiện thông báo thử lại |
| **503** | `ERR_SERVICE_UNAVAILABLE` | Dịch vụ bên thứ ba hoặc CSDL tạm thời gián đoạn | `"<Localized service unavailable message>"` | Kích hoạt Circuit Breaker, cho phép người dùng thử lại sau cooldown |

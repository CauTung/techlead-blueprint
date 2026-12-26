# Quy Chuẩn 06: An Toàn Thông Tin & Tuân Thủ (Security & Compliance)

Tài liệu này định nghĩa các quy tắc phòng thủ chiều sâu (Defense in Depth), bảo vệ dữ liệu nhạy cảm (PII) và kiểm toán hệ thống, áp dụng cho mọi loại hình dự án.

---

## 1. PHÒNG THỦ TOÀN DIỆN OWASP TOP 10

1. **Chống SQL Injection**:
   * 100% câu truy vấn cơ sở dữ liệu phải dùng Tham số hóa (Parameterized Queries / Prepared Statements) hoặc qua ORM/Query Builder uy tín.
   * CẤM TUYỆT ĐỐI việc nối chuỗi thô (String concatenation) trực tiếp dữ liệu từ request vào câu SQL.
2. **Chống XSS (Cross-Site Scripting)**:
   * Tự động encode HTML mọi dữ liệu hiển thị trên Client.
   * Thiết lập HTTP Header `Content-Security-Policy` (CSP) nghiêm ngặt, chặn thực thi inline scripts trái phép.
3. **Chống CSRF (Cross-Site Request Forgery)**:
   * Nếu dùng Cookies để xác thực: Bắt buộc cấu hình cờ `HttpOnly`, `Secure`, và `SameSite=Strict` (hoặc `Lax`).
   * Sử dụng Anti-CSRF Token cho các thao tác nhạy cảm (Thay đổi mật khẩu, Đổi email, Chuyển tiền, Thao tác quyền hạn).
4. **Chống SSRF (Server-Side Request Forgery)**:
   * Khi backend cần gọi ra URL do người dùng cung cấp (vd: Webhook URL, Import Avatar từ URL): Bắt buộc kiểm tra danh sách trắng (Whitelist) tên miền, chặn toàn bộ dải IP nội bộ private (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `127.0.0.1/8`, `169.254.169.254` Cloud metadata).
5. **Chống BOLA / IDOR (OWASP API1:2023)**:
   * Mọi endpoint nhận `:id` / `:handle` bắt buộc kiểm tra quyền sở hữu tài nguyên ở tầng service/DB (`WHERE id = :id AND owner_id = :auth_actor_id` hoặc scope tenant), không chỉ dựa vào xác thực JWT.
6. **Bảo mật Tải lên Tệp tin (File Upload Security)**:
   * Kiểm tra **magic bytes** thay vì chỉ tin đuôi file hay header `Content-Type`; giới hạn dung lượng chặt chẽ; cấm render file `.svg` do người dùng upload trực tiếp cùng origin (chống stored XSS); ưu tiên upload qua presigned URL sang Object Storage cô lập.
7. **CORS Allowlist Nghiêm Ngặt**:
   * Khai báo tường minh danh sách origin được phép (`Access-Control-Allow-Origin` whitelist); cấm dùng wildcard `*` đi kèm `Access-Control-Allow-Credentials: true`.

---

## 2. QUẢN LÝ PHIÊN & XÁC THỰC (AUTHENTICATION & JWT)

1. **Lưu trữ Token an toàn**:
   * **Web SPA**: Lưu Access Token trong bộ nhớ JS (Memory) hoặc dùng BFF (Backend-For-Frontend) với `HttpOnly Cookie`. Tuyệt đối không lưu Access Token hoặc Refresh Token vào `localStorage` vì dễ bị đánh cắp qua XSS.
   * **Mobile App**: Lưu Token vào Keychain (iOS) hoặc Keystore / EncryptedSharedPreferences (Android).
2. **Xoay vòng Refresh Token (Refresh Token Rotation)**:
   * Mỗi khi dùng Refresh Token để lấy Access Token mới $\rightarrow$ Vô hiệu hóa Refresh Token cũ và phát hành Refresh Token mới.
   * Nếu phát hiện một Refresh Token đã cũ bị sử dụng lại $\rightarrow$ Lập tức thu hồi toàn bộ phiên đăng nhập của tài khoản đó (phòng chống kẻ gian đánh cắp token).

---

## 3. BẢO VỆ DỮ LIỆU CÁ NHÂN (PII PROTECTION) & CHE GIẤU LOG

1. **Mã hóa dữ liệu nhạy cảm khi lưu trữ (Encryption at Rest)**:
   * Các trường thông tin cá nhân, tài chính hoặc định danh nhạy cảm (Giấy tờ định danh `<GOVERNMENT_ID>`, Số điện thoại, Số thẻ, Thông tin xác thực): Bắt buộc mã hóa AES-256 trước khi ghi vào Database; dùng **Blind Index (HMAC xác định có khóa riêng)** nếu cần truy vấn tìm kiếm chính xác và định kỳ xoay vòng khóa qua KMS.
2. **Quy tắc Che Giấu Log (Log Masking Iron Rule)**:
   * **CẤM TUYỆT ĐỐI** ghi log thô các trường nhạy cảm: `password`, `token`, `otp`, `secret`, `credit_card`.
   * Số điện thoại trong log phải che các số giữa: `<MASKED_PHONE>` *(vd: `+XX****123`)*.
   * Email trong log phải che phần thân: `u***r@domain.com`.
3. **Xóa Dữ liệu Cá nhân Không Phá vỡ Toàn vẹn Giao dịch (`QR-PV-02` vs Rule 02 Snapshots & Audit Log)**:
   * Áp dụng khi hệ thống có tính năng *"Xóa tài khoản / Quyền được lãng quên"* (GDPR / PDPD / APPs) trên web có đơn hàng, hóa đơn hoặc `audit_logs` gắn `ON DELETE RESTRICT`:
     - **Cách 1 — PII Anonymization tại chỗ (Khuyến nghị Web Monolith):** Xóa/ghi đè các cột PII định danh trong bảng `users` và cột snapshot PII trên bảng giao dịch (`email = 'deleted_<id>@anonymized.invalid'`, `phone = NULL`, `full_name = 'REDACTED'`, `address_line = 'REDACTED'`, xóa `blind_index`), thu hồi toàn bộ token/session, đánh dấu `deleted_at = NOW()`, nhưng **giữ nguyên** `id`, `total_amount`, `tax`, `currency`, `items`, `created_at` để báo cáo tài chính/kế toán không sai lệch.
     - **Cách 2 — Tách bảng `user_pii` hoặc Crypto-shredding:** Lưu PII vào bảng/kho riêng mã hóa bằng khóa theo user (DEK); khi xóa tài khoản chỉ xóa bản ghi `user_pii` hoặc hủy DEK, mọi bảng giao dịch & `audit_logs` chỉ tham chiếu `actor_id` vô danh.
     - **Với `audit_logs`:** Không lưu raw PII có thể nhận diện lại người dùng đã xóa; chỉ giữ `actor_id` + diff trường nghiệp vụ/trạng thái (hoặc mask PII trước khi ghi log).
4. **Cổng Đồng Thuận Quyền Riêng Tư (`Privacy Consent Gate & Official Consent API`)**:
   * Tại các khu vực pháp lý yêu cầu đồng thuận cookie/tracking (vd GDPR UK/EU, CCPA/CPRA): trạng thái mặc định trước khi người dùng tương tác bắt buộc là **`denied`** cho nhóm analytics/marketing (không thả cookie hoặc bắn pixel theo dõi trước khi có tín hiệu chấp thuận).
   * Bắt buộc đọc và lắng nghe tín hiệu qua **API quản trị đồng thuận chính thức của nền tảng / CMP**; nghiêm cấm cạo sự kiện click nút trên DOM của banner hoặc tự chế bộ đệm `localStorage` phát lại trạng thái cũ không qua API chuẩn.

---

## 4. MA TRẬN PHÂN QUYỀN (RBAC & ABAC MATRIX)

Mọi endpoint và thao tác nghiệp vụ phải được định nghĩa trong Ma trận Phân quyền rõ ràng theo các nhóm vai trò chuẩn:

| Nhóm Hành động / Quyền hạn | Khách vãng lai (Guest) | Người dùng (Standard User) | Nhân viên vận hành (Operator) | Quản trị viên (Admin) | Quản trị cấp cao (Super Admin) |
|---|:---:|:---:|:---:|:---:|:---:|
| Xem danh mục công khai | Cho phép | Cho phép | Cho phép | Cho phép | Cho phép |
| Tạo giao dịch / Đơn hàng mới | Chặn mặc định *(hoặc Guest Checkout có CSRF + rate limit nếu Spec duyệt)* | Cho phép | Cho phép | Cho phép | Cho phép |
| Quản lý tài nguyên của chính mình | Chặn | Cho phép | Cho phép | Cho phép | Cho phép |
| Quản lý tài nguyên người khác | Chặn | Chặn | Theo phạm vi phân công | Toàn quyền chi nhánh/nhóm | Toàn quyền hệ thống |
| Cấu hình hệ thống & Phân quyền | Chặn | Chặn | Chặn | Chỉ xem | Toàn quyền |

* **ABAC (Attribute-Based Access Control)**: Áp dụng khi quyền hạn phụ thuộc vào ngữ cảnh động (vd: Nhân viên chỉ được xem và xử lý các bản ghi thuộc phạm vi chi nhánh hoặc ca trực được phân công).

---

## 5. NHẬT KÝ KIỂM TOÁN (AUDIT LOGGING)

Mọi thao tác thay đổi dữ liệu trọng yếu (Tạo/Hủy giao dịch, Sửa cấu hình hệ thống, Đổi trạng thái, Xuất dữ liệu) bắt buộc phải ghi lại bảng `audit_logs`:
* `actor_id`: ID người thực hiện thao tác.
* `action`: Tên hành động (vd: `ORDER_CANCELLED`, `USER_ROLE_UPDATED`).
* `target_entity` & `target_id`: Tên bảng và ID của bản ghi bị tác động.
* `old_values`: JSON giá trị cũ trước khi thay đổi.
* `new_values`: JSON giá trị mới sau khi thay đổi.
* `ip_address` & `user_agent`: Địa chỉ IP và thiết bị của người dùng.

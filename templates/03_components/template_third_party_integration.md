# Template: Third-Party Integration & Webhook Specification (Hợp Đồng Tích Hợp Bên Thứ Ba)

File này là mẫu chuẩn đặc tả một cổng dịch vụ ngoại vi hoặc Webhook theo [11_third_party_integration_webhook_rules.md](../../rules/11_third_party_integration_webhook_rules.md).
Sử dụng đính kèm trong The Hub hoặc Domain Spoke liên quan.

---

# HỢP ĐỒNG TÍCH HỢP NGOẠI VI: <TÊN_ĐỐI_TÁC_HOẶC_DỊCH_VỤ>

* **Mã tích hợp:** `EXT-<NN>-<provider-slug>` *(ghi đúng mã định danh thực tế của tích hợp trong dự án)*
* **Loại dịch vụ:** Cổng thanh toán | SMS OTP | Dịch vụ AI | Đơn vị vận chuyển | Định danh eKYC
* **Tài liệu API chính thức:** `<URL_DOCS_CHÍNH_THỨC_CỦA_ĐỐI_TÁC>`
* **Môi trường:** `SANDBOX` & `PRODUCTION`

---

## 1. Phương Thức Xác Thực & Quản Lý Khóa (Authentication & Credentials)

* **Loại xác thực:** Bearer Token | Basic Auth | API Key Header | HMAC-SHA256 Sign
* **Khóa bí mật cấu hình qua biến môi trường (Environment Variables)**:
  - `<PROVIDER>_API_KEY`: Khóa truy cập gọi API đi (Outbound).
  - `<PROVIDER>_WEBHOOK_SECRET`: Khóa bí mật dùng để tính toán và đối soát chữ ký Webhook đến (Inbound).
  - `<PROVIDER>_BASE_URL`: URL endpoint đối tác.

---

## 2. Đặc Tả Giao Tiếp Chiều Đi (Outbound API Calls)

| Thao Tác Nghiệp Vụ | Endpoint Đối Tác | HTTP Method | Timeout Budget | Circuit Breaker (Ngưỡng mở) | Fallback Khi Lỗi |
|---|---|:---:|:---:|:---:|---|
| `<OUTBOUND_ACTION_1>` | `<OUTBOUND_ENDPOINT_1>` | `<METHOD>` | $\le <TIMEOUT_MS>\text{ms}$ | `<BREAKER_THRESHOLD>` | `<FALLBACK_BEHAVIOR_1>` |
| `<OUTBOUND_ACTION_2>` | `<OUTBOUND_ENDPOINT_2>` | `<METHOD>` | $\le <TIMEOUT_MS>\text{ms}$ | `<BREAKER_THRESHOLD>` | `<FALLBACK_BEHAVIOR_2>` |

---

## 3. Đặc Tả Chiều Đến Nhận Webhook (Inbound Webhook Security)

* **Webhook URL phía ta:** `POST /api/v1/webhooks/<provider_slug>`
* **Header chữ ký số:** `<Tên Header - ví dụ: X-Signature, X-Hub-Signature-256>`
* **Header thời gian chống Replay:** `<Tên Header - ví dụ: X-Timestamp>` (Bắt buộc $|\text{Time} - \text{Now}| \le 300\text{s}$).
* **Thuật toán chữ ký:** HMAC-SHA256 (Áp dụng `crypto.timingSafeEqual`).
* **Trường định danh duy nhất (Idempotency Key):** `payload.<event_id_or_trans_ref>`
* **Quy trình phản hồi:**
  1. Validate chữ ký & timestamp trong $< 50\text{ms}$.
  2. Lưu trạng thái `PENDING` vào DB / Redis.
  3. Đẩy raw payload vào Queue: `<domain>.webhook_<provider>`.
  4. Trả về HTTP 200 `{"received": true}` ngay trong $< 500\text{ms}$.

---

## 4. Kế Hoạch Mô Phỏng & Dữ Liệu Test Sandbox (Mock & Test Matrix)

### 4.1. Mock Server Contract Khi Chưa Có Sandbox Thật
* **File Mock Contract:** `tests/mocks/<provider_slug>.openapi.yaml` (hoặc MSW handlers).
* Cung cấp sẵn 3 kịch bản phản hồi giả lập:
  - `Happy Path`: HTTP 200 kèm trạng thái `SUCCESS`.
  - `Insufficient Funds / Rejected`: HTTP 400 kèm mã lỗi nghiệp vụ.
  - `Third-Party Timeout / Down`: Trì hoãn 10 giây hoặc trả HTTP 503.

### 4.2. Danh Sách Dữ Liệu Thử Nghiệm Trên Sandbox
* **Tài khoản / Thẻ test thành công:** `<Số thẻ / Số ĐT test>`
* **Tài khoản / Thẻ test thất bại (Không đủ tiền):** `<Số thẻ test>`
* **Mã OTP cố định cho Sandbox:** `123456`

---

## 5. Chiến Lược Giáng Cấp Dịch Vụ Khi Đối Tác Bị Sập (Graceful Degradation)

Khi Circuit Breaker chuyển sang trạng thái `OPEN` (đối tác bị sập hoàn toàn):
1. **Thông báo người dùng:** Hiển thị thông báo nhã nhặn, hướng dẫn giải pháp thay thế.
2. **Kênh thay thế:** `<Kênh fallback - ví dụ: Cổng B hoặc chuyển khoản ngân hàng trực tiếp>`.
3. **Cơ chế tự phục hồi (Self-healing):** Sau $60\text{s}$, Circuit Breaker chuyển sang `HALF-OPEN` gửi 1 request thăm dò; nếu thành công mới cho phép traffic chảy lại bình thường.

---

## 6. Ma Trận Phân Định Quyền Hạn Hệ Sinh Thái Ứng Dụng (SaaS App Ecosystem Authority Matrix)

> Áp dụng bắt buộc khi hệ thống tích hợp nhiều ứng dụng SaaS hoặc App Store (Shopify / Salesforce / BigCommerce / WooCommerce) theo [11_third_party_integration_webhook_rules.md](../../rules/11_third_party_integration_webhook_rules.md).

### 6.1. Phân Định Quyền Tính Giá & Khuyến Mãi (Pricing & Discount Authority)
| Phân Vùng Nghiệp Vụ | Đơn Vị Nắm Quyền Tối Cao (Single Authority) | Vai Trò Các Ứng Dụng Khác | Cơ Chế Kiểm Soát Xung Đột (Conflict Prevention) |
|---|---|---|---|
| **Giá Sản Phẩm Gốc (Base Price)** | ERP / Master Catalog | Storefront nhận đồng bộ | Storefront chỉ đọc (Read-only), cấm ghi đè |
| **Giá Bundle / Khuyến Mãi Giỏ Hàng** | [Tên App hoặc Native Engine duy nhất] | App khác chỉ hiển thị Badge | App hiển thị không được tự chèn script sửa subtotal |
| **Giá Cuối Tại Checkout** | Native Platform Checkout Engine | [None] | Chặn mọi script bên ngoài sửa đổi payload thanh toán |

### 6.2. Phân Định Vị Trí Giao Diện & DOM Injection (UI Placement & DOM Authority)
| Vị Trí Màn Hình | Selector DOM / Khu Vực Theme | Ứng Dụng Làm Chủ (Owner App) | Trạng Thái Fallback Khi App Lỗi / Tắt |
|---|---|---|---|
| `<UI_SLOT_1>` | `<DOM_SELECTOR_1>` | `<OWNER_APP_1>` | `<FALLBACK_BEHAVIOR_1>` |
| `<UI_SLOT_2>` | `<DOM_SELECTOR_2>` | `<OWNER_APP_2>` | `<FALLBACK_BEHAVIOR_2>` |
| `<UI_SLOT_3>` | `<DOM_SELECTOR_3>` | `<OWNER_APP_3>` | `<FALLBACK_BEHAVIOR_3>` |

### 6.3. Cơ Chế Tắt Khẩn Cấp (Emergency Kill-Switch Protocol)
* **Thời gian ngắt kết nối tối đa**: $< 1\text{ phút}$.
* **Quy trình thực hiện**: Tắt cờ Feature Flag hoặc vô hiệu hóa Extension / Plugin trong Admin Console $\rightarrow$ Hệ thống tự động trở về giao diện Native OOTB mà không cần hotfix code.

---

## 7. Bảng Chi Phí Nhà Cung Cấp, Licensing & Điểm Mở Cần Xác Nhận Bằng Văn Bản

*(Dùng khi dự án có chi phí phát triển của bên thứ 3 — ERP/3PL Vendor — hoặc license app trả phí hàng tháng đi kèm tích hợp:)*

| Hạng mục / Nhà cung cấp | Loại chi phí (`Dev One-Off` / `Setup` / `Monthly SaaS`) | Số tiền dự kiến | Bên chi trả | Trạng thái (`Quoted` / `Approved` / `Open Question`) |
|---|---|---:|:---:|---|
| `<Tên Vendor ERP / Middleware Host>` | `Dev One-Off` (`<Mô tả scope vendor làm>`) | `<$X>` | Client | `Open -> OI-NN` |
| `<Tên App / Platform Hosting>` | `Monthly SaaS` | `<$Y / tháng>` | Client | `Quoted` |

* **Cam kết bằng văn bản bắt buộc xin Vendor trước khi Build**: `<vd: Xác nhận webhook refund/cancel có nằm trong báo giá $X hay tính thêm; xác nhận mở FTPS thay vì plain FTP hoặc ký chấp nhận rủi ro bảo mật.>`

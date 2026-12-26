# Quy Chuẩn 11: Tích Hợp Bên Thứ Ba, Bảo Mật Webhook & Mock Strategy (Third-Party Integration & Webhook Security)

Tài liệu này định nghĩa các quy chuẩn bảo mật và vận hành bắt buộc khi tích hợp với các hệ thống ngoại vi (Cổng thanh toán, SMS OTP, AI APIs, Đơn vị vận chuyển, CRM/ERP).

---

## 1. PHÒNG VỆ AN TOÀN KHI NHẬN WEBHOOK (INBOUND WEBHOOK DEFENSE)

Các cổng webhook mở công khai trên Internet là mục tiêu hàng đầu của tấn công giả mạo dữ liệu và tấn công gửi lại (Replay Attack). Mọi endpoint nhận Webhook bắt buộc phải thỏa mãn 4 lớp phòng thủ:

```mermaid
flowchart TD
    Request["Webhook Request từ Đối tác"] --> Guard1{"1. Kiểm tra Timestamp<br/>(Chênh lệch <= 300s?)"}
    Guard1 -->|Quá hạn| Reject1["Từ chối: HTTP 401<br/>(Replay Attack Detected)"]
    Guard1 -->|Hợp lệ| Guard2{"2. Xác thực Chữ ký số<br/>(HMAC SHA256 Timing-Safe?)"}
    Guard2 -->|Sai chữ ký| Reject2["Từ chối: HTTP 401<br/>(Invalid Signature)"]
    Guard2 -->|Đúng| Guard3{"3. Kiểm tra Idempotency<br/>(Event ID đã xử lý chưa?)"}
    Guard3 -->|Đã có| AckDuplicate["Bỏ qua & Trả về HTTP 200<br/>(Already Processed)"]
    Guard3 -->|Chưa có| Enqueue["4. Đẩy Payload vào Queue<br/>- Ghi nhận trạng thái PENDING<br/>- Phản hồi HTTP 200 ngay (< 500ms)"]
```

### 1.1. Xác Thực Chữ Ký Số An Toàn Chống Đoán Thời Gian (Timing-Safe HMAC Verification)
* Tuyệt đối không kiểm tra chữ ký bằng toán tử so sánh chuỗi thông thường (`if sig == expected_sig`). Kiểu so sánh này có lỗ hổng **Timing Attack** cho phép tin tặc đoán dần từng ký tự.
* Bắt buộc sử dụng hàm so sánh an toàn:
  ```typescript
  // Node.js crypto
  const computedHash = crypto.createHmac('sha256', WEBHOOK_SECRET)
                             .update(rawBody)
                             .digest('hex');
  const sigBuf = Buffer.from(signatureHeader, 'utf-8');
  const expectedBuf = Buffer.from(computedHash, 'utf-8');
  const isValid = sigBuf.length === expectedBuf.length && crypto.timingSafeEqual(sigBuf, expectedBuf);
  ```
* Bắt buộc lấy **Raw Request Body** (chuỗi byte gốc chưa bị parser JSON của framework biến đổi thứ tự key).

### 1.2. Phòng Chống Tấn Công Gửi Lại (Replay Attack Guard)
* Đọc header thời gian từ đối tác (ví dụ: `X-Timestamp`, `Stripe-Signature timestamp`).
* Nếu độ lệch đồng hồ $|\text{Server Time} - \text{Webhook Timestamp}| > 300\text{s}$ (5 phút) $\rightarrow$ Từ chối xử lý ngay lập tức để ngăn chặn kẻ tấn công chụp gói tin cũ gửi lại.

### 1.3. Nguyên Tắc Phản Hồi Siêu Tốc (Fast ACK & Async Offloading)
* **Tuyệt đối CẤM**: Chạy các tác vụ nặng (cập nhật DB phức tạp, gửi email khách hàng, gọi API khác) trực tiếp bên trong Webhook Controller. Xử lý quá $3\text{s} - 5\text{s}$ sẽ bị đối tác coi là timeout và tự động retry dồn dập gây sập server.
* **Quy trình chuẩn**:
  1. Xác thực Chữ ký & Timestamp.
  2. Lưu Event ID vào bảng CSDL/Redis với trạng thái `PENDING`.
  3. Đẩy raw payload vào Message Queue nội bộ (RabbitMQ, Redis Stream, BullMQ).
  4. Trả ngay mã HTTP 200/204 cho đối tác trong vòng $< 500\text{ms}$.
  5. Background Worker sẽ nhận job từ Queue để xử lý logic thực tế.

---

## 2. CHIẾN LƯỢC MÔ PHỎNG & ĐỐI PHÓ LỆCH PHA SANDBOX (MOCK STRATEGY & SANDBOX DIVERGENCE)

### 2.1. Hợp Đồng Mô Phỏng Trước (Mock Contract First)
Khi đối tác chưa kịp cấp tài khoản Sandbox hoặc môi trường thử nghiệm của đối tác không ổn định:
* Tech Lead bắt buộc định nghĩa **Mock Server Contract** (sử dụng Prism OpenAPI, MSW - Mock Service Worker, hoặc WireMock).
* Cả Frontend và Backend phát triển song song dựa trên Mock Contract này, không bị nghẽn tiến độ chờ bên thứ ba.

### 2.2. Xử Lý Hiện Tượng Lệch Pha Sandbox vs Production (Sandbox Divergence)
* Trong thực tế, môi trường Sandbox thường xuyên bỏ qua các validation khắt khe (ví dụ: không trừ tiền thật, chấp nhận thẻ giả, không gửi webhook thất bại).
* **Quy tắc bắt buộc**:
  1. Lập bảng **Third-Party Test Matrix** ghi rõ: Số tài khoản/thẻ test thành công, thẻ test lỗi số dư, thẻ test lỗi OTP, và thẻ test trigger lỗi Timeout.
  2. Bắt buộc thực hiện ít nhất một giao dịch thật với số tiền tối thiểu (`<SMALL_TEST_AMOUNT>` theo đơn vị tiền tệ dự án) trên môi trường Production/Staging có kết nối cổng thật trước khi nghiệm thu bàn giao (kèm hoàn tiền/hủy test sau khi kiểm tra).

---

## 3. CHIẾN LƯỢC CHỊU LỖI & GIÁNG CẤP DỊCH VỤ (DEGRADATION & FALLBACK)

Khi dịch vụ bên thứ ba bị gián đoạn hoặc sập hoàn toàn (Circuit Breaker kích hoạt sang trạng thái `OPEN`):

| Dịch Vụ Ngoại Vi | Kịch Bản Gián Đoạn | Giải Pháp Chịu Lỗi & Giáng Cấp (Fallback) |
|---|---|---|
| **Cổng Thanh Toán Chính (`<Provider A>`)** | Cổng A bị timeout hoặc trả lỗi 5xx kéo dài $\ge 2\text{ phút}$. | 1. Tự động chuyển hướng giao diện gợi ý khách chọn `<Provider B>` (cổng dự phòng).<br/>2. Bật phương thức thanh toán thủ công dự phòng nếu đối tác sập hoàn toàn. |
| **Dịch Vụ SMS OTP** | Telco bị nghẽn hoặc Brandname SMS bị khóa. | 1. Tự động chuyển sang gửi mã OTP qua Email hoặc `<Backup Notification Channel>`.<br/>2. Hiển thị nút gửi lại qua kênh thay thế theo `<PROJECT_LOCALE>` sau cooldown. |
| **AI API (`<AI Provider>`)** | Vượt quá Rate Limit (429) hoặc API phản hồi chậm $> 15\text{s}$. | 1. Fallback trả về dữ liệu mẫu có cấu trúc hoặc kết quả cached.<br/>2. Hiển thị thông báo thân thiện theo `<PROJECT_LOCALE>`. Tuyệt đối không quăng lỗi thô. |
| **Đơn Vị Vận Chuyển** | API tính cước vận chuyển bị gián đoạn. | Sử dụng bảng cước ước lượng cố định theo vùng miền (Flat-rate fallback cache) để không chặn luồng đặt hàng của khách. |

---

## 4. QUY CHUẨN GIẢI QUYẾT XUNG ĐỘT HỆ SINH THÁI ỨNG DỤNG SAAS (SAAS APP ECOSYSTEM CONFLICT & AUTHORITY RESOLUTION)

Trong các nền tảng E-commerce / CMS mở (Shopify, BigCommerce, Salesforce Commerce, WooCommerce), kiến trúc hệ thống thường không phải là code viết mới hoàn toàn mà là sự lắp ghép của nhiều ứng dụng bên thứ 3 (App Store Ecosystem). Tech Lead bắt buộc phải giải quyết 4 điểm nghẽn xung đột sau:

### 4.1. Phân Định Quyền Tính Giá Duy Nhất (Single Price Authority Invariant)
* **Rủi ro**: Khi nhiều app cùng can thiệp vào giá (ví dụ: Bundle Builder App, Tiered Discount App, Cổng khuyến mãi, Loyalty points), chúng sẽ ghi đè giá cart của nhau hoặc gây lỗi giảm giá chồng chéo (Double-discounting).
* **Quy chuẩn**:
  - Toàn hệ thống **CHỈ CÓ MỘT NGUỒN QUYỀN LỰC DUY NHẤT (Single Price Authority)** được phép tính toán số tiền cuối cùng của đơn hàng (ưu tiên Native Platform Pricing Engine / Server-Side Validation Rules).
  - Các app còn lại chỉ đóng vai trò hiển thị (Display-only / Badge presentation) hoặc gửi tham số gợi ý, tuyệt đối không được tự ý ghi đè giá giỏ hàng độc lập.

### 4.2. Phân Định Quyền Render & Tiêm Giao Diện (DOM & UI Placement Inventory)
* **Rủi ro**: Hai app khác nhau (ví dụ: Search & Merchandising App và Product Recommendations App) cùng cố gắng render sản phẩm liên quan trên cùng một trang, gây hiện tượng Double-rendering, chớp nháy giao diện hoặc xung đột JavaScript bundle.
* **Quy chuẩn**:
  - Bắt buộc lập **Bảng Phân Định Vị Trí Giao Diện (UI Placement Inventory)**:
    - *Vị trí A (Search bar & Search results)*: 100% do App X làm chủ.
    - *Vị trí B (PDP Cross-sell / Mini-cart upsell)*: 100% do App Y làm chủ.
  - Tuyệt đối không để 2 app cùng lắng nghe và can thiệp vào cùng một Custom Event hoặc Selector DOM.

### 4.3. Phân Ranh Giới Dữ Liệu Gốc (Master Source of Truth for Data Sync)
* **Rủi ro**: Nhiều hệ thống (ERP nội bộ, 3PL Warehouse, WMS, POS tại cửa hàng, Kênh bán lẻ Marketplace) cùng ghi đồng thời vào nền tảng thương mại, gây lệch số liệu tồn kho và hủy đơn oan uổng.
* **Quy chuẩn**:
  - Bắt buộc định nghĩa rõ **Mô Hình Chủ - Tớ (Master-Slave Mapping)** cho từng trường dữ liệu:
    - *Tồn kho (Inventory Level)*: ERP/WMS là Master; Storefront chỉ là Consumer.
    - *Làm giàu sản phẩm (Enrichment - Mô tả, Hình ảnh, Custom Metadata / Attributes)*: Storefront/PIM là Master; ERP cấm ghi đè khi đồng bộ giá/mã SKU.
    - *Trạng thái Giao vận (Fulfilment & Tracking)*: Đơn vị 3PL là Master.

### 4.4. Cơ Chế Cách Ly & Cô Lập Lỗi (Switchable App & Blast Radius Protection)
* **Quy chuẩn**:
  - Mọi ứng dụng tùy biến (Custom App) hoặc ứng dụng bên thứ ba cài thêm phải được thiết kế dưới dạng **Mô-đun có thể tắt mở (Switchable Component)**.
  - Khi app bên thứ ba bị lỗi hoặc có bug đếm sản phẩm gây timeout, quản trị viên có thể tắt cờ Feature Flag hoặc vô hiệu hóa Extension / Plugin trong Admin Console trong $< 1$ phút để Storefront tự động fallback về giao diện Native OOTB mà không cần deploy lại code.

### 4.5. Chủ Nguồn Duy Nhất Cho Sự Kiện Đo Lường (`Single Analytics & Telemetry Event Authority`)
* **Rủi ro**: Bật chồng chéo kênh đo lường tích hợp sẵn của nền tảng, trình quản lý thẻ (Tag Manager) và script gắn tay của ứng dụng bên thứ ba khiến một hành vi (`view_item`, `add_to_cart`, `purchase`, `form_submit`) bị đếm nhân đôi hoặc gửi trước khi người dùng đồng ý quyền riêng tư.
* **Quy chuẩn**:
  - Lập bảng **Event Authority Matrix**: mỗi sự kiện đo lường chỉ có **1 chủ nguồn phát sự kiện duy nhất** (`0` double-counted events khi nghiệm thu bằng công cụ debug mạng/tag).
  - Tắt toàn bộ pixel/tracker cũ bị trùng trước khi mở UAT và nối trực tiếp với cổng đồng thuận quyền riêng tư (`Rule 06 §3.4`).

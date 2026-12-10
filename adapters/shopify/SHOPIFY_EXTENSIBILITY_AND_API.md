# Shopify Extensibility, APIs, Data & Production Architecture (`adapters/shopify/`)

> **Phạm vi nạp**: Chỉ nạp khi dự án chạy **Shopify Apps, Functions, Checkout Extensibility, Admin/Storefront API, B2B, Translations, hoặc ERP/3PL Middleware** (`Profile B` nâng cao hoặc `Profile C Hybrid`). Tài liệu bổ trợ trực tiếp cho [SHOPIFY_PLAYBOOK.md](./SHOPIFY_PLAYBOOK.md) và [HORIZON_GOTCHAS.md](./HORIZON_GOTCHAS.md).

---

## 1. Plan Capability Gate Matrix (`Basic` / `Grow` / `Advanced` vs `Shopify Plus`)

> [!IMPORTANT]
> Trước khi thiết kế giải pháp hoặc ký Scope ở **Gate 1 / ARB**, Tech Lead bắt buộc đối chiếu bảng năng lực theo gói Shopify (`Settings → Plan`) để chặn tình trạng hứa tính năng Plus-only cho store thường:

| Năng lực / API | `Basic` / `Grow` / `Advanced` | `Shopify Plus` | Lưu ý Kiến trúc & Hard-Veto |
|---|:---:|:---:|---|
| **Checkout UI Extensions (Checkout steps)** | Không | **Có** | Ngoài Plus **chỉ** tùy biến được trang `Thank you` & `Order status` |
| **Checkout Branding API** | Không | **Có** | Non-Plus chỉ chỉnh logo/màu cơ bản trong Theme Editor Checkout |
| **Post-Purchase Checkout Extensions** | Có *(App)* | **Có** | Giới hạn nghiêm ngặt về timeout & 1-click upsell offer |
| **Shopify Functions (Discount / Delivery / Payment / Validation)** | Chỉ **Public App** trên App Store | **Custom App + Public App** | Custom store-specific Function bắt buộc Shopify Plus *(trừ app public)* |
| **Cart Transform Function (`merge` / `expand`)** | Public App | **Có (`merge`, `expand`, `update`)** | Operation **`update`** (ghi đè giá bundle/dịch vụ đặc thù) chỉ chạy trên Plus |
| **B2B (`Company`, `CompanyLocation`, Net Terms, B2B Catalogs)** | Không | **Có** | Ngoài Plus phải tách kênh hoặc dùng Wholesale App (tách riêng Price Authority) |
| **Multipass SSO Login** | Không | **Có** | Non-Plus dùng New Customer Accounts (passwordless OTP/OIDC) hoặc App |
| **Market `Catalogs` Pricing (Fixed / `%` per Market)** | Có từ **`Grow+`** | **Có** | Checkout đa tiền tệ vẫn cần Shopify Payments (xem [SHOPIFY_PLAYBOOK.md](./SHOPIFY_PLAYBOOK.md#4-shopify-hard-veto-constraints--platform-gotchas-chặn-từ-cổng-arb)) |
| **Admin GraphQL Cost Bucket** | `100` (`Basic/Grow`) / `200` (`Advanced`) pts/s | `1,000` – `2,000` pts/s | Ảnh hưởng trực tiếp SLA đồng bộ ERP/tồn kho số lượng lớn |
| **Shopify Flow** | Có *(theo tính năng gói)* | **Có đầy đủ** | Có thể kết hợp `Run code` / Webhook trigger cho automation nhẹ |

---

## 2. Shopify Functions (WASM) & Checkout Extensibility Hard-Veto Limits

1. **Giới hạn cứng của Shopify Functions (WASM Sandbox)**:
   - **Dung lượng binary WASM**: Tối đa **`256 KB`** (không nhúng thư viện nặng/JSON catalog lớn vào binary).
   - **Ngân sách thực thi**: Tối đa **`<= 5 ms`** / **`<= 11M` instructions** mỗi lần chạy giỏ hàng/checkout — logic `O(N^2)` hoặc regex nặng trên giỏ hàng nhiều line item dễ bị Shopify kill ngay tại Checkout.
   - **ZERO Network I/O**: Function **tuyệt đối không gọi HTTP/API ra ngoài** lúc runtime. Mọi cấu hình quy tắc (bảng giá, ma trận vùng giao, danh sách chặn) phải đồng bộ sẵn vào **Metafields / Metaobjects / Cart Attributes**.
   - **Input Query & Metafield Cap**: Tổng Input Query JSON `<= 64 KB`; mỗi giá trị Metafield đọc vào input bị giới hạn `<= 10 KB` (nếu cấu hình lớn phải nén gọn hoặc tách khóa theo phạm vi).
2. **Cart Transform Function Caveats**:
   - Phân biệt `merge` (gộp nhiều SKU thành 1 bundle hiển thị) và `expand` (tách 1 parent SKU thành nhiều component SKU cho kho 3PL/ERP trừ tồn).
   - Thao tác **`update`** ghi đè giá chỉ dùng được trên **Shopify Plus** và phải kiểm tra tương tác với **Discount Stacking** + **Selling Plans / Subscriptions** ngay trong `SPIKE-01`.
3. **Checkout UI Extensions Sandbox**:
   - Không có quyền truy cập DOM thô, CSS tùy ý, hoặc `localStorage`/`window` của Theme.
   - Chỉ tương tác qua sandboxed UI components và hooks chuẩn (`useApplyCartLinesChange`, `useBuyerJourneyIntercept`, `useApplyAttributeChange`).
   - Nếu chặn checkout bằng `useBuyerJourneyIntercept`, bắt buộc cung cấp thông báo lỗi theo ngôn ngữ thị trường và fallback khi extension không phản hồi (`block_progress` cấu hình rõ trong Admin).

---

## 3. App Proxy Security & Caching Contract (`/apps/*`)

1. **Xác thực Chữ ký App Proxy (`signature` HMAC SHA-256)**:
   - Shopify ký query string của mọi request đi qua App Proxy bằng `App Secret` với tham số `signature` (KHÔNG dùng `hmac` như OAuth admin):
     1. Tách bỏ `signature` khỏi query params.
     2. Sắp xếp các cặp `key=value` còn lại theo **thứ tự bảng chữ cái của key**, giữ giá trị chưa URL-encode lại thành chuỗi `key=value` (các phần tử nhiều giá trị nối bằng `,`), **ghép liền KHÔNG CÓ ký tự `&`** ở giữa.
     3. Tính `HMAC-SHA256` bằng `SHOPIFY_API_SECRET` ra chuỗi `hex`, so sánh với `signature` qua `crypto.timingSafeEqual` **có kiểm tra `sigBuf.length === expectedBuf.length` trước** (Rule 11).
2. **Ranh giới Tin cậy & Caching**:
   - **`logged_in_customer_id`**: Nếu rỗng `""`, user chưa đăng nhập Shopify — backend **cấm tin** `customer_id` gửi kèm trong JSON body/query từ client.
   - **`Content-Type: application/liquid` vs `application/json`**: Phản hồi `application/liquid` đi qua trình render Liquid của Storefront (phức tạp và chậm hơn); ưu tiên `application/json` kèm header `Cache-Control: private, no-store` cho dữ liệu theo user/tồn kho real-time để tránh CDN/Browser cache nhầm giữa 2 phiên khách hàng.
   - Nhớ rằng prefix `/apps/*` thuộc nhóm reserved path của Shopify Admin Redirects.

---

## 4. Admin GraphQL API, Bulk Operations & Storefront API Production Patterns

### 4.1. Admin GraphQL API (Thay thế REST Product/Variant Deprecated)
- **Chuẩn bắt buộc API 2025+**: Dùng **`productSet`**, **`productVariantsBulkCreate`**, **`productVariantsBulkUpdate`** (hỗ trợ tối đa **2,048 variants** và 3 options mỗi product thay vì giới hạn 100 variants của REST cũ).
- **Pinning API Version**: Khai báo tường minh version theo quý (`2025-04`, `2025-10`...) có vòng đời 12 tháng; cấm dùng `unstable` trên Production.
- **Adaptive Cost-Bucket Throttling**: Đọc `extensions.cost.throttleStatus` (`currentlyAvailable`, `maximumAvailable`, `restoreRate`) sau mỗi mutation/query nặng để tự điều tiết tốc độ worker trước khi chạm HTTP `429` / `THROTTLED`.

### 4.2. Bulk Operations (`bulkOperationRunQuery` / `bulkOperationRunMutation`)
- **Giới hạn đồng thời cứng**: Tại một thời điểm, **1 Shop chỉ chạy được tối đa 1 Bulk Query VÀ 1 Bulk Mutation** cho mỗi App. Phải có hàng đợi tuần tự (Mutex/Queue lock) ở tầng Middleware khi nhiều trigger bắn cùng lúc.
- **Xử lý JSONL kết quả**: File JSONL trả về sắp xếp theo quan hệ cha-con (`__parentId`); phải đọc dạng **stream từng dòng** (không load toàn bộ file vào RAM) để ghép Product ↔ Variants ↔ Media/Inventory.
- **Trigger hoàn tất**: Đăng ký webhook **`bulk_operations/finish`** làm tín hiệu chính (chỉ dùng polling backoff làm fallback dự phòng nếu mất webhook).

### 4.3. Storefront API (Headless SSR & Section Hydration)
- **Chống Rate Limit IP Dùng Chung Trên SSR**: Khi gọi Storefront API từ server Node/Next.js/Edge SSR, **bắt buộc** dùng **Delegate Access Token (`Shopify-Storefront-Private-Token`)** kèm header **`Shopify-Storefront-Buyer-IP`** chứa IP thật của shopper — nếu không toàn bộ traffic SSR của website bị tính chung vào 1 IP và dễ bị Shopify throttle hàng loạt.
- **Đa thị trường & Đa ngôn ngữ**: Luôn bọc query trong `@inContext(country: $countryCode, language: $languageCode)` để nhận đúng giá Market Catalog, đơn vị tiền tệ và bản dịch đã publish.

---

## 5. Shopify Webhooks Production Resilience

1. **Giới hạn Cứng của Hạ tầng Webhook Shopify**:
   - **Timeout ACK**: Handler phải trả HTTP `200 OK` trong **< 5 giây** (chuẩn hệ thống của chúng ta: `< 500ms` qua Async Queue — Rule 11).
   - **Retry & Auto-Deletion Trap**: Shopify retry trong tối đa `48 giờ`, nhưng **TỰ ĐỘNG XÓA vĩnh viễn webhook subscription sau 19 lần giao thất bại liên tiếp**. Middleware phải theo dõi health + chạy **Reconciliation Job định kỳ** đối soát đơn hàng/tồn kho mỗi `15–60 phút` (tránh mất đơn im lặng khi endpoint từng down).
2. **At-Least-Once & Chống Đảo Thứ Tự (`Out-of-Order Delivery`)**:
   - Deduplicate theo header **`X-Shopify-Webhook-Id`** (khóa idempotency trong DB/Redis).
   - Bảo vệ trạng thái không bị ghi đè ngược bởi gói tin đến trễ bằng cách đối chiếu **`X-Shopify-Triggered-At`** (hoặc `updated_at` của resource) với timestamp đã lưu mới nhất trước khi ghi xuống ERP/DB.
3. **High-Volume Scale (`Shopify Plus`)**: Nếu lưu lượng flash sale vượt khả năng nhận HTTP trực tiếp, chuyển webhook target sang **Amazon EventBridge** hoặc **Google Cloud Pub/Sub** tích hợp native trong `Partner Dashboard / shopify.app.toml`.

---

## 6. Data Governance, B2B, Translations (`Translate & Adapt`) & Theme JSON Drift

### 6.1. Metafields & Metaobjects Governance
- **Trap `storefront: NONE`**: Định nghĩa Metafield/Metaobject tạo qua Admin GraphQL mặc định khóa quyền đọc Storefront (`NONE`); bắt buộc truyền `access: { storefront: "PUBLIC_READ" }` nếu Liquid hoặc Storefront API cần truy xuất.
- **Giới hạn Pinned & Definitions**: Mỗi Resource (`product`, `variant`, `collection`...) chỉ ghim tối đa **`20` pinned definitions** lên giao diện Admin (tổng tối đa **`256` definitions/resource**) — tránh tạo tràn lan làm rác giao diện nhập liệu của khách non-tech.
- **Chọn cấu trúc dữ liệu**:
  - `Metaobject`: Dùng cho nội dung tái sử dụng nhiều nơi, có cấu trúc bảng/danh sách hoặc cần khách tự thêm/sửa trực quan trong **Content → Metaobjects** (bảng size, danh sách cửa hàng, lookbook, swatch).
  - `json` Metafield: Chỉ dùng cho payload cấu hình do App/ERP tự sinh máy-đọc (`read-only` với người dùng thường).
- Chuẩn hóa thuộc tính lọc toàn cục ưu tiên theo **Shopify Standard Product Taxonomy / Category Metafields** khi dùng chung với `Search & Discovery`.

### 6.2. B2B on Shopify Plus (`Company`, `Catalogs`, `Net Terms`)
- Kiểm tra `customer.b2b?`, `customer.current_company`, `customer.current_location` trong Liquid khi làm hybrid B2C + B2B store.
- **Thứ tự ưu tiên giá**: `B2B Company Location Catalog` ghi đè `Market Catalog` thông thường. Phải khóa rành mạch trong Single Price Authority xem bảng giá B2B đồng bộ từ ERP vào `B2B Catalog` (GraphQL `catalogCreate` / `priceListFixedPricesAdd`) hay tách kênh.

### 6.3. Translations (`Translate & Adapt`, CSV & GraphQL)
- **Bẫy Mồ Côi Bản Dịch (`Translation Orphan Trap`)**: Shopify gắn bản dịch nội dung Theme (`sections`, `blocks`) theo **Section ID & Block ID** trong `templates/*.json` và `sections/*-group.json`. **Tuyệt đối cấm đổi tên key ID của section/block đang có nội dung dịch trên Live**, nếu không toàn bộ bản dịch trong `Translate & Adapt` sẽ biến mất im lặng.
- **CSV & Digest Validation**: Export/import CSV đa ngôn ngữ bắt buộc giữ chuẩn **UTF-8 BOM** cho Excel; ghi qua GraphQL `translationsRegister` bắt buộc truyền đúng `translatableContentDigest` lấy mới từ `translatableResources`.

### 6.4. Theme JSON Drift & `theme pull`/`push` Reconciliation
- Phân định quyền sở hữu file JSON giữa Merchant (chỉnh trực tiếp trong Admin Theme Editor) và Developer (Git):
  - **Merchant-Owned / Runtime-Mutated JSON**: `config/settings_data.json`, `templates/*.json`, `sections/*-group.json`.
  - **Dev-Owned Code**: `sections/<prefix>-*.liquid`, `snippets/<prefix>-*.liquid`, `blocks/<prefix>-*.liquid`, `assets/<prefix>-*`, `locales/*`.
- **Quy trình chống đè cấu hình của khách**:
  1. Trước khi mở PR/deploy trên theme có merchant thao tác, luôn chạy `shopify theme pull --theme <TARGET_ID> --only config/settings_data.json templates/*.json sections/*-group.json` để đồng bộ JSON mới nhất về Git.
  2. Khi dev đẩy nhanh bằng CLI lên staging, ưu tiên `--ignore config/settings_data.json` nếu không có nhu cầu thay đổi preset toàn cục.
  3. **Tuyệt đối cấm `git push --force`** lên nhánh nối với Shopify GitHub Integration vì sẽ xóa sạch các commit tự động từ Theme Editor của khách hàng.

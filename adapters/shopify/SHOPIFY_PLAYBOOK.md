# Shopify Enterprise & Greenfield Playbook (`adapters/shopify/`)

> **Ranh giới Stack Adapter**: Tài liệu này **chỉ nạp khi dự án chạy trên Shopify** (`Profile B` hoặc `Profile C Hybrid`). Tuyệt đối không pha các quy ước Shopify dưới đây vào bộ Rules/Templates tổng quát ở gốc skill. Với dự án chạy **Shopify Horizon**, nạp thêm sổ tay bẫy kỹ thuật tại [HORIZON_GOTCHAS.md](./HORIZON_GOTCHAS.md); khi thiết kế Custom App / Shopify Functions / Checkout UI / Admin GraphQL / Bulk Ops / B2B / Translations, nạp thêm [SHOPIFY_EXTENSIBILITY_AND_API.md](./SHOPIFY_EXTENSIBILITY_AND_API.md) và dùng preset cấu hình tại [template_shopify_project_config.json](./template_shopify_project_config.json).

---

## 0. PHA 0 — LIVE SHOPIFY ADMIN AUDIT CHECKLIST (Bắt buộc khi có quyền Admin)

Audit theme code hoặc live storefront **không bao giờ thấy hết cấu hình vận hành trên Shopify Admin**. Trước Gate 1 (khi dự án làm trên store sẵn có), Tech Lead / BE bắt buộc kiểm tra 8 hạng mục sau (100% read-only, không bấm `Update` OAuth hay `Save`):

1. **Plan, Legal Entity & Staff Permission Verification (`Settings → Plan`, `Settings → General`)**: Ghi nhận gói Shopify (`Basic`/`Grow`/`Advanced`/`Plus`), quốc gia đăng ký pháp nhân (`Store address`), `Store currency` và email liên hệ chính thức. *(Lưu ý trên store đối tác/khách hàng: tài khoản staff bị giới hạn quyền thường không mở được `Settings → Plan`, `Domains` hoặc `Customer events` — nếu bị ẩn phải đánh dấu ngay `PARTIAL` trong `access_checklist.md` và mở `OI-*` thay vì tự đoán hạng gói.)*
2. **Payment Providers (`Settings → Payments`)**: Xác nhận có **Shopify Payments** hay chỉ có third-party gateways (vd OnePay, PayPal, Stripe, VNPAY...), trạng thái `Payment method customizations` và Manual payment methods.
3. **Markets & Catalogs (`Markets`, `Catalogs`)**: Xác nhận danh sách Markets active, Currency từng Market (có bị khóa theo Store Base Currency không), và kiểm tra `/catalogs/new` xem gói hiện tại có cho set giá cố định/`%` riêng theo Market bằng Store Base Currency không.
4. **Active Discounts (`Discounts`)**: Phân biệt `Discount Code` vs `Automatic Discount` đang chạy live để khóa phạm vi test (Rule 2).
5. **Checkout Rules (`Settings → Checkout`)**: Kiểm tra Checkout configuration đang active, `Add-to-cart limit`, Post-purchase app và các rule validation theo khu vực (vd address validation app) bắt buộc phải bảo toàn.
6. **Customer Events / Web Pixels & Consent Mode (`Settings → Customer events`, `Settings → Customer privacy`)**: Liệt kê toàn bộ Web/Server Pixels đang bật để khóa **Single Analytics Authority** (bắt sớm lỗi **double-counting GA4** khi bật song song `Google & YouTube`, manual GA4 pixel, app analytics và GTM trong theme) và đối chiếu cấu hình Cookie Banner theo vùng với `window.Shopify.customerPrivacy` (`consent-tracking-api`, mặc định `denied` tại vùng bắt buộc consent, không tự phát lại qua `localStorage` tự chế).
7. **Installed Apps (tất cả các trang `Settings → Apps`)**: Tách rõ 3 nhóm: (a) Chuỗi vận hành/fulfillment/shipping/returns bắt buộc giữ nguyên (căn cứ đánh giá không tách sang store mới), (b) App UI legacy cần tắt trên theme mới, (c) App đã cài sẵn (vd `Search & Discovery`, `Matrixify`, `Shopify Flow`) hoặc đang tắt hoàn toàn.
8. **Metafields, Metaobjects & Search Filters (`Settings → Metafields and metaobjects`, `Search & Discovery → Filters`)**: Kiểm đếm định nghĩa hiện hữu để tránh trùng namespace/handle và ghi nhận bộ lọc đang sống trên live (là tài nguyên Global).
9. **Brownfield Liquid Snippet Callers & Legacy JS Hijack Audit (Pha 0)**:
   - Trước khi chèn code vào snippet/section chung (vd `snippets/product.liquid`, `snippets/product-grid-item.liquid`), bắt buộc grep toàn repo tìm 100% caller (`render`, `templates/*.json`, `sections/*.liquid`) và gắn guard chặn rò rỉ sang Quickshop/Featured Product (`{% unless is_product_modal or is_featured_product %}`).
   - Bắt buộc kiểm tra `assets/*.js` (`theme.js`/`custom.js`) tìm legacy click/submit listeners đè lên header cart button hoặc form `/cart` (xác minh đổi số lượng trên `/cart` là AJAX hay full form POST trước khi thiết kế Cart Event Bus).

---

## 1. GREENFIELD DAY-0 SHOPIFY CHECKLIST (Khi Build Store Mới Từ Đầu)

1. **Khóa Store Base Currency Trước Đơn Hàng Đầu Tiên**:
   - Shopify khóa vĩnh viễn Store Base Currency ngay khi phát sinh đơn hàng thật đầu tiên. Phải chốt ngay tại Day 0 (`USD` / `VND` / `AUD`) khớp với cổng thanh toán chính (lưu ý Việt Nam hiện **không có Shopify Payments**, cần spike cổng đa tiền tệ từ Ngày 1 theo `Rule 08 §5.6`).
2. **Product Modeling (Native Variants vs Product Stitching)**:
   - Mặc định ưu tiên **1 Product chứa đầy đủ `Color × Size` native variants** (giới hạn biến thể/options theo gói Shopify) để không phải dựng app Product Stitching trung gian.
   - Chỉ chọn tách mỗi màu thành 1 Product riêng + **Product Stitching** khi: (a) ERP kế thừa xuất riêng SKU/product per colour, hoặc (b) mỗi màu cần URL SEO/hình ảnh/inventory riêng biệt vượt giới hạn variant.
3. **Matrixify / Product CSV Seed Ownership**:
   - Xác định rõ trong `02_wbs.md` Track 2 bên nào chuẩn bị và import file Matrixify/CSV (`Client/Agency` vs `Dev`), tiêu chuẩn cột (`Handle`, `Option1/2/3`, `Variant Image`, `Metafields`), và media aspect ratios gửi studio trước khi chụp ảnh.
4. **OOTB vs Custom Pages Scope Boundary (Chống Trượt Scope)**:
   - Liệt kê tường minh trong `01_spec.md` §2.3 những trang được code **Custom theo Thiết kế UI đã duyệt (Figma / Mockup / Prototype)** (vd chỉ Home, PLP, PDP) và những trang bắt buộc giữ **Horizon OOTB Theme Settings** (Header, Footer, Cart, Account, Search, Static Pages, Blog).

---

## 2. HYBRID ARCHITECTURE (`Profile C`: Horizon Theme + Custom App + Middleware)

Khi dự án vượt khỏi Theme (`sections/<prefix>-*`) sang **Custom Apps** và **ERP/3PL Middleware**:

| Tầng Kiến Trúc | Công nghệ / Nơi chứa code | Nguyên tắc Bắt buộc |
|---|---|---|
| **Storefront UI (Theme)** | Shopify Horizon (`sections/`, `blocks/`, `assets/`) | Horizon Vendor Guard (chỉ file prefix dự án + insertion-only ledger); `custom` section chỉ render UI, không chứa logic ERP. |
| **App-Driven UI Blocks** | **Shopify Theme App Extension (App Block)** | Với tính năng có vòng đời tách rời hoặc Stage 1 tạm thời (vd Product Stitching, Bundle Widget), ưu tiên đặt UI vào **Theme App Extension** để merchant bật/tắt 1 click và tự sạch sẽ khi gỡ app. |
| **App / Admin Tools** | **Shopify Remix App / App-Owned Metafields** | Mọi metafield do app sinh ra dùng app-owned namespace hoặc chuẩn `custom.*`, có nút *"Rebuild One / Rebuild All"* trên Admin + Bulk Operations API cho catalog $\ge 500$ SP. |
| **Middleware / 3PL / ERP** | **Gadget.dev / Node Worker + Webhooks** | Dịch Shopify Webhooks (`orders/paid`, `refunds/create`, `orders/cancelled`) ↔ ERP/3PL (REST, GraphQL, hoặc FTP/XML). Bắt buộc verify HMAC, Idempotency-Key, retry backoff và platform spike thật trước khi build. |

**Native-First Rule (Metaobject Graph + Section Rendering API vs Custom App):** Trước khi đề xuất dựng Custom App (kéo theo phí hosting, OAuth và bảo trì), bắt buộc đánh giá xem bài toán tương tác theo quy tắc (vd guided product finder / configurator `<= 250` entries/trang và không chứa bí mật server-side) có giải được bằng **Custom Theme Section + Metaobject graph + deferred Custom Element JS + URL state + Section Rendering API** (`$0` hosting, merchant tự sửa trực tiếp trong Admin) hay không.

---

## 3. SHOPIFY ENTERPRISE GOTCHAS CẦN CHỐT TRONG BLUEPRINT

1. **Webhook `orders/paid` vs `orders/fulfilled` & Auto-Fulfil/Unfulfil Trap**:
   - Nếu ERP chỉ ghi nhận đơn khi `fulfilled` sẽ gây trễ trừ tồn kho tới 24h (nguy cơ overselling); ưu tiên `orders/paid` + webhook `refunds/create` / `orders/cancelled` đảo tồn kho.
   - Tuyệt đối cảnh báo nếu ERP yêu cầu *auto-fulfil rồi unfulfil*: `unfulfil` không có đường native sạch và email shipment notification dễ bắn nhầm ra khách hàng/Shop Pay/Click & Collect.
2. **Multi-Location Mapping & Store Availability Collection Filter**:
   - Map kho giữa Shopify và ERP/3PL bằng **Immutable Shopify Location ID**, tuyệt đối không match theo Location Name.
   - Native Shopify chỉ hiển thị sẵn sàng theo chi nhánh trên **PDP**; muốn lọc *"Còn hàng tại chi nhánh X"* trên **Collection PLP** phải có giải pháp riêng (Shopify Flow lắng nghe inventory change -> ghi per-location variant/product metafield hoặc app Search & Discovery extension) và tách riêng ET/scope.
3. **Catalog Audit Định Lượng Trước Khi Build Stitching / Migration**:
   - Luôn chạy `python3 <SKILL>/scripts/audit_shopify_catalog.py` trên file CSV export hoặc `/products.json` để có số liệu chính xác bao nhiêu SP có `Colour+Size`, `Size-only`, `1-value Colour`, hay `No-option` (cấm đoán thứ tự `option1`/`option2`).
4. **Catalogue-Only / Non-Transactional Enforcement, JSON-LD & Pre-Transfer Free-Plan Trap**:
   - Ẩn giá/ATC/checkout ở Theme Liquid/CSS **chỉ là tầng hiển thị** — khách vẫn gọi trực tiếp được `/cart/add` hoặc `/checkout`. Muốn chặn checkout thật ở tầng server trên gói Non-Plus phải dùng **public Shopify Functions Validation app** (reject non-empty cart) kèm client/meta-refresh fallback trên `/cart` (Admin 301 chặn cứng `/cart`). Bắt buộc kiểm tra lại điều kiện **free tier / eligibility** của app trước khi transfer từ Development Store sang paid store.
   - Ở chế độ Catalogue Mode, ẩn price block trên PDP **không tự xóa `Offer`, `price`, `priceCurrency`** trong `structured_data` hay `og:price:*` — bắt buộc override `Product` JSON-LD tường minh (và dựng renderer riêng cho `FAQPage` JSON-LD thay vì giả định accordion native tự phát sinh).
5. **Markets Product-Level vs Variant-Level Publishing & Shared Universal/QR Links**:
   - Shopify Markets chỉ publish ở **cấp Product**, không ẩn riêng từng variant/size theo Market → cần variant metafield (vd `custom.markets`) đồng bộ ẩn trên cả variant picker, tài liệu đi kèm trên PDP (SDS/spec) lẫn guided finder/search.
   - Markets **không tự tạo trang chọn quốc gia** cho shared multi-market QR/universal URL — bắt buộc chốt rõ URL đích, cơ chế giữ nguyên đường dẫn sản phẩm khi chuyển domain và fallback khi SP không khả dụng ở market đích.

---

## 4. SHOPIFY HARD-VETO CONSTRAINTS & PLATFORM GOTCHAS (CHẶN TỪ CỔNG ARB)

Mọi thiết kế vi phạm các giới hạn cứng dưới đây **BẮT BUỘC bị `REJECTED (BLOCKER)`** tại Gate 1 / ARB — tuyệt đối không hạ xuống `WARNING`:

1. **Multi-Currency Checkout vs Market `Catalogs` Pricing (Phân tách rõ 2 lớp)**:
   - **Checkout Multi-Currency** (thu tiền ở bước Shopify Checkout bằng nhiều đồng tiền khác nhau trong cùng 1 store) **BẮT BUỘC có Shopify Payments** *(hoặc hợp đồng enterprise trực tiếp với Adyen trên Shopify Plus)*. Store có pháp nhân tại quốc gia chưa hỗ trợ Shopify Payments (vd Việt Nam) luôn bị khóa cứng thanh toán ở **1 Store Base Currency duy nhất** — kể cả tạo store mới tại quốc gia đó cũng không mở được 2 đồng tiền Checkout. *(Lưu ý phụ: đổi Store Base Currency sang nội tệ như `VND` sẽ làm mất cổng `PayPal`.)*
   - **Market `Catalogs` Pricing (Phương án Thực dụng 1-Store — PA 1)**: Gói Shopify tiêu chuẩn (`Grow`/tương đương) **VẪN cho tạo `Catalog` riêng theo từng Market** để nhập giá cố định từng sản phẩm hoặc điều chỉnh `%` riêng **tính bằng Store Base Currency** (kết hợp Currency Converter App hiển thị quy đổi tham khảo ngoài Storefront + khóa switcher tại thị trường nội địa). Khi chọn hướng này bắt buộc **xin xác nhận văn bản từ khách hàng** về việc bước Checkout hiển thị Store Base Currency; chỉ khi khách bắt buộc Checkout thu nội tệ native mới mở **Change Request tách 2 Store độc lập** (hoặc khách dùng pháp nhân & tài khoản ngân hàng nước ngoài sửa `Store address` + KYC Shopify Payments ngay trên store hiện tại).
   - **Hard-Veto**: Cấm hứa hẹn thanh toán Checkout đa tiền tệ native trên 1 store khi không có Shopify Payments, hoặc coi client-side Currency Converter làm nguồn giá Checkout chính thức.
2. **Reserved URL Redirect Prefixes**:
   - Shopify Admin URL Redirects **chặn cứng** các prefix `/apps`, `/application`, `/cart`, `/orders`, `/services`. Cấm đặt AC yêu cầu 301 native cho các đường dẫn này.
3. **Liquid & Storefront AJAX API Traps**:
   - `requires_shipping` chỉ tồn tại trên **`variant`** (`product.selected_or_first_available_variant.requires_shipping`), **KHÔNG tồn tại trên `product`** (`product.requires_shipping` luôn là `nil`).
   - `/cart.js` **không trả `product.tags`**. Cấm giả định cache `product.tags` từ Liquid ban đầu sẽ phủ các sản phẩm được thêm động qua Rebuy/Quick-Buy mà không F5.
   - Section Rendering API với OS 2.0 `header-group.json` / `footer-group.json` trả key theo dynamic ID (`sections--<theme_id>__<section_id>`), không dùng cứng tên file section đứng lẻ.
4. **Native Contact Form vs Klaviyo & Email Line Properties**:
   - `{% form 'contact' %}` gửi server-side về duy nhất Store Customer Email; `klaviyo-onsite-embed` không chặn hay định tuyến form này tới nhiều phòng ban. Muốn chia phòng ban phải dùng Klaviyo Events/Profiles API hoặc embedded form riêng.
   - Email Order Confirmation mặc định của Shopify đã tự in mọi `line.properties` không bắt đầu bằng `_`. Nếu thêm bảng custom hiển thị lại properties mà không tắt vòng lặp mặc định sẽ in trùng 2 lần.
   - **Shopify Forms + Shopify Flow Routing & Shadow Customer Creation**: Khi cần chia thông báo theo form/phòng ban mà không dựng CRM ngoài, có thể dùng **Shopify Forms + Shopify Flow** (bắt buộc verify email giao thật trong UAT); lưu ý **Shopify Forms vẫn âm thầm tạo/cập nhật Customer Profile ngay cả khi đã tắt hoàn toàn link đăng nhập/tài khoản trên storefront** (cần đánh giá tác động PII/privacy).
5. **Synthetic Variant (`Made to Measure`) & Mobile Express Checkout**:
   - Nếu tạo variant thật cho dịch vụ đặc thù (`continue selling when out of stock`), bắt buộc khóa đồng thời 5 bề mặt: Quick Add trên Product Card, Variant Swap trong Cart Drawer, Search & Discovery Facets, JSON-LD `structured_data` (`InStock` giả), và Dynamic Checkout Buttons.
   - Mobile iOS/Android không bắn `pointerenter` trước khi chạm nút Wallet iframe (`Apple Pay`/`Google Pay`/`Shop Pay`), và native payment sheet không kích hoạt `unload` (`sendBeacon`). Mọi ghi chú/thuộc tính giỏ hàng phải lưu ngay khi `change` (debounce ngắn) + có cơ chế khóa/chờ sync xong trước khi kích hoạt checkout.
6. **Shared Live Store Cutover Safety & 6 Live-Store Isolation Guardrails**:
   - Trên Shopify, **Unpublished Preview Theme CHỈ cách ly Theme UI** (Liquid/CSS/JS, `templates/*.json`, App Embed toggle). Order, Inventory, Discounts/CTKM, Email Notifications, Markets/Catalogs, `Search & Discovery` Filters, Product Variants/Media và `301` Redirects đều là **Global Store State**.
   - **Cấm tuyệt đối** bật `Bogus Gateway` trên live store, bật `Automatic Discount` toàn store để test, hoặc tắt live widget của 3rd-party App đang bán hàng. Bắt buộc áp bộ **6 Rule Cô Lập** ở Mục 5 bên dưới.

---

## 5. SIX LIVE-STORE ISOLATION GUARDRAILS & DEV-SAFE vs CUTOVER-ONLY MATRIX

Áp dụng bắt buộc cho mọi dự án **In-Place Rebuild trên 1 Store Live duy nhất** (khách đang bán hàng và nhập sản phẩm mới hằng ngày):

| Rule | Tên Quy Tắc | Cơ Chế Thực Thi Bắt Buộc |
|:---:|---|---|
| **1** | **Test Order & Custom Flow (`$0` Unlisted Test)** | Cấm bật `Bogus Gateway` trên Live. Tạo 1–2 SP test đặt trạng thái **`Unlisted`** của Shopify (ẩn tự nhiên khỏi Collections, Search, Catalog & SEO mà vẫn mở được trực tiếp qua URL/checkout; chỉ fallback `seo.hidden = 1` nếu store không hỗ trợ `Unlisted`) + gắn tag `<prefix>-test` + Discount Code `100%` tên ngẫu nhiên khóa cứng `Specific customers` = email QA/Dev để checkout đơn `$0`; test xong bắt buộc **Cancel & Delete** hẳn đơn test. *(Spike cổng thanh toán thật chỉ chạy 1–2 đơn nhỏ rồi hoàn tiền/hủy ngay.)* |
| **2** | **Khóa Phạm Vi Coupon / CTKM / Checkout Rules** | Cấm bật `Automatic Discount` / CTKM phạm vi toàn store trong lúc dev/QA. Mọi mã coupon test khóa `Specific customers`; nếu test Automatic Discount hoặc Checkout Rules chỉ trỏ vào 1–2 SP test ẩn `<prefix>-test`. |
| **3** | **Cô Lập Notification Email Liquid** | **Shopify không lưu Notification Emails trong Theme Git (`master`)**. Trước khi sửa `Order confirmation` / `New order` ở `Settings → Notifications`, bắt buộc copy thủ công code email gốc từ Admin lưu vào `docs/templates/`. Bọc toàn bộ khối custom (vd M2M) trong điều kiện property riêng (`{% if line.properties['_<prefix>_flag'] == 'true' %}`) để 100% email khách hàng thật trên theme live không thay đổi. |
| **4** | **Khách Nhập Liệu Mới vs Batch Catalog (Cutover-Only)** | Khách thoải mái nhập SP mới và dữ liệu namespace mới (`<prefix>.*` / `<prefix>_*` — theme live cũ không đọc). Lúc dev chỉ tạo biến thể tổng hợp (vd `Made to Measure`) trên SP test ẩn; **khóa batch thêm biến thể cho SP thật & `productReorderMedia` đảo ảnh sang cửa sổ Cutover ngay trước Publish**. |
| **5** | **Khóa Markets Catalog, Search Filters & 301 (Cutover-Only)** | Chuẩn bị sẵn file giá theo Market & CSV 301 Redirects trước. **Chỉ kích hoạt Catalog giá vùng / Geo-IP redirect, thêm/sửa Filter mới trên `Search & Discovery` (Global) và import 301 Redirects cho URL đang chạy vào cửa sổ Cutover ngay trước Publish**. |
| **6** | **Deploy Guard, Sandbox App Mới & Rollback `< 5m`** | CLI/CI luôn khóa `--theme <UNPUBLISHED_ID> --nodelete` (cấm `--live`, cấm ghi đè `config/settings_data.json` live; khi UAT trên Transfer/Sandbox có chỉnh Theme Editor, thêm `--ignore 'templates/*.json' --ignore 'templates/**/*.json' --ignore 'sections/*.json' --ignore config/markets.json` và backup `docs/uat-snapshots/`). Sau Go-Live cân nhắc ignore `locales/*.json` (giữ `locales/*.schema.json`) để bảo vệ nội dung khách sửa trong *Edit default theme content*. App 3P mới cài phải test nhanh trên Partner Dev Store tạm tránh ScriptTag/rác global rồi mới cài lên Live (chỉ bật App Embed trên Draft). Trước Publish (T-24h): lọc `tag:<prefix>-test = 0` và Duplicate theme live thành `[BACKUP-PRE-REBUILD-YYYY-MM-DD]` để rollback `< 60 giây`. |

### Ma Trận Phân Loại Thay Đổi Trên Live Store
- **Dev-Safe (An toàn làm sớm trong Sprint)**: Code trên Unpublished Draft Theme (`--nodelete`), tạo Metafield/Metaobject definitions & entries mang prefix dự án (`<prefix>.*`, `<prefix>_*`), tạo Page/Menu mới có handle riêng chưa gắn lên live, 1–2 SP test **`Unlisted`** (`<prefix>-test`), chuẩn bị file CSV/dry-run scripts.
- **Cutover-Only (KHÓA CỨNG chỉ chạy ở cửa sổ T-0 ngay trước Publish)**: Batch thêm synthetic variant lên SP thật, batch `productReorderMedia` đổi ảnh gallery live, bật Market `Catalog` giá riêng + Geo-IP redirect, thay đổi `Search & Discovery` filters, import `301` Redirects cho URL cũ đang hoạt động, chuyển CTKM/Discounts mới, bấm **Publish**.

### 5.1. Vận Hành UAT Trên Transfer Store Đã Đổ Dữ Liệu Khách/Đơn Thật Chạy Song Song Live (`Real-Data Safety Lock`)
Khi dự án tách một **Transfer Store** riêng đã backfill danh sách khách hàng và đơn hàng lịch sử để UAT/QA trong khi Store Live cũ vẫn đang bán hàng:
1. **Khóa Thông Báo Khách Hàng (`Notifications Kill-Lock`)**: Giữ tắt toàn bộ toggle thông báo tự động cho khách hàng (`Settings → Notifications → Customer notifications`) cho tới đúng mốc mở bán chính thức.
2. **Ngắt Kênh Ngoại Vi Chưa Tới Mốc Chuyển**: Giữ ngắt kết nối CRM/Email Marketing, app vận chuyển/3PL và kênh quảng cáo đồng bộ sản phẩm trên Transfer Store cho tới sau lượt Delta Sync cuối cùng.
3. **Cô Lập Truy Cập & Chống Trùng Lặp SEO**: Giữ bật Storefront Password ở pha UAT và bật thẻ `noindex` trong suốt giai đoạn chạy song song 2 store trước khi cắt `301` từ domain cũ sang domain đích.
4. **Cấm Chạm Đơn Lịch Sử Đã Migrate**: Tuyệt đối không fulfill, cancel, refund hoặc bắn lại hóa đơn trên bất kỳ đơn hàng thật nào đã migrate; chỉ test thanh toán bằng tài khoản email trung tính (`qa.test+<ts>@example.com`) trên sản phẩm `Unlisted` (`<prefix>-test`).
5. **Khóa `FORBIDDEN_STORES` Trong Script Batch**: Mọi script di chuyển/sửa hàng loạt dữ liệu giữ nguyên tên Transfer Store trong `FORBIDDEN_STORES` sau khi backfill xong, chỉ mở khóa tường minh trong cửa sổ Delta Sync / Cutover được duyệt.

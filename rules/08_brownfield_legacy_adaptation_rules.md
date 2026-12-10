# Quy Chuẩn 08: Kiến Trúc Tương Thích & Hệ Thống Kế Thừa (Brownfield & Legacy Adaptation)

Tài liệu này định nghĩa các quy chuẩn bắt buộc khi Tech Lead / AI thiết kế giải pháp cho các dự án **Brownfield** (mở rộng, chắp vá, hoặc tái cấu trúc trên nền tảng mã nguồn và cơ sở dữ liệu cũ), chiếm hơn 80% thực tế thị trường.

---

## 1. NGUYÊN TẮC BẤT KHẢ XÂM PHẠM VỚI HỆ THỐNG CŨ (LEGACY INVARIANTS)

1. **Cấm Ảo Tưởng "Đập Đi Xây Lại" (Zero-Rewrite Fallacy)**:
   * Tuyệt đối không đề xuất viết lại toàn bộ hệ thống (Total Rewrite) trừ khi có sự chấp thuận ngân sách rõ ràng từ khách hàng.
   * Mọi kiến trúc mới phải được thiết kế để sống chung hòa bình với hệ thống cũ đang chạy ra tiền trên Production.

2. **Bảo Tồn Toàn Vẹn Dữ Liệu Sống (Zero-Downtime Data Safety)**:
   * Nghiêm cấm chạy các lệnh DDL phá hủy: `DROP TABLE`, `DROP COLUMN`, `RENAME COLUMN` trên cơ sở dữ liệu cũ đang có người dùng truy cập.
   * Không bao giờ giả định dữ liệu cũ là "sạch": Dữ liệu legacy luôn chứa giá trị NULL bất thường, chuỗi rỗng, dữ liệu mồ côi (Orphan records do thiếu Foreign Key), và encoding hỗn tạp (latin1 lẫn utf8mb4).

3. **Nguyên Tắc Mặc Định Nền Tảng Cho Dự Án SaaS/PaaS (Platform Default Behavior Invariant)**:
   * Áp dụng bắt buộc cho các dự án xây dựng hoặc di chuyển lên nền tảng E-commerce / CMS / SaaS có sẵn (Shopify, BigCommerce, Magento, Salesforce Commerce, WooCommerce...):
   * **Quy chuẩn phạm vi bất biến (Scope Golden Rule)**:
     - Bất kỳ yêu cầu nào không được mô tả cụ thể trong Bản Blueprint/Spec hoặc Figma thì **mặc định áp dụng hành vi có sẵn chuẩn mực (Out-Of-The-Box - OOTB) của nền tảng**.
     - Bất kỳ tính năng hoặc khả năng nào không được nhắc tới ở cả hai tài liệu đều **mặc định coi là Ngoài phạm vi (Out-of-Scope)** trừ khi được ghi nhận trong Statement of Work (SOW).
     - Mọi ngoại lệ bắt buộc phải được lập hồ sơ Change Request (CR) bằng văn bản kèm thỏa thuận chi phí/thời gian trước khi bắt đầu code.

---

## 2. QUY TRÌNH ĐẢO NGƯỢC KHẢO SÁT HỆ THỐNG CŨ (REVERSE ENGINEERING)

Trước khi viết bất kỳ dòng Blueprint nào cho dự án Brownfield, Tech Lead / AI bắt buộc phải thực hiện 3 bước khảo sát:

1. **Bóc tách Lược đồ Dữ liệu Hiện hữu (Schema Extraction)**:
   * Yêu cầu hoặc phân tích file dump SQL thật (`schema.sql`), migrations cũ, hoặc models ORM hiện tại.
   * Vẽ bản đồ phụ thuộc: Xác định rõ các bảng nào là "Hotspot" (nhiều hệ thống cùng đọc/ghi), các cột nào chứa logic ẩn (ví dụ: cờ `status = 99` là logic nội bộ không có tài liệu).

2. **Khoanh Vùng Ranh Giới Chịu Lỗi (Blast Radius Mapping)**:
   * Đánh dấu các module cũ không được phép đụng vào (Untouchable Legacy Core).
   * Lập danh sách các API / Webhook cũ mà client bên ngoài hoặc ứng dụng di động cũ vẫn đang gọi.
3. **Brownfield Blast-Radius Grep Audit & `Insertion Guard Contract`**:
   * Trước khi chọn điểm chèn vào file cũ (đặc biệt trên Theme/Frontend), bắt buộc chạy đủ 4 bước grep (Callers của snippet/section, Legacy JS event listeners, Catalog/Schema distribution, và CI secrets) và khóa điểm chèn bằng **3-Phase Rollout** theo [references/reasoning_slicing_rollout.md](../references/reasoning_slicing_rollout.md).

---

## 3. CÁC MẪU THIẾT KẾ KIẾN TRÚC BROWNFIELD CHUẨN MỰC

```mermaid
flowchart LR
    subgraph NEW_WORLD ["HỆ THỐNG MỚI (Clean Architecture)"]
        NewApp["New Service / Module"]
        NewDB["New Schema / Tables (3NF)"]
    end

    subgraph ACL_LAYER ["TẦNG CHỐNG THA HÓA (Anti-Corruption Layer)"]
        Adapter["Data Mapper & Adapter"]
        EventBus["Sync Bus / Dual-write"]
    end

    subgraph OLD_WORLD ["HỆ THỐNG CŨ (Legacy Core)"]
        LegacyApp["Monolith Cũ (PHP/Java/Rails...)"]
        LegacyDB["Legacy DB (200 Bảng, No FK, Mixed Encoding)"]
    end

    NewApp --> Adapter
    Adapter --> LegacyDB
    Adapter --> LegacyApp
    NewApp --> NewDB
```

### 3.1. Tầng Chống Tha Hóa (Anti-Corruption Layer - ACL)
* **Mục đích**: Ngăn chặn mô hình dữ liệu méo mó của hệ thống cũ làm "ô nhiễm" Domain Model của module mới.
* **Quy chuẩn**:
  * Module mới chỉ giao tiếp với Domain Entities chuẩn mực.
  * Tầng ACL đóng vai trò thông dịch viên (Translator/Mapper):
    - Chuyển đổi mã trạng thái cũ (`st = 'A'`) thành Enum mới (`OrderStatus::ACTIVE`).
    - Ép kiểu dữ liệu an toàn, xử lý triệt để các trường hợp NULL hoặc dữ liệu sai định dạng từ hệ thống cũ.

### 3.2. Chiến Lược Di Chuyển Không Gián Đoạn (Expand and Contract Pattern)
Khi cần sửa đổi bảng dữ liệu cũ:
* **Pha 1 (Expand - Mở rộng)**: Tạo cột/bảng mới song song. Backend mới ghi đồng thời vào cả cột cũ và cột mới (Dual-Write).
* **Pha 2 (Migrate - Chuyển dịch)**: Chạy background job để backfill toàn bộ dữ liệu lịch sử từ cột cũ sang cột mới.
* **Pha 3 (Contract - Thu hẹp)**: Chuyển toàn bộ luồng đọc (Read) sang cột mới. Sau 2-4 tuần kiểm tra ổn định mới ngừng ghi cột cũ.

### 3.3. Mô Hình Cây Si (Strangler Fig Pattern)
* Đối với việc bóc tách tính năng từ Monolith cũ:
  * Đặt một Reverse Proxy (Nginx, Traefik, AWS CloudFront) phía trước.
  * Định tuyến từng đường dẫn cụ thể (ví dụ: `/api/v2/checkout`) sang Module mới.
  * Toàn bộ các đường dẫn khác tiếp tục trỏ về Monolith cũ.
  * Triệt tiêu rủi ro "bàn giao tất cả cùng lúc" (Big Bang Release).

### 3.4. Kiến Trúc Quá Độ 2 Chặng (Two-Stage Pragmatic Cutover Architecture)
Khi hiện đại hóa hệ thống mà đối tác ngoại vi (Legacy ERP, POS, WMS cũ) **chưa kịp nâng cấp API hoặc feed dữ liệu** để tương thích với nền tảng mới:
* **Triết lý chỉ đạo**: *"Giải pháp tùy biến tạm thời ở tầng ngoài luôn dễ tháo bỏ để quay về hành vi native hơn là cố ép tính năng native hoạt động tùy biến ngay từ đầu"* (*Custom and temporary is easier to revert to native behaviour than native is to make custom*).
* **Quy trình 2 chặng**:
  * **Chặng 1 (Go-live Fast-Track / Tạm thời)**:
    - Chấp nhận thiết kế giải pháp cầu nối tạm thời (Temporary Bridge) ở tầng ngoài: Frontend stitching, adapter middleware, hoặc luồng dữ liệu trung gian.
    - Khách hàng và stakeholder phải ký xác nhận chấp nhận một trải nghiệm có độ suy giảm có chủ đích (ví dụ: chuyển trang theo màu thay vì đổi variant in-place) để bảo đảm ngày ra mắt (Go-live on time).
  * **Chặng 2 (Post-launch Native Consolidation / Chuẩn hóa)**:
    - Xác định rõ mốc thời hạn cam kết (Day 30 hoặc Day 60 sau Go-live).
    - Khi phía ERP/kế thừa hoàn tất nâng cấp feed/API: Tiến hành di chuyển dữ liệu (Data Migration / Custom Metadata Remap), chuyển dịch 100% về tính năng Native của nền tảng và tháo dỡ toàn bộ code cầu nối tạm thời của Chặng 1.

---

## 4. BẢNG TIÊU CHÍ AN TOÀN KHI DUYỆT BẢN THIẾT KẾ BROWNFIELD

1. [ ] **Khả năng tương thích ngược (Backward Compatibility)**: 100% các API cũ không bị phá vỡ hợp đồng dữ liệu.
2. [ ] **Kế hoạch Rollback tức thì (Instant Rollback Plan)**: Nếu module mới gặp sự cố trên Production, hệ thống có thể bật cờ Feature Flag hoặc đổi cấu hình Reverse Proxy để quay lại luồng cũ trong vòng $< 5$ phút.
3. [ ] **Kiểm thử đối soát song song (Shadow/Dark Launching)**: Các giao dịch quan trọng (tính giá, thanh toán) phải có cơ chế chạy ngầm song song giữa logic cũ và logic mới để so sánh kết quả trước khi switch chính thức.
4. [ ] **Nguyên tắc Mặc định Nền tảng (Platform OOTB Baseline)**: Đối với SaaS/PaaS, đã xác lập rõ ràng các hành vi Out-of-the-box làm ranh giới phạm vi.
5. [ ] **Lộ trình Quá độ 2 Chặng (Two-Stage Roadmap)**: Nếu có giải pháp chắp vá tạm thời để kịp Go-live, bắt buộc phải có tài liệu đặc tả ngày tháo dỡ và kế hoạch chuẩn hóa Native ở Chặng 2.

---

## 5. PHỤ LỤC CÓ ĐIỀU KIỆN: HỆ THỐNG CÓ PHÂN HỆ SAAS-HOSTED / BASE-THEME CMS

> [!CAUTION]
> **ĐIỀU KHOẢN KÍCH HOẠT BẮT BUỘC (CONDITIONAL ACTIVATION GUARD)**:
> * **CHỈ áp dụng** mục này khi dự án có phân hệ chạy trên nền tảng **SaaS-hosted / Commerce SaaS / Base-Theme CMS** (dù Storefront/Middleware tự build hay dùng Base Theme). *(Nếu dự án dùng Shopify/Horizon, nạp thêm Stack Adapter [SHOPIFY_PLAYBOOK.md](../adapters/shopify/SHOPIFY_PLAYBOOK.md) và [HORIZON_GOTCHAS.md](../adapters/shopify/HORIZON_GOTCHAS.md)).*
> * **BỎ QUA HOÀN TOÀN** nếu dự án là hệ thống Custom 100% (Profile A thuần túy).
> * **PHÂN BIỆT 2 HÌNH THÁI TRÁNH NHẦM LẪN PHẠM VI**:
>   - **`In-Place Storefront Rebuild` (Làm ngay trên Store/CMS đang chạy)**: Dựng Preview Theme / Storefront mới trực tiếp trên cùng hệ thống đang vận hành (`100%` dữ liệu danh mục, đơn hàng, khách hàng giữ nguyên tại chỗ). **KHÔNG CÓ** thao tác migrate dữ liệu giữa 2 nền tảng — chỉ chuẩn hóa dữ liệu tại chỗ (thứ tự media, custom metadata/structured content, biến thể phụ trợ) và nạp `301` redirect cho các URL/plugin cũ bị thay thế. Nghiêm cấm ghi nhầm *"migrate từ \<domain đang chạy\>"* vào tài liệu.
>   - **`Cross-Platform Migration` (Chuyển từ nền tảng khác sang hệ thống mới)**: Chỉ kích hoạt khi dữ liệu thực sự chuyển từ hệ thống nguồn khác sang môi trường mới.

1. **Phân Loại Màn Hình Platform-Hosted Trong Screen Inventory**:
   * Tách rõ trạng thái màn hình đội ngũ tự code (`Not started` / `In progress` / `Done`) khỏi màn hình do nền tảng SaaS host hoặc khách hàng tự cấu hình:
     - `Platform-native`: Màn hình gốc của nền tảng không can thiệp code (vd: Checkout chuẩn, Thank-you page, Transactional Email mặc định).
     - `Configured by Client`: Màn hình cấu hình trong Admin Console do khách hàng vận hành (vd: Catalog, Promotions/Discounts, Automation Workflows, Translations).
   * Mục đích: Khóa phạm vi build & QA, tránh dev hoặc QA tự mở ticket cho phần thuộc về Admin nền tảng.
2. **Tách Ranh Giới SLA & NFR Trong `quality_requirements.md`**:
   * Phân định rõ chỉ tiêu nào do nền tảng SaaS gánh theo SLA của hãng (vd: Core Checkout uptime, Platform Storefront API) và chỉ tiêu nào thuộc về các thành phần Vendor tự xây dựng (Headless Storefront, Middleware, Custom Backoffice).
3. **Kỷ Luật Shared Environment (Khi Dev & Prod Dùng Chung 1 SaaS Store / CMS)**:
   * Nếu khách hàng vận hành trên 1 môi trường dùng chung cho Dev/UAT và Prod (khách vẫn bán hàng & nhập dữ liệu mới hằng ngày):
     - Bắt buộc lập **1 ADR riêng** ghi rõ cơ chế tách môi trường và đưa vào `risk_register.md` (`R-NN`), phân tách tường minh **Dev-Safe** vs **Cutover-Only** (cấm chạy sớm batch variant/media/giá vùng/bộ lọc tìm kiếm global/`301` redirect lên dữ liệu đang vận hành).
     - **Cấm bật chế độ Test/Sandbox Payment toàn hệ thống hoặc Automatic Global Discount** trên Live Store đang bán; tuân thủ đầy đủ Stack Adapter Isolation Guardrails (nếu dùng) và **Test Data Hygiene** (Rule 07) để không để sót đơn hàng/dữ liệu test trên hệ thống thật.
     - **Cấm mở URL cài đặt app/plugin của Production** trong khi môi trường Dev đang gắn chung; thực hiện cutover các tích hợp gắn store (carrier service, webhook receiver, tax service) từng bước theo checklist.
4. **Kỷ Luật 2-Commit Baseline Cho Base-Theme / Upstream Template Rebuild (Vendor Guard)**:
   * Khi thay thế hoặc nâng cấp Base Theme/Template trên nhánh rebuild mới, bắt buộc tách mốc khởi tạo thành **2 commit độc lập** (đề xuất user chạy tay):
     - **Commit 1 (Vanilla Upstream Base Theme/Template Only)**: Chỉ chứa mã nguồn template/theme gốc sạch của hãng/nhà cung cấp. Mục đích tạo mốc `HEAD` sạch để Vendor Guard script kích hoạt kiểm tra diff thật ngay lập tức.
     - **Commit 2 (DX Tooling & Docs)**: Chứa file cấu hình ignore/lint, hooks, scripts kiểm tra, `AGENTS.md` và `docs/`.
5. **Danh Mục Kiểm Chứng SEO & Machine-Readable Parity Bắt Buộc (Legacy vs New Storefront)**:
   * Trước khi Cutover, task SEO/Go-Live bắt buộc có bài kiểm tra `V-02` đối chiếu từng URL mẫu (Home, Listing/PLP gốc, Listing có tham số lọc & phân trang `?page=2`, Detail/PDP, trang Editorial, `/robots.txt`, `/sitemap.xml`) giữa Live cũ và Preview mới:
     - `canonical` đúng chuẩn (không trỏ nhầm trang lọc/phân trang gây duplicate index).
     - `hreflang` khớp giữa các vùng thị trường / đa ngôn ngữ (nếu bán đa thị trường).
     - `meta title/description`, `og:*` / `twitter:*`, và `JSON-LD` (`Organization`, `WebSite`, `Product`, `BreadcrumbList` — **0 duplicate schema**, tắt mọi snippet schema trùng từ app/plugin cũ).
     - Mã xác minh chủ sở hữu (GSC) & Tag Manager (`GTM`) tuân thủ Consent Mode / Privacy quy định từng khu vực.
     - **`/llms.txt`**: Nếu không nằm trong SOW/BID thì xếp theo `Platform OOTB Baseline` và mở 1 dòng quyết định rõ trong `OI-NN` (chỉ làm khi Tech Lead / Client chốt).
6. **Kiểm Chứng Admin & Thanh Toán Đa Tiền Tệ Ngày 1 (Multi-Currency & Admin Spike)**:
   * Với dự án SaaS Commerce có yêu cầu giá đa thị trường ở quốc gia **không hỗ trợ cổng thanh toán bản địa của nền tảng**: bắt buộc kiểm tra trực tiếp Admin ở Pha 0 (`Plan`, `Region/Store settings`, `Payment Gateways`, `Multi-Region Pricing`), tách rõ **Checkout Currency** (do cổng thanh toán/nền tảng ràng buộc) vs **Regional Catalog / Display Pricing** (giá theo vùng + Currency Converter hiển thị tham khảo), và gắn nhãn **`[SPIKE_REQUIRED]`** / tách `SPIKE-01` (`P0`) nếu chưa kiểm chứng được thực tế — **cấm đánh dấu ADR là `ACCEPTED` trước khi có bằng chứng xác nhận**.

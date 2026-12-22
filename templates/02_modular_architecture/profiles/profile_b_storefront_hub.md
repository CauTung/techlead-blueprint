# Profile B Module: Storefront & Block-Based Theme Hub (`00_master_architecture.md`)

> **Khi nào nạp:** Dự án thuộc **Profile B** (Headless/Block CMS Theme, BigCommerce, WooCommerce, Magento, Shopify OS 2.0...) hoặc tầng Storefront của **Profile C**. Thay thế các mục 2.2, 4 và 5 của [template_master_architecture.md](../template_master_architecture.md). *(Nếu dự án dùng Shopify, nạp kèm [SHOPIFY_PLAYBOOK.md](../../../adapters/shopify/SHOPIFY_PLAYBOOK.md)).*

---

## 2.2. Level 2: Container Diagram (Storefront & Theme Ecosystem — Profile B)

```mermaid
flowchart TD
    subgraph ClientBrowser ["Trình Duyệt Khách Hàng (End-User Browser)"]
        StorefrontUI["Storefront UI (Template / Component Engine / CSS Tokens / Web Components)"]
        StateBus["Global Client State & Event Bus (window.<ProjectNamespace>.<StateService>)"]
    end

    subgraph PlatformCloud ["Nền Tảng SaaS Commerce / CMS"]
        EdgeCDN["Edge CDN & Asset Server"]
        CoreEngine["Core Commerce / CMS & Checkout Engine"]
        MetadataStore["Custom Metadata & Structured Content Store"]
        AjaxAPI["Storefront AJAX / Rendering API"]
        PlatformGQL["Storefront GraphQL / REST API"]
    end

    subgraph AppEcosystem ["Hệ Sinh Thái Tiện Ích / Ứng Dụng (Extensions & Apps)"]
        SearchApp["Search & Filter Extension"]
        MerchApp["Merchandising / Promotions Extension"]
        UgcApp["Reviews & UGC Extension"]
    end

    StorefrontUI -->|Fetch Assets & CSS/JS| EdgeCDN
    StorefrontUI <-->|State Mutate & Event Sync| StateBus
    StateBus -->|Async JSON Requests| AjaxAPI
    StorefrontUI -->|Filters & Search| SearchApp
    StorefrontUI -->|Recommendations & Badges| MerchApp
    StorefrontUI -->|Reviews Widget| UgcApp
    AjaxAPI & PlatformGQL -->|Core Actions & Inventory| CoreEngine
    CoreEngine <-->|Read / Write Metadata| MetadataStore
```

## 2.3. Nền Tảng Storefront Toàn Cục & Quyền Chi Phối App (Global Foundations)
- **Base Theme & Vendor Guardrails**: Ghi rõ Base Theme/Template version, quy tắc prefix file custom (`<CUSTOM_MODULE_PREFIX>` — vd: `components/<prefix>-*` / `sections/<prefix>-*`), và ledger sửa đổi vendor files (nếu có).
- **Design Tokens & Breakpoints**: Bảng CSS custom properties (`--color-*`, `--font-*`, `--space-*`), breakpoint Mobile `375px` (`P0`), Desktop `1440px` (`P0`), touch target >= `44px × 44px`, input mobile `font-size >= 16px`.
- **SaaS App / Plugin Authority Matrix** (Rule 11):

| Khu vực / Quyền kiểm soát | Hệ thống làm chủ duy nhất (Single Authority) | App/Plugin bị cấm ghi đè | Phương án Kill-Switch (< 1 phút) |
|---|---|---|---|
| Hiển thị giá & giảm giá | `<Core Platform / Promotion Engine>` | `<Các app/plugin khác>` | Tắt Extension toggle hoặc Feature Flag |
| `<PRIMARY_UI_SLOT>` | `<Extension Block / Custom Module>` | `<Script inject trực tiếp>` | Bật/tắt Module/Block trong Admin Console |

- **Platform & Extension Tier / Quota Readiness (Pre-Transfer Gate)** *(chốt năng lực kỹ thuật & điều kiện chuyển giao gói dịch vụ trước khi go-live; báo giá chi tiết xem riêng ở tài liệu thương mại)*:

| Nhóm (Platform Plan / Extension) | Giải pháp / Tier dự kiến | Ngưỡng dữ liệu quyết định Tier | Chủ sở hữu tài khoản & thanh toán | Kiểm tra chuyển giao (Sandbox → Live) |
|---|---|---|---|---|
| `<Platform Plan>` | `<Tier khuyến nghị>` | `<vd: số staff accounts / Catalogs / API quota>` | `<Client / Owner>` | `<Xác nhận quyền transfer & billing>` |
| `<Extension / Plugin>` | `<Tên & Tier>` | `<vd: tổng số locations / entries / events>` | `<Client / Owner>` | `<Kiểm tra giữ free-tier / license trên Live>` |

---

## 4. KIẾN TRÚC DỮ LIỆU METADATA & STRUCTURED CONTENT (SINGLE SOURCE OF DATA TRUTH)

> [!IMPORTANT]
> Trong dự án Storefront/Block CMS không quản trị DDL SQL trực tiếp *(Custom Fields / Metafields / ACF / CMS Content Types — tùy nền tảng)*, hai bảng dưới đây là **Lược đồ Dữ liệu Duy nhất** cho toàn bộ các Spoke màn hình (`domains/*.md`).

### 4.1. Bảng Đăng Ký Custom Fields / Metadata Trung Tâm (Central Metadata Registry)

| Namespace / Group | Key | Resource / Entity Target | Field Type | List? | Validation / Regex | Master Ownership | Mục đích sử dụng |
|---|---|---|---|:---:|---|---|---|
| `<NAMESPACE_1>` | `<FIELD_KEY_1>` | `<TARGET_ENTITY_1>` | `<TYPE_1>` | `<Yes / No>` | `<VALIDATION_RULE_1>` | `<OWNER_ROLE_1>` | `<Mục đích nghiệp vụ>` |
| `<NAMESPACE_2>` | `<FIELD_KEY_2>` | `<TARGET_ENTITY_2>` | `<TYPE_2>` | `<Yes / No>` | `<VALIDATION_RULE_2>` | `<OWNER_ROLE_2>` | `<Mục đích nghiệp vụ>` |

### 4.2. Danh Mục Thực Thể Nội Dung Có Cấu Trúc (Structured Content / Custom Entity Definitions)

| Tên Thực Thể | Handle / Slug | Danh sách Fields & Types | Liên kết tham chiếu | Quyền quản trị |
|---|---|---|---|---|
| `<ENTITY_NAME_1>` | `<ENTITY_HANDLE_1>` | `<field_1 (type), field_2 (type), ...>` | `<REFERENCED_BY_1>` | `<ADMIN_OWNER_1>` |
| `<ENTITY_NAME_2>` | `<ENTITY_HANDLE_2>` | `<field_1 (type), field_2 (type), ...>` | `<REFERENCED_BY_2>` | `<ADMIN_OWNER_2>` |

### 4.3. Bản Đồ Dữ Liệu Theo Màn Hình & Dữ Liệu Mẫu (`Per-Screen Data Map & Sample Records`)
- **Per-Screen Data Map**: Bảng ánh xạ từng màn hình (`SCR-xx`) cần đọc/ghi những Metadata/Custom Fields hoặc Native Objects nào.
- **Sample Records (`Dữ liệu mẫu`)**: Đính kèm tối thiểu **1 ví dụ giá trị/JSON mẫu cụ thể** cho từng Custom Entity/Content Definition hoặc cấu trúc JSON phức tạp để PM/Khách hàng hình dung được cách nhập liệu thực tế trong Admin.

---

## 5. QUẢN LÝ TRANH CHẤP CLIENT STATE & EVENT BUS (PROFILE B)

1. **Chống Race Condition Client Mutation (Async State Concurrency)**:
   - Nút hành động (`<PRIMARY_MUTATION_CTA>`, `+` / `-`) chuyển ngay sang trạng thái `is-loading` (`disabled` / `aria-busy="true"`), kèm **In-Flight Mutation Lock** chống bấm đúp cho đến khi response hoàn tất.
   - Áp dụng **Debounce `300ms`** cho thao tác tăng/giảm liên tiếp trước khi gửi `<MUTATE_UPDATE_ENDPOINT>`.
2. **Optimistic Availability Guard**:
   - Kiểm tra trạng thái khả dụng của lựa chọn/biến thể trên client trước khi gửi request.
   - Khi nền tảng trả về `422 Unprocessable Entity` (vượt giới hạn/tồn kho) $\rightarrow$ phát sự kiện `<state:error>`, hiển thị thông báo rõ ràng, khôi phục giá trị hợp lệ tối đa.
3. **Client State & Event Bus Chuẩn Hóa**:
   ```javascript
   window.<ProjectNamespace> = window.<ProjectNamespace> || {};
   window.<ProjectNamespace>.<StateService> = {
     async add(payload) { /* <MUTATE_ADD_ENDPOINT> -> dispatch '<state:updated>' */ },
     async change(key, value) { /* <MUTATE_UPDATE_ENDPOINT> -> dispatch '<state:updated>' */ },
     async get() { /* <STATE_GET_ENDPOINT> */ }
   };
   ```
4. **Modal / Drawer Stacking & Cross-Page Fragment Contract**:
   - **Cross-Page Fragment**: Nếu modal/popup toàn cục cần nạp schema hoặc dữ liệu của thực thể khác khi đang đứng ngoài trang chi tiết (vd bấm `Edit` từ Cart Drawer ở Home/PLP), định nghĩa rõ endpoint fragment chuẩn của nền tảng (trên Shopify OS 2.0 dùng Section Rendering API `?section_id=<prefix>-<feature>`, không tạo template `?view=` rời rạc).
   - **Top-Layer & Focus-Trap Handoff**: Nếu một `<dialog>` / Drawer đang mở (giữ browser top-layer `showModal()` hoặc `trapFocus`), bắt buộc đóng drawer hiện tại **trước khi** mở modal portal; giữ cache DOM theo entity ID trong portal thay vì xóa node modal của trang hiện tại.

# Template: Master Architecture (The Hub — Trung Tâm Kiến Trúc & Dữ Liệu Duy Nhất)

> **MÔ HÌNH KIẾN TRÚC HUB-AND-SPOKE & PROFILE MODULES**:
> File này là **Lõi The Hub (`architecture/00_master_architecture.md`)**. Để tiết kiệm context window và tránh nhầm ngữ cảnh giữa các hình thái hệ thống, chỉ nạp đúng **1 module Profile tương ứng** dưới đây khi soạn các mục 2.2, 4 và 5:
> - **Profile A (Full-Stack / Backend-Heavy — SQL DDL, Redis Lua, Docker):** [profiles/profile_a_backend_hub.md](./profiles/profile_a_backend_hub.md)
> - **Profile B (Storefront & Block-Based Theme — Custom Metadata, Client Event Bus, App Authority):** [profiles/profile_b_storefront_hub.md](./profiles/profile_b_storefront_hub.md)
> - **Profile C (Hybrid Storefront + Custom App / Middleware / ERP):** [profiles/profile_c_hybrid_hub.md](./profiles/profile_c_hybrid_hub.md)
> - **Các cánh Spoke (`architecture/domains/<domain_slug>.md`):** Kế thừa từ The Hub, chỉ giữ Screens, State Machine, APIs và Edge Cases của từng Bounded Context.
> - **Hợp đồng dùng chung (`architecture/contracts/shared_registry.md`):** DTOs, UI Components, HTTP Headers và Event Envelopes dùng chung.

---

# BẢN VẼ KIẾN TRÚC TRUNG TÂM (MASTER ARCHITECTURE HUB): `<TÊN_DỰ_ÁN>`

*Hình thái:* `[ Profile A | Profile B | Profile C ]` · *Single Source of Truth cho Dữ liệu & Hạ tầng Toàn cục.*  
*Quy chuẩn áp dụng:* [Rule 01](../../rules/01_architecture_adr_rules.md) · [Rule 02](../../rules/02_database_data_integrity_rules.md) · [Rule 03](../../rules/03_concurrency_locking_rules.md) · [Rule 04](../../rules/04_api_resilience_rules.md) · [Rule 06](../../rules/06_security_compliance_rules.md) · [Rule 08](../../rules/08_brownfield_legacy_adaptation_rules.md)

---

## MỤC LỤC THE HUB
1. [Nguyên tắc Thiết kế & Ràng buộc Bất biến (System Invariants)](#1-nguyên-tắc-thiết-kế--ràng-buộc-bất-biến-system-invariants)
2. [Tô-pô Hệ thống & Sơ đồ C4 (Topology & C4 Models)](#2-tô-pô-hệ-thống--sơ-đồ-c4-topology--c4-models)
3. [Hồ sơ Quyết định Kiến trúc Nền tảng (Core ADR Master Registry)](#3-hồ-sơ-quyết-định-kiến-trúc-nền-tảng-core-adr-master-registry)
4. [Mô hình Dữ liệu Duy nhất (Single-Source Data Model)](#4-mô-hình-dữ-liệu-duy-nhất-single-source-data-model)
5. [Cơ chế Đồng thời, Khóa & Phòng vệ Tích hợp (Global Concurrency)](#5-cơ-chế-đồng-thời-khóa--phòng-vệ-tích-hợp-global-concurrency)
6. [Giao thức Truyền thông & Chuẩn Báo lỗi RFC 7807](#6-giao-thức-truyền-thông--chuẩn-báo-lỗi-rfc-7807)
7. [Bản đồ Phân rã Bounded Context (Domain Boundary Map)](#7-bản-đồ-phân-rã-bounded-context-domain-boundary-map)

---

# 1. NGUYÊN TẮC THIẾT KẾ & RÀNG BUỘC BẤT BIẾN (SYSTEM INVARIANTS)

## 1.1. Hệ thống Mã Định danh Truy vết 2 Chiều & Quy tắc Một Ngôi Nhà
- **Luật Bất Biến ID (Immutable & Never Reused)**: Mọi ID đã cấp tuyệt đối không đánh số lại và không tái sử dụng; mục bỏ giữ trạng thái `Retired`.
- **One Home Per Fact**: Business Rules sống tại `01_spec.md` §6; NFR tại `architecture/quality_requirements.md`; Open Items tại `docs/tracking/open_items.md`; chi phí vận hành tại 1 mục duy nhất. Các file khác chỉ trích dẫn ID.
- Bảng chuẩn tiền tố: `F-xx` (Feature), `BR-<DOM>-NN` / `BR-xx` (Business Rule), `<AREA>-NN` / `SCR-xx` (Screen), `QR-<CAT>-NN` (NFR), `OI-NN` (Open Item kèm `Provisional: ... (OI-NN)`), `R-NN` (Risk), `ADR-NNNN` (Decision), `E-xx` (Edge Case), `AC-xx` (EARS Criteria), `TASK-NNN` / `T-xx` (Task).

## 1.2. Các Ràng buộc Bất biến Cốt lõi
1. **Độ chính xác Định lượng & Tài chính**: Lưu số nguyên nhỏ nhất (smallest unit) hoặc `NUMERIC`/`DECIMAL`, kèm ISO-4217 (`VND`, `USD`, `AUD`). Cấm `FLOAT`/`DOUBLE`.
2. **Snapshot Giao dịch Bắt buộc**: Mọi bản ghi giao dịch cam kết (Order, Booking, Contract, Invoice) phải sao lưu bất biến giá, tên thực thể và chính sách tại thời điểm commit — cấm JOIN ngược bảng danh mục để tính lại lịch sử.
3. **Chuẩn Thời gian UTC**: Backend/DB lưu `TIMESTAMPTZ` / UTC; Client format theo múi giờ cục bộ.
4. **Chiến lược Xóa**: Soft Delete (`deleted_at NULL`) + Partial Index cho thực thể nghiệp vụ; Hard Delete chỉ dùng cho lock/session/OTP hết hạn.

---

# 2. TÔ-PÔ HỆ THỐNG & SƠ ĐỒ C4 (TOPOLOGY & C4 MODELS)

## 2.1. Level 1: System Context Diagram (C4 Context)
```mermaid
flowchart TD
    User["End Users / Client Applications"] -->|HTTPS / WSS| Edge["Edge Network / CDN / Reverse Proxy"]
    Operator["Internal Operators / Admins"] -->|HTTPS / SSO| Edge
    Edge --> Core["Core Application / Commerce Platform"]
    Core --> Auth["Identity Provider (OAuth2 / OIDC)"]
    Core --> Partners["External APIs (Payment / ERP / 3PL / Vendor)"]
    Core --> Notify["Notification Services (Email / SMS / Push)"]
```

## 2.2 & 2.3. Container Diagram & Hạ tầng theo Profile
*(Chèn trực tiếp mục 2.2 & 2.3 từ module Profile tương ứng: [Profile A](./profiles/profile_a_backend_hub.md) | [Profile B](./profiles/profile_b_storefront_hub.md) | [Profile C](./profiles/profile_c_hybrid_hub.md).)*

---

# 3. HỒ SƠ QUYẾT ĐỊNH KIẾN TRÚC NỀN TẢNG (CORE ADR MASTER REGISTRY)

| Mã ADR | Quyết định kỹ thuật | Phương án chọn | Đánh đổi / Lý do chính | Trạng thái |
|:---:|---|---|---|:---:|
| `ADR-0001` | Kiến trúc tổng thể | `<ARCHITECTURE_STYLE>` | `<Tối ưu TCO, tránh over-engineering>` | `ACCEPTED` |
| `ADR-0002` | Lưu trữ & Khóa chính | `<PRIMARY_DATA_STORE>` | `<Chuẩn 3NF, bảo vệ index / Single Data Map>` | `ACCEPTED` |
| `ADR-0003` | Xác thực & Phân quyền | `<AUTH_MECHANISM>` | `<Chống XSS, tách quyền rạch ròi>` | `ACCEPTED` |
| `ADR-0004` | Đồng thời & Khóa | `<CONCURRENCY_STRATEGY>` | `<Triệt tiêu overselling / double submit>` | `ACCEPTED` |
| `ADR-0005` | Giao tiếp & Mã lỗi | `<API_AND_ERROR_PROTOCOL>` | `<Chuẩn hóa xử lý lỗi đa client>` | `ACCEPTED` |

*(Chi tiết từng ADR theo [template_adr.md](../03_components/template_adr.md).)*

---

# 4. MÔ HÌNH DỮ LIỆU DUY NHẤT (SINGLE-SOURCE DATA MODEL)
*(Chèn trực tiếp mục 4 từ module Profile tương ứng:)*
- **Profile A:** Master ERD + Executable SQL DDL + Snapshot Columns ([profile_a_backend_hub.md](./profiles/profile_a_backend_hub.md#4-mô-hình-csdl--mã-nguồn-ddl-chuẩn-production-central-single-source-ddl))
- **Profile B:** Central Metadata Registry + Structured Content Definitions ([profile_b_storefront_hub.md](./profiles/profile_b_storefront_hub.md#4-kiến-trúc-dữ-liệu-metadata--structured-content-single-source-of-data-truth))
- **Profile C:** Hybrid Source-of-Truth Matrix + cả Storefront Data Map & Middleware DB ([profile_c_hybrid_hub.md](./profiles/profile_c_hybrid_hub.md#4-phân-định-quyền-làm-chủ-dữ-liệu-hybrid-source-of-truth-matrix))
- **Bắt buộc cho nghiệm thu PM/Khách hàng**: Với mỗi custom entity / bảng cấu trúc phức tạp / metadata definition, đính kèm **(1) Bản đồ phụ thuộc Dữ liệu theo Màn hình (`SCR-xx -> Data Source`)** và **(2) 1 Bản ghi mẫu cụ thể (`Sample Record / JSON Payload`)** để Dev và khách hàng hiểu thống nhất.

---

# 5. CƠ CHẾ ĐỒNG THỜI, KHÓA & PHÒNG VỆ TÍCH HỢP (GLOBAL CONCURRENCY)
*(Chèn trực tiếp mục 5 từ module Profile tương ứng: [Profile A](./profiles/profile_a_backend_hub.md#5-cơ-chế-đồng-thời--khóa-phân-tán-toàn-cục-profile-a) | [Profile B](./profiles/profile_b_storefront_hub.md#5-quản-lý-tranh-chấp-client-state--event-bus-profile-b) | [Profile C](./profiles/profile_c_hybrid_hub.md#5-phòng-vệ-webhook-idempotency--kill-switch-profile-c).)*

---

# 6. GIAO THỨC TRUYỀN THÔNG & CHUẨN BÁO LỖI RFC 7807

Mọi API trả lỗi `4xx`/`5xx` dùng `Content-Type: application/problem+json` (mẫu đầy đủ tại [rfc7807_problem_details.json](../../examples/code_samples/rfc7807_problem_details.json)):

```json
{
  "type": "https://api.domain.com/errors/RESOURCE_LOCKED",
  "title": "Tài nguyên đang được xử lý",
  "status": 409,
  "detail": "Tài nguyên hiện đang được một phiên giao dịch khác xử lý. Vui lòng thử lại sau giây lát.",
  "instance": "/v1/resources/123/mutate",
  "code": "ERR_RESOURCE_LOCKED",
  "timestamp": "<ISO8601_UTC_TIMESTAMP>",
  "invalid_params": []
}
```

- **400** `ERR_VALIDATION_FAILED` / `ERR_INVALID_PARAMETER` · **401** `ERR_UNAUTHENTICATED` · **403** `ERR_FORBIDDEN_ACCESS` · **404** `ERR_RESOURCE_NOT_FOUND`
- **409** `ERR_RESOURCE_CONFLICT` · **422** `ERR_BUSINESS_RULE_VIOLATED` · **429** `ERR_RATE_LIMIT_EXCEEDED` · **502/503** `ERR_SERVICE_UNAVAILABLE`

---

# 7. BẢN ĐỒ PHÂN RÃ BOUNDED CONTEXT (DOMAIN BOUNDARY MAP)

| Mã Domain | Tên Bounded Context | Quyền sở hữu Dữ liệu (Tables / Metadata / Content Types) | Màn hình chi phối | File Domain Spoke | Task IDs |
|:---:|---|---|---|---|---|
| `DOM-01` | `<DOMAIN_1_NAME>` | `<OWNED_TABLES_OR_ENTITIES_1>` | `SCR-01..03` | `architecture/domains/<domain_1_slug>.md` | `<TASK_RANGE_1>` |
| `DOM-02` | `<DOMAIN_2_NAME>` | `<OWNED_TABLES_OR_ENTITIES_2>` | `SCR-04..05` | `architecture/domains/<domain_2_slug>.md` | `<TASK_RANGE_2>` |
| `DOM-03` | `<DOMAIN_3_NAME>` | `<OWNED_TABLES_OR_ENTITIES_3>` | `SCR-06..08` | `architecture/domains/<domain_3_slug>.md` | `<TASK_RANGE_3>` |
| `DOM-04` | `<DOMAIN_4_NAME>` | `<OWNED_TABLES_OR_ENTITIES_4>` | `SCR-09..10` | `architecture/domains/<domain_4_slug>.md` | `<TASK_RANGE_4>` |

## 7.1. Giao thức Tương tác Chéo (Cross-Domain Communication)
- **Cross-Domain Read**: Modular Monolith được phép JOIN qua FK; tách service bắt buộc đọc qua Internal API hoặc Read Projection.
- **Cross-Domain Mutation**: Cấm Domain A `UPDATE`/`DELETE` trực tiếp bảng của Domain B; bắt buộc gọi Domain Service Interface hoặc phát Domain Event qua Event Bus.

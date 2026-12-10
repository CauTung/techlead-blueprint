# Profile C Module: Hybrid Storefront + Custom App / Middleware Hub (`00_master_architecture.md`)

> **Khi nào nạp:** Dự án **Enterprise Hybrid Commerce (`Profile C`)** vừa build **Storefront Theme** (`Profile B`), vừa build **Custom App / Theme App Extension** và/hoặc **Middleware tích hợp ERP / 3PL / Đa kho**.
> Kết hợp phần Storefront từ [profile_b_storefront_hub.md](./profile_b_storefront_hub.md) và phần Backend/DB (nếu có CSDL riêng) từ [profile_a_backend_hub.md](./profile_a_backend_hub.md), bổ sung thêm kiến trúc cầu nối dưới đây. Nếu dự án dùng Shopify, nạp kèm [SHOPIFY_PLAYBOOK.md](../../../adapters/shopify/SHOPIFY_PLAYBOOK.md).

---

## 2.2. Level 2: Container Diagram (Hybrid Storefront + Middleware — Profile C)

```mermaid
flowchart TD
    subgraph Storefront ["Tầng 1: Storefront & Platform Extensions"]
        ThemeUI["Storefront Theme / UI (Custom Sections + OOTB Pages)"]
        AppExt["Platform Extensions / Plugins"]
        StateBus["Global Client State Event Bus"]
    end

    subgraph CommercePlatform ["Tầng 2: Nền Tảng SaaS Commerce / CMS"]
        CoreAPI["Platform Core & Admin GraphQL/REST API"]
        MetadataStore["Custom Metadata & Structured Content Store"]
        Webhooks["Outbound Webhooks (<WEBHOOK_TOPICS>)"]
    end

    subgraph MiddlewareLayer ["Tầng 3: Custom App & Middleware / Worker"]
        AppBackend["Custom App / Middleware API (<MIDDLEWARE_RUNTIME>)"]
        AsyncQueue["Durable Queue + DLQ + Reconciliation Scheduler"]
        StateDB[("Middleware Operational DB (Sync Ledger & Idempotency)")]
    end

    subgraph ExternalSystems ["Tầng 4: Hệ Thống Ngoại Vi (ERP / 3PL / POS)"]
        ERP["ERP / POS (Master SKU, Pricing, Multi-Location Stock)"]
        WMS["3PL / Warehouse Management System (Fulfilment / Tracking)"]
    end

    ThemeUI & AppExt <--> StateBus
    StateBus --> CoreAPI
    CoreAPI <--> MetadataStore
    Webhooks -->|HMAC + Fast ACK < 500ms| AppBackend
    AppBackend --> AsyncQueue
    AppBackend & AsyncQueue <--> StateDB
    AsyncQueue <-->|Retry + Circuit Breaker| ERP & WMS
    AsyncQueue -->|Bulk Mutations / Inventory Sync| CoreAPI
```

---

## 4. PHÂN ĐỊNH QUYỀN LÀM CHỦ DỮ LIỆU (HYBRID SOURCE-OF-TRUTH MATRIX)

| Miền dữ liệu | Hệ thống làm chủ (System of Record) | Nơi tiêu thụ (Consumers) | Cơ chế đồng bộ & Tần suất | Quy tắc xung đột |
|---|---|---|---|---|
| Catalog & Pricing | `<ERP / Platform Admin>` | Storefront, Middleware | `<Webhook / Batch Sync>` | Single Price Authority (Rule 11) |
| Tồn kho đa điểm | `<ERP / WMS>` | Platform Locations (`<Location ID>`) | `<Delta Webhook + Hourly Reconciliation>` | Map bằng **Immutable Location ID**, cấm map theo tên |
| Đơn hàng & Hoàn tiền | `<Platform Core>` | ERP, 3PL, Middleware | `<EVENT_TOPIC_1>, <EVENT_TOPIC_2>` | Ghi nhận bằng `Idempotency-Key` + Ledger |
| Metadata hiển thị | `<Custom Metadata / Content Store>` | Storefront UI / Extension | Admin / Bulk Operations API | Định nghĩa tập trung theo Profile B §4 |

*(Bổ sung chi tiết đa kho tại [template_multi_location_fulfilment.md](../../03_components/template_multi_location_fulfilment.md) và chi tiết hợp đồng bên thứ 3 tại [template_third_party_integration.md](../../03_components/template_third_party_integration.md).)*

---

## 5. PHÒNG VỆ WEBHOOK, IDEMPOTENCY & KILL-SWITCH (PROFILE C)

1. **Webhook Zero-Trust Ingress (Rule 11)**:
   - Xác thực chữ ký Timing-Safe HMAC SHA256 trên raw body + Replay Window `<= 300s`.
   - Phản hồi HTTP `200 OK` trong `< 500ms` bằng cách đẩy Event Envelope vào Durable Queue (`Async Offloading`).
2. **Idempotent Sync Ledger & Reconciliation (Rule 10)**:
   - Mọi webhook/job đối chiếu qua bảng `<IDEMPOTENCY_LEDGER_TABLE>` (`<EVENT_ID_COL>`, `<TOPIC_COL>`, `<PAYLOAD_HASH_COL>`, `<STATUS_COL>`, `<ATTEMPTS_COL>`, `<PROCESSED_AT_COL>`).
   - Lỗi vượt ngưỡng retry đẩy vào **Dead Letter Queue (DLQ)** + chạy **Reconciliation Job** định kỳ đối soát giao dịch treo khi ERP/3PL gián đoạn `>= 2h`.
3. **Circuit Kill-Switch & Graceful Degradation (Rule 11 & 13)**:
   - Ngắt từng Extension / Sync Pipeline trong `< 60s` qua Feature Flag / Admin Console mà không làm sập luồng Checkout/Core gốc.
   - Khi ERP/Middleware gián đoạn, Storefront giáng cấp an toàn về dữ liệu metadata/read cache gần nhất thay vì trả lỗi 500.

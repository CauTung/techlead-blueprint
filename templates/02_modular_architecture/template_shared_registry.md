# Template: Shared Registry & Universal Contracts (Hợp Đồng & Thành Phần Dùng Chung)

> **MÔ HÌNH KIẾN TRÚC HUB-AND-SPOKE (MODULAR ARCHITECTURE SPECIFICATION)**:
> File này là mẫu chuẩn cho **Hồ sơ Thành phần & Hợp đồng Dùng chung (`architecture/contracts/shared_registry.md`)**.
> - **Mục đích**: Lưu trữ các Data Transfer Objects (DTOs), UI Components dùng chung, HTTP Headers chuẩn, và Cấu trúc Sự kiện nền (Event Envelopes) được chia sẻ giữa nhiều Domain Spoke.
> - **Nguyên tắc đóng gói**: Chỉ đưa vào các thực thể và hợp đồng mang tính phổ quát toàn hệ thống (DRY có kiểm soát). Không đưa logic nghiệp vụ riêng tư của một domain vào đây.

---

# HỢP ĐỒNG & THÀNH PHẦN DÙNG CHUNG (SHARED REGISTRY): <TÊN_DỰ_ÁN>

*Tài liệu quy chuẩn giao tiếp xuyên suốt các Domain Bounded Contexts.*  
*Dành cho: Frontend Developer, Backend Developer, QA Engineer, và AI Coding Agents.*  
*Tài liệu liên quan:*  
- **Kiến trúc trung tâm (The Hub)**: `architecture/00_master_architecture.md`
- **Các cánh Domain Spoke**: `architecture/domains/`

---

# MỤC LỤC SHARED REGISTRY
1. [Các Đối Tượng Truyền Dữ Liệu Dùng Chung (Universal Shared DTOs)](#1-các-đối-tượng-truyền-dữ-liệu-dùng-chung-universal-shared-dtos)
2. [Hệ Thống Thành Phần Giao Diện Chuẩn (Shared UI Components)](#2-hệ-thống-thành-phần-giao-diện-chuẩn-shared-ui-components)
3. [Quy Chuẩn HTTP Headers & Middleware Toàn Cục](#3-quy-chuẩn-http-headers--middleware-toàn-cục)
4. [Cấu Trúc Sự Kiện Nền & Chuẩn Hàng Đợi (Universal Event Envelopes)](#4-cấu-trúc-sự-kiện-nền--chuẩn-hàng-đợi-universal-event-envelopes)

---

# 1. CÁC ĐỐI TƯỢNG TRUYỀN DỮ LIỆU DÙNG CHUNG (UNIVERSAL SHARED DTOS)

## 1.1. DTO Phân Trang Con Trỏ Hiệu Năng Cao (`CursorPaginationDTO`)
Chuẩn phân trang Keyset/Cursor hiệu năng cao, áp dụng cho mọi bảng dữ liệu lớn trong hệ thống:

```typescript
export interface CursorPaginationDTO<T> {
  items: T[];
  limit: number;
  has_next_page: boolean;
  /** Con trỏ dùng cho request tiếp theo (base64 của timestamp/index + id) */
  next_cursor: string | null;
  /** Tổng số bản ghi ước tính (tùy chọn) */
  total_count?: number;
}
```

## 1.2. DTO Thông Tin Kiểm Toán & Khóa Lạc Quan (`AuditMetadataDTO`)
Chuẩn theo dõi vết dữ liệu và cơ chế Optimistic Locking trên toàn bộ thực thể:

```typescript
export interface AuditMetadataDTO {
  created_at: string;          // ISO 8601 UTC
  created_by?: string;         // Actor UUID
  updated_at: string;          // ISO 8601 UTC
  updated_by?: string;         // Actor UUID
  version: number;             // Tăng tuần tự (+1) cho Optimistic Lock
}
```

## 1.3. DTO Khoảng Thời Gian & Bộ Lọc Tra Cứu (`DateRangeFilterDTO`)
```typescript
export interface DateRangeFilterDTO {
  from_date_utc: string;       // ISO 8601 UTC
  to_date_utc: string;         // ISO 8601 UTC
  timezone_offset?: number;    // Phút chênh lệch so với UTC (e.g. +420 cho UTC+7)
}
```

## 1.4. Các Value Objects Tùy Biến Theo Lĩnh Vực (Domain Value Objects)
*(Tùy thuộc vào đặc thù của dự án, định nghĩa các DTOs dùng chung cho các phân hệ tại đây):*

```typescript
// Ví dụ: Cho dự án có yếu tố Tiền tệ / Tài chính
export interface MoneyDTO {
  amount: number;              // Số nguyên nhỏ nhất (smallest unit)
  currency: string;            // Mã tiền tệ ISO-4217 (VND, USD)
  formatted: string;           // Chuỗi định dạng hiển thị
}

// Ví dụ: Cho dự án có yếu tố Tọa độ / Địa điểm
export interface GeoLocationDTO {
  latitude: number;
  longitude: number;
  address_line?: string;
}
```

---

# 2. HỆ THỐNG THÀNH PHẦN GIAO DIỆN CHUẨN (SHARED UI COMPONENTS)

> [!IMPORTANT]
> Toàn bộ các component dùng chung bắt buộc phải đáp ứng:
> 1. Vùng chạm cảm ứng tối thiểu **$44\text{px} \times 44\text{px}$** trên thiết bị di động.
> 2. Đầy đủ nhãn `aria-label` cho độc giả khiếm thị (Accessibility WCAG 2.1 AA).
> 3. Hỗ trợ đầy đủ phím điều hướng (`Tab`, `Escape`, `Enter`).

| Tên Component | Mục Đích Sử Dụng | Props Đầu Vào Chính | Các Trạng Thái Hỗ Trợ |
|---|---|---|---|
| **`DataTable`** | Hiển thị danh sách dữ liệu có sắp xếp, lọc và phân trang | `data`, `columns`, `pagination`, `onSort`, `onPageChange`, `isLoading` | Empty, Loading, Populated, Error |
| **`ModalDialog`** | Cửa sổ thông báo / xác nhận hành động nguy hiểm | `isOpen`, `title`, `description`, `confirmText`, `cancelText`, `onConfirm`, `onClose`, `isDestructive` | Idle, Processing (Disable nút & Spinner), Closed |
| **`ToastNotifier`** | Hiển thị thông báo nổi góc màn hình | `type` (`success`, `error`, `warning`, `info`), `title`, `message`, `durationMs` (mặc định 4000ms) | SlideIn, Active, Dismissing |
| **`EmptyStateWidget`**| Hiển thị khi danh sách hoặc bảng không có dữ liệu | `icon`, `title`, `description`, `actionLabel`, `onAction` | Static |
| **`LoadingSkeleton`** | Khung hiển thị giả lập dữ liệu đang tải | `variant` (`card`, `table_row`, `text`, `avatar`), `count` | Shimmer Animation |

---

# 3. QUY CHUẨN HTTP HEADERS & MIDDLEWARE TOÀN CỤC

## 3.1. Danh Sách HTTP Headers Bắt Buộc
| Tên Header | Định Dạng Giá Trị | Phạm Vi Áp Dụng | Mục Đích Kỹ Thuật |
|---|---|---|---|
| **`Idempotency-Key`** | `UUIDv4` | 100% API `POST` / `PUT` phát sinh hoặc biến đổi giao dịch | Ngăn chặn thực thi trùng lặp khi mất kết nối mạng hoặc người dùng ấn đúp. |
| **`X-Correlation-ID`** | `UUIDv7` hoặc `UUIDv4` | 100% Request gửi đến hệ thống | Truy vết luồng log phân tán xuyên suốt từ Client $\rightarrow$ Gateway $\rightarrow$ Service $\rightarrow$ DB. |
| **`Authorization`** | `Bearer <JWT_TOKEN>` | Mọi API yêu cầu đăng nhập | Xác thực danh tính người dùng và quyền hạn vai trò (Role). |
| **`Accept-Language`** | `<PROJECT_LOCALE>` *(vd: `en-AU`, `en-US`, `vi-VN`)* | Toàn bộ request Client | Hỗ trợ đa ngôn ngữ hóa thông báo lỗi và email/SMS. |
| **`Content-Type`** | `application/json` hoặc `application/problem+json` | Request có body & Response lỗi | Chuẩn hóa truyền nhận dữ liệu RESTful. |

---

# 4. CẤU TRÚC SỰ KIỆN NỀN & CHUẨN HÀNG ĐỢI (UNIVERSAL EVENT ENVELOPES)

## 4.1. Cấu Trúc Khung Sự Kiện Chuẩn (Universal Event Envelope)
Mọi tin nhắn phát vào Message Queue (Redis Stream, RabbitMQ, Kafka) đều phải tuân thủ schema:

```json
{
  "event_id": "<UUID_V7>",
  "event_type": "<bounded_context>.<aggregate_type>.<action_verb>",
  "event_version": "1.0",
  "aggregate_type": "<AggregateName>",
  "aggregate_id": "<UUID_V7>",
  "timestamp_utc": "<ISO8601_UTC_TIMESTAMP>",
  "producer_service": "<service_or_monolith_name>",
  "correlation_id": "<UUID_V7_OR_V4>",
  "actor_id": "<UUID_V7>",
  "payload": {
    "entity_code": "<ENTITY_CODE>",
    "status": "PROCESSED",
    "metadata": {}
  }
}
```

## 4.2. Quy Chuẩn Đặt Tên Topic & Xử Lý Hàng Đợi Chết (DLQ Policy)
1. **Quy tắc đặt tên Topic / Queue**:
   * Format: `<domain>.<aggregate>.<action>`
   * Ví dụ: `<domain>.<entity>.created`, `<domain>.<allocation>.confirmed`.
2. **Quy tắc Thử lại & Dead Letter Queue (DLQ)**:
   * **Retry Policy**: Tối đa 3–5 lần với Exponential Backoff + Jitter theo công thức $\min(t_{\max}, 2^{\text{attempt}} \times \text{base\_delay}) \pm \text{jitter}$ (xem `Rule 10` & `template_worker_spec.md`).
   * **Dead Letter Queue (DLQ)**: Khi vượt quá số lần retry tối đa, message lập tức được chuyển sang queue `<domain>.<topic_or_queue_name>.dlq` để bảo toàn dữ liệu và bắn cảnh báo tới kênh vận hành của đội kỹ thuật.

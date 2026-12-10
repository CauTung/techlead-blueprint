# Template: Background Worker & Async Queue Specification (Đặc Tả Hàng Đợi & Xử Lý Nền)

File này là mẫu chuẩn đặc tả một luồng xử lý bất đồng bộ hoặc Worker ngầm theo [10_observability_async_worker_rules.md](../../rules/10_observability_async_worker_rules.md).
Sử dụng bên trong Domain Spoke hoặc đính kèm vào Task thi công Worker.

---

# ĐẶC TẢ WORKER: <TÊN_WORKER_VÀ_HÀNG_ĐỢI>

* **Mã Worker:** `WRK-<NN>-<slug>`
* **Domain sở hữu:** `<Tên Bounded Context sở hữu>`
* **Công nghệ Hàng đợi:** `<Queue Broker theo tech stack — vd: Redis Stream | BullMQ | RabbitMQ | SQS>`
* **Tên Hàng đợi (Queue Name):** `<domain>.<topic_or_queue_name>`
* **Tên Dead Letter Queue (DLQ):** `<domain>.<topic_or_queue_name>.dlq`

---

## 1. Mục Đích & Trigger Kích Hoạt

* **Mục đích nghiệp vụ:** <Giải thích 1-2 câu tác vụ ngầm này làm gì: gửi email, trừ tồn kho kho bãi, cập nhật báo cáo, đồng bộ dữ liệu bên thứ 3>.
* **Sự kiện kích hoạt (Trigger):** Được sinh ra khi nào? (ví dụ: ngay sau khi Webhook thanh toán được ACK thành công).

---

## 2. Đặc Tả Khung Sự Kiện Đầu Vào (Event Envelope Schema)

Mọi tin nhắn gửi đến Worker này bắt buộc phải tuân theo cấu trúc JSON:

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
    "<field_1>": "<kiểu_dữ_liệu_và_ý_nghĩa>",
    "<field_2>": "<kiểu_dữ_liệu_và_ý_nghĩa>"
  }
}
```

---

## 3. Cơ Chế Chống Trùng Lặp & Khóa Idempotency (Idempotent Consumer)

* **Khóa kiểm tra Idempotency:** `idempotency:worker:<worker_code>:<event_id>` (Lưu trên Redis với TTL = 7 ngày hoặc bảng CSDL `processed_events`).
* **Hành vi khi phát hiện trùng lặp:** 
  1. Ghi log `WARN: Duplicate event detected, skipping execution`.
  2. Bỏ qua logic xử lý.
  3. Gửi lệnh ACK cho Message Queue để loại bỏ tin nhắn khỏi hàng đợi.

---

## 4. Chính Sách Retry, Timeout & Xử Lý Lỗi (Resilience & Failure Policy)

| Thông Số Cấu Hình | Giá Trị Chuẩn Hóa | Ý Nghĩa / Mục Đích |
|---|:---:|---|
| **Concurrency (Số luồng đồng thời)** | `<1 - 10>` | Giới hạn số job xử lý cùng lúc để không làm quá tải CPU/Database |
| **Job Timeout Budget** | `<TIMEOUT_MS — vd: 5000ms–30000ms (max 60s)>` | Thời gian tối đa cho 1 job trước khi bị ngắt cưỡng bức |
| **Max Retry Count** | `3–5` lần | Số lần thử lại tối đa trước khi cô lập vào DLQ |
| **Retry Backoff Strategy** | Exponential + Jitter | $t = \min(t_{\max}, 2^{\text{attempt}} \times \text{base\_delay}) \pm \text{jitter}$ |
| **Chính sách Dead Letter Queue (DLQ)** | Tự động chuyển sau khi hết retry | Chuyển sang `<domain>.<topic_or_queue_name>.dlq` và gửi Alert vận hành |

---

## 5. Quy Trình Các Bước Thực Thi Của Worker (Step-by-Step Logic)

1. **Bước 1: Trích xuất Context**: Đọc `correlation_id` và gán vào Logging Context của tiến trình.
2. **Bước 2: Kiểm tra Idempotency**: Tra cứu `event_id` trong bảng `processed_events`. Nếu đã có $\rightarrow$ ACK và kết thúc.
3. **Bước 3: Thực thi Nghiệp vụ**:
   - `<Bước 3.1: Gọi Database / CSDL>`
   - `<Bước 3.2: Gọi API bên ngoài kèm Circuit Breaker>`
4. **Bước 4: Đánh dấu Hoàn tất**:
   - Thêm bản ghi vào `processed_events` trong cùng Database Transaction (nếu có tác động DB).
   - Phản hồi ACK cho hàng đợi.
5. **Bước 5: Ghi Structured JSON Log**: Xuất log chứa `action = COMPLETED`, `duration_ms`, `event_id`.

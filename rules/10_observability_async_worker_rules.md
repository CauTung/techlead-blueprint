# Quy Chuẩn 10: Vận Hành, Giám Sát & Xử Lý Bất Đồng Bộ (Observability, Event Envelope & Idempotent Workers)

Tài liệu này định nghĩa các quy chuẩn kỹ thuật bắt buộc để đảm bảo hệ thống vận hành ổn định trong môi trường Production (Day-2 Operations), cho phép truy vết lỗi tức thì khi xảy ra sự cố và bảo vệ tính toàn vẹn dữ liệu trong các tác vụ xử lý hàng đợi ngầm.

> [!NOTE]
> **Phạm vi áp dụng theo Archetype**: Áp dụng đầy đủ cho **Profile A** và tầng Backend/Middleware của **Profile C**. Dự án **Profile B (Storefront thuần)** áp dụng phần structured logging/error reporting phía client và bỏ qua phần Message Queue / SQL Zero-Downtime Migration.

---

## 1. HỆ THỐNG TRUY VẾT & GIÁM SÁT TOÀN DIỆN (OBSERVABILITY)

### 1.1. Chuẩn Hóa Lan Truyền Định Danh Truy Vết (Correlation ID / Trace ID Propagation)
Mọi luồng nghiệp vụ bắt buộc phải gắn duy nhất một mã `correlation_id` (chuẩn UUIDv7 hoặc UUIDv4) xuyên suốt từ đầu đến cuối:
1. **Tại Client (Web/Mobile)**: Tự sinh mã hoặc nhận mã từ API Gateway qua Header `X-Correlation-ID`.
2. **Tại API Gateway & Backend Services**: 
   - Đọc `X-Correlation-ID` từ request header. Nếu chưa có, tự sinh mới ngay tại middleware đầu tiên.
   - Bắt buộc trả ngược lại Header `X-Correlation-ID` trong mọi HTTP response.
3. **Tại Hàng Đợi Ngầm (Message Queue)**: Nhúng `correlation_id` vào trường metadata của Event Envelope.
4. **Tại Background Worker**: Trích xuất `correlation_id` từ event và đính kèm vào mọi log xử lý nội bộ.

### 1.2. Chuẩn Ghi Nhật Ký Có Cấu Trúc (Structured JSON Logging)
Tất cả log từ backend và worker bắt buộc phải xuất ra chuẩn JSON một dòng (Single-line JSON) với các trường cố định:
```json
{
  "timestamp": "<ISO8601_UTC_TIMESTAMP>",
  "level": "INFO",
  "correlation_id": "<UUID_V7_OR_V4>",
  "service": "<service_name>",
  "action": "<DOMAIN_ACTION_COMPLETED>",
  "actor_id": "<ACTOR_UUID>",
  "duration_ms": 142,
  "metadata": {
    "entity_id": "<ENTITY_UUID>",
    "amount": "<INTEGER_SMALLEST_UNIT>",
    "provider": "<PROVIDER>"
  }
}
```
* **Quy tắc bảo mật PII**: Nghiêm cấm ghi log chứa mật khẩu, thẻ tín dụng (PAN/CVV), token JWT đầy đủ, hoặc mã OTP. Bắt buộc dùng hàm Masking (ví dụ: `<MASKED_PHONE>`, `**** **** **** 1234`).

### 1.3. Chuẩn Điểm Kiểm Tra Sức Khỏe Hệ Thống (Health Checks & Probes)
Mọi ứng dụng backend và worker bắt buộc phải mở 2 endpoints phục vụ Container / Kubernetes probes:
1. **Liveness Probe (`GET /healthz`)**:
   - Kiểm tra tiến trình ứng dụng có còn sống và không bị deadlock luồng xử lý không.
   - Phản hồi HTTP 200 `{"status": "alive"}` ngay lập tức (không kiểm tra DB/Network).
2. **Readiness Probe (`GET /readyz`)**:
   - Kiểm tra các phụ thuộc bắt buộc: Ping `<Primary DB>` ($\le 200\text{ms}$), Ping `<Cache>`, Ping `<Message Queue>`.
   - Nếu bất kỳ phụ thuộc cốt lõi nào bị mất kết nối: Phản hồi HTTP 503 `{"status": "unavailable", "database": "disconnected"}` để bộ cân bằng tải (Load Balancer) không điều phối traffic vào.

---

## 2. QUY CHUẨN XỬ LÝ HÀNG ĐỢI & WORKER (ASYNC QUEUE & EVENT-DRIVEN)

### 2.1. Chuẩn Khung Sự Kiện Bất Biến (The Universal Event Envelope)
Mọi tin nhắn (Message/Event) đẩy vào hàng đợi (Redis Stream, BullMQ, RabbitMQ, Kafka, AWS SQS) bắt buộc phải đóng gói theo cấu trúc tiêu chuẩn (nhất quán với `shared_registry.md` và `template_worker_spec.md`):
```json
{
  "event_id": "<UUID_V7>",
  "event_type": "<bounded_context>.<aggregate_type>.<action_verb>",
  "event_version": "1.0",
  "timestamp_utc": "<ISO8601_UTC_TIMESTAMP>",
  "correlation_id": "<UUID_V7_OR_V4>",
  "producer_service": "<producer_service_name>",
  "payload": {
    "aggregate_id": "<UUID_V7>",
    "actor_id": "<ACTOR_UUID>",
    "data": {}
  }
}
```

### 2.2. Nguyên Tắc Người Tiêu Thụ Lũy Thừa (Idempotent Consumer)
Do mọi hệ thống Message Queue thực tế chỉ đảm bảo truyền tin tối thiểu 1 lần (*At-least-once delivery*), Worker có thể nhận cùng 1 tin nhắn nhiều lần khi gặp sự cố mạng:
1. **Bắt buộc khóa Idempotency trước khi xử lý**:
   - Worker dùng `event_id` làm khóa tra cứu trong Redis/CSDL.
   - Nếu `event_id` đã được ghi nhận trạng thái `COMPLETED`: Bỏ qua (ACK message ngay), không chạy lại tác vụ.
2. **Chiến lược Atomic Check-and-Set**:
   ```sql
   INSERT INTO processed_events (event_id, handler_name, processed_at)
   VALUES (:event_id, :handler_name, NOW())
   ON CONFLICT (event_id, handler_name) DO NOTHING;
   ```
   Nếu câu lệnh trả về 0 dòng affected $\rightarrow$ Phát hiện trùng lặp, dừng xử lý ngay.

### 2.3. Phòng Thủ Ngộ Độc Hàng Đợi & Dead Letter Queue (Poison Message & DLQ)
1. **Exponential Backoff kèm Jitter**:
   - Khi worker gặp lỗi tạm thời (External API timeout, DB lock): Retry tối đa 3–5 lần theo công thức:
     $$t_{\text{retry}} = \min(t_{\max}, 2^{\text{attempt}} \times 1\text{s}) \pm \text{jitter}(0, 500\text{ms})$$
2. **Cô lập vào Dead Letter Queue (DLQ)**:
   - Nếu vượt quá số lần retry tối đa: Bắt buộc chuyển tin nhắn sang hàng đợi `<domain>.<topic_or_queue_name>.dlq` kèm lý do lỗi (`last_error`).
   - Tuyệt đối không để tin nhắn lỗi đứng đầu hàng đợi làm nghẽn toàn bộ luồng xử lý (Queue Poisoning).
   - Phát cảnh báo khẩn cấp (Alert qua Slack/Telegram/PagerDuty) khi phát hiện tin nhắn rơi vào DLQ.

---

## 3. CHIẾN LƯỢC TIẾN HÓA CSDL KHÔNG GIÁN ĐOẠN (ZERO-DOWNTIME MIGRATION)

Khi hệ thống đã lên Production, nghiêm cấm chạy các câu lệnh DDL trực tiếp làm khóa bảng (Exclusive Table Lock). Bắt buộc áp dụng mô hình **Expand and Contract (Mở rộng trước - Thu hẹp sau)** qua 3 giai đoạn:

```mermaid
flowchart LR
    Step1["Giai đoạn 1 (Expand):<br/>- Thêm cột mới nullable<br/>- Dual Write (Ghi song song cả 2 cột)"] --> Step2["Giai đoạn 2 (Backfill):<br/>- Script chạy ngầm sao chép dữ liệu cũ sang mới theo batch nhỏ"]
    Step2 --> Step3["Giai đoạn 3 (Contract):<br/>- Đổi code sang đọc hoàn toàn từ cột mới<br/>- Xóa cột cũ an toàn"]
```

1. **Quy tắc Đổi Tên Cột (Rename Column)**:
   - CẤM: `ALTER TABLE <TABLE_NAME> RENAME COLUMN <OLD_COL> TO <NEW_COL>;` (Làm sập toàn bộ backend code phiên bản cũ đang chạy).
   - ĐÚNG:
     * *Sprint N (Expand)*: Thêm cột `<NEW_COL>`. Backend ghi đồng thời vào cả `<OLD_COL>` và `<NEW_COL>`.
     * *Backfill*: Worker ngầm sao chép dữ liệu cũ sang `<NEW_COL>`.
     * *Sprint N+1 (Contract)*: Backend đổi sang chỉ đọc/ghi `<NEW_COL>`. Xóa bỏ cột `<OLD_COL>`.
2. **Quy tắc Tạo Index trên Bảng Lớn (Safe Index Creation)**:
   - Với PostgreSQL: Bắt buộc dùng `CREATE INDEX CONCURRENTLY` để không khóa thao tác `INSERT`/`UPDATE` của người dùng.
3. **Quy tắc Thêm Cột Bắt Buộc (`NOT NULL`)**:
   - CẤM: `ALTER TABLE <TABLE_NAME> ADD COLUMN <NEW_COL> VARCHAR(50) NOT NULL;` (Lỗi ngay nếu bảng đã có dữ liệu).
   - ĐÚNG: Thêm cột cho phép NULL $\rightarrow$ Backfill giá trị mặc định theo từng batch $\rightarrow$ Thêm ràng buộc `NOT NULL` sau cùng.

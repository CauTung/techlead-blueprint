# Quy Chuẩn 01: Kiến Trúc Hệ Thống & Ra Quyết Định Kỹ Thuật (ADR)

Tài liệu này định nghĩa các quy chuẩn kiến trúc bắt buộc mà Tech Lead / AI phải tuân thủ khi thiết kế một hệ thống mới (Greenfield) hoặc tái cấu trúc (Brownfield), áp dụng cho mọi lĩnh vực phần mềm.

---

## 1. NGUYÊN TẮC LỰA CHỌN KIẾN TRÚC TỔNG THỂ

1. **Ưu tiên Modular Monolith cho Greenfield MVP / Scale vừa**:
   * Tuyệt đối không nhảy cóc vào Microservices phân tán nếu: Team quy mô $< 15$ engineers, hoặc ranh giới nghiệp vụ (Bounded Contexts) chưa ổn định.
   * Cấu trúc Modular Monolith: Chia module theo Domain (vd: `modules/identity`, `modules/core_business`, `modules/billing_payment`, `modules/notifications`), mỗi module quản lý DB schema/bảng riêng, giao tiếp nội bộ qua Interfaces/Domain Events.
   * Khi cần scale độc lập: Tách module thành service độc lập mà không phải đập đi xây lại.

2. **Quy tắc Kiến trúc Đa tầng (Clean / Hexagonal Architecture)**:
   * **Domain Layer (Core)**: Chứa Entities, Value Objects, Business Rules thuần túy. Cấm phụ thuộc vào Framework, ORM, hoặc thư viện bên ngoài.
   * **Application Layer (Use Cases)**: Điều phối luồng dữ liệu, DTOs, Command/Query handlers.
   * **Infrastructure Layer**: Triển khai Database (ORM/SQL), External APIs (Cổng thanh toán, SMS/Email Gateway, Third-party Webhooks), Message Broker, Cache.
   * **Interface / Presentation Layer**: Controllers (REST/GraphQL/gRPC), CLI commands, Background Job Workers.

---

## 2. QUY CHUẨN MÔ HÌNH HÓA C4

Mọi Blueprint kỹ thuật bắt buộc phải có sơ đồ kiến trúc C4 ở tối thiểu 2 cấp độ:
* **Level 1: System Context Diagram**: Thể hiện hệ thống trong mối quan hệ với các Actor người dùng (End Users, Operators, Admins) và các hệ thống bên thứ ba (Cổng thanh toán, SMS Gateway, Social Auth, Mail Server).
* **Level 2: Container Diagram**: Thể hiện các đơn vị thực thi (Single Page Application, Mobile App, API Gateway/Backend Service, Relational DB, In-memory Cache, Message Queue, Background Workers) kèm giao thức giao tiếp (HTTPS/JSON, WSS, TCP, AMQP, gRPC).

---

## 3. TIÊU CHUẨN GIAO TIẾP ĐỒNG BỘ VS BẤT ĐỒNG BỘ

1. **Đồng bộ (Synchronous - Request/Response)**:
   * Chỉ dùng cho các thao tác yêu cầu phản hồi ngay lập tức đến người dùng (User-facing queries, Authentication, Khóa giữ tài nguyên tạm thời).
   * Áp dụng Timeout chặt chẽ (Client timeout $\le 5s$, Internal gateway timeout $\le 3s$).

2. **Bất đồng bộ (Asynchronous - Event-Driven / Message Queue)**:
   * Bắt buộc áp dụng cho mọi tác vụ: Gửi email/SMS/Push thông báo, Đồng bộ webhook bên thứ ba, Tạo báo cáo nặng, Xử lý ảnh/video/tệp tin, Xử lý hậu giao dịch.
   * Các Worker xử lý hàng đợi phải có cơ chế: **Exponential Backoff Retry**, **Dead Letter Queue (DLQ)**, và **Cảnh báo lỗi khi retry quá số lần quy định**.

---

## 4. CHIẾN LƯỢC CACHING ĐA TẦNG (TIERED CACHING)

* **L1 (Client-side / Edge)**: HTTP Cache-Control headers (`stale-while-revalidate`), CDN caching cho assets tĩnh.
* **L2 (Application In-Memory)**: Lưu các cấu hình hệ thống hiếm khi thay đổi (System settings, Role permissions) với TTL ngắn ($60s - 300s$).
* **L3 (Distributed Cache — vd: Redis / Memcached; áp dụng cho Profile A/C)**: Lưu Session, OTP tokens, Rate limiting counters, và Distributed Lock.
* **Cache Invalidation Strategy**: Ưu tiên Cache-Aside pattern kèm chủ động xóa cache theo Event (Event-driven eviction), luôn thiết lập TTL bắt buộc để tránh rò rỉ dữ liệu (Never rely on infinite TTL).

---

## 5. NGUYÊN TẮC SO SÁNH VÀ LẬP HỒ SƠ QUYẾT ĐỊNH (ADR)

Mọi quyết định kiến trúc cốt lõi (Lựa chọn Stack, Chọn CSDL, Chọn Message Broker, Chiến lược Khóa) đều phải được lập thành bảng ADR (`ADR-NNNN` — 4 chữ số, bất biến) gồm:
1. **Bối cảnh & Vấn đề cần giải quyết**: Nêu rõ ràng bài toán kỹ thuật hoặc nghiệp vụ.
2. **Phương án A (Được chọn)**: Mô tả, Lý do chọn, Đánh đổi (Trade-offs).
3. **Phương án B (Thay thế)**: Mô tả, Lý do bị loại bỏ.
4. **Hệ quả kỹ thuật**: Các rủi ro phát sinh và biện pháp phòng ngừa.

**Quy tắc Bất biến Lịch sử ADR (ADR Immutability)**:
* Không bao giờ viết đè hoặc sửa nội dung của một ADR đã chốt khi quyết định thay đổi.
* Thay vào đó, tạo một ADR mới (`ADR-000X`) cho quyết định mới, và cập nhật phần `Status` của ADR cũ thành `SUPERSEDED (by ADR-000X)`.

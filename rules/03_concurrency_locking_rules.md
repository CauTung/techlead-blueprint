# Quy Chuẩn 03: Xử Lý Đồng Thời & Khóa Dữ Liệu (Concurrency & Locking)

Tài liệu này định nghĩa các quy tắc xử lý tranh chấp tài nguyên (Race Condition), khóa phân tán và đảm bảo tính bất biến (Idempotency) trong hệ thống backend, áp dụng cho mọi loại hình dự án.

> [!NOTE]
> **Phạm vi áp dụng theo Archetype**: Áp dụng đầy đủ cho **Profile A** và tầng Backend/Middleware của **Profile C**. Dự án **Profile B (Storefront thuần)** áp dụng phần Client Mutation Lock & Event Bus tại [Rule 05](./05_frontend_ux_state_rules.md) và Profile B Hub.

---

## 1. BA KỊCH BẢN XUNG ĐỘNG ĐỒNG THỜI BẮT BUỘC PHẢI PHÒNG VỆ

1. **Tranh chấp Tài nguyên Giới hạn (Overselling / Double Allocation)**: Nhiều người dùng cùng thao tác trên một tài nguyên có số lượng giới hạn tại cùng một phần nghìn giây (mua món hàng cuối cùng trong kho, chuyển số dư ví, giành một chỗ ngồi/vé duy nhất, chiếm quyền thực thi độc quyền).
2. **Gửi Trùng Thao Tác (Duplicate Requests / Double Action)**: Người dùng sốt ruột click liên tục nút "Xác nhận", hoặc kết nối mạng chập chờn khiến client gửi retry 2 lần cùng một payload nhạy cảm (thanh toán, tạo đơn hàng, trừ tiền, gửi tin nhắn).
3. **Ghi Đè Mất Mát Dữ Liệu (Lost Updates)**: Hai người dùng/quản trị viên cùng mở một bản ghi tại cùng một thời điểm, chỉnh sửa độc lập và cùng ấn Lưu, khiến thao tác của người sau xóa sạch dữ liệu của người trước mà không có cảnh báo.

---

## 2. NGUYÊN TẮC LỰA CHỌN CƠ CHẾ KHÓA (LOCKING STRATEGY)

| Cơ chế | Trường hợp sử dụng tối ưu | Ưu điểm | Nhược điểm & Phòng ngừa |
|---|---|---|---|
| **Distributed Lock (Redis Lua / Redlock)** | Khóa giữ tài nguyên tạm thời (Temporary Resource Hold, TTL ngắn), Rate limiting, Lock giữa nhiều backend instances phân tán. | Cực nhanh (in-memory $< 5\text{ms}$), giải phóng tự động qua TTL, không gây nghẽn DB. | Bắt buộc dùng Lua Script để kiểm tra và nhả khóa nguyên tử (chỉ client sở hữu lock mới được nhả, tránh nhả nhầm lock của request khác khi quá hạn). |
| **Pessimistic Locking (`SELECT FOR UPDATE`)** | Giao dịch tài chính, thanh toán số dư ví, trừ tồn kho trong Database transaction ngắn ($< 100\text{ms}$). | Tuyệt đối an toàn theo chuẩn ACID của RDBMS. | Gây lock hàng (Row lock), có thể gây nghẽn nếu transaction kéo dài hoặc Deadlock nếu không sắp xếp thứ tự lock đồng nhất. |
| **Optimistic Locking (`version INTEGER NOT NULL DEFAULT 1`)** | Chỉnh sửa thông tin hồ sơ, cập nhật trạng thái đơn hàng khi xác suất xung đột ghi thấp. | Không lock database, thông lượng đọc cao (high throughput). | Khi xung đột xảy ra, request sau sẽ bị từ chối (`version` không khớp) $\rightarrow$ Client phải hiển thị thông báo để người dùng tải lại dữ liệu mới nhất. |
| **Skip Locked (`SELECT ... FOR UPDATE SKIP LOCKED`)** | Hệ thống hàng đợi công việc (Job Queue) xử lý bằng Database. | Cho phép nhiều workers cùng lấy các job khác nhau mà không bị block lẫn nhau. | Chỉ khả dụng trên các RDBMS hiện đại (PostgreSQL 9.5+, MySQL 8.0+). |

---

## 3. QUY TRÌNH IDEMPOTENCY KEY (CHỐNG TRÙNG THAO TÁC)

Mọi API làm biến đổi trạng thái nhạy cảm (Tạo giao dịch, Thanh toán, Trừ tiền, Đổi mật khẩu, Gửi thông báo tốn phí) **BẮT BUỘC PHẢI HỖ TRỢ HTTP HEADER `Idempotency-Key`**:

1. **Client**: Sinh mã UUIDv4 duy nhất gắn vào header `Idempotency-Key` trước khi gửi request. Nếu request bị timeout hoặc lỗi mạng, client gửi lại đúng `Idempotency-Key` đó.
2. **Backend**:
   * Kiểm tra key `idempotency:<actor_id>:<key>` trong Redis hoặc bảng Idempotency của RDBMS:
     * **Trạng thái 1 (`PROCESSING`)**: Đang có một request trước đó xử lý $\rightarrow$ Trả về mã lỗi HTTP `409 Conflict` kèm thông báo chuẩn theo `<PROJECT_LOCALE>`.
     * **Trạng thái 2 (`COMPLETED`)**: Đã xử lý xong $\rightarrow$ Trả về ngay lập tức Response Body và Status code đã được cache sẵn từ lần trước mà **KHÔNG ĐƯỢC PHÉP THỰC THI LẠI NGHIỆP VỤ**.
     * **Chưa có key** *(hoặc bản ghi `FAILED` đã hết lock)*: Khóa nguyên tử (`SET key PROCESSING NX EX 120` hoặc `INSERT ... ON CONFLICT`) để chiếm quyền, thực thi nghiệp vụ, sau đó cập nhật thành `COMPLETED` lưu kèm kết quả response (TTL 24 giờ; hoặc `FAILED` nếu lỗi để cho phép retry an toàn).

---

## 4. QUY TẮC PHÒNG NGỪA DEADLOCK

1. **Quy tắc sắp xếp khóa (Deterministic Lock Ordering)**:
   * Khi một nghiệp vụ cần khóa nhiều hơn 1 tài nguyên (vd: chuyển tiền từ tài khoản A sang B, hoặc thao tác trên nhiều sản phẩm trong giỏ hàng):
   * **Bắt buộc khóa theo thứ tự ID tăng dần** (`ORDER BY id ASC`).
   * Tuyệt đối không để Thread 1 khóa A rồi chờ B, trong khi Thread 2 khóa B rồi chờ A.
2. **Luôn có Timeout cho Lock**:
   * Mọi distributed lock phải có TTL (thời gian sống tối đa) được tính toán dựa trên thời gian xử lý tối đa cộng thêm buffer an toàn.
   * Cấm tuyệt đối set lock vĩnh viễn (Infinite lock) đề phòng trường hợp instance backend bị crash đột tử.

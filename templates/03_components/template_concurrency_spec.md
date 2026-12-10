# Mẫu Chuẩn: Đặc Tả Xử Lý Đồng Thời & Khóa Dữ Liệu (Concurrency Spec Phi Dự Án)

---

# Đặc Tả Kỹ Thuật: Cơ Chế Đồng Thời & Khóa Phân Tán (Concurrency Specification)
**Module**: [Tên Module - ví dụ: Resource Allocation / Inventory / Financial Transaction]  
**Áp dụng cho**: [Các Endpoint và Tác vụ nền liên quan đến tài nguyên giới hạn]

---

## 1. MÔ TẢ TRANH CHẤP TÀI NGUYÊN (RACE CONDITION SCENARIO)

* **Tài nguyên bị tranh chấp (Constrained Resource)**: [Ví dụ: Bản ghi tài nguyên có số lượng giới hạn hoặc độc quyền thời gian/không gian - Entity X tại thời điểm T hoặc với số lượng Q]
* **Điều kiện kích hoạt (Trigger Condition)**: [Ví dụ: Hai hoặc nhiều yêu cầu cùng thao tác tranh chấp tài nguyên này tại cùng một thời điểm $\Delta t < 100\text{ms}$]
* **Rủi ro nếu không xử lý (Blast Radius)**: [Ví dụ: Bán quá số lượng trong kho (Overselling), Phân bổ trùng lặp (Double Allocation), hoặc Trừ số dư âm (Negative Balance)]

---

## 2. KIẾN TRÚC KHÓA ĐA TẦNG (MULTI-LAYER LOCKING ARCHITECTURE)

```
[User Request 1] ──┐
                   ├─► [API Gateway / Service] ──► [Tầng 1: Redis Distributed Lock (TTL)]
[User Request 2] ──┘                                      │ (Thành công chiếm quyền)
                                                          ▼
                                              [Tầng 2: DB Transaction & Exclusion / Row Lock]
                                                          │ (Lưu vĩnh viễn)
                                                          ▼
                                              [Tầng 3: Database Committed Record]
```

---

## 3. GIAO THỨC & THUẬT TOÁN KHÓA PHÂN TÁN (DISTRIBUTED LOCKING PROTOCOL)

* **Quy chuẩn định danh Khóa (Lock Key Convention)**: `lock:<bounded_context>:<resource_type>:<resource_id>`
* **Mã định danh chủ sở hữu (Owner Token)**: Chuỗi UUIDv4 ngẫu nhiên được sinh ra cho mỗi phiên thao tác để bảo đảm chỉ chủ nhân của khóa mới có quyền giải phóng khóa.
* **Thời hạn giữ khóa (TTL Budget)**: Cấu hình TTL tối đa (ví dụ: $5s - 15s$) để tự động giải phóng tài nguyên trong trường hợp worker/client bị chết đột ngột.
* **Mã nguồn thực thi mẫu**: Xem chi tiết script Lua nguyên tử (chiếm khóa, giải phóng an toàn, trừ tài nguyên) tại [redis_lua_concurrency.lua](../../examples/code_samples/redis_lua_concurrency.lua).

---

## 4. CHIẾN LƯỢC BẢO VỆ TẠI TẦNG CƠ SỞ DỮ LIỆU (DATABASE LEVEL SAFEGUARDS)

1. **Ràng buộc Chống Trùng lặp & Xung đột Không gian/Thời gian (DB Constraints)**:
   * Áp dụng `UNIQUE INDEX` hoặc `EXCLUSION CONSTRAINT` (PostgreSQL GiST) để ngăn chặn tuyệt đối dữ liệu xung đột được commit vào DB.
2. **Chiến lược Khóa Dòng (Pessimistic Locking `SELECT ... FOR UPDATE`)**:
   * Khóa tài nguyên ngay trong giao dịch DB ngắn hạn.
   * **Bắt buộc Lock Ordering**: Luôn sắp xếp thứ tự khóa tài nguyên theo chiều tăng dần của Khóa chính (`ORDER BY id ASC`) để triệt tiêu nguy cơ Deadlock giữa các tiến trình chạy song song.
3. **Chiến lược Khóa Lạc quan (Optimistic Locking)**:
   * Bổ sung cột `version INT DEFAULT 1` vào thực thể tài nguyên.
   * Câu lệnh cập nhật: `UPDATE resources SET version = version + 1, ... WHERE id = :id AND version = :current_version;`
   * Nếu số dòng cập nhật $= 0 \rightarrow$ Báo lỗi `409 Conflict` và yêu cầu Client fetch lại trạng thái mới nhất.

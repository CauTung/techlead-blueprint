# Quy Chuẩn 02: Thiết Kế Dữ Liệu & Toàn Vẹn CSDL (Database Integrity)

Tài liệu này định nghĩa các quy tắc bất biến khi thiết kế Mô hình Dữ liệu và sinh mã nguồn DDL Database từ con số 0, áp dụng cho mọi loại hình dự án.

---

## 1. NGUYÊN TẮC KHÓA CHÍNH (PRIMARY KEY STRATEGY)

1. **Lựa chọn Khóa chính**:
   * **UUIDv7 hoặc ULID (Khuyến nghị cho Hệ thống hiện đại)**: Vừa đảm bảo tính duy nhất phân tán (Distributed uniqueness), vừa có tính tuần tự theo thời gian (Time-ordered), giúp B-tree Index không bị phân mảnh (B-tree index friendly).
   * **BIGSERIAL / BIGINT AUTO_INCREMENT**: Chỉ dùng cho các bảng nội bộ, tra cứu danh mục tĩnh (Lookup/Config tables) hoặc khi không lộ ID ra ngoài URL công khai.
   * **CẤM DÙNG UUIDv4 làm khóa chính Clustered Index**: Do tính ngẫu nhiên hoàn toàn gây suy giảm nghiêm trọng hiệu năng ghi (Page splits) khi dữ liệu đạt hàng triệu bản ghi.

---

## 2. NGUYÊN TẮC CHUẨN HÓA & LƯU VẾT LỊCH SỬ (SNAPSHOTS)

1. **Chuẩn hóa (3NF) cho Dữ liệu Quan hệ Thực thể**:
   * Tách bạch các bảng thực thể độc lập (vd: `users`, `organizations`, `catalog_items`, `accounts`).
   * Sử dụng bảng quan hệ n-n (Junction table) khi có quan hệ nhiều-nhiều.

2. **BẮT BUỘC SNAPSHOT DỮ LIỆU GIAO DỊCH (TRANSACTIONAL SNAPSHOTS)**:
   * **Quy tắc Vàng**: Mọi dữ liệu mang tính thời điểm trong giao dịch (Đơn hàng, Hợp đồng, Lịch hẹn, Giao dịch chuyển tiền, Hóa đơn thanh toán) **BẮT BUỘC PHẢI COPY SNAPSHOT** trực tiếp vào bảng giao dịch đó:
     * Tên khách hàng, số điện thoại, địa chỉ tại thời điểm tạo giao dịch.
     * Tên sản phẩm/dịch vụ/tài nguyên, đơn giá, % chiết khấu, thuế tại thời điểm thanh toán.
   * **Lý do**: Nếu sau này người dùng đổi tên trong Profile, hoặc Danh mục cập nhật giá mới, hoặc Nhà cung cấp đổi thương hiệu $\rightarrow$ Toàn bộ lịch sử giao dịch và kế toán cũ không bị biến dạng hoặc sai lệch doanh thu.

---

## 3. QUY TẮC XÓA DỮ LIỆU: SOFT DELETE VS HARD DELETE

1. **Soft Delete (`deleted_at TIMESTAMP NULL`)**:
   * Bắt buộc áp dụng cho: Người dùng, Tài khoản, Danh mục sản phẩm/dịch vụ, Cấu hình hệ thống, Dữ liệu giao dịch nghiệp vụ.
   * Mọi câu query tra cứu nghiệp vụ mặc định phải có điều kiện `WHERE deleted_at IS NULL`.
   * Tạo Partial Index cho các trường thường xuyên query kèm `deleted_at IS NULL`.

2. **Hard Delete (`DELETE FROM ...`)**:
   * Chỉ áp dụng cho: Dữ liệu tạm thời (Temporary holds / locks đã hết hạn), Log rác sau thời hạn lưu trữ (Data retention cleanup), Verification OTP tokens đã hết hạn.

3. **Xóa Dữ liệu Cá nhân theo Pháp lý (PII Erasure vs Snapshots & `ON DELETE RESTRICT`)**:
   * Khi người dùng yêu cầu xóa tài khoản (`QR-PV-02`), **CẤM `DELETE`** các bản ghi giao dịch/hóa đơn đang gắn `ON DELETE RESTRICT`. Phải giữ nguyên bản ghi kế toán (`amount`, `tax`, `currency`, `items`, `created_at`) và thực hiện **Anonymization hoặc Crypto-shredding** các trường PII theo chuẩn tại [Rule 06 §3.3](./06_security_compliance_rules.md#3-bảo-vệ-dữ-liệu-cá-nhân-pii-protection--che-giấu-log).

---

## 4. CHIẾN LƯỢC ĐÁNH CHỈ MỤC (INDEXING STRATEGY)

1. **Chỉ mục kết hợp (Composite Index) - Quy tắc ESR (Equality, Sort, Range)**:
   * Đặt các cột tìm kiếm chính xác (`=`) lên đầu.
   * Đặt các cột sắp xếp (`ORDER BY`) ở giữa.
   * Đặt các cột tìm kiếm khoảng (`>`, `<`, `BETWEEN`, `LIKE`) ở cuối.
2. **Partial Index (Chỉ mục có điều kiện)**:
   * Giảm kích thước index bằng cách chỉ đánh index trên tập dữ liệu còn hiệu lực.
   * Ví dụ: `CREATE INDEX idx_active_transactions ON transactions (account_id, created_at) WHERE deleted_at IS NULL AND status != 'CANCELLED';`
3. **Chỉ mục chuyên dụng**:
   * `GiST / btree_gist` (PostgreSQL): Dùng cho phạm vi thời gian (`tstzrange`) hoặc phạm vi số học để kiểm tra xung đột chồng lấn bằng ràng buộc `EXCLUDE`.
   * `GIN`: Dùng cho các cột JSONB hoặc Full-text search.

---

## 5. ĐẶC TẢ DDL CHUẨN PRODUCTION (ZERO-GUESSWORK DDL)

1. **Mọi câu lệnh DDL phải đầy đủ, copy là thực thi được ngay**:
   * Kiểu dữ liệu chính xác (vd: `VARCHAR(255)`, `TIMESTAMPTZ`, `DECIMAL(12,2)`, `BOOLEAN`).
   * Khóa ngoại `FOREIGN KEY` phải có hành động cụ thể: `ON DELETE RESTRICT` (mặc định để tránh mất dữ liệu vô ý) hoặc `ON DELETE CASCADE` (chỉ dùng cho bảng chi tiết phụ thuộc bảng cha).
   * Mọi bảng đều phải có 2 trường kiểm toán cơ sở: `created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP` và `updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP`.
   * Lưu trữ thời gian bắt buộc chuẩn hóa theo **UTC (`TIMESTAMPTZ` hoặc `DATETIME` UTC)**. Chỉ format theo múi giờ địa phương ở tầng hiển thị Client.

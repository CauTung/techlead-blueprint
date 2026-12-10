# Template: Seed Data & Test Accounts Matrix (Ma Trận Dữ Liệu Mồi & Tài Khoản Kiểm Thử)

File này là mẫu chuẩn đặc tả toàn bộ dữ liệu mẫu (Seed Data) bắt buộc phải có sau khi chạy migration CSDL, giúp Developer và QA có môi trường chuẩn xác để thi công và kiểm thử E2E ngay lập tức.
Tài liệu được đính kèm vào The Hub hoặc tạo thành script tại `database/seeds/`.

---

# MA TRẬN DỮ LIỆU MỒI HỆ THỐNG: <TÊN_HỆ_THỐNG>

* **Môi trường áp dụng:** `LOCAL_DEV` & `STAGING_UAT`
* **Lệnh nạp dữ liệu:** `npm run db:seed` (hoặc `php artisan db:seed`, `python manage.py seed`)
* **Lệnh dọn sạch và nạp lại:** `npm run db:reset`

---

## 1. Danh Sách Tài Khoản Kiểm Thử Mặc Định (Pre-configured Test Accounts)

*Tất cả tài khoản trong môi trường Local Dev lấy mật khẩu cấu hình từ biến môi trường:* `process.env.SEED_DEFAULT_PASSWORD` *(khai báo trong `.env.local`, cấm hardcode mật khẩu cố định vào repo).*

| Vai Trò (Role) | Email / Tên Đăng Nhập | Số Điện Thoại | Quyền Hạn Chi Phối (Permissions) | Mục Đích Kiểm Thử |
|---|---|---|---|---|
| **Super Admin** | `qa.admin@example.com` | `<TEST_PHONE_1>` | Toàn quyền quản trị hệ thống (`*`) | Test cấu hình hệ thống, quản lý người dùng, xem audit logs |
| **Store / Branch Manager** | `qa.manager@example.com` | `<TEST_PHONE_2>` | Quản lý chi nhánh, duyệt đơn hàng | Test luồng phê duyệt và quản lý tài nguyên chi nhánh |
| **Operator / Staff** | `qa.staff@example.com` | `<TEST_PHONE_3>` | Thao tác nhập liệu, cập nhật trạng thái | Test màn hình nghiệp vụ hàng ngày |
| **Standard User (Khách A)** | `qa.user.a@example.com` | `<TEST_PHONE_4>` | Tài khoản người dùng có đầy đủ thông tin | Test luồng mua hàng / đặt lịch tiêu chuẩn (Happy path) |
| **Suspended User (Khách B)** | `qa.user.banned@example.com`| `<TEST_PHONE_5>` | Tài khoản bị khóa (`status = BANNED`) | Test kịch bản chặn đăng nhập và từ chối hành động |

---

## 2. Dữ Liệu Thực Thể Nền Tảng (Baseline Master Entities)

Bắt buộc nạp sẵn danh mục dữ liệu tối thiểu để các màn hình giao diện không bị rỗng:

### 2.1. Tổ Chức / Chi Nhánh / Doanh Nghiệp (Tenants / Organizations)
* **Tổ chức 1:** `<TENANT_1>` (Mã: `<TENANT_CODE_1>`, Trạng thái: `ACTIVE`, Gói: `<PLAN_1>`).
* **Tổ chức 2:** `<TENANT_2>` (Mã: `<TENANT_CODE_2>`, Trạng thái: `TRIAL`, Hết hạn sau `<N ngày>`).

### 2.2. Danh Mục Tài Nguyên / Sản Phẩm Mẫu (Catalog Items)
* **Mục tiêu chuẩn 1:** Mã `ITEM-01`, Tên `<ITEM_NAME_1>`, Giá `<PRICE_1>`, Số lượng tồn: `<STOCK_1>` (Test happy path).
* **Mục tiêu chuẩn 2:** Mã `ITEM-02`, Tên `<ITEM_NAME_2>`, Giá `<PRICE_2>`, Số lượng tồn: `<STOCK_2>`.

---

## 3. Dữ Liệu Phục Vụ Kiểm Thử Tình Huống Biên (Edge-Case Test Entities)

Bắt buộc chuẩn bị sẵn các dữ liệu "đặc biệt" để Developer và QA không phải tự tạo tay khi test:

1. **Thực thể Hết hàng / Hết chỗ (Out of Stock / Fully Booked)**:
   - Mã: `<OUT_OF_STOCK_ITEM_CODE>`, Số lượng tồn = `0`.
   - Dùng để test: Nút bấm chuyển sang `Disabled`, nhãn trạng thái hết tài nguyên theo `<PROJECT_LOCALE>`, và thông báo từ chối khi bấm thao tác.
2. **Thực thể Giới hạn Tối đa (Max Threshold Entity)**:
   - Tài khoản có giá trị đạt ngưỡng trần (`<MAX_THRESHOLD_AMOUNT>`) để test chặn nạp/vượt hạn mức.
3. **Thực thể Có Ký tự Đặc biệt & Tên Rất Dài (Layout Overflow & XSS Guard)**:
   - Tên thực thể: `<LONG_TITLE_AND_XSS_TEST_PAYLOAD>` *(vd chuỗi > 120 ký tự kèm `<script>alert(1)</script>` để kiểm tra escape HTML & CSS line-clamp 2–3 dòng)*.

# Template: Executive Business Capability Summary (Bản Tóm Tắt Nghiệp Vụ Dành Cho Lãnh Đạo & Khách Hàng)

File này là mẫu tóm tắt phi kỹ thuật (Non-Technical Executive Summary) được tạo ra song song với `00_master_architecture.md` tại **Chặng 2** để Khách hàng, Product Owner (PO), và Ban Giám Đốc có thể thẩm định và phê duyệt **Gate 2** một cách tự tin, không bị ngợp bởi DDL SQL hay C4 Diagram.
Tài liệu lưu tại: `docs/00_executive_summary.md`.

---

# BẢN TÓM TẮT NĂNG LỰC HỆ THỐNG: <TÊN_DỰ_ÁN>

* **Dành cho:** Ban Giám Đốc, Khách Hàng, Product Owner (PO), và Trưởng Phòng Nghiệp Vụ.
* **Tài liệu kỹ thuật nền tảng:** `architecture/00_master_architecture.md` (Dành cho Kỹ sư).
* **Phiên bản:** `1.0` | Ngày lập: `YYYY-MM-DD`
* **Trạng thái:** `PENDING_EXECUTIVE_APPROVAL` | `APPROVED`

---

## 1. Mục Đích & Giá Trị Kinh Doanh Đạt Được (Business Outcomes)

<Tóm tắt 1-2 đoạn văn ngắn gọn, dễ hiểu về bài toán kinh doanh hệ thống giải quyết, chỉ số kỳ vọng (KPIs), và sự khác biệt so với quy trình vận hành thủ công trước đây.>

---

## 2. Bản Đồ Năng Lực Nghiệp Vụ (Business Capability Map)

Hệ thống được chia thành `<Số lượng>` Khối Nghiệp Vụ độc lập để phục vụ các nhóm người dùng:

| Khối Nghiệp Vụ | Đối Tượng Sử Dụng (Actors) | Năng Lực Cung Cấp Cho Người Dùng | Giá Trị Kinh Doanh Mang Lại |
|---|---|---|---|
| **Khối Định Danh & Phân Quyền** | Toàn bộ người dùng & Quản trị viên | Đăng ký, đăng nhập an toàn, bảo vệ tài khoản 2 lớp (OTP) | Ngăn chặn gian lận, bảo vệ thông tin khách hàng |
| **Khối Vận Hành Cốt Lõi A** | Khách hàng | Tra cứu, xem danh mục, chọn lựa tài nguyên | Tăng trải nghiệm mượt mà, giảm thời gian thao tác |
| **Khối Giao Dịch & Xử Lý B** | Khách hàng & Nhân viên | Đặt chỗ/Đặt hàng, Thanh toán tự động, Xác nhận tức thì | `<Giảm X% công sức đối soát thủ công / KPI kỳ vọng>` |
| **Khối Báo Cáo & Quản Trị** | Ban Lãnh Đạo & Kế Toán | Theo dõi doanh thu thời gian thực, quản trị chi nhánh | Ra quyết định kinh doanh dựa trên số liệu chuẩn xác |

---

## 3. Vòng Đời & Chính Sách Quản Lý Dữ Liệu (Data Lifecycle & Privacy)

Giải thích bằng ngôn ngữ quản trị về cách hệ thống chăm sóc và bảo vệ tài sản dữ liệu của doanh nghiệp:

1. **Dữ Liệu Khách Hàng (Tên, Số điện thoại, Email)**:
   - Được bảo vệ theo tiêu chuẩn bảo mật (Mã hóa lưu trữ). Nhân viên chỉ nhìn thấy thông tin đã che giấu (ví dụ: `<MASKED_PHONE>`) để chống lộ dữ liệu nội bộ.
2. **Dữ Liệu Giao Dịch & Tiền Bạc (Hóa đơn, Lịch hẹn, Đơn hàng)**:
   - **Bảo lưu vĩnh viễn**: Mọi thay đổi về giá, khuyến mãi trong tương lai tuyệt đối **không làm sai lệch lịch sử giao dịch cũ**.
   - Doanh nghiệp có thể xuất báo cáo kế toán đối soát bất kỳ lúc nào với độ chính xác 100%.
3. **Chính Sách Lưu Trữ & Xóa Bỏ (Data Retention)**:
   - Dữ liệu lịch sử giao dịch: Lưu trữ tối thiểu `<X năm>` phục vụ kiểm toán.
   - Mã OTP và phiên làm việc: Tự động hết hạn và xóa sạch sau `<Y phút>`.

---

## 4. Cam Kết Mức Độ Phục Vụ & Dự Phòng Rủi Ro (SLA & Business Continuity)

* **Cam kết thời gian hoạt động (Uptime SLA):** `<SLA_TARGET>` *(theo hợp đồng / `quality_requirements.md` — cấm tự bịa)*.
* **Kịch bản khi Cổng Thanh toán / Đối tác bên ngoài gặp sự cố:**
  - Hệ thống tự động chuyển hướng sang phương thức dự phòng (`<Phương thức fallback đã thống nhất>`) để khách hàng không bị chặn giao dịch.
* **Kịch bản Khôi phục khi gặp sự cố máy chủ:**
  - Dữ liệu được sao lưu tự động hàng ngày.
  - Thời gian tối đa để khôi phục hệ thống hoạt động bình thường: `<RTO_TARGET>` *(theo `quality_requirements.md` / `QR-AV-02`)*.

---

## 5. Bảng Phê Duyệt Của Lãnh Đạo (Executive Sign-off Gate 2)

*Bằng việc ký phê duyệt bên dưới, Đại diện Khách hàng / Lãnh đạo Nghiệp vụ xác nhận:*
1. Khung năng lực nghiệp vụ ở Mục 2 đã đáp ứng đầy đủ yêu cầu kinh doanh.
2. Chính sách quản lý dữ liệu và cam kết vận hành ở Mục 3 & 4 đã được thống nhất.
3. Đồng ý cho Đội ngũ Kỹ thuật chuyển sang giai đoạn xây dựng Hợp đồng chi tiết và Phân rã Task thi công.

* **Các điểm chờ Khách hàng cung cấp (`WITH CLIENT`)**: Tham chiếu đúng mã `OI-NN` từ `tracking/open_items.md` *(chỉ giữ dữ liệu kinh doanh/nội dung độc quyền, đồng bộ 1-1 với Open Items)*.

* **Đại diện Quản lý Dự án / Khách Hàng (`PM` / `Client`)**: _______________________ | Ngày: ____________
* **Project Lead / Tech Lead phụ trách Dự Án**: _______________________ | Ngày: ____________

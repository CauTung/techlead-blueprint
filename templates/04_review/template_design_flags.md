# Template: Design Flags Register (`docs/tracking/design_flags.md`)

> **Mục đích tách biệt khỏi `open_items.md`**:
> * `open_items.md` (`OI-NN`): Câu hỏi **nghiệp vụ, phạm vi, chính sách, dữ liệu đầu vào** (PM & Client chốt).
> * `design_flags.md` (`DF-NN`): Sổ đối chiếu **lệch UI / Thiết kế phát hiện trong quá trình dựng thật** (thiếu board trạng thái, thiếu hover/focus, sai khác tỷ lệ với preset nền tảng, lỗi chính tả trên mockup, dữ liệu media tạm).
>
> **Áp dụng**: Khởi tạo ở **Tier 2 & Tier 3** (Profile B/C hoặc dự án có nhiều bề mặt thiết kế UI) làm cầu nối sạch giữa giai đoạn Blueprint và giai đoạn Code/Visual QA.

---

# Design Flags Register — <TÊN_DỰ_ÁN>

*Cập nhật lần cuối: `YYYY-MM-DD`*

**Quy tắc Sắt (Iron Rules)**:
1. **Đánh số `DF-NN` bất biến**: Luôn thêm mục mới dưới nhóm vòng kiểm tra có ngày (`### Round YYYY-MM-DD, <Surface>`). Không bao giờ đánh số lại hay xóa dòng cũ.
2. **Giải quyết tại chỗ (Resolve In-Place)**: Khi Designer/Client/Lead chốt, ghi thêm `RESOLVED YYYY-MM-DD (<quyết định / commit / ticket>)` ngay cuối mục đó.
3. **Đủ 3 thành phần**: Mỗi flag phải nêu rõ: (1) Screen / Design Ref (vd Figma Node ID hoặc Mockup frame), (2) Hệ thống đã dựng tạm như thế nào, và (3) Câu hỏi cụ thể cần Designer/Client xác nhận.

---

## 1. Thiếu Thiết Kế / Chưa Có Board (No Design Exists — Built Platform OOTB)

### Round YYYY-MM-DD, <Surface>
- **`DF-01`** `<Thành phần / breakpoint>` (`<Design Ref / Node ID hoặc N/A>`): Chưa có màn hình thiết kế cho trạng thái/breakpoint này. Đã dựng theo mặc định nền tảng (`OOTB`). **Câu hỏi Designer/Client**: Xác nhận giữ mặc định hay bổ sung thiết kế?

---

## 2. Thiếu Nội Dung / Media Tạm (Content or Data Undefined — Placeholder In Place)

### Round YYYY-MM-DD, <Surface>
- **`DF-02`** `<Vùng media / copy>` (`<Design Ref / Node ID>`): Chưa có ảnh/video/copy thật từ khách hàng (liên kết `OI-NN`). Đang hiển thị ảnh placeholder / fallback tĩnh. **Chờ input**: `<Người phụ trách>`.

---

## 3. Thiếu Spec Tương Tác / Trạng Thái Trên Thiết Kế (Interaction / Export Gaps)

### Round YYYY-MM-DD, <Surface>
- **`DF-03`** `<Hover / Focus / Empty / Error / Motion state>` (`<Design Ref / Node ID>`): Thiết kế chỉ vẽ trạng thái Default, không mô tả trạng thái hover/focus/lỗi. Đã áp chuẩn hệ thống (`<mô tả cụ thể>`). **Câu hỏi Designer**: Xác nhận giữ theo chuẩn chung hay yêu cầu điều chỉnh?

---

## 4. Sai Khác Do Giới Hạn Nền Tảng / Đã Xử Lý (Platform Constraint Deltas & Resolved)

### Round YYYY-MM-DD, <Surface>
- **`DF-04`** `<Thành phần lệch tỷ lệ / spacing / font>` (`<Design Ref / Node ID>`): Nền tảng gốc quy định `<giới hạn cụ thể>` khác với số đo thiết kế (`<X px vs Y px>`). Đề xuất xử lý bằng `<scoped CSS / chấp nhận OOTB>`. *(Khi chốt ghi: `RESOLVED YYYY-MM-DD (<ruling / commit>)`.)*

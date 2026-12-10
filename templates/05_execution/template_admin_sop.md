# Template: Hướng Dẫn Quản Trị 1 Trang Cho Khách Hàng Non-Tech (Admin SOP)

> **Áp dụng cho**: Hệ thống có đội ngũ vận hành phi kỹ thuật (**Rule 07 §7 — Non-Tech Merchant / Operator Operability** — Profile B Storefront, CMS, Backoffice). Lưu bản dự án tại `docs/tasks/evidence/<TASK_ID>/admin_sop_non_tech.md` (hoặc bàn giao PDF/Notion riêng sau Go-Live). Tuyệt đối không bắt khách nhớ tên file kỹ thuật hay quy tắc lập trình.

```markdown
# Hướng Dẫn Vận Hành Nhanh — <TÊN_DỰ_ÁN> (Dành Cho Quản Trị Viên)

* **Áp dụng từ**: Ngày Go-Live (`YYYY-MM-DD`) | **Đường dẫn Admin**: `<Admin URL>`

---

## 1. Quy Trình Tạo & Cập Nhật `<PRIMARY_ENTITY>` (3 Bước Chuẩn)

1. **Bước 1 (`<MEDIA_OR_CORE_FIELDS_STEP>`)**:
   - Đưa ảnh/tài nguyên chính ở **vị trí #1** và ảnh/tài nguyên phụ ở **vị trí #2** theo đúng quy ước hiển thị.
   - *(Mẹo an toàn)*: Có thể chọn trực tiếp qua trường **`<Custom Metadata / Field Name>`** nếu giao diện hỗ trợ ghim vị trí riêng; hệ thống vẫn hiển thị an toàn khi chỉ có 1 ảnh.
2. **Bước 2 (`<SPECIAL_OPTIONS_OR_STATE_STEP>`)** *(nếu có phân loại/trạng thái đặc biệt)*:
   - Bật **`<Flag / Field Name> = True`** *(chỉ bật khi muốn kích hoạt hành vi đặc biệt ngoài thiết kế mặc định)*.
   - Cấu hình đúng tùy chọn **`<Special Option / Rule Name>`** theo hướng dẫn vận hành.
3. **Bước 3 (`<PRICING_OR_PUBLISH_CHECK_STEP>`)**:
   - Kiểm tra dữ liệu theo từng vùng/ngôn ngữ/phân quyền (`<Region / Segment A>`, `<Region / Segment B>`) trong **`<ADMIN_MENU_PATH>`** trước khi chuyển trạng thái **`<Active / Published>`**.

*[Chèn ảnh chụp màn hình Admin đánh số 1–2–3 tại đây]*

---

## 2. Chỉnh Sửa Nội Dung Biên Tập (Không Cần Dev)

| Vùng nội dung cần sửa | Mở mục nào trong Admin | Lưu ý kích thước / Tỷ lệ chuẩn |
|---|---|---|
| `<UI_BANNER_OR_NAVIGATION_REGION>` | **`<ADMIN_VISUAL_EDITOR_PATH>`** | `<MEDIA_GUIDELINE>` *(vd: Tỷ lệ `<ratio>`, dung lượng `<= <MAX_MB> MB`)* |
| `<STRUCTURED_CONTENT_REGION>` | **`<ADMIN_CONTENT_ENTITY_PATH>`** | Không xóa bản ghi đang gắn trên màn hình chính trước khi thay bản mới |
| `<EDITORIAL_OR_POLICY_PAGES>` | **`<ADMIN_PAGES_PATH>`** | Giữ nguyên URL slug/handle nếu không muốn làm gãy link/SEO cũ |

---

## 3. Quy Tắc An Toàn Khi Tự Thao Tác (Tránh Làm Lỗi Giao Diện)

- **Tạo bản sao lưu trước khi chỉnh sửa lớn**: Thực hiện **`<BACKUP_PROCEDURE>`** trước khi bật/tắt tiện ích mở rộng mới hoặc thay đổi bố cục trên giao diện đang chạy.
- **Không tự ý đổi mã định danh đang liên kết**: Giữ nguyên **`<PROTECTED_IDENTIFIERS>`** (handle, slug, option key, SKU/ID) của dữ liệu đang chạy chiến dịch hoặc gắn với logic hệ thống.
- **Liên hệ hỗ trợ kỹ thuật**: Khi gặp lỗi hiển thị hoặc cần chạy cập nhật hàng loạt (`> <BATCH_THRESHOLD>` bản ghi), gửi kèm link trang bị lỗi + ảnh chụp màn hình cho `<PM / Support Contact>`.
```

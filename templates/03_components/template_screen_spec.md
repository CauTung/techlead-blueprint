# Template Đặc Tả Màn Hình Chi Tiết (Screen Specification Template Phi Dự Án)

> **QUY TẮC SẮT**: Bắt buộc áp dụng template này cho **100% các màn hình** xuất hiện trong `Screen Inventory`. Tuyệt đối không bỏ qua màn hình nội bộ/admin với lý do "CRUD đơn giản". Nếu chưa có thiết kế UI đã duyệt (Figma / Mockup / Prototype), bắt buộc dùng template này để tạo **Text-based Spec** (hoặc ghi rõ `Chưa có thiết kế — Dùng OOTB`).

---

### <SCR_ID> · <TÊN_MÀN_HÌNH> [<PHASE_TAG: MVP / Phase 2>]

* **Mã màn hình**: `<SCR_ID>` (VD: `SCR-01`, `CUS-01`, `ADM-05`)
* **Đường dẫn (Route)**: `<ROUTE_PATH>` (VD: `/dashboard`, `/orders/new`, `/admin/users`)
* **Đối tượng truy cập (Actor)**: `<ACTOR_NAME>` (VD: `Khách vãng lai`, `Người dùng xác thực`, `Quản trị viên`)
* **Điều kiện xác thực & Phân quyền**: `<AUTH_REQUIREMENTS>` (VD: `Public / Không cần auth`, `JWT Cookie httpOnly role = ADMIN`)
* **Nhiệm vụ liên quan (Related Tasks)**: `<TASK_IDS>` (VD: `T-06a, T-06b`)
* **Chức năng liên quan (Related Functions)**: `<FUNCTION_IDS>` (VD: `F-01, F-02`)

---

#### 1. Bố cục giao diện (ASCII Wireframe Layout)

* **Mobile Viewport (375px - 430px)**:
```
+-----------------------------------------------+
| [Header / Top Navigation]                     |
+-----------------------------------------------+
| [Section 1: Tiêu đề & Bộ lọc / Lựa chọn chính]|
| [Dropdown / Filter 1]  [Filter 2]             |
+-----------------------------------------------+
| [Section 2: Lưới nội dung chính / Form fields] |
| [Item Card / Data Tile / Input Row]           |
| [Item Card / Data Tile / Input Row]           |
+-----------------------------------------------+
| [Sticky Bottom Action Bar / Pagination]       |
| [Nút hành động chính]  [Nút hành động phụ]    |
+-----------------------------------------------+
```

* **Desktop Viewport (1280px+)** *(nếu có giao diện desktop riêng hoặc trang admin)*:
```
+---------------------------------------------------------------------------------------+
| [Header Bar: Logo | Context Selector | User Profile Badge | Đăng xuất]                |
+---------------------------------------------------------------------------------------+
| [Sidebar: Menu 1 | Menu 2] | [Main Content: Tiêu đề trang & Thanh công cụ hành động] |
|                            | [Bảng dữ liệu / Lưới dữ liệu phân trang]                |
|                            | [Dòng 1: Cột 1 | Cột 2 | Cột 3 | Cột 4 | [Thao tác ▼] ] |
|                            | [Dòng 2: Cột 1 | Cột 2 | Cột 3 | Cột 4 | [Thao tác ▼] ] |
+---------------------------------------------------------------------------------------+
```

---

#### 2. Danh mục Thành phần & Nguồn dữ liệu (Sections & Components Inventory)

##### 2.1. Đối với Ứng dụng Web / Mobile Tùy Biến (Custom SPA / Mobile App)
| # | Tên Khu vực / Component | Kiểu hiển thị (UI Primitives) | Data Source (API / Store) | Tương tác người dùng (Interactions) |
|---|---|---|---|---|
| 1 | `<Tên_Component>` | Select / Radio Card / Button Grid / Modal | `GET /api/v1/...` (Query param) | Khi tương tác: Cập nhật state, validate, hoặc chuyển route |
| 2 | `<Tên_Component>` | Sticky Bottom Bar / Drawer | Local / Global Client Store | Hiển thị thông tin tổng hợp, nút submit chính |

##### 2.2. Đối với Nền tảng Giao diện Khối (Block-Based Theme / Modular CMS)
* **Approved UI Design Reference (Figma / Mockup / Prototype):** `[Design Node / Screen Link](<DESIGN_URL>)`
* **Admin Editor / Preview Config URL:** `[Đường dẫn cấu hình Admin Preview](<ADMIN_PREVIEW_URL>)`
* **Cây phân cấp Section / Module & Blocks**:
  * **Section / Module:** `<SECTION_OR_MODULE_NAME>` *(OOTB | Customised | Custom)*
    - Settings tùy biến: `<Padding / Layout Width / Toggle flags (mặc định OFF nếu ngoài thiết kế chính)>`
    - **Nested Blocks (Khối lồng)**:
      - `[Block 1]`: `<BLOCK_1_NAME>` *(Shared / OOTB)*
      - `[Block 2]`: `<BLOCK_2_NAME>` *(Customised styling)*
      - `[Block 3]`: `<BLOCK_3_CONTAINER>`
        - `<NESTED_ELEMENT_1>` *(Native)*
        - `<NESTED_ELEMENT_2>` *(Dynamic data / Gateway slot)*
        - `<NESTED_ELEMENT_3>` *(Interactive selector / action)*
      - `[Extension Slot]`: `<THIRD_PARTY_SLOT_NAME>` *(Cài đặt qua Extension/Plugin)*

---

#### 3. Bảng từ điển trường dữ liệu (Form Field Dictionary & Validation)

> **CẤM NÓI CHUNG CHUNG**: Mọi trường dữ liệu người dùng nhập đều phải có quy tắc Validation Schema cụ thể (Zod / Yup / Pydantic / ...) và **câu thông báo lỗi chuẩn theo `<PROJECT_LOCALE>`**.

| Tên trường (Field Name) | Nhãn hiển thị (Label) | Loại Input | Giá trị mặc định | Bắt buộc? | Quy tắc kiểm tra (Validation Schema) | Câu thông báo lỗi (`<PROJECT_LOCALE>`) |
|---|---|---|---|:---:|---|---|
| `<fieldName>` | `<Tên hiển thị>` | Text / Select / Tel / Date / Number | `null` / `""` | Có | `z.string().min(2).max(100)` | `"<Localized min-length error message>"` |
| `<email>` | `<Email Label>` | Email | `""` | Có | `z.string().email()` | `"<Localized invalid email message>"` |
| `<phone>` | `<Phone Label>` | Tel | `""` | Tùy chọn | `z.string().regex(/^\+[1-9]\d{6,14}$/)` | `"<Localized E.164 phone error message>"` |

---

#### 4. Bốn trạng thái giao diện bắt buộc (Comprehensive States)

1. **Trạng thái Đang tải (Loading Skeleton)**:
   * Mô tả chính xác: Hiển thị bao nhiêu skeleton box, vị trí nhấp nháy, có chặn người dùng thao tác không.
2. **Trạng thái Trống (Empty State)**:
   * Điều kiện kích hoạt: Khi API trả về mảng rỗng `[]` (ví dụ: không có kết quả tìm kiếm phù hợp hoặc danh mục chưa có dữ liệu).
   * Hình ảnh / Icon hiển thị và **thông báo trạng thái trống theo `<PROJECT_LOCALE>`**. Có nút bấm hướng dẫn hành động tiếp theo (Reset bộ lọc / Tạo mới).
3. **Trạng thái Lỗi mạng / Lỗi máy chủ (Error State)**:
   * Điều kiện kích hoạt: Khi API trả về `5xx` hoặc mất kết nối mạng.
   * Giao diện: Khung thông báo lỗi nhẹ (lightweight error banner), có **Nút Retry** theo `<PROJECT_LOCALE>` để fetch lại dữ liệu mà không bắt người dùng tải lại toàn bộ trang.
4. **Trạng thái Hết hạn / Timeout (Session / Action Expired)** *(nếu có)*:
   * Điều kiện: Hết thời gian đếm ngược giữ tài nguyên hoặc hết hạn phiên làm việc.
   * Hành vi: Bật Dialog cảnh báo, nút bấm điều hướng người dùng quay lại bước trước an toàn.

---

#### 5. Bảng từ điển từ ngữ hiển thị (`UI Copywriting Dictionary` — `<PROJECT_LOCALE>`)

* **Tiêu đề chính (H1 / Title)**: `"<Câu chữ cố định>"`
* **Dòng mô tả phụ (Subtitle / Helper text)**: `"<Câu chữ cố định>"`
* **Nhãn nút bấm chính (Primary CTA)**: `"<Câu chữ cố định>"`
* **Thông báo thành công (Success Toast)**: `"<Câu chữ cố định>"`
* **Cảnh báo quan trọng (Warning Alert)**: `"<Câu chữ cố định>"`

---

#### 6. Quy tắc tương thích màn hình (Responsive Breakpoints)

* **Mobile (`375px – 767px`)**: Bố cục 1 cột, form fields xếp dọc, bảng dữ liệu chuyển sang card list dạng accordion, nút hành động ghim đáy màn hình, input `font-size >= 16px`.
* **Tablet (`768px – 1023px`)**: Bố cục 2 cột, padding co giãn, bộ lọc dạng drawer / popover.
* **Desktop (`>= 1024px`)**: Bố cục đa cột, sidebar điều hướng cố định, bảng dữ liệu đầy đủ các cột kèm thanh cuộn ngang nếu vượt quá chiều rộng.

---

#### 7. Khả Năng Tự Cấu Hình Của Quản Trị Viên (Client Configurability & UAT Training Scope)

*(Dùng để khóa kỳ vọng với khách hàng/PM và chuyển thẳng thành checklist Admin Training trong UAT.)*

* **Thực thể/Mục có thể thêm, sửa, sắp xếp không cần code**: `<Liệt kê danh mục dữ liệu có cấu trúc / entries quản trị viên tự thao tác trong Admin>`.
* **Nội dung/Cấu hình chỉnh qua Settings hoặc Metadata**: `<Liệt kê copy, media, toggle flags, hoặc rule metadata đi kèm màn hình>`.
* **Ranh giới bắt buộc can thiệp kỹ thuật (Dev Required)**: `<Liệt kê thay đổi layout/logic ngoài Settings/Metadata cần lập ticket hoặc CR>`.

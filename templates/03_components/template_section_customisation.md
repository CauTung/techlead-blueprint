# 03.01.XX · Module / Section — <Tên Màn Hình hoặc Section> (`<Mã SCR / Design Ref>`)

> **Hướng dẫn thích ứng theo Archetype**:
> * **Nếu là Profile A (Web App / Mobile / SaaS)**: Liệt kê Route/Component (`Next.js` / `Vue` / `Flutter`...), State/Cache, API Contract kết nối, Validation & 4 UI States.
> * **Nếu là Profile B (Storefront / Block CMS Theme — Headless CMS, BigCommerce, WooCommerce, Shopify...)**: Liệt kê Template/Section/Block, Admin Editor Settings và quy tắc OOTB vs Custom.

### Scope & Entry Points
`<path_to_module_or_template>` *(vd: `src/modules/<slug>/...` hoặc `sections/<prefix>-<slug>.*` — liệt kê đúng file/route thực tế thuộc phạm vi phần này)*

### Design
- **Approved UI Design Reference (`Figma / Mockup / Prototype`)**: Nếu dùng Figma, ưu tiên kiểm chứng theo thứ tự **`PROTOTYPE`** (trạng thái/layout sạch) > **`DESIGN`** (annotation/tokens); bỏ qua `WIREFRAME` cũ. Ghi rõ `<Tên màn hình Desktop>` (`<node_or_screen_id>`) và `<Tên màn hình Mobile>` (`<node_or_screen_id>`) trên tài liệu `<Tên file thiết kế>` (`<file_key_or_url>`).
- **Design Preview**: *(Nên export PNG sạch từ màn hình đã duyệt để không bị chữ note sidebar đè lên ảnh A4)*

![<Caption Desktop>](images/<desktop-filename>.png)
![<Caption Mobile>](images/<mobile-filename>.png)

### Configuration / Environment Preview
*TBC — bổ sung link Staging / Preview sau khi hoàn thiện triển khai.*

---

### Structure & Component Hierarchy
*(Gắn nhãn rõ ràng cho từng mục để phân biệt phần thiết kế đã duyệt với phần kỹ thuật bổ sung: **`[Design Confirmed]`** | **`[Engineering Spec]`** | **`[Optional / Comment]`**)*
- **Root (`CUSTOMISED` / `CUSTOM`):** `<Tên Module / Page / Section>`
  - `<Thành phần có sẵn — OOTB>` (nếu dùng nền tảng CMS/SaaS)
  - `<Sub-component / Nested block>` (`[Design Confirmed]`)
  - `<Trạng thái/ràng buộc bổ sung — validation/debounce/skeleton>` (`[Engineering Spec]`)
  - `<Tùy chọn theo comment khách — mặc định OFF/chừa toggle>` (`[Optional / Comment]`)
  - `<Third-party widget / integration slot>` (`APP` / `INTEGRATION` — ghi rõ chủ quản)

### Configurable Properties / Settings / Inputs
- `<Tên field / prop / setting>` (`type`, ràng buộc/default): Mô tả mục đích, regex/range validation và nguồn dữ liệu.
- Nếu màn hình/khối có Video hoặc Media đa tỷ lệ giữa Desktop (`16:9` / `2:1` / `12:5`) và Mobile (`9:16` / `5:7` / `7:5`): tách rõ slot `desktop_media` và `mobile_media` kèm ảnh dự phòng và kích thước `W×H` thực đo từ Figma.

### Layout, Responsive & Interactive UI States
- Lưới Desktop (`1440px`) & Mobile (`375px`), khoảng chạm tối thiểu `44×44px`, ngăn Layout Shift (CLS = 0) và tôn trọng safe-area trên iOS.
- Quy định rõ **Interactive States** thực tế của section (vd: Filter OFF vs ON, Mega Menu Desktop vs Mobile Level 1/Level 2, Hover swap) **cùng 4 UI States kỹ thuật**: **Loading** (Skeleton/Lock), **Empty**, **Error with Retry**, **Success**.

### Behaviour, Business Rules & Edge Cases
- Luồng tương tác chính, kết nối API/Event Bus, xử lý lỗi mạng/timeout/concurrency và fallback khi dịch vụ bên thứ 3 gián đoạn.
- Ghi rõ mọi quyết định tạm thời theo chuẩn `Provisional: ... (OI-NN)` kèm nhãn `WITH CLIENT` / `WITH TEAM`. *(Tự kiểm chứng trước — không đẩy bài toán kỹ thuật sang `WITH CLIENT`.)*

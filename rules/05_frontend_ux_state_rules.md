# Quy Chuẩn 05: Kiến Trúc Giao Diện & Quản Lý Trạng Thái (Frontend & UX)

Tài liệu này định nghĩa các quy tắc kiến trúc tầng Client (Web SPA / Mobile App), quản lý State và trải nghiệm người dùng chuẩn Senior, áp dụng cho mọi loại hình dự án.

---

## 1. PHÂN CẤP TRẠNG THÁI (STATE HIERARCHY TAXONOMY)

Tuyệt đối không nhồi nhét mọi thứ vào một Store toàn cục. Client state phải được phân tầng rõ ràng:

1. **Server State (Dữ liệu từ API)**:
   * Quản lý bằng công cụ chuyên dụng (TanStack Query / SWR / RTK Query).
   * Chịu trách nhiệm Caching, Revalidation khi focus màn hình, Polling, Deduplication, và Quản lý trạng thái `isLoading`, `isError`, `isFetching`.
   * Cấm lưu Server State thủ công vào `useState` hoặc `useEffect` tự chế.
2. **Global Client State (Trạng thái UI toàn cục)**:
   * Quản lý bằng công cụ nhẹ, không boilerplate (Zustand, Pinia, hoặc Redux Toolkit).
   * Chỉ lưu các trạng thái xuyên suốt các màn hình: Thông tin User đã đăng nhập, Quyền hạn (Permissions), Cấu hình Theme/Ngôn ngữ, Giỏ hàng/Khay tài nguyên tạm thời, Session timer.
3. **URL State (Trạng thái qua Query Parameters)**:
   * Bắt buộc lưu các trạng thái tìm kiếm, lọc (Filter), sắp xếp (Sort), và số trang (Pagination) lên URL (`?category_id=1&status=active&sort=desc&page=2`).
   * Giúp người dùng có thể Reload trang, Copy link chia sẻ cho người khác hoặc dùng nút Back/Forward của trình duyệt mà không bị mất trạng thái.
4. **Local Form / Component State**:
   * Chỉ tồn tại trong phạm vi Component (Form draft, Toggle accordion, Modal open/close).

---

## 2. BẮT BUỘC 4 TRẠNG THÁI GIAO DIỆN (THE 4 CORE UI STATES)

Mọi màn hình và Component chứa dữ liệu bất đồng bộ bắt buộc phải được thiết kế và kiểm thử 4 trạng thái:

```
[Screen/Component]
  ├── 1. Loading State: Skeleton Screen (khớp kích thước nội dung), cấm dùng Spinner toàn màn hình che mất bố cục
  ├── 2. Empty State: Biểu tượng/Hình minh họa + Thông báo rõ ràng theo <PROJECT_LOCALE> + Nút hành động kêu gọi (CTA)
  ├── 3. Error State: Thông báo thân thiện + Mã lỗi kỹ thuật nhỏ bên dưới + Nút "Thử lại" (Retry Action)
  └── 4. Success State: Dữ liệu hoàn chỉnh, tương tác mượt mà, phản hồi ngay lập tức (Optimistic updates nếu có)
```

---

## 3. CHU KỲ VALIDATION BIỂU MẪU (FORM VALIDATION LIFECYCLE)

1. **Schema Validation Tập Trung (Zod / Yup / Vuelidate)**:
   * Định nghĩa toàn bộ quy tắc kiểm tra dữ liệu bằng Schema (Độ dài, Định dạng Regex, Điều kiện logic tương quan giữa các trường).
2. **Quy tắc hiển thị thông báo lỗi**:
   * **Không báo lỗi sớm**: Khi người dùng mới click vào ô nhập liệu (Focus), tuyệt đối chưa được hiện lỗi đỏ.
   * **Báo lỗi khi rời ô (On Blur)**: Khi người dùng chuyển sang ô khác mà ô hiện tại không hợp lệ $\rightarrow$ Hiện lỗi ngay dưới chân ô nhập liệu.
   * **Tự động xóa lỗi khi gõ đúng (On Change)**: Ngay khi người dùng sửa đúng định dạng $\rightarrow$ Gỡ bỏ viền đỏ và câu báo lỗi lập tức.
   * **Khóa nút bấm Submit & In-Flight Mutation Lock**:
     - Khi form đang Submit $\rightarrow$ chuyển nút sang `Disabled` kèm Spinner nhỏ chống double-click.
     - Khi có bất kỳ mutation bất đồng bộ nào đang nằm trong hàng đợi debounce hoặc đang bay (đổi biến thể, tăng/giảm số lượng, lưu ghi chú, áp mã giảm giá) $\rightarrow$ **bắt buộc khóa CTA chính (`Checkout` / `Confirm` / `Save`) và chặn form submit** cho tới khi hàng đợi `pendingMutations == 0` để tránh gửi đơn với dữ liệu cũ (stale state).
3. **Ưu Tiên Thiết Kế UI Đã Duyệt & Luật Default-OFF (`Approved UI Design Precedence`)**:
   * Khi dự án có **Thiết kế UI đã duyệt** (Figma, Design Mockup, Interactive Prototype, hoặc Design System specs), trạng thái hiển thị mặc định của giao diện **phải khớp 1-1 với bản thiết kế đó** — tuyệt đối không để câu chữ chung chung trong Spec/ADR khiến Dev tự bật thêm control/section không xuất hiện trên màn hình đã duyệt.
   * Mọi tính năng mở rộng hoặc dự phòng được Spec đề cập nhưng **không hiển thị trên bản thiết kế UI đã duyệt** bắt buộc bọc sau setting/feature flag với giá trị mặc định **`OFF` (`false`)**.

---

## 4. XỬ LÝ LỆCH ĐỒNG HỒ TRÊN MÁY NGƯỜI DÙNG (CLOCK SKEW RESILIENCE)

* **Vấn đề**: Đồng hồ trên điện thoại/máy tính cá nhân của người dùng thường xuyên bị sai lệch (nhanh hơn hoặc chậm hơn 2-10 phút so với giờ chuẩn). Nếu dùng `Date.now()` để đếm ngược thời gian phiên làm việc, thời hạn giữ chỗ tài nguyên hoặc thời gian đếm lùi flash-sale $\rightarrow$ Bộ đếm sẽ bị nhảy loạn xạ hoặc báo hết hạn sớm.
* **Quy tắc Kỹ thuật Bắt buộc**:
  1. Khi nhận response từ Server: Đọc header `Date` của HTTP Response hoặc trường `server_timestamp` trong payload.
  2. Tính toán độ lệch đồng hồ: `clock_offset = server_timestamp - client_local_time`.
  3. Mọi phép so sánh thời gian hết hạn hoặc bộ đếm ngược đều phải cộng thêm `clock_offset`:
     $$\text{current\_true\_time} = \text{Date.now}() + \text{clock\_offset}$$

---

## 5. QUY CHUẨN ĐÁP ỨNG THIẾT BỊ (RESPONSIVE & TOUCH TARGETS)

* **Mobile First Breakpoints & Kiểm Chứng 3 Mốc Viewport (`V-02`)**:
  * Mobile: $375\text{px} - 767\text{px}$ (Thao tác bằng một tay, menu bottom bar).
  * Tablet: $768\text{px} - 1023\text{px}$ (Grid 2 cột, điểm chuyển tiếp Drawer/Header/Filter dễ vỡ nhất).
  * Desktop: $\ge 1024\text{px} - 1440\text{px}$ (Sidebar cố định, bảng dữ liệu đầy đủ).
  * Mọi màn hình có Navigation/Drawer, Modal, Multi-Column Grid hoặc Filter Bar bắt buộc verify trực quan ở đủ **3 mốc `375px`, `768px` và `1440px`** (không bỏ trống khoảng trung gian Tablet).
* **Kích thước vùng chạm cảm ứng & Chống Auto-Zoom trên Mobile**:
  * Mọi nút bấm, icon action, checkbox, radio trên màn hình cảm ứng bắt buộc có vùng chạm tối thiểu **$44\text{px} \times 44\text{px}$** (Apple HIG / Material Design) để tránh bấm nhầm.
  * Mọi ô nhập liệu (`<input>`, `<textarea>`, `<select>`) trên viewport Mobile ($\le 767\text{px}$) bắt buộc đặt **`font-size >= 16px`** (hoặc kỹ thuật tương đương ngăn trình duyệt phóng to) để tránh iOS Safari tự động auto-zoom làm vỡ bố cục Drawer/Modal.

---

## 6. PHỤ LỤC CÓ ĐIỀU KIỆN: DỰ ÁN STOREFRONT & BLOCK-BASED CMS (`Profile B / C`)

> **Điều kiện áp dụng:** Chỉ nạp mục này khi dự án là **Storefront / E-commerce Theme / Block CMS** (`Profile B` hoặc `Profile C`). Bỏ qua với ứng dụng Custom Web/SaaS (`Profile A`).

### 6.1. Kiến Trúc Dữ Liệu Storefront: Metadata / Custom Fields Thay Thế CSDL
* Trong các nền tảng SaaS/Theme, không có CSDL SQL riêng do lập trình viên quản trị. Toàn bộ mô hình dữ liệu tùy biến mở rộng được hiện thực hóa qua **Metadata / Custom Fields** (vd: Metafields & Metaobjects, ACF, Custom Attributes).
* **Tech Lead bắt buộc phải lập bảng Central Data Dictionary**:
  - *Namespace & Key*: Quy chuẩn đặt tên nhất quán (ví dụ: `custom.size_guide`, `theme.swatch_color`).
  - *Resource Target*: Gắn vào đâu (`product`, `variant`, `collection`, `customer`, `order`).
  - *Type & List*: Kiểu dữ liệu (`text`, `integer`, `boolean`, `file_reference`, `entity_reference`, `list`).
  - *Validations*: Regex kiểm tra, giới hạn ký tự, danh sách giá trị cho phép.
  - *Master Ownership*: Hệ thống nào được quyền ghi đè (ERP/PIM ghi thuộc tính thương mại; CMS Admin ghi nội dung hiển thị). Cấm để ERP ghi đè làm mất mô tả giàu hoặc hình ảnh do Content team nhập.

### 6.2. Kiến Trúc Giao Tiếp Giỏ Hàng & Event Bus Toàn Cục (Cart AJAX & State Bus)
* **Tuyệt đối cấm**: Gọi trực tiếp endpoint giỏ hàng (`/cart/...`) hoặc reload trang rải rác trong từng nút bấm của component.
* **Quy chuẩn**: Bắt buộc trừu tượng hóa một **Storefront Cart Service & Event Bus toàn cục** (ví dụ: `window.StorefrontTheme.Cart`):
  - Hỗ trợ các hành động cơ bản: `Cart.add()`, `Cart.change()`, `Cart.update()`, `Cart.clear()`.
  - Tự động phát Custom Event trên `window`:
    - `cart:updated` (truyền payload giỏ hàng mới nhất).
    - `cart:error` (truyền mã lỗi và câu thông báo khi hết tồn kho / vượt quá số lượng mua).
  - Mọi thành phần phụ thuộc (Header Cart Count Badge, Cart Drawer, Progress Bar, Mini-cart Upsell) chỉ việc lắng nghe sự kiện `cart:updated` để tự re-render mà không cần reload trang.

### 6.3. Phòng Thủ Bẫy "Màn Hình Lý Tưởng" (Anti-Happy-Case Edge Cases trên Storefront)
100% Section và Block giao diện bắt buộc phải được thiết kế và kiểm thử chống các tình huống vỡ giao diện thực tế:
1. **Tiêu đề sản phẩm quá dài**: Kiểm tra tiêu đề 3–4 dòng $\rightarrow$ Áp dụng CSS `line-clamp-2` và tính toán chiều cao đồng đều trên Product Grid để không làm lệch hàng các nút CTA.
2. **Sản phẩm thiếu ảnh đại diện**: Khi ảnh chính rỗng $\rightarrow$ Luôn render SVG Placeholder chuẩn của Theme, tuyệt đối không để lộ icon ảnh lỗi của trình duyệt.
3. **Biến thể hết hàng (Sold-out / Out of stock)**:
   - Giao diện Swatch/Option phải tự động gạch chéo hoặc làm mờ (opacity 50%).
   - Nút Mua hàng chuyển sang trạng thái Disabled kèm chữ *"Hết hàng"* (hoặc ngôn ngữ cam kết).
   - Kích hoạt form đăng ký nhận thông báo khi có hàng lại (nếu In-Scope).
4. **Không có giá khuyến mãi**: Nếu giá so sánh (`compare_at_price`) `<=` giá bán hoặc `null` $\rightarrow$ Ẩn hoàn toàn nhãn Sale/Badge giảm giá, không hiển thị `% giảm giá = 0%`.
5. **Giỏ hàng rỗng (Empty Cart)**: Không hiển thị khung trắng; bắt buộc có Empty State (icon, thông báo rõ ràng, và nút CTA điều hướng hợp lệ).

### 6.4. Tối Ưu Tải Tài Nguyên & Core Web Vitals (Performance & Asset Hygiene)
* **Chống CLS (Cumulative Layout Shift = 0)**: 100% thẻ `<img>` trong template phải được gán thuộc tính `width`, `height`, hoặc dùng `aspect-ratio` để trình duyệt giữ chỗ trước khi ảnh tải xong.
* **Tối ưu LCP (Largest Contentful Paint)**: Ảnh Hero Banner trang chủ hoặc ảnh chính đầu tiên của trang chi tiết phải có `loading="eager"` và `fetchpriority="high"`. Ảnh below-the-fold bắt buộc `loading="lazy"`.
* **Vệ sinh JavaScript & Tái Đồng Bộ DOM Sau AJAX (`Dynamic DOM Re-hydration & Overlay Z-Index`)**:
  - Không cài đặt thư viện cồng kềnh; ưu tiên Vanilla JS (ES6+), Web Components chuẩn W3C (`customElements.define`), hoặc micro-library siêu nhẹ ($< 15\text{KB}$).
  - Mọi luồng cập nhật giao diện từng phần không tải lại trang (AJAX filter/sort, predictive search dropdown, infinite load-more, DOM morphing) bắt buộc phát sự kiện hoặc gọi hook tái định dạng (tiền tệ/ngôn ngữ/badge) trên các node mới chèn vào DOM.
  - Mọi Custom Modal / Drawer trọng yếu bắt buộc định nghĩa rõ hợp đồng tầng nổi (`top-layer <dialog>` hoặc thang `z-index` thống nhất) để không bị tooltip/floating widget của bên thứ ba đè lên nút đóng hay ô nhập liệu.

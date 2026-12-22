# Mẫu Chuẩn: 01_spec.md (Đặc Tả Yêu Cầu Kỹ Thuật Nghiệp Vụ Phi Dự Án)

---

# Đặc Tả Yêu Cầu Kỹ Thuật (System Specification)
**Tên dự án**: [Tên dự án]  
**Lĩnh vực**: [E-commerce / Fintech / SaaS B2B / Logistics / Booking / Social Network / AI Platform / Khác]  
**Phiên bản**: 1.0.0 | **Ngày lập**: YYYY-MM-DD | **Tác giả**: Tech Lead / Architecture Team  
**Trạng thái phê duyệt**: [CONFIRMED & READY / DRAFT]

### Nguồn Tài Liệu & Thiết Kế Baseline (Input Version Pinning)
*(Chốt chính xác phiên bản tài liệu đầu vào để tránh lệch baseline khi PM/Khách nghiệm thu.)*

| Loại tài liệu nguồn | Phiên bản / Mã định danh (File Key / URL) | Ngày cập nhật | Ghi chú phạm vi |
|---|---|---:|---|
| Proposal / SOW / Brief | `<vX.Y>` | `<YYYY-MM-DD>` | Nguồn phạm vi hợp đồng |
| WBS / Báo giá (`project-et` / BID) | `<vX.Y>` | `<YYYY-MM-DD>` | Nguồn `--dev-budget` |
| Thiết kế UI đã duyệt *(Figma / Mockup / Prototype)* | `<File Key / URL / Không có>` | `<YYYY-MM-DD>` | Trạng thái mặc định hiển thị theo bản thiết kế này |

---

## 1. BỐI CẢNH & MỤC TIÊU DỰ ÁN (CONTEXT & OBJECTIVES)
* **Bối cảnh & Vấn đề cần giải quyết**: [Mô tả bối cảnh thị trường, nghiệp vụ và bài toán từ Brief của khách hàng]
* **Mục tiêu sản phẩm (SMART Objectives)**:
  * [Mục tiêu 1: Hiệu năng - ví dụ: Thời gian phản hồi API trung bình P95 < 200ms]
  * [Mục tiêu 2: Trải nghiệm - ví dụ: Luồng nghiệp vụ cốt lõi hoàn tất trong tối đa 3 bước]
  * [Mục tiêu 3: Chịu tải - ví dụ: Xử lý đồng thời tối thiểu 500 - 1.000 CCU không gây nghẽn dữ liệu]
* **Chỉ số đo lường thành công (KPIs)**:
  * [KPI 1: Tỷ lệ hoàn thành tác vụ nghiệp vụ chính > 80%]
  * [KPI 2: Tỷ lệ lỗi xung đột dữ liệu / thất thoát = 0.00%]

---

## 2. PHẠM VI HỆ THỐNG (SCOPE BOUNDARIES)

### 2.1. Trong phạm vi (In-Scope - MVP)
* [Phân hệ 1: Cổng tương tác Người dùng cuối (Client Web/App Portal)]
* [Phân hệ 2: Động cơ Xử lý Nghiệp vụ lõi & Trạng thái giao dịch (Core Business Engine)]
* [Phân hệ 3: Cổng Quản trị & Vận hành nghiệp vụ (Backoffice / Admin Portal)]
* [Phân hệ 4: Hệ thống Xác thực, Phân quyền & Thông báo tích hợp]

### 2.2. Ngoài phạm vi (Out-of-Scope)
* [Hạng mục 1: Tích hợp hệ thống mở rộng đa quốc gia (Dành cho Phase tiếp theo)]
* [Hạng mục 2: Ứng dụng di động Native (Tập trung hoàn thiện Responsive Web / PWA)]

### 2.3. Quy tắc Mặc định Nền tảng & Ranh giới OOTB vs Custom (Scope Guardrail)
> [!IMPORTANT]
> **ĐIỀU KHOẢN KHỐNG CHẾ PHẠM VI BẤT BIẾN**:
> * Đối với các dự án xây dựng trên nền tảng có sẵn hoặc dùng Base Theme/Framework (Shopify, BigCommerce, WooCommerce, CMS, UI Kit...):
> * **Hành vi mặc định (`OOTB`)**: Bất kỳ yêu cầu nào không được mô tả cụ thể trong Bản Đặc Tả này hoặc trong Thiết kế UI đã duyệt (Figma / Mockup / Prototype) thì **mặc định áp dụng hành vi có sẵn (Out-Of-The-Box - OOTB)** và chỉ cấu hình qua Settings (không custom code layout/JS).
> * **Ranh giới Out-of-Scope**: Bất kỳ tính năng hoặc khả năng nào không được nhắc tới ở cả hai tài liệu đều **mặc định coi là Ngoài phạm vi** trừ khi được ghi nhận trong SOW ký kết.
> * Mọi yêu cầu sửa khác hành vi OOTB sau khi chốt tài liệu này bắt buộc lập Change Request (`CR`) bằng văn bản kèm ET/chi phí trước khi thi công.

| Bề mặt / Trang | Phân loại (`Custom Design` / `OOTB Config Only` / `Out of Scope`) | Mức độ can thiệp code | Ghi chú ranh giới BUG vs CR |
|---|:---:|---|---|
| `<vd: Trang chủ, PLP, PDP>` | `Custom Design` | Build Custom theo thiết kế UI đã ký | Sai lệch với thiết kế UI đã ký = **BUG** |
| `<vd: Header, Cart, Account, Search, Static Pages>` | `OOTB Config Only` | Chỉ dùng Theme/Platform Settings | Đòi layout/animation mới ngoài Settings = **CR** |
| `<vd: Custom Checkout / ERP Middleware>` | `Out of Scope` *(hoặc nêu rõ nếu In-Scope)* | `—` | Phát sinh ngoài brief = **CR riêng** |

#### 2.3.1. Đối Soát Thay Đổi Phạm Vi So Với Hợp Đồng / SOW (Scope Changes vs SOW Delta)
*(Gom toàn bộ điểm lệch phát hiện sau Discovery so với SOW ký kết vào 1 bảng duy nhất để xin **1 văn bản xác nhận gộp** từ khách hàng trước khi build.)*

| # | Hạng mục | Cam kết SOW gốc | Kế hoạch hiện tại | Đã trao đổi khách? | Quyết định (`Absorb` / `CR` / `Revert to SOW`) | Trạng thái |
|:---:|---|---|---|:---:|:---:|:---:|
| 1 | `<Hạng mục lệch 1>` | `<Vị trí trong SOW gốc>` | `<Phương án sau Discovery>` | `Có / Chưa` | `<Absorb / CR / Revert>` | `WITH CLIENT` |
| 2 | `<Hạng mục lệch 2>` | `<Vị trí trong SOW gốc>` | `<Phương án sau Discovery>` | `Có / Chưa` | `<Absorb / CR / Revert>` | `WITH TEAM` |

### 2.4. Quyết Định Khởi Tạo Ngày 0 (`Day-0 Greenfield Decisions` — Chỉ bật khi xây mới 100% chưa có hệ thống cũ)
*(Bỏ qua mục 2.4 nếu dự án là In-Place Rebuild hoặc Brownfield Migration đã có dữ liệu/hệ thống sống.)*
- [ ] **Đơn vị tiền tệ gốc / Ngôn ngữ / Múi giờ chuẩn (`Base Currency & Locale Lock`)**: Chốt trước khi phát sinh giao dịch đầu tiên (tránh bị nền tảng khóa cứng sau này).
- [ ] **Mô hình thực thể & Biến thể (`Entity / Product Option Architecture`)**: Chốt thiết kế chuẩn ngay từ đầu (vd: gộp biến thể Màu/Size trong 1 sản phẩm thay vì tách lẻ rồi phải vá bằng App Stitching).
- [ ] **Quy chuẩn Media & Tài sản đầu vào**: Giao bảng tỷ lệ khung hình (`16:9`, `5:7`, `9:16`), dung lượng tối đa và alt-text cho đội Content/Studio trước khi chụp/quay.
- [ ] **Chủ sở hữu Nhập liệu Khởi tạo (`Initial Seed / CSV Import`)**: Chốt rõ Khách hàng/Agency hay Đội ngũ Dev nhập dữ liệu ban đầu, kèm schema cột & hạn hoàn tất trên Track 2.
- [ ] **Hạ tầng Pháp lý & Đo lường Mới**: Chính sách (Shipping/Refund/Privacy/Terms), Domain/DNS, GSC, GA4/GTM, Cookie Privacy banner.

### 2.5. Ma Trận Thiết Bị & Trình Duyệt Nghiệm Thu (`Device & Browser Test Matrix`)
| Nhóm Thiết bị / OS | Trình duyệt chuẩn | Breakpoint ưu tiên | Mức độ nghiệm thu |
|---|---|---|:---|
| Desktop (macOS / Windows) | Chrome, Safari, Edge (2 bản mới nhất) | `1440px` (hoặc `1280px–1920px`) | **Bắt buộc (`P0`)** |
| Mobile (iOS / Android) | iOS Safari (2 bản gần nhất), Chrome Android | `375px` (`390px`) | **Bắt buộc (`P0`)** |
| Tablet (iPad / Android) | Safari / Chrome | `768px` / `1024px` | `[In-Scope hoặc Out-of-Scope theo Brief]` |

---

## 3. CÁC ĐỐI TƯỢNG TƯƠNG TÁC (ACTORS & PERMISSIONS)

| Mã Actor | Tên vai trò | Mô tả trách nhiệm & Phạm vi thao tác | Kênh truy cập |
|:---:|---|---|:---:|
| `ACT-01` | **Khách vãng lai (Guest)** | Truy cập danh mục công khai, tìm kiếm thông tin, khởi tạo giao dịch ban đầu | Web / Mobile Public |
| `ACT-02` | **Người dùng định danh (User / Customer)** | Quản lý thông tin tài khoản, thực thi giao dịch, xem lịch sử và nhận thông báo | Web / Mobile Authenticated |
| `ACT-03` | **Nhân viên vận hành (Operator / Staff)** | Xử lý yêu cầu, điều phối tài nguyên, hỗ trợ khách hàng theo phân quyền | Backoffice Portal |
| `ACT-04` | **Quản trị viên hệ thống (Admin)** | Cấu hình tham số hệ thống, quản lý danh mục, phân quyền tài khoản, báo cáo | Backoffice Portal |

---

## 4. DANH MỤC MÀN HÌNH TỔNG THỂ (SCREEN INVENTORY)

> [!IMPORTANT]
> * 100% màn hình Custom trong danh mục này bắt buộc có tài liệu đặc tả độc lập theo đúng mẫu [template_screen_spec.md](../03_components/template_screen_spec.md).
> * **Cấm để dấu `—` mơ hồ ở cột Thiết kế UI**: Màn hình không có thiết kế riêng bắt buộc ghi rõ **`Chưa có thiết kế — Dùng OOTB`** (`No Custom Design — Platform OOTB`) để khóa phạm vi nghiệm thu với PM/Khách hàng.
> * **Quy ước Prefix & Bất biến ID**: Dự án 1 cổng dùng `SCR-01..SCR-n`; dự án đa cổng đăng ký prefix theo cổng (`FO-01`, `BO-01`, `ADM-01`, `APP-01`). ID đã cấp **không bao giờ đánh số lại hay tái sử dụng** — màn hình bị bỏ giữ nguyên dòng với trạng thái `Retired`.

| Mã màn hình | Tên màn hình | Phân hệ (Module) | Actor chính | Thiết kế UI đã duyệt *(Figma / Mockup / OOTB)* | Trạng thái | Ghi chú & Độ phức tạp |
|:---:|---|---|:---:|---|:---:|---|
| `SCR-01` | Trang chủ & Tìm kiếm danh mục | Client Portal | `ACT-01`, `ACT-02` | `<Frame / Mockup ID>` | Active | Medium |
| `SCR-02` | Màn hình Chi tiết Tài nguyên / Cấu hình lựa chọn | Client Portal | `ACT-01`, `ACT-02` | `<Frame / Mockup ID>` | Active | High (Xử lý Realtime/Lock) |
| `SCR-03` | Màn hình Biểu mẫu nghiệp vụ & Xác thực | Client Portal | `ACT-01`, `ACT-02` | `<Frame / Mockup ID>` | Active | High (Form Validation & Security) |
| `SCR-04` | Màn hình Xác nhận Hoàn tất Giao dịch | Client Portal | `ACT-01`, `ACT-02` | `Chưa có thiết kế — Dùng OOTB` | Active | Low |
| `SCR-05` | Dashboard Bảng điều khiển Vận hành | Admin Portal | `ACT-03`, `ACT-04` | `<Frame / Mockup ID hoặc OOTB>` | Active | High (Bảng dữ liệu phân trang & Filter) |
| `SCR-06` | Quản lý Danh mục Thực thể Lõi | Admin Portal | `ACT-04` | `Chưa có thiết kế — Dùng OOTB` | Active | Medium |
| `SCR-07` | Cấu hình Tham số Hệ thống & Quy tắc nghiệp vụ | Admin Portal | `ACT-04` | `Chưa có thiết kế — Dùng OOTB` | Active | Medium |
| `SCR-08` | Lịch sử Giao dịch & Báo cáo Tổng hợp | Admin Portal | `ACT-03`, `ACT-04` | `Chưa có thiết kế — Dùng OOTB` | Active | Medium |

---

## 5. ĐẶC TẢ YÊU CẦU CHỨC NĂNG (FUNCTIONAL REQUIREMENTS)

| Mã YC | Tên chức năng | Mô tả chi tiết hành vi | Mã màn hình | Mã quy tắc |
|:---:|---|---|:---:|:---:|
| `F-01` | Tra cứu & Kiểm tra Tính khả dụng | Hệ thống tính toán và hiển thị trạng thái khả dụng của tài nguyên theo bộ lọc | `SCR-01`, `SCR-02` | `BR-01`, `BR-02` |
| `F-02` | Khóa giữ tài nguyên tạm thời (Temporary Hold) | Khóa tài nguyên trong thời hạn cấu hình (vd: 10 phút) để chống xung đột thao tác đồng thời | `SCR-02` | `BR-03` |
| `F-03` | Xác thực Định danh & Bảo mật | Xác thực thông tin người dùng qua mã xác thực (OTP/Passwordless/2FA) kèm chống brute-force | `SCR-03` | `BR-04` |
| `F-04` | Hoàn tất Giao dịch & Chốt trạng thái | Chuyển trạng thái giao dịch sang chính thức, lưu Snapshot lịch sử và kích hoạt thông báo | `SCR-04` | `BR-05`, `BR-06` |

---

## 6. DANH MỤC QUY TẮC NGHIỆP VỤ (BUSINESS RULES)

> **One Home Per Fact & Open Items**: Mọi quy tắc nghiệp vụ chỉ định nghĩa 1 lần tại đây (hoặc dùng prefix `BR-<DOMAIN>-NN` khi dự án lớn); Spoke và Screen Spec chỉ trích dẫn mã `BR-*`. Các điểm chưa chốt đăng ký ở bảng `OI-NN` ([template_open_items.md](../04_review/template_open_items.md)) và ghi tại đây dạng `Provisional: <hành vi tạm> (OI-NN).`

* **`BR-01` (Giới hạn phạm vi thời gian / số lượng)**: Quy tắc về phạm vi hợp lệ khi khởi tạo giao dịch (ví dụ: giới hạn đặt trước tối đa N ngày, số lượng tối thiểu/tối đa cho mỗi yêu cầu).
* **`BR-02` (Ràng buộc độc quyền tài nguyên)**: Một tài nguyên độc quyền không thể được phân bổ cho 2 chủ thể khác nhau trong cùng một điều kiện xung đột.
* **`BR-03` (Thời hạn giữ tài nguyên tạm thời)**: Tài nguyên được khóa tạm trong một khoảng thời gian giới hạn (TTL). Nếu quá hạn mà người dùng chưa hoàn tất $\rightarrow$ Hệ thống tự động thu hồi cho chủ thể khác.
* **`BR-04` (Giới hạn tần suất & Chống lạm dụng)**: Giới hạn số lần thực hiện hành vi nhạy cảm (gửi mã xác thực, thử lại mật khẩu) trong một khung thời gian để chống tấn công và tiết kiệm chi phí viễn thông.
* **`BR-05` (Bảo toàn dữ liệu lịch sử - Snapshot)**: Khi hoàn tất giao dịch, toàn bộ dữ liệu mang tính thời điểm (tên chủ thể, thông tin liên hệ, giá trị, chính sách) phải được copy cố định vào bản ghi giao dịch, không tham chiếu động sang danh mục gốc.
* **`BR-06` (Quy định hủy & Thay đổi trạng thái)**: Quy định rõ thời hạn và quyền hạn được phép hủy hoặc điều chỉnh giao dịch (tự thao tác trước thời điểm T, sau thời điểm T phải qua Admin).

---

## 7. SƠ ĐỒ LUỒNG NGHIỆP VỤ CHÍNH (MAIN BUSINESS FLOW)

```mermaid
sequenceDiagram
    autonumber
    actor U as Người dùng (Actor)
    participant FE as Client Web/App
    participant BE as Backend API Service
    participant R as In-Memory Cache (Redis)
    participant DB as Relational Database
    participant EXT as Third-party Service

    U->>FE: 1. Lọc và chọn tài nguyên mong muốn
    FE->>BE: GET /api/v1/resources/availability
    BE->>DB: Truy vấn dữ liệu & điều kiện ràng buộc
    BE-->>FE: Trả về danh sách khả dụng
    U->>FE: 2. Nhấp chọn tài nguyên cụ thể
    FE->>BE: POST /api/v1/resources/holds (Khóa tạm thời)
    BE->>R: Thực thi Atomic Lock script (TTL)
    alt Tài nguyên đã bị khóa bởi người khác
        R-->>BE: Thất bại (Resource locked)
        BE-->>FE: HTTP 409 Conflict (ERR_RESOURCE_LOCKED)
        FE-->>U: Thông báo tài nguyên đang bận, hướng dẫn chọn lại
    else Khóa thành công
        R-->>BE: Thành công (Sinh hold_token)
        BE-->>FE: HTTP 201 Created (hold_token, expires_at)
        FE->>U: Hiển thị bộ đếm thời gian giữ chỗ & Form thông tin
        U->>FE: 3. Nhập dữ liệu & Xác thực
        FE->>BE: POST /api/v1/transactions/confirm (hold_token, payload)
        BE->>DB: Bắt đầu DB Transaction
        BE->>DB: Tạo bản ghi Giao dịch (Snapshot dữ liệu)
        BE->>R: Giải phóng khóa tạm thời
        BE->>DB: Commit Transaction
        BE->>EXT: Gửi thông báo bất đồng bộ (Async Queue)
        BE-->>FE: HTTP 201 Created (transaction_id)
        FE-->>U: Màn hình SCR-04 Xác nhận thành công
    end
```

---

## 8. TIÊU CHÍ NGHIỆM THU THEO CÚ PHÁP EARS

* **`AC-01`**: `WHEN` người dùng bấm chọn một tài nguyên còn khả dụng, `THE SYSTEM SHALL` khóa tạm thời tài nguyên đó với thời hạn cấu hình và hiển thị bộ đếm ngược trên giao diện.
* **`AC-02`**: `WHEN` người dùng cố tình thao tác trên tài nguyên đang bị khóa hoặc đã được xác nhận, `THE SYSTEM SHALL` lập tức trả về mã lỗi `409 Conflict` kèm thông báo giải thích rõ ràng và cập nhật giao diện.
* **`AC-03`**: `WHEN` bộ đếm thời gian đếm về 0 mà người dùng chưa hoàn tất giao dịch, `THE SYSTEM SHALL` tự động hủy quyền giữ chỗ, hiển thị cảnh báo hết hạn và đưa người dùng về bước chọn lại.
* **`AC-04`**: `WHEN` phát hiện tần suất yêu cầu vượt quá ngưỡng cho phép, `THE SYSTEM SHALL` chặn thực thi và trả về mã lỗi `429 Too Many Requests` kèm thời gian chờ còn lại.

---

## 9. CÂU HỎI MỞ & HÀNH VI TẠM (OPEN ITEMS — RÚT GỌN CHO TIER 1)

*(Với **Tier 2 & Tier 3**, tách mục này ra file độc lập `docs/tracking/open_items.md` theo [template_open_items.md](../04_review/template_open_items.md). Với **Tier 1 < 20 MD**, giữ gọn ngay tại bảng dưới đây):*

| ID | Vấn đề chưa chốt & Hành vi tạm (`Provisional`) | Owner | Done When | Status |
|---|---|---|---|---|
| `OI-01` | `<Câu hỏi mở cần xác nhận>` — Provisional: `<hành vi tạm>` | `<Client PM / Tech Lead>` | `<Văn bản/bằng chứng đóng>` | `WITH CLIENT` / `WITH TEAM` |

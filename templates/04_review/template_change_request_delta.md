# Template: Change Request Delta & Scope Evolution Report

File này là mẫu chuẩn để lập biên bản đánh giá tác động và lan truyền biến động khi khách hàng hoặc PM gửi yêu cầu mới giữa chừng (theo [09_change_request_evolution_rules.md](../../rules/09_change_request_evolution_rules.md)).
Tài liệu sau khi lập được lưu tại: `docs/change_requests/CR-<SỐ>-<tieu_de_ngan>.md`.

---

# BÁO CÁO BIẾN ĐỘNG YÊU CẦU: [CR-<SỐ_THỨ_TỰ>] <TÊN_BIẾN_ĐỘNG>

* **Mã biên bản:** `CR-<SỐ_THỨ_TỰ>`
* **Ngày tiếp nhận:** YYYY-MM-DD
* **Nguồn yêu cầu:** Email / Slack / Meeting / File mới: `<đường_dẫn_hoặc_tên_file>`
* **Người yêu cầu:** <Tên khách hàng / Product Manager>
* **Tech Lead phụ trách:** <Tên Tech Lead>
* **Trạng thái phê duyệt:** `DRAFT` | `PENDING_CLIENT_APPROVAL` | `APPROVED` | `REJECTED`

---

## 1. Bối cảnh, Phân Định BUG vs CR & Mục đích Thay đổi

<Tóm tắt 1-2 đoạn ngắn giải thích vì sao phát sinh yêu cầu này: Thay đổi định hướng kinh doanh, phản hồi từ người dùng thực tế, đối tác bên thứ ba thay đổi API, hoặc bổ sung tính năng mới.>

### Khung Phân Định Nhanh BUG vs CHANGE REQUEST (Áp dụng cho Task Khách / UAT gửi về)
| Phân loại | Tiêu chí Căn cứ (Grounds) | Hướng xử lý |
|---|---|---|
| **`BUG` (Bảo hành — 0h phát sinh)** | (1) Sai lệch so với thiết kế UI đã ký duyệt (Figma / Mockup / Prototype) trên các màn Custom; (2) Hỏng chức năng OOTB do code đè gây ra regression; (3) Vỡ giao diện trên trình duyệt thuộc **Test Matrix** hoặc vi phạm ngưỡng hiệu năng cam kết (`QR-PF-*`). | Xác định file lỗi gốc và fix ngay trong quỹ bảo hành/task gốc. |
| **`CHANGE REQUEST (CR)` (Cần Estimate ET & Duyệt)** | (1) Sửa thiết kế/layout/animation mới ngoài thiết kế UI đã ký; (2) Yêu cầu custom HTML/JS/CSS lên trang đã chốt **`OOTB Config Only`**; (3) Bổ sung tính năng/App/Integration mới ngoài Brief; (4) Nhờ nhập liệu/sửa CSV/media hộ khách ngoài thỏa thuận. | Lập Semantic Diff + Blast Radius + báo **ET (giờ công)**, rủi ro & phương án OOTB tối ưu trước khi làm. |

---

## 2. Bảng Phân Tích Delta Ngữ Nghĩa (Semantic Diff Matrix)

*Đối soát giữa Yêu cầu mới và `01_spec.md` hiện tại:*

| Mã Delta | Phân Loại (`ADD`/`MOD`/`DEL`/`CONFLICT`) | Nội Dung Hiện Tại (Spec Cũ) | Nội Dung Mới Đề Xuất | Lý Do Kỹ Thuật & Đánh Đổi |
|:---:|:---:|---|---|---|
| **D-01** | `[ADD]` | Chưa có chức năng `<tên_chức_năng>`. | Bổ sung chức năng `<tên_chức_năng>` phục vụ `<mục_tiêu>`. | Cần thêm màn hình mới và API mới. |
| **D-02** | `[MOD]` | Quy tắc `BR-xx`: `<mô_tả_cũ>`. | Cập nhật quy tắc `BR-xx`: `<mô_tả_mới>`. | Ảnh hưởng điều kiện kiểm tra hợp lệ và State Machine. |
| **D-03** | `[DEL]` | Chức năng `F-xx`: `<mô_tả_cũ>`. | Hủy bỏ chức năng `F-xx`, không đưa vào MVP. | Đánh dấu deprecated, thu hồi tài nguyên và bảng CSDL liên quan. |
| **D-04** | `[CONFLICT]` | Hạ tầng hiện tại chỉ hỗ trợ `<cơ_chế_A>`. | Yêu cầu mới đòi hỏi `<cơ_chế_B_không_tương_thích>`. | **NGUY CƠ VỠ KIẾN TRÚC**: Cần họp thống nhất lại giải pháp trước khi làm. |

---

## 3. Ma Trận Đánh Giá Tác Động Lan Truyền (Blast Radius Matrix)

Bảng phân tích các tài liệu và thành phần kiến trúc bị ảnh hưởng cần cập nhật:

### 3.1. Tài liệu Yêu cầu (`01_spec.md`)
- [ ] Bổ sung chức năng mới: `F-<mới>`
- [ ] Cập nhật quy tắc nghiệp vụ: `BR-xx`
- [ ] Bổ sung màn hình vào Screen Inventory: `SCR-<mới>`
- [ ] Cập nhật tiêu chí nghiệm thu EARS: `AC-<mới>`

### 3.2. Cánh Domain Spoke (`architecture/domains/<domain_slug>.md`)
- **Domain Spoke bị ảnh hưởng:** `<domain_a.md>`, `<domain_b.md>` (Các domain khác không chạm vào).
- [ ] Cập nhật Wireframe ASCII và Bảng Field Dictionary cho màn hình `SCR-xx`.
- [ ] Cập nhật Sơ đồ Máy trạng thái (State Machine Diagram).
- [ ] Cập nhật Hợp đồng API chi tiết của Domain (`POST/PUT /api/v1/...`).
- [ ] Bổ sung Ma trận Tình huống Biên mới (`E-xx`).

### 3.3. Trục Kiến trúc Trung tâm (The Hub: `architecture/00_master_architecture.md`)
- *Có thay đổi DDL CSDL toàn cục không?* [ ] CÓ  [ ] KHÔNG
- *Nếu CÓ, các bảng bị ảnh hưởng:* `<tên_bảng_1>`, `<tên_bảng_2>`.
- *Mã ADR mới được lập:* `ADR-<số>: <Tiêu đề quyết định thay đổi>`.

### 3.4. Hợp đồng Dùng chung (`architecture/contracts/shared_registry.md`)
- [ ] Cập nhật DTO dùng chung: `<DTO_Name>`.
- [ ] Cập nhật UI Components chung: `<Component_Name>`.

---

## 4. Kế Hoạch Đồng Bộ Task Thi Công (`docs/tasks/`)

| Mã Task | Trạng Thái Hiện Tại | Hành Động Điều Chỉnh | Chi Tiết Thay Đổi |
|:---:|:---:|:---:|---|
| `TASK-02` | `NOT_STARTED` | Cập nhật Scope | Sửa đổi trực tiếp File Scope và Tiêu chí EARS trong `TASK-02-<slug>.md`. |
| `TASK-05` | `IMPLEMENTED` | Tạo Task Phụ lục Delta | Giữ nguyên task cũ, tạo thêm `TASK-05b-delta-<slug>.md` để sửa đổi code. |
| `TASK-07` | `NOT_STARTED` | Hủy bỏ (`CANCELLED`) | Đổi trạng thái trong `backlog.md`, ghi rõ lý do hủy theo CR này. |
| `TASK-NEW`| Mới | Tạo mới | Khởi tạo task mới `TASK-xx-<slug>.md` theo [template_task.md](../05_execution/template_task.md). |

---

## 5. Điều Chỉnh Dự Toán Công Sức & Tiến Độ (`02_wbs.md`)

| Vai Trò | Công Sức Ban Đầu (MD) | Công Sức Phát Sinh ($\Delta$ MD) | Tổng Công Sức Sau Điều Chỉnh (MD) | Ghi Chú |
|---|:---:|:---:|:---:|---|
| **Backend (BE)** | `<X1>` MD | `+<delta_BE>` MD | `<X2>` MD | Thêm API và cập nhật migration CSDL |
| **Frontend (FE)** | `<Y1>` MD | `+<delta_FE>` MD | `<Y2>` MD | Thêm component và sửa validation form |
| **QA / Testing** | `<Z1>` MD | `+<delta_QA>` MD | `<Z2>` MD | Viết thêm test case cho các tình huống biên mới |
| **TỔNG CỘNG** | **`<SUM_1>` MD** | **`+<DELTA_SUM>` MD** | **`<SUM_2>` MD** | **Dự kiến Milestone M<n> dời thêm: <K> ngày.** |

---

## 6. Chữ Ký Đồng Thuận (Sign-off)

- [ ] **Tech Lead**: Xác nhận giải pháp kỹ thuật khả thi, không phá vỡ tính toàn vẹn hệ thống.  
  *Ký tên / Ngày:* ________________________
- [ ] **Product Manager / Khách hàng**: Xác nhận phê duyệt phạm vi điều chỉnh và thời gian dời lịch WBS.  
  *Ký tên / Ngày:* ________________________

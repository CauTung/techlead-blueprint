# Quy Chuẩn 09: Tiếp Nhận & Lan Truyền Biến Động Yêu Cầu (Change Request & Scope Evolution)

Tài liệu này định nghĩa các quy chuẩn bắt buộc mà Tech Lead / AI phải tuân thủ khi **Khách hàng hoặc Product Manager cập nhật yêu cầu giữa chừng** (qua chat, email, hoặc gửi file tài liệu mới đè lên bản cũ).

---

## 1. TRIẾT LÝ CỐT LÕI (THE CORE PRINCIPLES)

1. **Luật Chống Xóa Trắng (The Zero-Wipeout Law)**:
   * Tuyệt đối **KHÔNG ĐƯỢC XÓA TRẮNG BẢN BLUEPRINT CŨ** để viết lại từ đầu khi khách gửi tài liệu mới.
   * Xóa làm lại sẽ phá hủy toàn bộ các quyết định kiến trúc nền tảng (ADR), mô hình dữ liệu (DDL) đã chuẩn hóa 3NF, và các task thi công đã thẩm định ARB.
   * Mọi biến động phải được xử lý theo phương pháp **Lan truyền Vi phẫu (Surgical Delta Propagation)**: Chỉ can thiệp đúng các phần bị thay đổi.

2. **Bảo Toàn Hợp Đồng Đã Chốt (Contract Preservation)**:
   * Các màn hình, luồng nghiệp vụ và bảng dữ liệu không bị yêu cầu mới tác động phải được giữ nguyên vẹn 100%.
   * Không để biến động cục bộ của một chức năng lan tràn gây vỡ hợp đồng của các chức năng độc lập khác.

3. **Truy Vết Bằng Chứng Lịch Sử Theo Mô Hình Hybrid (Current-State Spec + Before/After CR History)**:
   * **Tài liệu hiện hành (`01_spec.md`, `00_master_architecture.md`, `domains/*.md`) chỉ mô tả trạng thái hiện tại (Current State Only)**: Không để khối văn bản chết `[SUPERSEDED]` / `[DEPRECATED]` nằm lẫn trong spec/spoke để tránh AI Coding Agent đọc nhầm và code sai logic cũ.
   * **Code Comments = Current State Only**: Comment trong mã nguồn chỉ mô tả logic hiện hành và lý do kỹ thuật tại chỗ; ngày chốt, người quyết định, mã ticket và phương án bị loại bỏ lưu tại `ADR-NNNN` / `CR-xx`. Dev làm ticket hằng ngày chỉ bắt buộc cập nhật `.md` khi chạm gate tự động (vd `HORIZON-VENDOR-DELTA.md`) hoặc phát sinh `ADR Delta` / đổi hợp đồng.
   * **Lịch sử Before/After & Lý do thay đổi** được lưu đầy đủ tại `docs/change_requests/CR-xx-<slug>.md` (cho khách hàng/PM duyệt CR) và trong các hồ sơ quyết định kiến trúc `ADR-xxxx` (ADR cũ đổi trạng thái thành `SUPERSEDED`, lập ADR mới).
   * Không âm thầm sửa code hoặc sửa blueprint mà không lưu vết vào `CR-xx` và/hoặc `ADR`.

---

## 2. QUY TRÌNH 4 BƯỚC XỬ LÝ BIẾN ĐỘNG (THE 4-STEP DELTA PIPELINE)

```mermaid
flowchart TD
    Inbound["ĐẦU VÀO BIẾN ĐỘNG:<br/>- Tin nhắn Chat / Email<br/>- File mới (Spec_v2.docx, PDF)"] --> Step1["BƯỚC 1: Chuẩn hóa & Lưu vết Đầu vào<br/>- docs/change_requests/YYYY-MM-DD_inbound.md<br/>- Chạy markitdown nếu là docx/pdf"]
    
    Step1 --> Step2["BƯỚC 2: Bóc tách Semantic Diff<br/>- So sánh với 01_spec.md hiện tại<br/>- Phân loại: ADD / MOD / DEL / CONFLICT"]
    
    Step2 --> Gate{"Có [CONFLICT] hoặc<br/>Phình to Scope ngoài Budget?"}
    
    Gate -->|CÓ| Brake["DỰNG PHANH PHẠM VI (SCOPE BRAKE):<br/>Báo cáo PM & Khách hàng chốt ET/Phí trước"]
    Gate -->|KHÔNG| Step3["BƯỚC 3: Lan truyền Kiến trúc Phân tầng<br/>- Cập nhật 01_spec.md<br/>- Cập nhật Domain Spoke tương ứng<br/>- Cập nhật The Hub & Thêm ADR (nếu đổi DDL/Hạ tầng)"]
    
    Brake -->|Đã thống nhất phương án| Step3
    
    Step3 --> Step4["BƯỚC 4: Đồng bộ Task & WBS<br/>- Cập nhật backlog.md & Task file<br/>- Tạo TASK-delta nếu đang code dở<br/>- Tính toán lại Man-Days trong 02_wbs.md"]
```

---

### BƯỚC 1: CHUẨN HÓA & LƯU VẾT ĐẦU VÀO (INGESTION & NORMALIZATION)

1. **Nếu yêu cầu đến từ Chat / Email**:
   - Tạo file lưu trữ vết: `docs/change_requests/YYYY-MM-DD_<tieu_de_ngan>.md`.
   - Copy nguyên văn nội dung trao đổi, người yêu cầu, thời gian nhận yêu cầu.
2. **Nếu khách gửi file tài liệu mới (`.docx`, `.pdf`, `.xlsx`, `.pptx`)**:
   - Sử dụng lệnh `markitdown` để chuyển đổi tự động sang Markdown:
     ```bash
     markitdown "<duong_dan_file_moi>" > docs/change_requests/YYYY-MM-DD_raw_inbound.md
     ```
   - Tuyệt đối không xóa file spec cũ mà đặt tài liệu mới vào thư mục biến động để làm căn cứ đối soát.

---

### BƯỚC 2: BÓC TÁCH DELTA NGỮ NGHĨA (SEMANTIC DIFF EXTRACTION)

Tech Lead / AI tiến hành đối soát chéo từng mục giữa **Tài liệu mới** và **`01_spec.md` hiện tại**, lập bảng **Delta Matrix** theo 4 phân loại chuẩn:

| Mã | Phân Loại | Định Nghĩa | Hành Động Kỹ Thuật Bắt Buộc |
|:---:|---|---|---|
| **`[ADD]`** | **Thêm mới** | Chức năng mới, màn hình mới, role mới, hoặc trường dữ liệu mới. | Cấp mã mới bất biến: `F-mới`, `SCR-mới`/`<AREA>-NN`, `BR-mới`, `AC-mới`. Bổ sung vào WBS để tính thêm ET. |
| **`[MOD]`** | **Sửa đổi** | Thay đổi điều kiện nghiệp vụ, thay đổi trạng thái State Machine, hoặc logic xử lý API. | **Current State Only**: Viết lại hành vi hiện hành trong Spec/Spoke kèm link `[CR-xx]` / `[ADR-xxxx]`; bảng Before/After đầy đủ lưu trong `docs/change_requests/CR-xx.md`. |
| **`[DEL]`** | **Loại bỏ** | Khách quyết định bỏ chức năng, không cần tích hợp cổng X, hoặc dẹp bỏ màn hình. | Gỡ khỏi luồng thi công hiện hành trong Spec/Spoke; **giữ nguyên dòng ID trong Inventory với trạng thái `Retired`** (cấm tái sử dụng số) và ghi vết vào `CR-xx.md`. |
| **`[SUPERSEDED]`** | **Bị thay thế** | Phương án kỹ thuật hoặc quyết định kiến trúc bị thay thế bởi phương án mới. | **Áp dụng trên ADR & CR**: Giữ nguyên ADR cũ và đổi Status thành `SUPERSEDED` (trỏ sang ADR mới); giữ bản so sánh ở `CR-xx.md`. Spec/Spoke viết sạch theo phương án mới. |
| **`[CONFLICT]`**| **Xung đột** | Yêu cầu mới mâu thuẫn với hạ tầng đã dựng, vi phạm tính toàn vẹn CSDL, hoặc đá logic cũ. | **KÍCH HOẠT SCOPE BRAKE**: Dừng lại lập báo cáo cảnh báo rủi ro gửi PM / Khách trước khi sửa. |

#### Quy Chuẩn Chống Mất Trí Nhớ Dự Án Theo Mô Hình Hybrid (Hybrid Anti-Amnesia Protocol)
* **Mục đích**: Vừa triệt tiêu hội chứng "mất trí nhớ dự án" (Project Amnesia) cho con người/khách hàng duyệt CR, vừa giữ cho Spec/Spoke sạch sẽ để AI Coding Agent không code nhầm đoạn cũ.
* **Quy tắc phân tách 2 lớp**:
  - **Lớp 1 — Tài liệu Thực thi (`01_spec.md`, `00_master_architecture.md`, `domains/*.md`)**: Chỉ giữ **Current State Only** + đường dẫn tham chiếu (`theo CR-02 / ADR-0005`). Khi mục nào bị xóa, giữ lại ID ở bảng Inventory với trạng thái `Retired`.
  - **Lớp 2 — Hồ sơ Lịch sử & Ký duyệt (`docs/change_requests/CR-xx.md` & `docs/architecture/decisions/ADR-NNNN-<slug>.md`)**: Lưu trọn vẹn nội dung cũ (`Before`), nội dung mới (`After`), lý do loại bỏ phương án A, và chữ ký xác nhận. ADR cũ không bao giờ bị sửa nội dung — chỉ đổi Status sang `SUPERSEDED` và link sang ADR mới.

---

### BƯỚC 3: LAN TRUYỀN KIẾN TRÚC THEO MÔ HÌNH HUB-AND-SPOKE

Tùy vào phạm vi ảnh hưởng (Blast Radius), áp dụng quy tắc cập nhật vi phẫu theo 4 cấp độ:

1. **Cấp 1: Yêu cầu Nghiệp vụ (`01_spec.md`)**:
   - Cập nhật bảng Yêu cầu chức năng (`F-xx`), Quy tắc nghiệp vụ (`BR-xx`), và Screen Inventory.
   - Thêm/sửa tiêu chí nghiệm thu EARS (`AC-xx`).

2. **Cấp 2: Cánh Domain Spoke (`architecture/domains/<domain_slug>.md`)**:
   - Nếu thay đổi chỉ gói gọn trong 1 Domain (ví dụ: đổi giao diện form, thêm bước xác thực OTP, sửa trường dữ liệu nội bộ): **CHỈ SỬA SPOKE CỦA DOMAIN ĐÓ**.
   - Cập nhật Wireframe ASCII, Field Dictionary, 4 Trạng thái UI, API contracts của Domain.
   - **Các Domain Spoke khác được bảo toàn nguyên vẹn 100%.**

3. **Cấp 3: Trục Trung Tâm (The Hub: `architecture/00_master_architecture.md`) — CHỈ SỬA KHI CẦN**:
   - Chỉ cập nhật The Hub khi:
     - Thêm bảng CSDL mới hoặc thay đổi cấu trúc bảng dùng chung.
     - Thay đổi hạ tầng C4 Container hoặc tích hợp hệ thống bên thứ ba mới.
   - **BẮT BUỘC LẬP ADR MỚI**: Tạo một mã Architecture Decision Record mới 4 chữ số (ví dụ: `ADR-0004: Chuyển đổi <PROVIDER_A> sang <PROVIDER_B> theo CR ngày YYYY-MM-DD`), ghi rõ Bối cảnh, Phương án thay thế, và Đánh đổi kỹ thuật.

4. **Cấp 4: Hợp đồng Dùng chung (`architecture/contracts/shared_registry.md`)**:
   - Cập nhật DTO, Common Headers, hoặc Shared UI Component nếu biến động có tác động liên Domain.

---

### BƯỚC 4: ĐỒNG BỘ TASK THI CÔNG & KHỐI LƯỢNG CÔNG VIỆC (`docs/tasks/` & `02_wbs.md`)

Rà soát toàn bộ danh mục task trong `docs/tasks/backlog.md`:

1. **Đối với Task CHƯA BẮT ĐẦU (`NOT_STARTED`)**:
   - Sửa đổi trực tiếp Scope, File danh sách, và Tiêu chí EARS trong file task `<TASK_ID>-<slug>.md`.
2. **Đối với Task ĐANG THI CÔNG hoặc ĐÃ XONG (`IN_PROGRESS` / `IMPLEMENTED` / `VERIFIED`)**:
   - **Nghiêm cấm sửa đè làm hỏng lịch sử thi công đã được test.**
   - Tạo một task phụ lục chuyên biệt: `<TASK_ID>-delta-<slug>.md` (ví dụ: `TASK-05-delta-update-payment-flow.md`) chứa riêng phần diff cần sửa đổi.
3. **Đối với Task BỊ HỦY BỎ (`CANCELLED`)**:
   - Đổi trạng thái sang `CANCELLED` trong `backlog.md`, kèm ghi chú lý do hủy theo Change Request.
4. **Cân đối lại WBS & Thời gian (WBS Reconciliation)**:
   - Cập nhật `02_wbs.md`: Tính toán bổ sung Man-Days phát sinh (BE, FE, QA).
   - Xuất thông báo tóm tắt gửi PM / Khách hàng:
     > *"Biến động yêu cầu [CR-xx] làm phát sinh thêm: BE +X Man-Days, FE +Y Man-Days, QA +Z Man-Days. Dự kiến ngày hoàn thành Milestone M2 dời thêm N ngày làm việc."*

---

## 3. BIÊN BẢN MẪU GHI NHẬN BIẾN ĐỘNG (CHANGE REQUEST REPORT FORMAT)

Mọi biến động phải được kết xuất thành file `docs/change_requests/CR-<SỐ_THỨ_TỰ>-<SLUG>.md` theo mẫu chuẩn:

```markdown
# CHANGE REQUEST: [CR-01] <TÊN BIẾN ĐỘNG NGẮN GỌN>

- **Ngày tiếp nhận:** YYYY-MM-DD
- **Nguồn yêu cầu:** Email / Slack / Meeting / File mới: `<tên_file_hoặc_link>`
- **Người đưa yêu cầu:** <Tên khách hàng / PM>
- **Trạng thái:** DRAFT | APPROVED | REJECTED

## 1. Bảng Phân Tích Delta Ngữ Nghĩa (Semantic Diff Matrix)

| Mã | Phân Loại | Mô Tả Yêu Cầu Cũ | Mô Tả Yêu Cầu Mới | Rủi Ro & Đánh Đổi |
|:---:|:---:|---|---|---|
| D-01 | [ADD] | Chưa có phương thức thanh toán / tích hợp `<PROVIDER_B>`. | Bổ sung luồng tích hợp `<PROVIDER_B>`. | Cần đăng ký tài khoản doanh nghiệp `<PROVIDER_B>` (External lead time `<N>` ngày). |
| D-02 | [MOD] | Quy định cũ (`<OLD_THRESHOLD>`). | Quy định mới (`<NEW_THRESHOLD>`). | Thay đổi logic State Machine và điều kiện job tự động. |

## 2. Ma Trận Đánh Giá Tác Động Lan Truyền (Blast Radius Matrix)

- **01_spec.md**: Sửa quy tắc `BR-xx`, cập nhật tiêu chí `AC-xx`.
- **Domain Spoke (`architecture/domains/<domain_slug>.md`)**: Thêm UI State cho `<PROVIDER_B>` vào `SCR-xx`, thêm API `POST /api/v1/<domain>/<provider-b>`.
- **The Hub (`architecture/00_master_architecture.md`)**: Thêm cột `<provider_b_tx_id>` vào `<TARGET_TABLE>`, lập `ADR-0005`.
- **Task thi công (`docs/tasks/`)**:
  - `<TASK_ID>-api.md`: Cập nhật scope tích hợp SDK `<PROVIDER_B>`.
  - Tạo mới `<TASK_ID>-delta-webhook.md` (`<X>h`).
- **Phát sinh WBS**: BE +`<X>` MD, FE +`<Y>` MD, QA +`<Z>` MD. Tổng: +`<TOTAL>` Man-Days.
```

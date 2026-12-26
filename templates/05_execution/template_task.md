# Template: Task Specification — Full Variant (Technical Execution Pack)

File này là mẫu chuẩn **`FULL`** cho từng task tính năng/tương tác **`> 3h`** `<TASK_ID>-<task-slug>.md` trong `docs/tasks/`.
- Với task ngắn **`1h – 3h`** (config, app install, static page, onboarding): dùng [template_task_lite.md](./template_task_lite.md) để tránh bloat.
- Với task kiểm thử ghép cặp 1-1 (`QA > 0h`): dùng [template_qa_subtask.md](./template_qa_subtask.md).
Mọi task bắt buộc tuân thủ quy chuẩn tác chiến thực địa theo [07_field_execution_discrepancy_rules.md](../../rules/07_field_execution_discrepancy_rules.md).

```markdown
# <TASK_ID> · <TASK_TITLE>

**Task ID:** <TASK_ID>
**Variant:** FULL
**Complexity:** 1 - Trivial | 2 - Low | 3 - Medium | 4 - High | 5 - Very High
**Readiness:** READY | BLOCKED_BY_SPIKE | BLOCKED_BY_CLIENT (OI-xx) | BLOCKED_BY_TASK | DRAFT
**Execution:** NOT_STARTED | IN_PROGRESS | IMPLEMENTED | VERIFIED | DONE
**Start dependencies:** <COMMA_SEPARATED_OPEN_TASK_IDS_OR_NONE>
**Acceptance dependencies:** <COMMA_SEPARATED_OPEN_TASK_IDS_OR_NONE>
**Group:** <GROUP_LETTER> · <GROUP_NAME>
**Effort:** BE `<X>h`, FE `<Y>h`, QA `<Z>h` *(QA tách riêng ngoài Dev Cap; Bottom-Up = Core + Edge/4 UI States + Self-Verify; bắt buộc FE > 0h nếu Scope chạm .tsx/.jsx/.vue/.svelte/.html/.css/.liquid hoặc UI .js — trừ dòng gắn nhãn `[non-ui]` cho file thuần metadata/analytics/head-tag)*
**Baseline already built:** <NONE | SHORT_HASH / PR_REF — liệt kê phần đã merge cần khấu trừ khỏi ET>
**Slice-Waiver:** <OPTIONAL — bắt buộc nếu `FULL` gộp > 2 màn hình `3-Medium+` hoặc > 4 màn hình `1-Trivial/2-Low`>
**Assignee / Window:** <DEV_OWNER_OR_TBD> · `YYYY-MM-DD` → `YYYY-MM-DD`
**Screens:** <SCREEN_CODES_AND_ROUTES>
**Feature doc:** `<PATH_TO_FEATURE_DOC_OR_SPEC>`

## Goal

<Mô tả 1-2 câu súc tích về giá trị nghiệp vụ và kết quả kỹ thuật của task này từ góc nhìn người dùng và hệ thống.>

## Out of scope

- <Ranh giới loại trừ tường minh ngay từ đầu (vd: automation workflow ngoài BID, DNS/cutover do đối tác quản lý, dữ liệu lịch sử không migrate) — tránh gold-plating trước khi code.>

## Sources and current state

- **Yêu cầu nghiệp vụ**: [01_spec.md](../01_spec.md) (Chức năng `F-xx`, Quy tắc `BR-xx`)
- **Kiến trúc trung tâm (The Hub)**: [00_master_architecture.md](../architecture/00_master_architecture.md) (hoặc `03_blueprint.md` cho dự án Tier 1)
- **Đặc tả Domain chi tiết (The Spoke)**: [<domain_spoke>.md](../architecture/domains/<domain_spoke>.md) (Màn hình `SCR-xx`, State Machine, API contracts)
- **Hợp đồng & DTO dùng chung**: [shared_registry.md](../architecture/contracts/shared_registry.md) (DTOs, UI Components, Common Headers)
- **Thiết kế UI đã duyệt (Figma / Mockup / Prototype)**: `<LINK_THIẾT_KẾ_HOẶC_CHƯA_CÓ_DÙNG_OOTB>`
- **Hiện trạng mã nguồn & Insertion Guard Contract (nếu Brownfield)**:
  - *Verified Callers*: `<Danh sách 100% module/route/template đang gọi thành phần định sửa — lấy từ grep Pha 0>`
  - *Leakage Guard*: `<Điều kiện giới hạn phạm vi theo route/role/context + prefix/DOM ID duy nhất tránh rò rỉ sang modal/embed khác>`
  - *Legacy Coexistence*: `<Middleware, handler hoặc JS event listener cũ đang bám cùng route/selector và cách xử lý>`
- **Quyết định liên quan**: Liệt kê các mã ADR (`[VERIFIED]` / `[SPIKE_REQUIRED]`) và BR chi phối task này.

## Scope

| Action | Repository-relative path | Purpose |
| --- | --- | --- |
| Create | `<path_to_new_file>` | Tạo mới component / service / migration *(thêm `[non-ui]` nếu là file head-meta/analytics/ops của task BE `FE = 0h`)* |
| Modify | `<path_to_existing_file>` | Chỉnh sửa logic / cập nhật route / contract |
| Reuse  | `<path_to_shared_module>` | Tái sử dụng schema / utility hàm dùng chung |
| Remove | `<path_to_deprecated_file>` | Xóa bỏ code cũ / route template không dùng |

### Micro-DDL & Target Contract Snippets (Self-Contained Context)

> [!TIP]
> **Tối ưu Context Token & Chống Drift Hợp Đồng cho AI & Dev**: Trích xuất **NGUYÊN VĂN (verbatim — cấm tóm tắt bằng văn xuôi)** Schema DB/Metadata, tên biến **CSS Design Tokens / Hex**, và tên + payload **Custom Events / API Interfaces** liên quan trực tiếp đến task này từ The Hub / `shared_registry.md` / Spoke để Dev/AI code khớp 100% mà không phải đoán tên biến.

* **Target Data Schema (Trích xuất từ The Hub)**:
  - *Đối với Profile A (Full-stack Backend)*:
    ```sql
    -- DDL các bảng liên quan trực tiếp đến task này (Copy nguyên văn từ architecture/00_master_architecture.md)
    -- CREATE TABLE <TABLE_NAME> ( <COL_1> <TYPE>, ... );
    ```
  - *Đối với Profile B (Storefront / CMS)*:
    ```yaml
    # Custom Metadata / Structured Content trích xuất nguyên văn từ The Hub liên quan đến Module/Section này:
    - namespace_or_group: "<NAMESPACE_OR_GROUP>"
      key: "<FIELD_KEY>"
      type: "<FIELD_TYPE>"
      target: "<ENTITY_TARGET>"
    ```

* **Target API / Component Contract / Schema Settings (Trích xuất từ Spoke / Shared Registry)**:
  - *Đối với Profile A (Backend API / Component Props)*:
    ```typescript
    // Interface Request, Response, hoặc Component Props trích nguyên văn từ Spoke / Shared Registry
    // export interface <REQUEST_OR_PROPS_INTERFACE> { <field_1>: <type>; }
    ```
  - *Đối với Profile B (Block / Section Schema Settings)*:
    ```json
    {
      "name": "<BLOCK_OR_COMPONENT_NAME>",
      "settings": [
        { "type": "<CONTROL_TYPE>", "id": "<SETTING_ID>", "label": "<SETTING_LABEL>", "default": false }
      ],
      "blocks": [
        { "type": "<BLOCK_TYPE>", "name": "<BLOCK_LABEL>", "limit": 1 }
      ]
    }
    ```

## Dependencies and readiness

| Provider / gate | Start or acceptance | Needed capability and evidence | Current condition / resolution |
| --- | --- | --- | --- |
| `<TASK_ID_OR_GATE>` | Start | Schema DB hoặc API contract đã verified | Đã merge main hoặc mock contract sẵn sàng |
| `<EXTERNAL_GATE>` | Acceptance | Tài khoản bên thứ ba / Môi trường Sandbox | Đã có credentials trong môi trường Staging |

## Test data and preconditions

### 1. Dữ liệu tiên quyết (Preconditions)
- **Dữ liệu bắt buộc phải có để test**: `<Mô tả dữ liệu: ví dụ tài khoản user đã kích hoạt, sản phẩm mẫu có giá trị X...>`
- **Link kiểm thử / Môi trường**: `<URL màn hình hoặc API endpoint sandbox>`

### 2. Quy định vệ sinh dữ liệu kiểm thử của Dev (Data Hygiene Mandate)
- [ ] **BẮT BUỘC DỌN RÁC SAU KHI TEST XONG**: Toàn bộ dữ liệu do Dev tạo ra (tài khoản test, giao dịch test, tài nguyên test, dữ liệu mẫu) sau khi hoàn tất nghiệm thu **BẮT BUỘC PHẢI XÓA (Delete) hoặc chuyển về trạng thái `Draft` / `Inactive` / `Archived`**.
- [ ] Nghiêm cấm tuyệt đối để dữ liệu test bẩn (*"Test 123"*, *"asdfgh"*, hình ảnh linh tinh) hiển thị ra ngoài giao diện công khai của khách hàng.

### 3. Yêu cầu phía Khách hàng / Quản trị viên (Action Required from Client)
*(Nếu tính năng phụ thuộc vào dữ liệu thật mà chỉ khách hàng mới có quyền tạo trên Remote/Admin)*:
- **Hạng mục cần khách tạo/cấu hình**: `<Tên dữ liệu: Custom Metadata / CMS Config, cấu hình App/Plugin bên thứ 3, webhook URL, dữ liệu mẫu thực tế...>`
- **Đường dẫn trang Admin**: `<URL trực tiếp đến màn hình admin của khách>`
- **Mẫu dữ liệu hợp lệ (Input Specification)**: `<Cấu trúc JSON / Bảng giá trị mẫu đúng chuẩn>`
- **Lý do cần thiết**: `<Giải thích ngắn gọn tại sao hệ thống cần dữ liệu này để tính năng hoạt động>`

## Acceptance criteria

| Mã AC | Tiêu chí nghiệm thu (Chuẩn EARS — Task-Scoped ID) | Nguồn tham chiếu (Spec/BR/AC gốc) | Kiểm tra tương ứng |
| --- | --- | --- | --- |
| **<TASK_ID>-AC1** | WHEN `<điều kiện>` THE SYSTEM SHALL `<hành vi>` | `F-xx`, `BR-xx`, `AC-01` | V-01 |
| **<TASK_ID>-AC2** | WHEN `<điều kiện>` THE SYSTEM SHALL `<hành vi>` | `BR-xx`, `SCR-xx`, `AC-02` | V-02 |
| **<TASK_ID>-AC3** | WHEN `<điều kiện lỗi>` THE SYSTEM SHALL `<báo lỗi>` | Error Catalog | V-01, V-02 |

## Baseline common-sense guardrails (Chuẩn mực hiển nhiên)

> [!IMPORTANT]
> **Dù Blueprint không ghi chi tiết, Dev BẮT BUỘC phải tự giác tuân thủ các chuẩn mực cơ bản này**:
> 1. **Validation & An toàn dữ liệu**: Kiểm tra rỗng, đúng định dạng email/phone/ngày tháng, chặn số âm, escape ký tự chống XSS/SQLi.
> 2. **Giao diện đủ 4 trạng thái**: Có Loading skeleton, Empty state, Error state kèm nút Retry, và Success feedback. Disable nút submit khi đang gửi request để chống bấm đúp (double-click).
> 3. **Bảo mật cơ bản**: Tuyệt đối không hardcode bí mật (API key/password) trong code, không log dữ liệu nhạy cảm PII ra console.
> 4. **Xử lý mạng**: Bắt timeout và hiển thị thông báo lỗi thân thiện theo `<PROJECT_LOCALE>` khi mất kết nối mạng.
> *CẤM TUYỆT ĐỐI viện lý do "Blueprint không ghi nên tôi không làm".*

## Implementation steps

1. `<Bước 1: Chuẩn bị branch, đọc DTO/Schema shared, viết interface/contract>`
2. `<Bước 2: Triển khai logic cốt lõi / Component UI theo đúng Screen Spec và Edge Cases>`
3. `<Bước 3: Viết Unit / Integration test phủ các <TASK_ID>-AC1..n>`
4. `<Bước 4: Chạy toàn bộ quy trình kiểm chứng Verification V-01, V-02>`

## Verification

### V-01 (Typecheck, Lint, Build & Unit Tests)
**Working directory:** `.`
**Command:** `<CLI_COMMAND_ACCORDING_TO_TECH_STACK>` *(VD: `pnpm test`, `php artisan test`, `pytest`, `go test`)*
**Required:** yes
- **Success signal:** exit 0; toàn bộ test cases chạy xanh.

### V-02 (Browser Runtime & Component Inspection)
**Working directory:** `<APP_DIR>`
**Procedure:** 
- Khởi chạy server dev (`<DEV_SERVER_COMMAND>` theo tech stack của dự án). 
- Truy cập route `<ROUTE>` hoặc Preview URL.
- **Kiểm tra Viewport**: Mobile ($375\text{px} - 390\text{px}$), Tablet ($768\text{px}$ — bắt buộc khi có Drawer/Modal, Sticky Header, Multi-Column Grid hoặc Filter Bar đổi bố cục trung gian), và Desktop ($1440\text{px}$).
- **Kiểm tra Vùng chạm cảm ứng, Font Mobile & Accessibility (`QR-AX-01`)**: Đảm bảo nút bấm, icon CTA, option $\ge 44\text{px} \times 44\text{px}$; ô nhập liệu trên Mobile có `font-size >= 16px` để tránh iOS auto-zoom; kiểm tra điều hướng bàn phím (`Tab`/`Escape`), Focus Trap trong Modal/Drawer và độ tương phản WCAG 2.1 AA.
- **Clean Session Gate (Khi kiểm tra Live vs Preview/Staging)**: Nếu đối chiếu môi trường Live với Preview/Staging, bắt buộc xóa preview cookie / dùng context sạch và assert thông số runtime môi trường thật trước khi chụp ảnh.
- **Kiểm tra 4 UI States & Async Lock**: Loading skeleton khi fetch/chuyển trạng thái, Empty state, Error retry, và Success; các nút mutation/submit có khóa in-flight chống bấm đúp.
- **Kiểm tra Edge Cases giao diện**: Văn bản/tiêu đề dài 3+ dòng (chống vỡ grid/layout), bản ghi thiếu ảnh/asset (hiển thị placeholder SVG/fallback), và trạng thái hết tài nguyên / disabled.
- **DAG-Valid Constraint**: Chỉ kiểm chứng màn hình, section và API đã được tạo bởi task này hoặc các `Start dependencies` của nó (cấm test tích hợp vào màn hình của task làm sau).
- Chụp ảnh màn hình bằng chứng lưu vào thư mục `docs/tasks/evidence/<TASK_ID>/`.
**Required:** yes
- **Expected observations:** Đạt toàn bộ các quan sát của `<TASK_ID>-AC1` đến `<TASK_ID>-ACn`; không có console error hoặc document horizontal overflow (CLS = 0).

## Field operations & Exception log *(Optional — bỏ qua nếu đang dùng `process-task`)*

> Nếu dự án chạy sprint ticket qua skill `process-task`, **KHÔNG** lặp lại các log thực thi dưới đây trong `docs/tasks/`; toàn bộ blocker log, ADR drift, PR handover và comment bàn giao lưu tại `tasks/<TASK_ID>/evidence/changelog/`. Chỉ điền inline khi chạy trực tiếp từ `docs/tasks/`.

### 1. Blocker Escalation Log (Báo cáo điểm nghẽn bên thứ ba / Con người)
*(Điền khi bị block; đổi `Readiness` sang `BLOCKED_BY_TASK` / `BLOCKED_BY_CLIENT (OI-xx)` / `BLOCKED_BY_SPIKE`)*:
- **Blocker Source**: `[Chưa có / Đang bị block bởi: App bên thứ ba / Chờ quyền từ Khách / API sập]`
- **Bằng chứng kỹ thuật**: `<Dán log lỗi cURL, mã lỗi HTTP, hoặc link ảnh chụp màn hình>`
- **Hành động cần mở khóa**: `<Ai cần làm gì để unblock>`
- **Phương án làm song song**: `<Task/Module khác có thể triển khai trước trong lúc chờ>`

### 2. Pre-existing Defects & Scope Boundary (Lỗi cũ ngoại vi không do mình)
*(Điền khi phát hiện bug trên màn hình nhưng không phải do code mới của task gây ra)*:
- **Mô tả lỗi ngoại vi**: `<Lỗi gì, xảy ra ở đâu>`
- **Bằng chứng vô can (Baseline Proof)**: `<Log/Ảnh chứng minh lỗi đã tồn tại ở commit HEAD~1 hoặc trên Live>`
- **Khuyến nghị**: `<Báo PM/Tech Lead mở ticket riêng để bảo toàn Blast Radius của task>`

### 3. Blueprint Discrepancy & Drift Log (Báo lệch / Sai Blueprint)
*(Điền khi phát hiện Blueprint sai, không khả thi hoặc thiếu sót trong thực tế)*:
- **Mục Blueprint bị lệch**: `<Chương X trong 00_master_architecture.md hoặc domains/<domain_slug>.md (hoặc 03_blueprint.md)>`
- **Bằng chứng thực nghiệm**: `<Mã lỗi thật từ máy tính, API response thực tế, hoặc kết quả đo đạc>`
- **Đề xuất giải pháp khắc phục (ADR Delta)**: `<Phương án thay thế tối ưu hơn>`
- **Trạng thái đồng bộ**: `[PENDING REVIEW / APPROVED & SYNCED TO BLUEPRINT]`

## Completion and review

- [ ] Toàn bộ `<TASK_ID>-AC1` đến `<TASK_ID>-ACn` đã được verify bằng V-01 và V-02.
- [ ] Dữ liệu test của Dev đã được xóa hoặc đưa về `Draft`/`Archived`.
- [ ] Đã tách bạch lỗi cũ vào mục `Pre-existing Defects` (nếu có).
- [ ] Đã hoàn thành mục `Action Required from Client` (nếu có).
- [ ] Cập nhật trạng thái task trong `docs/tasks/backlog.md` từ `[ ]` sang `[x]`.

## Execution and handoff *(Optional — bỏ qua nếu đang dùng `process-task`)*

### Handoff log
- **Ngày hoàn thành**: `YYYY-MM-DD`
- **Người thực hiện**: `<DEV_OR_AI_AGENT>`
- **Commit hash & PR**: `<PR_LINK_OR_HASH>`
- **Kết quả nghiệm thu**: V-01 pass, V-02 pass.

### Mẫu Comment Bàn Giao cho QA / Khách hàng (Copy sẵn sàng)
```markdown
- **Task**: <TASK_ID> · <TASK_TITLE>
- **Trạng thái**: Hoàn thành, V-01 & V-02 đã kiểm chứng trên môi trường Staging.
- **Link kiểm thử / Dữ liệu mẫu**: <URL_TEST_HOẶC_SẢN_PHẨM_MẪU_THỎA_MÃN_PRECONDITIONS>
- **Vệ sinh dữ liệu**: Dữ liệu test nội bộ đã được dọn sạch / chuyển về Draft.
- **Action Required from Client** (nếu có):
  - Khách hàng cần cấu hình: <NỘI_DUNG_CẦN_CẤU_HÌNH>
  - Đường dẫn Admin: <ADMIN_URL>
- **Ghi chú lỗi ngoại vi (Pre-existing bugs)** (nếu có):
  - <MÔ_TẢ_LỖI_CŨ_ĐÃ_NOTE_ĐỂ_MỞ_TICKET_RIÊNG>
```

## Internal notes (Do not send to client)

- **Nguồn ET / Đối chiếu WBS:** `<Tham chiếu dòng WBS / BID + mọi điều chỉnh giờ nếu có>`
- **Lệch Blueprint vs BID / SOW (nếu có):** `<Ghi chú chênh lệch liên quan trực tiếp đến ticket này + người cần xác nhận>`
- **QA sub-ticket:** `<LINK_QA_SUBTASK_HOẶC_NONE (QA = 0h)>`
- **Tracker sync:** `<Đã set / chưa set: Time estimate, Time Budget, Complexity, ET-Internal/*, ET-External/*>`

## AI Execution Profile
- **Scope:** `<Task scope summary>`
- **Status:** Recommended
- **Preset:** `BUILD` | `CRITICAL` | `FAST` | `REVIEW`
- **Model Class:** General | Deep
- **Effort:** Medium | High
- **Verification:** Standard | Strict
```

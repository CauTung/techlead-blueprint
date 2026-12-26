# Phương Pháp Luận Tech Lead: Suy Luận, Phân Tích Bài Toán, Chia/ET Task & Rollout

Tài liệu bổ trợ **phi nền tảng (Domain-Agnostic & Tech-Stack Adaptive)** cho [SKILL.md](../SKILL.md). Áp dụng xuyên suốt từ Pha 0 đến Chặng 4 cho mọi loại hệ thống (Backend/API/SaaS, Web/Mobile SPA, hoặc Storefront/CMS). *(Các ràng buộc đặc thù theo từng stack cụ thể nằm riêng tại `adapters/`.)*

---

## 1. Suy Luận Logic Kỹ Thuật (Mechanism-First & Ripple Analysis)

### 1.1. Chuỗi Truy Vết Cơ Chế (`Mechanism-First Trace`)
Trước khi chốt bất kỳ thiết kế tương tác, luồng API, đồng bộ dữ liệu hay tích hợp bên thứ ba nào, bắt buộc truy vết đủ 4 mắt xích vật lý:
1. **`Trigger`**: Sự kiện thật kích hoạt luồng là gì? (`HTTP request`, `UI click/submit`, `mobile touch`, `cross-origin iframe`, `cron/scheduler`, `queue message`, `inbound webhook`) — phân biệt rõ khác biệt giữa Desktop vs Mobile Touch (không có hover/`pointerenter`), Sync vs Async.
2. **`Execution Boundary`**: Logic thực thi ở ranh giới nào? (Client Browser/App, Edge/CDN cache, Server API, DB Transaction, Background Worker, hay hệ thống bên thứ ba không thể can thiệp).
3. **`Live Data Available`**: Tại đúng thời điểm trigger chạy, ngữ cảnh/payload thực tế có chứa trường dữ liệu cần thiết không?
   - *Backend/API:* Transaction isolation có nhìn thấy dữ liệu chưa commit? Cache có bị stale khi read-after-write? Webhook có gửi đủ trường hay phải gọi ngược API lấy chi tiết?
   - *Frontend/Client:* API response động có trả đủ metadata/tags/quyền không hay chỉ có lúc SSR/initial load?
4. **`Side Effects & Consistency`**: Nếu luồng thành công một phần hoặc trả lỗi (`409`/`422`/`503`/timeout), các thành phần liên quan (DB tables, cache, queue, các bề mặt UI khác trên màn hình) có tự rollback và đồng bộ lại không?

### 1.2. Phân Tích Vùng Tối & Hiệu Ứng Lan Truyền (`Negative-Space / Ripple Analysis`)
Mỗi khi áp dụng một workaround hoặc thay đổi mô hình dữ liệu/module dùng chung (thêm trạng thái/loại thực thể mới, sửa shared component/service, đổi hành vi route/form), bắt buộc rà đủ 5 chiều lan truyền:
1. **Shared Callers & Consumers**: Toàn bộ module, endpoint, template, modal hoặc service khác đang gọi/phụ thuộc vào thành phần định sửa.
2. **Search, Filtering, Reporting & SEO**: Thay đổi dữ liệu có làm sai lệch bộ lọc tìm kiếm, báo cáo/đối soát kế toán, chỉ mục search, structured metadata, hay data feeds bên ngoài không?
3. **Alternate Entrypoints (Bypass Paths)**: Người dùng hoặc hệ thống khác có đường tắt đi vòng qua bước validate mới không? *(Ví dụ: API batch/import, quick-action trên danh sách, mobile app phiên bản cũ, express checkout / webhook tự động).*
4. **Notifications & Downstream Pipelines**: Email/SMS thông báo, hóa đơn/chứng từ, audit log, hoặc consumer bên thứ ba (ERP/CRM/Analytics) có bị in trùng, gửi nhầm hoặc nhận sai schema không?
5. **Shared Production Environment Impact**: Thay đổi cấu hình dùng chung (DB schema, feature flag, third-party SaaS settings, webhook URL, shared queue) có tác động ngay lên traffic Production trong lúc đang test Staging không?

### 1.3. Gắn Nhãn Độ Chắc Chắn Tri Thức (`Epistemic Tagging`)
Cấm trộn lẫn sự thật đã kiểm chứng với suy đoán. Mọi khẳng định kỹ thuật cốt lõi trong Spec/ADR/Blueprint phải gắn đúng 1 trong 3 nhãn:
- **`[VERIFIED]`**: Đã kiểm chứng trực tiếp bằng đọc code/grep repo, chạy probe/script, hoặc test trên môi trường thật (kèm đường dẫn, dòng code hoặc raw output).
- **`[SPIKE_REQUIRED]`**: Chạm giới hạn nền tảng, payment gateway, giao thức đối tác hoặc hiệu năng chưa có bằng chứng thực nghiệm $\rightarrow$ **Cấm đánh dấu `ADR` là `ACCEPTED`**, bắt buộc tách thành Task `SPIKE-01` P0.
- **`[ASSUMED]`**: Chỉ được phép dùng cho **Business Policy tạm thời (`Provisional`)** đã đăng ký `OI-NN` — **TUYỆT ĐỐI CẤM dùng cho giới hạn kỹ thuật nền tảng hoặc hành vi codebase hiện hữu**.

### 1.4. Phản Biện Đảo Ngược Trong ARB (`Inversion Red-Teaming`)
Thay vì tick checklist hình thức *"tài liệu đủ mục chưa"*, cả Lead BA và Principal SA bắt buộc trả lời:
> *"Nếu đội Dev code đúng nguyên văn bản thiết kế này vào thứ Hai, **3 chỗ đầu tiên sẽ sập logic, rò rỉ dữ liệu/scope, hoặc chặn luồng chính trên Production là chỗ nào?**"*
- Mọi giả định chạm giới hạn cứng nền tảng (**Platform Impossibility**), giả định lõi chưa kiểm chứng (`[SPIKE_REQUIRED]`), hoặc mâu thuẫn chéo giữa các tài liệu **BẮT BUỘC nhận `BLOCKER / REJECTED`** — cấm hạ cấp thành `WARNING` để thông qua.
- **Cold-Start Subagent Enforcement**: Cổng ARB ưu tiên chạy qua **2 subagent độc lập khởi tạo sạch (cold-start)** — 1 Principal SA đọc trực tiếp live repo/codebase và 1 Lead BA/QA đọc trực tiếp raw source (brief/Confluence export/WBS) — thay vì tự chấm bài trong cùng cửa sổ ngữ cảnh vừa viết (chống *confirmation bias*).

---

## 2. Phân Tích Bài Toán (Brownfield AS-IS, Risk Triage & Single Source)

### 2.1. Pha 0: Brownfield Blast-Radius Grep Audit (`AS-IS -> TO-BE`)
Khi mở rộng hoặc sửa hệ thống đang chạy (Brownfield / In-Place Rebuild), **cấm thiết kế trên tờ giấy trắng**. Trước khi chọn điểm chèn code, bắt buộc chạy đủ 4 bước kiểm tra thực tế:
1. **Callers & Dependents Audit**: Grep toàn repo tìm **100% nơi gọi** tới shared service, DB table, API route, hoặc UI component/template định sửa. Nếu thành phần được tái sử dụng ở nhiều ngữ cảnh (ví dụ: trang chính + modal + trang quản trị, hoặc Web + Mobile API) $\rightarrow$ bắt buộc thiết kế `Insertion Guard Contract` chống rò rỉ hành vi và tránh xung đột định danh.
2. **Legacy Behavior & Interceptor Check**: Kiểm tra toàn bộ middleware, DB triggers, cron jobs, hoặc event listeners cũ (`click`, `submit`, `change`, global interceptors) đang bám vào cùng route/table/selector để biết rõ luồng hiện tại chạy sync hay async và cái nào sẽ xung đột với code mới.
3. **Quantitative Data / Schema Audit**: Đọc trực tiếp migrations/schema thật hoặc chạy script thống kê dữ liệu mẫu (phân bố cột `NULL`, dữ liệu mồ côi, biến thể/option thực tế, kích thước bảng) — cấm giả định dữ liệu cũ là sạch hoặc đồng nhất.
4. **CI/CD, Git Hooks, Lint Baselines & Secret Hygiene Audit**: Kiểm tra cấu hình CI/CD (`.github/workflows/`, `.gitlab-ci.yml`, deploy scripts) tìm secret hardcoded, bộ test hiện có và quy trình release; đồng thời bắt buộc quét **`.husky/`, `scripts/githooks/`** (regex commit message / định dạng ID tracker đối tác, author email domain, filename prefix linter) và **`*baseline*.json`** đóng băng theo chuỗi/số dòng trước khi lập WBS. Khi hệ thống quản lý task nội bộ khác tracker đối tác, lập bảng **Internal ↔ Partner Tracker ID Mapping** trong `shared_registry.md`.

### 2.2. Phân Tầng Rủi Ro Ngay Chặng 1 (`Risk-First Feasibility Triage`)
- **Tầng Đỏ (Existential / Platform-Gated)**: Nếu sai sẽ làm sập kiến trúc cốt lõi *(vd: giới hạn cổng thanh toán/đa tiền tệ, API đối tác chưa test thực tế, migration bảng lớn có nguy cơ lock Production, xung đột cấu hình live với bên thứ ba)* $\rightarrow$ bắt buộc tách thành **Task `SPIKE-01` (P0)** hoàn tất trước khi chốt ADR và trước khi mở khóa các task phụ thuộc.
- **Tầng Vàng (External / Access-Dependent)**: Phụ thuộc quyền truy cập, credentials, sandbox, hoặc phê duyệt đối tác $\rightarrow$ thiết kế Mock Contract + theo dõi trên WBS Track 2 (`OI-NN` = `WITH CLIENT`).
- **Tầng Xanh (Local Logic / UI)**: Đủ dữ kiện kỹ thuật & hợp đồng nội bộ $\rightarrow$ đi thẳng vào thiết kế chi tiết.

### 2.3. Trị Split-Brain Khi Có Tài Liệu Bàn Giao Khách Hàng (Chặng 5)
- **Tier 1 (`< 20 MD`)**: Khóa 1 thư mục chuẩn duy nhất: `docs/01_spec.md`, `docs/clarification_matrix.md`, `docs/03_blueprint.md`, `docs/arb_critique.md`, `docs/consistency_audit.md`, `docs/tasks/`. Nếu cần xuất PDF từ `docs/blueprint/`, chỉ trích xuất/render chứ không duy trì 2 bộ spec độc lập khác câu chữ.
- **Tier 2–3 (`>= 20 MD`)**: Chọn rõ **Single Authoring Source** cho đặc tả màn hình/module; mọi file khác chỉ trích dẫn bằng ID/link, và sổ `Open Items` chỉ có 1 nguồn chân lý duy nhất tại `docs/tracking/open_items.md`.

---

## 3. Chia Task & Ước Lượng ET Chuẩn (Vertical Slicing & Bottom-Up)

### 3.1. Cấm "Reverse-Fitting" (Nén Scope Cho Vừa Dev Budget Cap)
1. **Ước lượng Bottom-Up trước, so trần Dev Cap cấu hình theo dự án sau**: Tỷ lệ trần phân bổ (`<DEV_CAP_PCT>%`) **được cấu hình riêng cho từng dự án** tại `project.json` (`budget.devCapPct`) hoặc cờ `--max-cap-pct` (mặc định gợi ý `80%` khi cần chừa quỹ UAT/bugfix trong cùng gói Dev; có thể đặt `85%–100%` nếu ngân sách fix bug tách riêng hoặc giảm xuống `70%–75%` với Brownfield rủi ro cao). Không tự cắt giờ hoặc nhồi nhiều màn hình/service vào 1 task chỉ để tổng giờ khớp ngân sách hợp đồng.
2. **Scope-vs-Budget Trade-off Gate**: Nếu tổng giờ Bottom-Up vượt trần `<DEV_CAP_PCT>%` đã cấu hình của dự án, dừng lại trình 3 phương án tường minh cho Project Lead/PM:
   - *(A)* Đẩy tính năng ưu tiên thấp (`P2`) sang Phase sau;
   - *(B)* Giảm tùy biến về cấu hình mặc định nền tảng (`OOTB Settings`);
   - *(C)* Cập nhật `budget.devCapPct` trong `project.json` hoặc xin duyệt **Budget Waiver** bằng văn bản (ghi rõ lý do và truyền `--cap-waiver-reason` nếu vượt trần đang cấu hình trong `project.json` khi chạy [verify_backlog.py](../scripts/verify_backlog.py)).
3. **Tách Build Cap vs Fixed 100% Delivery Buckets & Đối Soát Ngân Sách 3 Cột**:
   - Các task build tuân theo trần phân bổ của dự án (vd khuyến nghị TB `~70%` / tối đa `80%` dev, `~90%` test để PM giữ quỹ `20–30%` backup); các bucket bàn giao cố định (**UAT & Handover**) giữ nguyên **100%** (không cắt theo build cap).
   - Luôn đối soát ngân sách theo **3 cột tách biệt**: `Canonical BID` | `Current Tracker` | `Post-Baseline Rec.`, tách rõ khoản trừ **PR/Baseline credit** với khoản hạ về **Cap** để không trừ trùng. Với file BID Excel nhiều sheet, luôn cộng tổng từ **sheet WBS gốc** thay vì tin mù tab Summary (tránh lỗi lệch dòng công thức).

### 3.2. Luật Trọng Lượng, Nhóm P0 & Công Thức ET 3 Thành Phần
- **Vertical Slice Cap (Phân biệt theo độ phức tạp — tránh cắt vụn quá mức)**:
  - **Màn hình phức tạp / tương tác (`3 - Medium` → `5 - Very High`)**: tối đa **`2` màn hình/luồng độc lập** mỗi task.
  - **Trang tĩnh / OOTB nội dung đơn giản (`1 - Trivial` / `2 - Low`)**: được phép gộp tối đa **`4` trang** trong 1 task để tránh tạo quá nhiều PR nhỏ; nếu **`>= 5` trang** bắt buộc khai `**Slice-Waiver:** <lý do>`.
- **Baseline Already Built Check (Chống tính trùng giờ)**: Trước khi chốt `BE/FE` hours ở Chặng 4, bắt buộc kiểm tra `git log` và các file đã có trên nhánh tích hợp; ghi rõ vào `**Baseline already built:**` để khấu trừ phần scaffold/snippet/template đã dựng sẵn từ PR trước.
- **Nhóm Task P0 Bắt Buộc**: Luôn tính riêng task P0 cho **(1) `SPIKE` (nếu có Tầng Đỏ)** và **(2) Foundation + CI/DX Guardrails** (lint, type-check, guard script, env validation, README/branch rules) để không bị lọt thành ticket phát sinh.
- **Công thức ET 3 thành phần**:
  `Task Effort = Core Implementation + Edge Cases & 4 UI States (responsive, empty/error/rollback) + Self-Verification (V-01/V-02)`
- **Kỷ luật phân bổ `BE / FE`**: Task nào tạo/sửa file giao diện hoặc JS trình duyệt (`.tsx`, `.vue`, `.svelte`, `.html`, `.liquid`, `.css`, client `.js`) **BẮT BUỘC có `FE > 0`**. Chỉ task thuần backend/migration/worker/infra mới được ghi `FE = 0h`.

### 3.3. Luật Readiness, Task-Scoped AC & DAG-Valid `V-02`
- **Readiness thật**: Cấm gắn `READY` cho task còn phụ thuộc `OI-NN` (`WITH CLIENT` chưa chốt) hoặc chưa qua `SPIKE`. Phải ghi rõ `BLOCKED_BY_CLIENT (OI-xx)` hoặc `BLOCKED_BY_SPIKE`.
- **Task-Scoped AC IDs**: Dùng mã riêng theo task (`<TASK_ID>-AC1`, `<TASK_ID>-AC2`...) và trỏ cột *Trace* về Spec ID (`F-01`, `BR-02`, `AC-01` toàn cục) — cấm tái sử dụng `AC-01` cục bộ gây đụng ID toàn cục.
- **DAG-Valid `V-02`**: Kịch bản `V-02` của Task `X` chỉ được kiểm chứng màn hình/API đã tồn tại ở `X` và `Start dependencies` của `X`. Kiểm thử tích hợp với màn hình của Task `Y` làm sau phải đặt ở `V-02` của Task `Y`.
- **Wave 0 Hard Merge Gate (Chống xung đột khi chạy song song)**: Các task `P0` Foundation (Design Tokens, Shared Event Bus, Base Schema/Locale namespace, Vendor Delta/Shared Ledger hooks) **bắt buộc phải merge xong vào nhánh tích hợp trước khi mở khóa các feature tasks chạy song song ở Wave 1**. Tránh tình trạng 2 nhánh song song tự chế tên token/event riêng hoặc đụng conflict trên cùng file cấu hình dùng chung (`settings_schema.json`, `locales/*.json`, `shared_registry`, vendor ledger).
- **Shared-File Append Discipline**: Với mọi file dùng chung bắt buộc có nhiều task cùng ghi (config schema, locale JSON, route registry, vendor delta ledger), chia rạch ròi theo namespace/block của từng task hoặc gom đăng ký nền ở Wave 0 để tránh merge conflict dây chuyền.

### 3.4. Baseline Anchor Ranges (Mốc Tham Chiếu ET Khởi Điểm — Không Thay Thế Worklog Thật)
*(Dùng để kiểm tra độ hợp lý của ước lượng Bottom-Up; luôn ưu tiên hiệu chỉnh lại khi dự án có dữ liệu actual worklog thực tế.)*

| Profile | Độ phức tạp Task (`<= 2` màn hình/luồng độc lập) | Khung giờ tham chiếu (Dev-only) | Ghi chú cấu thành (`Core + Edge/4 States + V-01/V-02`) |
|---|---|---:|---|
| **Profile A** | Đơn giản (CRUD chuẩn, 1 migration + seed, 1 API endpoint đơn) | `4h – 6h` | `2.5–4h` build + `1–1.5h` test/V-01 + `0.5h` edge cases |
| **Profile A** | Trung bình (1 domain state machine, 1–2 màn hình có form + 4 states) | `8h – 12h` | `5–8h` build + `2–2.5h` integration/V-01 + `1–1.5h` 4 states/V-02 |
| **Profile A** | Phức tạp (Distributed lock đa tầng, webhook HMAC + DLQ, checkout/payment flow) | `12h – 16h` | Nếu `> 16h`: bắt buộc tách thành 2 vertical slices |
| **Profile B** | Đơn giản (1 static section/layout hoặc cấu hình dữ liệu/metadata CMS) | `3h – 4h` | `1.5–2.5h` code/config + `1–1.5h` Mobile `375px` & V-02 |
| **Profile B** | Trung bình (1 interactive section: Navigation, Filter/Search Grid, Interactive Card) | `5h – 7h` | `3–4.5h` UI/CSS/JS + `1–1.5h` edge cases + `1h` V-02 `1440px/375px` |
| **Profile B** | Phức tạp (Dynamic Drawer/Modal đa trạng thái, customizer phức tạp + state sync) | `8h – 10h` | Nếu `> 10h` hoặc `>= 3` trang độc lập: bắt buộc tách task riêng |
| **P0 Setup** | `SPIKE-01` (nền tảng/gateway) hoặc CI/DX Guardrails & Repo Bootstrap | `3h – 6h` | Tách thành task riêng ở đầu `P0`, không nhồi ẩn vào task khác |
| **LITE / Config** | Onboarding (`1h/người`), cài app, form config, schema metadata nhỏ (`Variant: LITE`) | `1h – 3h` | Dùng `template_task_lite.md`; không ép floor `3h–4h` của task `FULL` |

### 3.5. AI-Discount Boundary (`>= 15%` Fallback Rule), Partner Blueprint Mode & Tracker Readiness
- **Nguyên tắc Fallback tối thiểu `15%` & Ranh giới giảm giờ bằng AI**:
  - **Mặc định an toàn:** Mọi dự toán có AI hỗ trợ **tự động giữ fallback tối thiểu `15%` trên mỗi task** (tức mức phân bổ tối đa `<= 85%` giờ gốc, giữ `>= 15%` làm buffer dự phòng lỗi nền tảng/trình duyệt/chỉnh sửa nhỏ).
  - **Bảng ranh giới giảm giờ theo bản chất công việc:**
    | Nhóm công việc | Mức giảm AI hợp lý | Lý do thực tế |
    |---|:---:|---|
    | Code thuần, script parse/seed, boilerplate UI, OOTB config lặp | **`-20%` → `-30%`** *(vẫn giữ fallback `>= 15%`)* | AI sinh mã & test khung nhanh gấp `2–3x`. |
    | Tương tác phức tạp, đa thị trường, Responsive 4 breakpoints | **`-15%` (sàn fallback)** | AI code nhanh nhưng vẫn tốn giờ debug logic & pixel. |
    | Làm sạch dữ liệu bẩn, QA hàng trăm URLs/PDFs, tùy biến CSS/JS quanh 3rd-party widget, consent mode / cross-domain, thiết bị thật | **Không cắt quá `-15%`** *(ưu tiên giữ `0%`–`-15%` reserve hiển thị)* | Nút thắt là dữ liệu thiếu/bẩn, widget ngoài tầm kiểm soát và QA thực địa — AI không thay thế được. |
- **Chọn đúng biến thể task (`FULL` vs `LITE` vs `QA`)**:
  - `FULL` (`template_task.md`): tính năng/tương tác `> 3h`, cần Micro-DDL, 4 UI states và verification sâu. Khi dự án chạy ticket qua `process-task`, bỏ trống/lược bỏ các block log thực thi inline để tránh trùng vai với `tasks/<ID>/evidence/changelog/`.
  - `LITE` (`template_task_lite.md`): task cấu hình/tĩnh/onboarding `1h – 3h`, cắt bỏ boilerplate không liên quan (SQLi/double-click/Micro-DDL).
  - `QA` (`template_qa_subtask.md`): tạo **1-1 QA sub-ticket** cho mọi Dev task có `QA > 0h` (ma trận browser/device `100%` máy chính / `~30%` máy phụ, lịch nối tiếp sau Dev). Task thuần config `QA = 0h` không tạo sub-ticket.
- **Tách rạch ròi Client-Facing vs Internal**: Mọi task có `## Out of scope` ngay đầu (chặn gold-plating trước khi code), `**Complexity:**` (`1 - Trivial` → `5 - Very High`) để PM cân tải, và khối `## Internal notes (Do not send to client)` ở cuối (nguồn ET/WBS, cảnh báo lệch Blueprint ↔ BID/SOW, trạng thái đồng bộ tracker).
- **Partner Blueprint Mode (Không sinh thừa tài liệu, nhưng bắt buộc Implementation-Ready)**: Khi đối tác đã bàn giao sẵn Blueprint (vd export Confluence/Notion), **bỏ qua** việc viết lại `docs/blueprint/` và `00_executive_summary.md`. Chạy checklist đối soát 5 chiều [template_partner_blueprint_audit.md](../templates/04_review/template_partner_blueprint_audit.md), lập sổ xung đột đa nguồn [template_scope_conflicts.md](../templates/04_review/template_scope_conflicts.md) (`CF-NN`) + bảng đối soát 3 cột [template_tracker_scope_map.md](../templates/05_execution/template_tracker_scope_map.md), **bắt buộc sinh đủ 4 file lock kỹ thuật** (`arb_review_report.md`, `VENDOR-DELTA.md`, `shared_registry.md`, `quality_requirements.md`) cùng **spec chi tiết theo từng ticket** (`tasks/specs/<ID>.md` theo [template_partner_ticket_spec.md](../templates/05_execution/template_partner_ticket_spec.md)) và kiểm chứng tự động qua `verify_backlog.py --partner-map <docs_or_tasks/_blueprint>/tasks/tracker_scope_map.md --check-all`.
- **In-Repo Local Blueprint Workspace (Lưu Ngay Trong Root Project, Không Đẩy Lên Git)**: Khi không muốn đẩy hồ sơ phân tích/Blueprint/ET/ARB nội bộ lên Git từ xa (repo đối tác bị khóa, giới hạn dung lượng, CI/hooks chặt hoặc chính sách bảo mật nội bộ), **KHÔNG tách thành 2 project rời rạc hay dùng symlink ngoài repo**. Khởi tạo trực tiếp bên trong root project tại `tasks/_blueprint/` qua [bootstrap_local_blueprint.py](../scripts/bootstrap_local_blueprint.py) và khóa cục bộ bằng `.git/info/exclude` (kiểm chứng `git status --porcelain` rỗng, **tuyệt đối không sửa `.gitignore`**; không `git add -f tasks/_blueprint`). Khi cần gửi nội bộ cho PM/Dev/QA, đóng gói bản phát hành đánh version (`.zip` + `.pdf`) trực tiếp từ `tasks/_blueprint/`.
- **Living-Blueprint Reconcile (Chống trôi tài liệu giữa Sprint & trước Cutover)**: Mỗi khi đóng một `OI-*` / `CF-*`, đổi giải pháp bên thứ ba, đổi tên file khi code hoặc cập nhật `ADR`, chạy lại `verify_backlog.py --check-all --repo-root <repo>` để đảm bảo Hub, Spokes, `open_items.md`, `backlog.md`/`tracker_scope_map.md` và mã nguồn khớp 100% trước UAT/Cutover.
- **Tracker Sync Parity**: Khi đẩy task lên ClickUp/Jira/Teamwork, bắt buộc set cả **field có cấu trúc** (`Time estimate`, `Complexity`, `ET-*` fields, `Assignee`, `Start..Due`) — không chỉ dán số `Planned` bằng text trong description. Nếu một dòng WBS bị `close`/hủy sớm, phải ghi comment lý do ngay trên ticket.

---

## 4. Chiến Lược Triển Khai An Toàn (Production Rollout & Brownfield Safety)

### 4.1. Mẫu Triển Khai 3 Pha Cho Tài Nguyên Dùng Chung Production (`Shared Dependency Rollout`)
Áp dụng bắt buộc khi thay đổi chạm vào tài nguyên không thể tách riêng hoàn toàn giữa Staging và Production (DB bảng sống, third-party SaaS settings, outbound webhooks, payment gateway, email templates, shared queues):
1. **Pha 1 — Dark-Launch / Shadow Mode (An toàn Staging & Backward-Compatible)**:
   - Backend/DB: Áp dụng **Expand & Contract** (chỉ thêm cột/bảng mới, dual-write hoặc giữ API cũ tương thích ngược) và bọc tính năng mới sau **Feature Flag**.
   - Frontend/SaaS: Dùng preview flag / config guard để phát triển và verify `V-02` trên Staging **mà không làm hỏng cấu hình hay trải nghiệm Live đang chạy**.
2. **Pha 2 — Atomic Cutover Runbook**:
   - Đóng gói checklist thứ tự thao tác cụ thể theo từng bước (bật flag / switch traffic / tắt tích hợp cũ / chạy smoke test Production trong `< 5 phút`).
3. **Pha 3 — Instant Rollback (`< 5 phút`, `RPO = 0`)**:
   - Ghi rõ bước hoàn tác cho cả mã nguồn lẫn cấu hình ngoại vi (feature flag, app config, routing) nếu smoke test thất bại.
- **Cấm tuyệt đối** mọi thao tác phá hủy trên môi trường Production dùng chung để test (tắt cổng thanh toán thật, chạy DDL khóa bảng/xóa cột trực tiếp, sửa template thông báo live không có guard, hoặc tạo/xóa dữ liệu khách thật).

### 4.2. Hợp Đồng Điểm Chèn Brownfield (`Insertion Guard Contract`)
Mọi task chỉnh sửa vào module/file dùng chung có sẵn bắt buộc khai báo đủ 3 dòng trong `Sources and current state` / `Scope`:
1. **Verified Callers**: Danh sách 100% callers/consumers đã grep ở Pha 0.
2. **Leakage Guard**: Điều kiện giới hạn phạm vi (flag theo ngữ cảnh/route/role, namespace/DOM ID duy nhất) để không rò rỉ hiệu ứng sang các caller ngoài scope.
3. **Legacy Coexistence Plan**: Cách vô hiệu hóa, thay thế hoặc đồng bộ với middleware/handler/listener cũ đang chạy song song để tránh double-execution hoặc xung đột trạng thái.

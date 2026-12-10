# Template: Biên Bản Kiểm Tra Tính Nhất Quán Toàn Tài Liệu (`Cross-Document Consistency Audit` — Bước ANALYZE)

> **VAI TRÒ TRONG QUY TRÌNH (BƯỚC 6 — ANALYZE)**:
> * Bắt buộc thực thi tại **cuối Chặng 4**, ngay sau khi đã sinh xong `docs/tasks/backlog.md` và các file task `docs/tasks/<TASK_ID>-<slug>.md`, **TRƯỚC KHI bàn giao cho Dev/AI thi công hoặc xuất Client PDF (Chặng 5)**.
> * **Mục tiêu kép**:
>   1. Chạy cổng kiểm tra tự động [scripts/verify_backlog.py](../../scripts/verify_backlog.py) `--profile <A|B|C> --check-all` *(tự đọc `budget.devHours`/`budget.devCapPct` từ `project.json`, hoặc truyền `--dev-budget <H> --max-cap-pct <CAP_PCT>`, mặc định `80%` nếu chưa cấu hình)* để kiểm toán học giờ công, trần Dev Cap theo dự án, `FE > 0h` cho task UI, `Readiness`, link ảnh, đồng bộ `OI-NN` 2 chiều, truy vết `F-xx`/`BR-xx`/`SCR-xx`, khớp Hub SQL DDL và JS Namespace methods.
>   2. Chạy **Soát Chéo Ngữ Nghĩa 4 Chiều (4-Way Semantic Consistency Audit)** để bảo đảm 100% tên bảng/cột DDL, tên field JSON / Metadata / Custom Field, JS method, enum, endpoint API, rule `BR-xx`, và Task-Scoped AC khớp tuyệt đối giữa **Spec ↔ Hub ↔ Spokes ↔ Tasks**.

---

# Cross-Document Consistency Audit Report — `<TÊN_DỰ_ÁN>`

*Thời điểm kiểm tra:* `<YYYY-MM-DD HH:mm>`  
*Phạm vi tài liệu đã soát:* `01_spec.md`, `02_wbs.md`, `clarification_matrix.md`, `architecture/00_master_architecture.md`, `architecture/contracts/shared_registry.md`, `architecture/domains/*.md`, `architecture/quality_requirements.md` *(hoặc `03_blueprint.md` với Tier 1)*, `docs/tracking/open_items.md`, `docs/tracking/design_flags.md`, `docs/tracking/risk_register.md`, `docs/tasks/backlog.md`, `docs/tasks/*.md`

---

## 1. BẰNG CHỨNG CỔNG TỰ ĐỘNG ([scripts/verify_backlog.py](../../scripts/verify_backlog.py))

```bash
python3 <SKILL>/scripts/verify_backlog.py --backlog docs/tasks/backlog.md --profile <A|B|C> --dev-budget <H> --max-cap-pct <CAP_PCT> --check-all
# (Có thể bỏ --dev-budget / --max-cap-pct nếu đã khai báo budget.devHours / budget.devCapPct trong project.json)
```

*(Gồm `--check-hygiene`, `--check-sync`, và `--check-consistency`. Cấm hạ chuẩn hoặc chấp nhận kết quả `0 spec ID(s)` / `0 OI-NN item(s)` như là PASS.)*

* **Kết quả thô (Raw Output):** `<Dán nguyên văn output PASSED/FAILED — cấm tự tóm tắt "passed" không có bằng chứng>`
* **Trạng thái cổng máy:** `[ PASSED / FAILED ]`

---

## 2. MA TRẬN SOÁT CHÉO NGỮ NGHĨA 4 CHIỀU (4-WAY SEMANTIC AUDIT)

*(AI tự đọc đối chiếu chéo các tài liệu thực tế đã sinh ra theo từng trục dưới đây. Nếu phát hiện bất kỳ sai lệch nào dù nhỏ — ví dụ tên cột `snake_case` trong DDL khác `camelCase` không qua mapper hoặc thiếu enum trong task — bắt buộc ghi vào Mục 3.)*

### Trục 1: `01_spec.md` ↔ `domains/*.md` & `00_master_architecture.md` (Truy vết Nghiệp vụ & Phạm vi)
* [ ] **100% Chức năng (`F-xx`), Business Rules (`BR-xx`), và Màn hình (`SCR-xx`)** đang active (không phải `Retired`) trong `01_spec.md` đều có nơi đặc tả tương ứng trong Hub hoặc Spoke.
* [ ] **Zero Drift Scope**: Không có màn hình, endpoint, hay rule "tự chế" xuất hiện trong `domains/*.md` hoặc `docs/tasks/` mà không có nguồn gốc trong `01_spec.md` / `Thiết kế UI đã duyệt` / `CR-xx`.
* [ ] **One Home Per Fact**: Quy tắc nghiệp vụ (`BR-*`), NFR (`QR-*`), và câu hỏi mở (`OI-NN`) được giữ đúng 1 nguồn gốc duy nhất; các file khác chỉ trích dẫn bằng ID.

### Trục 2: `00_master_architecture.md` (DDL Hub) ↔ `shared_registry.md` & `domains/*.md` (API / DTO / State Machine)
* [ ] **Khớp 100% Tên bảng, Tên cột, Kiểu dữ liệu & Ràng buộc**: Mọi trường dữ liệu xuất hiện trong Request/Response JSON, DTO (`shared_registry.md`), và Field Dictionary (`domains/*.md`) đều ánh xạ rõ ràng về đúng cột DDL / Custom Metadata trong `00_master_architecture.md` (hoặc có quy tắc mapping tường minh).
* [ ] **Khớp 100% Enum & State Machine**: Toàn bộ giá trị `status` / `enum` trong State Machine của `domains/*.md` khớp từng ký tự với `CHECK (...)` / `ENUM` trong DDL Hub và mã trạng thái trong API contracts.
* [ ] **Khớp Mã lỗi RFC 7807**: Mọi mã lỗi (`409`, `422`, `429`, `503`...) nêu trong luồng API của `domains/*.md` đều tồn tại thống nhất trong `error_catalog` / `shared_registry.md`.

### Trục 3: Hub & Spokes ↔ `docs/tasks/*.md` (Độ khớp Thi công & Chia Task)
* [ ] **Micro-DDL / Custom Metadata & JS API khớp Hub/Spoke 100%**: Tên bảng/cột SQL, Metadata keys, và tên method JS (`Namespace.method()`) trong task khớp nguyên văn với Hub/Spoke/Shared Registry.
* [ ] **API Endpoint & Payload khớp Spoke 100%**: Method, URI, HTTP Headers (`Idempotency-Key`, `X-Correlation-ID`), Request/Response fields, tên file UI/module (`.tsx`/`.vue`/`.svelte`/`.html`/`.css`/`.js`/template theo stack) trong task khớp với `domains/*.md` / `03_blueprint.md`.
* [ ] **Task-Scoped AC, Readiness & DAG-Valid `V-02`**: Task dùng mã `Txx-ACn` (không đụng `AC-01..n` toàn cục), không gắn `READY` khi còn `OI-NN` blocking hoặc chưa qua `SPIKE`, `FE > 0h` nếu chạm file UI, và `V-02` không assert màn hình của task làm sau.

### Trục 4: `02_wbs.md` ↔ `docs/tasks/backlog.md` & `docs/tracking/*` (Kế hoạch & Đồng bộ)
* [ ] **Dependency Graph & Budget Cap hợp lệ**: Thứ tự phụ thuộc trong `backlog.md` không vòng lặp; không nén > 2 màn hình độc lập vào 1 task để ép trần Dev Cap đã cấu hình theo dự án (nếu vượt trần phải có Budget Waiver chính thức).
* [ ] **Đồng bộ 2 chiều `OI-NN` & `Gate 1`**: Trạng thái `OI-NN` khớp 100% giữa `clarification_matrix.md`, `01_spec.md`, `tracking/open_items.md`, `00_master_architecture.md`/`03_blueprint.md` và `*open-items*.md` (không có ID thừa hoặc `Provisional`/`GIGO BRAKE ACTIVE` bị quên gỡ).
* [ ] **Zero Split-Brain & Client Blueprint (nếu chạy Chặng 5)**: `docs/blueprint/*.md` không mâu thuẫn chính sách nghiệp vụ với `domains/*.md`; không rò rỉ giờ công nội bộ / path local; ảnh `images/*.png` tồn tại đủ.

---

## 3. NHẬT KÝ SAI LỆCH PHÁT HIỆN (`SEMANTIC DRIFT & MISMATCH LOG`)

*(Liệt kê toàn bộ điểm lệch giữa các file được phát hiện ở Mục 2 và trạng thái khắc phục trước khi đóng Gate ANALYZE.)*

| Mã | Trục | File A (Nguồn chuẩn) | File B (Bị lệch) | Mô tả sai lệch cụ thể | Mức độ | Trạng thái |
|:---:|:---:|---|---|---|:---:|:---:|
| `AN-01` | `<Trục 2>` | `00_master_architecture.md` | `domains/<domain_slug>.md` | `<Mô tả lệch tên cột/field giữa Hub và Spoke>` | `HIGH` | `[OPEN / FIXED]` |
| `AN-02` | `<Trục 3>` | `domains/<domain_slug>.md` | `<TASK_ID>-<slug>.md` | `<Mô tả lệch header/contract giữa Spoke và Task>` | `CRITICAL` | `[OPEN / FIXED]` |

---

## 4. KẾT LUẬN CỔNG ANALYZE (FINAL CONSISTENCY VERDICT)

* **Tổng hợp sai lệch còn mở:** `CRITICAL = <N_CRIT>`, `HIGH = <N_HIGH>`, `LOW = <N_LOW>`
* **Điều kiện thông qua:** [verify_backlog.py](../../scripts/verify_backlog.py) `== PASSED` **VÀ** `CRITICAL == 0 && HIGH == 0`.
* **QUYẾT ĐỊNH:** **`[ PASSED — SẴN SÀNG BÀN GIAO CHO DEV/AI ]`** / **`[ FAILED — PHẢI ĐỒNG BỘ LẠI CÁC FILE BỊ LỆCH TRƯỚC KHI BÀN GIAO ]`**

# Technical Backlog (Dev-Only, `<DEV_CAP_PCT>%` Cap) — `<PROJECT_NAME>`

*Source scope:* [01_spec.md](../01_spec.md) · [02_wbs.md](../02_wbs.md) · [00_master_architecture.md](../architecture/00_master_architecture.md) *(hoặc `03_blueprint.md` với Tier 1)*  
*Chính sách phân bổ:* Tách riêng QA & PM; tổng phân bổ Feature Tasks (`<TASK_PREFIX>-01` → `<TASK_PREFIX>-n`) tối đa **`<DEV_CAP_PCT>%`** ngân sách Dev hợp đồng (cấu hình theo dự án tại `project.json` → `budget.devCapPct` hoặc `--max-cap-pct`; mặc định gợi ý `80%`, giữ **`<RESERVE_MIN_PCT>%`** dự phòng UAT/Bugfix/Cutover nếu không tách riêng quỹ fix bug).  
*Kích thước chuẩn:* Profile A `4h–16h`/task · Profile B `3h–10h`/task · Profile C `3h–16h`/task.

> Đọc kỹ task file `docs/tasks/<TASK_ID>-<slug>.md` và chỉ nạp đúng Domain Spoke liên quan trước khi code.
> **Wave 0 Hard Merge Gate:** Toàn bộ task nhóm `P0` Foundation (Design Tokens, Shared Event Bus, Base Schema/Locale hooks) **bắt buộc merge xong vào nhánh tích hợp trước khi mở khóa chạy song song các task Wave 1**, nhằm tránh lệch tên token/event và merge conflict trên các file dùng chung.
> **Onboarding & QA Sub-tickets:** Tính riêng task **Onboarding** (`LITE`, ~`1h/thành viên` đọc Brief/Blueprint/Figma đầu dự án nếu cần) ngoài Feature Dev Cap. Mọi task có `QA > 0h` tạo **1 QA sub-ticket 1-1** theo [template_qa_subtask.md](./template_qa_subtask.md); task thuần config (`QA = 0h`) không tạo sub-ticket riêng.
> **Tracker Sync Hygiene:** Khi đồng bộ sang ClickUp/Jira/Teamwork, giữ tách biệt khối `Internal notes (Do not send to client)` khỏi mô tả nghiệp vụ và **set đầy đủ các trường số liệu** (`Time estimate`, `Complexity`, `ET-*` fields) thay vì chỉ ghi text trong description.

---

## 1. BẢNG QUY ƯỚC TRẠNG THÁI & NGÂN SÁCH DEV-ONLY

* **Readiness**: `READY` (đủ contract, code được ngay) · `BLOCKED_BY_SPIKE` (chờ `SPIKE-01` Tầng Đỏ pass) · `BLOCKED_BY_CLIENT (OI-xx)` (chờ chốt `OI-xx` `WITH CLIENT`) · `BLOCKED_BY_TASK` (chờ task trước) · `DRAFT`.
* **Execution**: `[ ]` (`NOT_STARTED`) · `[~]` (`IN_PROGRESS` / `IMPLEMENTED`) · `[x]` (`VERIFIED V-01 + V-02` & PR Ready/Merged) · `[x] superseded` · `[x] cancelled`.

| Hạng mục ngân sách (Đối chiếu `02_wbs.md` / `project-et`) | BE (h) | FE (h) | Tổng (h) | Tỷ trọng Dev Cap |
|---|---:|---:|---:|:---:|
| **Tổng ngân sách Dev hợp đồng (`--dev-budget`)** | **`<DEV_BE_H>h`** | **`<DEV_FE_H>h`** | **`<DEV_TOTAL_H>h`** | `100.0%` |
| **Phân bổ Feature Tasks (`<FIRST_TASK>` → `<LAST_TASK>`)** | **`<ALLOC_BE_H>h`** | **`<ALLOC_FE_H>h`** | **`<ALLOC_TOTAL_H>h`** | **`<ALLOC_PCT>%`** *(≤ `<DEV_CAP_PCT>%`)* |
| **Quỹ dự phòng Dev (UAT Fix, QA Bugfix, Polish, Cutover)** | **`<RESERVE_BE_H>h`** | **`<RESERVE_FE_H>h`** | **`<RESERVE_TOTAL_H>h`** | **`<RESERVE_PCT>%`** *(≥ `<RESERVE_MIN_PCT>%`)* |
| **QA & PM (Tách riêng ngoài Dev Cap)** | — | — | `<QA_H>h QA + <PM_H>h PM` | — |

---

## 2. TIẾN ĐỘ THEO NHÓM (GROUP PROGRESS)

| Nhóm chức năng (Group) | Số lượng Tasks | Effort (`BE / FE`) | Trạng thái hiện tại |
| --- | :---: | :---: | --- |
| **P0 · Spike & Foundation (`CI/DX`, Infra)** | `<N_P0>` | `<P0_BE>h / <P0_FE>h` | `<DONE_P0> / <N_P0> done` |
| **A · `<GROUP_A_NAME>`** | `<N_A>` | `<A_BE>h / <A_FE>h` | `<DONE_A> / <N_A> done` |
| **B · `<GROUP_B_NAME>`** | `<N_B>` | `<B_BE>h / <B_FE>h` | `<DONE_B> / <N_B> done` |
| **C · `<GROUP_C_NAME>`** | `<N_C>` | `<C_BE>h / <C_FE>h` | `<DONE_C> / <N_C> done` |
| **TỔNG CỘNG** | **`<TOTAL_TASKS>`** | **`<ALLOC_BE_H>h / <ALLOC_FE_H>h` (`<ALLOC_TOTAL_H>h`)** | **`<TOTAL_DONE> / <TOTAL_TASKS> done`** |

---

## 3. SƠ ĐỒ PHỤ THUỘC THỰC THI (DEPENDENCY GRAPH)

```mermaid
flowchart LR
    subgraph GroupP0["P0: Spike & Foundation"]
        T01["<TASK_ID_01>: <SPIKE_OR_FOUNDATION> (<BE>h / <FE>h)"]
        T02["<TASK_ID_02>: <CI_DX_FOUNDATION> (<BE>h / <FE>h)"]
    end

    subgraph GroupA["Group A: <GROUP_A_NAME>"]
        T02 --> T03["<TASK_ID_03>: <CORE_MODULE_1> (<BE>h / <FE>h)"]
        T01 & T03 --> T04["<TASK_ID_04>: <CORE_MODULE_2> (<BE>h / <FE>h)"]
    end

    subgraph GroupB["Group B: <GROUP_B_NAME>"]
        T02 --> T05["<TASK_ID_05>: <UI_SHELL> (<BE>h / <FE>h)"]
        T04 & T05 --> T06["<TASK_ID_06>: <FEATURE_SCREEN> (<BE>h / <FE>h)"]
    end

    subgraph GroupC["Group C: <GROUP_C_NAME>"]
        T04 & T06 --> T07["<TASK_ID_07>: <INTEGRATION_CUTOVER> (<BE>h / <FE>h)"]
    end
```

---

## 4. BẢNG TỔNG HỢP CHI TIẾT CÁC TASK (MASTER TASK INVENTORY)

*(Cú pháp tương thích [scripts/verify_backlog.py](../../scripts/verify_backlog.py) `--check-all`: header-aware parser đọc tự động theo tên cột — giữ Mã task `` **`ID`** ``, Effort `` `Xh / Yh` ``, cột QA tùy chọn `` `Zh` ``, cột Complexity `` `1 - Trivial`..`5 - Very High` ``, cột cuối link `[ID](./ID-slug.md)`. Chọn [template_task_lite.md](./template_task_lite.md) cho task `LITE` `1h–3h`, [template_task.md](./template_task.md) cho task `FULL` `> 3h`, và [template_qa_subtask.md](./template_qa_subtask.md) cho từng cặp QA sub-ticket.)*

| Mã Task | Tiêu đề Task | Nhóm | Màn hình (`SCR-*`) | Complexity | Effort (`BE / FE`) | QA | Phụ thuộc (`Start`) | Readiness | Status | File Chi Tiết |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`<TASK_ID_01>`** | `<P0 Spike nếu có Tầng Đỏ [SPIKE_REQUIRED]>` | P0 | `—` | `3 - Medium` | `<BE_H>h / <FE_H>h` | `0h` | `None` | `READY` | `[ ]` | [<TASK_ID_01>](./<TASK_ID_01>-<slug>.md) |
| **`<TASK_ID_02>`** | `<P0 Foundation: Repo, Lint, CI/DX Guardrails>` | P0 | `—` | `2 - Low` | `<BE_H>h / <FE_H>h` | `0h` | `None` | `READY` | `[ ]` | [<TASK_ID_02>](./<TASK_ID_02>-<slug>.md) |
| **`<TASK_ID_03>`** | `<Core Domain / Schema / API Slice>` | A | `<SCR_LIST>` | `3 - Medium` | `<BE_H>h / <FE_H>h` | `1h` | `<TASK_ID_02>` | `READY` | `[ ]` | [<TASK_ID_03>](./<TASK_ID_03>-<slug>.md) |
| **`<TASK_ID_04>`** | `<Feature / Integration Slice phụ thuộc Spike>` | A | `<SCR_LIST>` | `3 - Medium` | `<BE_H>h / <FE_H>h` | `2h` | `<TASK_ID_01>`, `<TASK_ID_03>` | `BLOCKED_BY_SPIKE` | `[ ]` | [<TASK_ID_04>](./<TASK_ID_04>-<slug>.md) |
| **`<TASK_ID_05>`** | `<UI Shell / Design System / Tokens>` | B | `<SCR_LIST>` | `3 - Medium` | `<BE_H>h / <FE_H>h` | `1.5h` | `<TASK_ID_02>` | `READY` | `[ ]` | [<TASK_ID_05>](./<TASK_ID_05>-<slug>.md) |
| **`<TASK_ID_06>`** | `<Screen / Flow Slice phụ thuộc Open Item>` | B | `<SCR_LIST>` | `2 - Low` | `<BE_H>h / <FE_H>h` | `1h` | `<TASK_ID_04>`, `<TASK_ID_05>` | `BLOCKED_BY_CLIENT (OI-xx)` | `[ ]` | [<TASK_ID_06>](./<TASK_ID_06>-<slug>.md) |
| **`<TASK_ID_07>`** | `<Cutover, SEO Parity & 3-Phase Rollback>` | C | `<SCR_LIST>` | `3 - Medium` | `<BE_H>h / <FE_H>h` | `2h` | `<TASK_ID_04>`, `<TASK_ID_06>` | `BLOCKED_BY_TASK` | `[ ]` | [<TASK_ID_07>](./<TASK_ID_07>-<slug>.md) |

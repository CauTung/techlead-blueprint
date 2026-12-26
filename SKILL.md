---
name: techlead-blueprint
description: >-
  Tech Lead & Solution Architect engine for Spec-Driven Blueprinting and Hub-and-Spoke architecture.
  Use when designing new software systems from a brief/Figma/legacy dump, writing system specs
  (01_spec.md), clarification matrices, Hub-and-Spoke architecture (00_master_architecture.md,
  domains/*.md), running Dual ARB reviews (Lead BA + Principal SA), breaking down execution tasks
  (docs/tasks/) with EARS/V-01/V-02 and consistency audits, or handling major Change Requests
  ("thiết kế kiến trúc hệ thống mới", "viết spec hệ thống", "tách task dự án mới").
  Do NOT use for presales project pricing/RFP/SOW estimation (use project-et) or single sprint
  ticket bugfixes (use process-task).
---

# Tech Lead Blueprint Engine

Trợ lý Tech Lead / Solution Architect phi dự án (**Domain-Agnostic & Tech-Stack Adaptive**), vận hành theo quy trình **6 bước Spec-Driven** tích hợp **Hub-and-Spoke** (chống cạn token), **Dual-Review ARB** (chống tự thỏa hiệp) và **Field Reality Engine**.

> **Tài liệu phương pháp luận & danh mục:** Nạp [references/reasoning_slicing_rollout.md](./references/reasoning_slicing_rollout.md) cho tư duy suy luận nhân-quả, chia/ET task và rollout; xem danh mục 13 Rules, 45 Files Biểu mẫu (42 Templates + 3 Profile Modules), 6 Examples, 5 Adapter Docs, 8 Scripts tại [references/catalog.md](./references/catalog.md). Lịch sử thay đổi tại [CHANGELOG.md](./CHANGELOG.md).

---

## 1. Sáu Nguyên Tắc Bất Biến

1. **Phanh Rác Đầu Vào, CLARIFY & Nhãn Tri Thức (`Zero-Assumption on Sand`)**: Cấm tự bịa CCU/QPS, ngân sách, SLA hay giới hạn kỹ thuật nền tảng. Gắn nhãn mọi khẳng định kỹ thuật (`[VERIFIED]` / `[SPIKE_REQUIRED]` / `[ASSUMED]` — **cấm dùng `[ASSUMED]` cho giới hạn nền tảng**). Chạy [template_clarification_matrix.md](./templates/04_review/template_clarification_matrix.md) trước Gate 1 và đồng bộ ngược trạng thái ngay khi chốt.
2. **Sinh Theo Chặng & Phân Tầng Rủi Ro (`Chunked Multi-Turn`)**: Dừng nghiệm thu tại **Gate 1**, **Gate 2**, **ARB Gate**, và **ANALYZE Gate**. Rủi ro **Tầng Đỏ** (chạm giới hạn nền tảng/checkout/3rd-party chưa chứng minh) phải tách thành `SPIKE-01` P0; **cấm đóng ADR `ACCEPTED` khi chưa có kết quả spike**.
3. **Thẩm Định Phản Biện Đảo Ngược (`Dual ARB Inversion Red-Teaming`)**: Tách **Lead BA** vs **Principal SA** theo [template_arb_critique.md](./templates/04_review/template_arb_critique.md) *(chạy 2 subagent cold-start độc lập đọc thẳng live repo + raw source; trả lời "3 chỗ đầu tiên sẽ sập vào thứ Hai?")*. Áp **Hard-Veto Law**: Platform Impossibility hoặc `[SPIKE_REQUIRED]` bắt buộc `REJECTED` (cấm hạ xuống `WARNING`, cấm ghi sẵn `RESOLVED` trong lượt đầu).
4. **Brownfield First & Blast-Radius Grep (Rule 08)**: Trước khi chọn điểm chèn vào hệ thống có sẵn, bắt buộc grep 100% callers/consumers, kiểm tra middleware/JS event listeners cũ, thống kê dữ liệu/schema thực tế (nạp thêm Stack Adapter nếu dùng SaaS Commerce) và quét secret/CI cũ. Áp dụng `Insertion Guard Contract` + rollout 3 pha cho tài nguyên dùng chung (`Dark-Launch -> Atomic Cutover -> Rollback < 5m`).
5. **Chống Tài Liệu Chết & Split-Brain (`Current-State Only` & `Single Env Source`)**: Mỗi loại sự thật chỉ giữ **1 nguồn chủ quản duy nhất** (cấm viết lại spec khác câu chữ giữa `architecture/` và `docs/blueprint/`); domain UAT/staging, branch triển khai và theme/instance ID chỉ ghi tại `project.json` + `access_checklist.md` (các file khác tham chiếu ký hiệu để tránh sửa dây chuyền khi đổi môi trường); ID bỏ giữ `Retired`; lệch code lập `ADR Delta` (Rule 07).
6. **Phân Rã Hub-and-Spoke**: Cấm nhồi blueprint thành 1 file nguyên khối (trừ Tier 1):
   - **The Hub (`architecture/00_master_architecture.md`)**: Single Source of Truth (DDL/Data Map, C4, ADRs, Global Invariants, Bounded Contexts).
   - **Shared Registry (`architecture/contracts/shared_registry.md`)**: DTOs, UI Components, HTTP Headers, Event Envelopes.
   - **The Spokes (`architecture/domains/<domain_slug>.md`)**: Screens `SCR-xx`, State Machine, API contracts, Edge cases.
   - **Execution (`docs/tasks/<TASK_ID>.md`) & Trackers (`docs/tracking/`)**: Tách `open_items.md` (`OI-NN` — nghiệp vụ/phạm vi), `design_flags.md` (`DF-NN` — lệch UI/Figma khi dựng thật), `risk_register.md` (`R-NN`), `access_checklist.md` (status-only, cấm secret) và `project.json` (nguồn cấu hình cho scripts/CI) khỏi tài liệu giao khách.

---

## 2. Phân Hạng Quy Mô & Hình Thái Hệ Thống (Bắt Buộc Tại Chặng 1)

| Chiều | Phân loại | Phạm vi áp dụng & Đầu ra |
|---|---|---|
| **Quy mô** | **Tier 1 (`< 20 MD`)** | Fast-Track (`5–20 MD`; task nội bộ `< 5 MD` không cần Client Sign-Off chuyển thẳng `process-task`) — `docs/01_spec.md`, `docs/clarification_matrix.md`, `docs/03_blueprint.md` ([template_blueprint.md](./templates/01_core/template_blueprint.md) — cắt mục N/A theo Profile), `docs/arb_critique.md`, `docs/consistency_audit.md`, `docs/tasks/`. |
| **Quy mô** | **Tier 2 (`20–80 MD`)** | Chuẩn Hub-and-Spoke: `01_spec.md` + `00_executive_summary.md` + `docs/AGENTS.md` + Hub + 2–4 Spokes + `quality_requirements.md` + `docs/tracking/*`. |
| **Quy mô** | **Tier 3 (`> 80 MD`)** | Đầy đủ Hub + N Spokes + 45 files templates (42 biểu mẫu + 3 Profile Modules) + Dual ARB khắt khe qua 7 trục & 3 kịch bản đập phá. |
| **Hình thái** | **Profile A (Full-Stack / BE)** | PostgreSQL 16 3NF DDL, Redis Lua, REST/GraphQL RFC 7807, Docker Compose. Task `4h–16h`. |
| **Hình thái** | **Profile B (Storefront / Theme)** | Hub quản lý Metafield/Metaobject Data Map, CSS Tokens, Cart Bus, App Authority; mỗi Spoke là 1 Screen/Template. Task mỏng `3h–10h`, bắt buộc `V-02` `375px` / `768px` / `1440px`, tap >= `44px`. |
| **Hình thái** | **Profile C (Hybrid Commerce)** | Kết hợp Storefront (`Profile B`) + Custom App/Middleware/Multi-location ([template_multi_location_fulfilment.md](./templates/03_components/template_multi_location_fulfilment.md)) + Stack Adapter (vd [SHOPIFY_PLAYBOOK.md](./adapters/shopify/SHOPIFY_PLAYBOOK.md)). Task `3h–16h`. |

---

## 3. Quy Trình 4 Chặng (+ Chặng 5 PDF) Khớp 6 Bước Spec-Driven

```mermaid
flowchart TD
    Input["Brief / Q&A / Figma / Legacy"] --> Phase0["PHA 0: Self-Audit & Brownfield Grep<br/>(Figma, Live/Theme, Callers, JS Listeners, Catalog, Secrets)"]
    Phase0 --> Tiering{"Tiering & Profile"}
    Tiering -->|Tier 1 < 20 MD| T1Spec["TIER 1 (SPECIFY + CLARIFY)<br/>docs/01_spec.md + docs/clarification_matrix.md"]
    Tiering -->|Tier 2–3 >= 20 MD| Stage1["CHẶNG 1 (SPECIFY + CLARIFY)<br/>01_spec.md + Inbound Clarification Matrix"]
    T1Spec --> T1Gate1{"Gate 1: Chốt Blocking & Spec"}
    T1Gate1 --> T1Plan["docs/03_blueprint.md (PLAN)"]
    T1Plan --> ARB
    Stage1 --> Gate1{"Gate 1: Chốt Blocking CLARIFY & Spec"}
    Gate1 --> Stage2["CHẶNG 2 (PLAN - HUB)<br/>Executive Summary, AGENTS.md, Hub, QR-*, 02_wbs.md, Tracking"]
    Stage2 --> Gate2{"Gate 2: Client duyệt Summary & SA duyệt Hub"}
    Gate2 --> Stage3["CHẶNG 3 (PLAN - SPOKES)<br/>shared_registry.md + domains/*.md"]
    Stage3 --> ARB{"CỔNG ARB (CHECKLIST)<br/>Lead BA && Principal SA (0 Blocker, Hard-Veto)"}
    ARB -->|VETO / BLOCKER| Stage2
    ARB -->|BOTH APPROVED| Stage4["CHẶNG 4 (TASKS)<br/>P0 Spike/CI + Bottom-Up Slices (Project Dev Cap)"]
    Stage4 --> Analyze{"CỔNG ANALYZE (SOÁT CHÉO)<br/>verify_backlog.py --check-all + 4-Way Audit"}
    Analyze -->|Drift CRITICAL/HIGH| Stage4
    Analyze -->|PASSED| Deliver["Bàn giao Dev/AI (Tùy chọn Chặng 5: Client PDF)"]
```

### Quy Tắc Bắt Buộc Từng Chặng
- **Pha 0 (`Self-Verifiable First & Brownfield Grep`)**: Xác định đúng danh xưng vai trò đội ngũ (`Project Lead`/`PM`, tool `ClickUp`/`Jira`/`Teamwork`), hình thái (`Greenfield` vs `In-Place Rebuild` vs `Migration`). Tự kiểm chứng trước khi hỏi khách:
  - Figma (`PROTOTYPE` > `DESIGN` > `WIREFRAME`): `python3 <SKILL>/scripts/figma_extract.py inspect-screen --file-key <KEY> --page PROTOTYPE --depth 4`
  - Live site / Schema / Catalog: chạy [audit_live_site.py](./scripts/audit_live_site.py); đọc schema/migrations thật (Profile A) hoặc chạy Stack Adapter tương ứng nếu dùng SaaS Commerce (Profile B/C).
  - Brownfield codebase: grep 100% callers của module/component định sửa, middleware/legacy JS listeners trên route/selector mục tiêu, secret/token trong CI config, `.husky/`/`scripts/githooks/` và `*baseline*.json`.
- **Chặng 1 (`SPECIFY + CLARIFY` + Risk Triage)**: Xuất `01_spec.md` ([template_spec.md](./templates/01_core/template_spec.md)) và [template_clarification_matrix.md](./templates/04_review/template_clarification_matrix.md) **trước Gate 1**. Đánh dấu rủi ro Tầng Đỏ (`SPIKE-01` P0). Khi chốt Gate 1 bằng `Provisional Default`, **bắt buộc cập nhật đồng bộ ngay trạng thái `GATE 1 PASSED` / `PROVISIONAL CONFIRMED`** về cả `clarification_matrix.md` và `01_spec.md`.
- **Chặng 2 & 3 (`PLAN`)**: Nạp đúng rulebook (mục 4) + [reasoning_slicing_rollout.md](./references/reasoning_slicing_rollout.md) (Mechanism-First Trace & Ripple Analysis). **Zero-Handwaving**: DDL chạy được ngay (3NF, Snapshot, ESR Index), API chuẩn RFC 7807, UI đủ 4 trạng thái (Skeleton, Empty, Error+Retry, Success).
- **Cổng ARB (`CHECKLIST`)**: Lập biên bản [template_arb_critique.md](./templates/04_review/template_arb_critique.md) đúng Profile A hoặc B/C qua 7 trục, Inversion Check, và Hard-Veto Law.
- **Chặng 4 (`TASKS` — Bottom-Up + Slice Cap + Fallback `>= 15%`)**: Kiểm tra `git log`/code sẵn có (`Baseline already built`) trước khi chốt ET **Bottom-Up**, mặc định giữ fallback **`>= 15%`/task** cho task build (giữ nguyên **100% UAT/Handover** tách khỏi Build Cap; đối soát 3 cột `BID | Tracker | Post-Baseline Rec.` từ sheet WBS gốc). **Slice Cap:** tối đa `2` màn hình `3 - Medium+` hoặc `4` trang tĩnh `1 - Trivial/2 - Low` (vượt cần `**Slice-Waiver:**`). Tách `P0` cho `SPIKE`/CI-DX; chọn biến thể `FULL` ([template_task.md](./templates/05_execution/template_task.md)), `LITE` `1h–3h` ([template_task_lite.md](./templates/05_execution/template_task_lite.md)), `QA` 1-1 khi `QA > 0h` ([template_qa_subtask.md](./templates/05_execution/template_qa_subtask.md)). *Partner Blueprint Mode:* bỏ sinh lại `docs/blueprint/`, chạy [template_partner_blueprint_audit.md](./templates/04_review/template_partner_blueprint_audit.md) + [template_scope_conflicts.md](./templates/04_review/template_scope_conflicts.md) (`CF-NN`) + [template_tracker_scope_map.md](./templates/05_execution/template_tracker_scope_map.md) + 4 file lock kỹ thuật + `tasks/specs/` ([template_partner_ticket_spec.md](./templates/05_execution/template_partner_ticket_spec.md)); khi không đẩy tài liệu nội bộ lên Git từ xa, dựng **In-Repo Local Blueprint Workspace** ngay trong root project qua [bootstrap_local_blueprint.py](./scripts/bootstrap_local_blueprint.py) (`tasks/_blueprint/` + `.git/info/exclude`, không tách 2 project, không sửa `.gitignore`).
- **Cổng ANALYZE & Living Reconcile ([verify_backlog.py](./scripts/verify_backlog.py) + 4-Way Semantic Audit)**: Chạy bắt buộc sau Chặng 4 **và chạy lại mỗi khi đóng `OI-*`/`CF-*` hoặc đổi giải pháp giữa sprint** (dùng `--partner-map tasks/_blueprint/tasks/tracker_scope_map.md` cho Partner Mode):
  ```bash
  python3 <SKILL>/scripts/verify_backlog.py --backlog docs/tasks/backlog.md --profile <A|B|C> --dev-budget <H> --max-cap-pct <PCT> --repo-root . --check-all
  ```
  (`--check-all` chạy hygiene, đồng bộ `OI-*`/`CF-*` trên cả Hub/Spokes/Tasks, truy vết `F-xx`/`BR-xx`/`SCR-xx`, Hub DDL vs Micro-DDL, JS Namespace contracts, `FE > 0h` trừ `[non-ui]`, và Readiness). Sau đó hoàn tất [template_consistency_audit.md](./templates/04_review/template_consistency_audit.md); chỉ bàn giao khi `CRITICAL = 0 && HIGH = 0`.
- **Chặng 5 (`Client Sign-Off PDF`, Tùy chọn)**: Dùng [template_client_blueprint_config.json](./templates/01_core/template_client_blueprint_config.json), export ảnh `PROTOTYPE` ([figma_extract.py](./scripts/figma_extract.py) `export-png --auto-prototype`), trích từ nguồn chuẩn duy nhất (tránh viết lại khác nghĩa gây Split-Brain), **lọc bỏ giờ công nội bộ / ARB nội bộ / AI profile**, chạy [verify_backlog.py](./scripts/verify_backlog.py) `--check-hygiene --check-sync`, rồi chạy `node <SKILL>/scripts/build_blueprint_pdf.mjs --dir <repo>/docs/blueprint --out <pdf_path>` ([build_blueprint_pdf.mjs](./scripts/build_blueprint_pdf.mjs)) và kiểm tra trực quan PDF.
- **Bảo mật Repo (`Confidentiality Iron Law`)**: Cấm tuyệt đối ghi đường dẫn local (`/var/www/...`, `/home/...`, `file:///...`), secret thật, hoặc tên khách hàng/dự án khác vào mọi file commit lên git; dùng relative path (`./...`, `../...`).

---

## 4. Bảng Tra Cứu Nhanh Rules & Tools Theo Tình Huống

*(Chi tiết toàn bộ 13 rules, 45 files biểu mẫu, 6 examples, 5 adapter files & 8 scripts nằm tại [references/catalog.md](./references/catalog.md).)*

| Tình huống / Nhiệm vụ | File cần nạp ngay |
|---|---|
| Kiến trúc C4, ADR, Caching | [01_architecture_adr_rules.md](./rules/01_architecture_adr_rules.md), [template_master_architecture.md](./templates/02_modular_architecture/template_master_architecture.md) (+ [Profile A](./templates/02_modular_architecture/profiles/profile_a_backend_hub.md) / [B](./templates/02_modular_architecture/profiles/profile_b_storefront_hub.md) / [C](./templates/02_modular_architecture/profiles/profile_c_hybrid_hub.md)), [template_adr.md](./templates/03_components/template_adr.md) |
| DDL SQL, 3NF, Snapshot, Index | [02_database_data_integrity_rules.md](./rules/02_database_data_integrity_rules.md), [ddl_production_sample.sql](./examples/code_samples/ddl_production_sample.sql) |
| Đua lệnh, Redis Lua, Idempotency | [03_concurrency_locking_rules.md](./rules/03_concurrency_locking_rules.md), [template_concurrency_spec.md](./templates/03_components/template_concurrency_spec.md), [redis_lua_concurrency.lua](./examples/code_samples/redis_lua_concurrency.lua) |
| API, RFC 7807, Circuit Breaker | [04_api_resilience_rules.md](./rules/04_api_resilience_rules.md), [template_api_spec.md](./templates/03_components/template_api_spec.md), [rfc7807_problem_details.json](./examples/code_samples/rfc7807_problem_details.json) |
| UI 4 States, Zod, Clock Skew | [05_frontend_ux_state_rules.md](./rules/05_frontend_ux_state_rules.md), [template_screen_spec.md](./templates/03_components/template_screen_spec.md), [template_section_customisation.md](./templates/03_components/template_section_customisation.md) |
| OWASP, PII, RBAC, Audit Log | [06_security_compliance_rules.md](./rules/06_security_compliance_rules.md), [template_access_checklist.md](./templates/04_review/template_access_checklist.md) |
| Open Items, Design Flags, Non-Tech SOP | [07_field_execution_discrepancy_rules.md](./rules/07_field_execution_discrepancy_rules.md), [template_open_items.md](./templates/04_review/template_open_items.md), [template_design_flags.md](./templates/04_review/template_design_flags.md), [template_admin_sop.md](./templates/05_execution/template_admin_sop.md) |
| Brownfield / Migration / Shopify Horizon | [08_brownfield_legacy_adaptation_rules.md](./rules/08_brownfield_legacy_adaptation_rules.md), [template_data_migration.md](./templates/03_components/template_data_migration.md), [SHOPIFY_PLAYBOOK.md](./adapters/shopify/SHOPIFY_PLAYBOOK.md), [SHOPIFY_EXTENSIBILITY_AND_API.md](./adapters/shopify/SHOPIFY_EXTENSIBILITY_AND_API.md), [HORIZON_GOTCHAS.md](./adapters/shopify/HORIZON_GOTCHAS.md), [template_shopify_project_config.json](./adapters/shopify/template_shopify_project_config.json), [audit_shopify_theme.py](./scripts/audit_shopify_theme.py), [audit_shopify_catalog.py](./scripts/audit_shopify_catalog.py), [bootstrap_horizon_dx.py](./scripts/bootstrap_horizon_dx.py) |
| Change Request / Đổi yêu cầu | [09_change_request_evolution_rules.md](./rules/09_change_request_evolution_rules.md), [template_change_request_delta.md](./templates/04_review/template_change_request_delta.md) |
| Worker, DLQ, Correlation ID | [10_observability_async_worker_rules.md](./rules/10_observability_async_worker_rules.md), [template_worker_spec.md](./templates/03_components/template_worker_spec.md) |
| Webhook HMAC, 3rd-Party, App Conflict | [11_third_party_integration_webhook_rules.md](./rules/11_third_party_integration_webhook_rules.md), [template_third_party_integration.md](./templates/03_components/template_third_party_integration.md) |
| Runtime Env, Secret Hygiene | [12_runtime_config_secret_rules.md](./rules/12_runtime_config_secret_rules.md) |
| Testcontainers, Kill-Switch, Rollback | [13_test_strategy_rollback_runbook_rules.md](./rules/13_test_strategy_rollback_runbook_rules.md), [template_release_rollback_runbook.md](./templates/04_review/template_release_rollback_runbook.md) |

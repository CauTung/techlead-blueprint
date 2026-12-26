# Tech Lead Blueprint — Tài Nguyên Chi Tiết (Rules, Templates, Examples & Scripts)

Tài liệu tham chiếu đầy đủ cho [SKILL.md](../SKILL.md). Chỉ đọc từng file được liên kết khi bước hiện tại cần dùng để tiết kiệm context window.

---

## 1. Hệ Thống 13 Sổ Tay Quy Chuẩn Kỹ Thuật (`rules/`)

1. [01_architecture_adr_rules.md](../rules/01_architecture_adr_rules.md): Phân loại kiến trúc (Modular Monolith vs Microservices), Clean/Hexagonal Architecture, C4 (Context & Container), Sync vs Async Queue, Caching đa tầng (L1/L2/L3), chuẩn ADR.
2. [02_database_data_integrity_rules.md](../rules/02_database_data_integrity_rules.md): Khóa chính (UUIDv7/ULID vs BigInt), 3NF, **bắt buộc Snapshot dữ liệu giao dịch**, Soft vs Hard delete, PII Erasure (`Rule 06 §3.3`), Indexing (ESR, Partial, GiST/GIN), DDL SQL Production.
3. [03_concurrency_locking_rules.md](../rules/03_concurrency_locking_rules.md): Phòng vệ tranh chấp tài nguyên, gửi trùng, mất cập nhật; Redis Lua script, `SELECT FOR UPDATE`, Optimistic lock `version`, `Idempotency-Key` (UUIDv4), sắp xếp khóa chống Deadlock.
4. [04_api_resilience_rules.md](../rules/04_api_resilience_rules.md): RESTful URI, **RFC 7807 (Problem Details)**, Cursor/Keyset vs Offset pagination, Circuit Breaker, Exponential Backoff + Jitter, Budget Timeout, Rate Limiting.
5. [05_frontend_ux_state_rules.md](../rules/05_frontend_ux_state_rules.md): Phân tầng State, **4 Trạng thái UI bắt buộc (Loading Skeleton, Empty, Error with Retry, Success)**, Zod form validation, Clock Skew Resilience, Touch target >= 44x44px.
6. [06_security_compliance_rules.md](../rules/06_security_compliance_rules.md): OWASP Top 10, HttpOnly cookies & Refresh Token Rotation, bảo vệ PII (mã hóa, che log & PII Anonymization/Crypto-shredding khi xóa tài khoản), RBAC/ABAC, Audit Logging.
7. [07_field_execution_discrepancy_rules.md](../rules/07_field_execution_discrepancy_rules.md): Tác chiến thực địa tạo/triển khai Task: Data Hygiene, Action Required from Client, Blocker Escalation, sổ `OI-NN` (`WITH CLIENT` vs `WITH TEAM`) + `Provisional` + `NEEDS_CLARIFICATION`, Blast Radius isolation, `ADR Delta`.
8. [08_brownfield_legacy_adaptation_rules.md](../rules/08_brownfield_legacy_adaptation_rules.md): Brownfield vs In-Place Rebuild, **Platform OOTB Baseline**, ACL, Strangler Fig, Expand & Contract, **Phụ lục có điều kiện cho SaaS-hosted (`Profile B`/`C`)**.
9. [09_change_request_evolution_rules.md](../rules/09_change_request_evolution_rules.md): Change Request & Scope Evolution: Zero-Wipeout Law, **Hybrid Model** (Spec/Spoke giữ Current State Only; Before/After lưu tại `CR-xx.md` và `ADR-xxxx` `SUPERSEDED`; ID bỏ giữ trạng thái `Retired`), Semantic Diff, Scope Brake.
10. [10_observability_async_worker_rules.md](../rules/10_observability_async_worker_rules.md): `X-Correlation-ID`, Structured JSON Logging, `/healthz` & `/readyz`, Event Envelope, Idempotent Consumer, Poison Message / DLQ, Zero-downtime DB Migration.
11. [11_third_party_integration_webhook_rules.md](../rules/11_third_party_integration_webhook_rules.md): Timing-Safe HMAC SHA256, Replay Guard (<= 300s), Fast ACK (< 500ms) + Async offloading, xung đột App SaaS (Single Price Authority, DOM Inventory, Kill-Switch < 1m), Mock Contract First, Graceful Degradation.
12. [12_runtime_config_secret_rules.md](../rules/12_runtime_config_secret_rules.md): 12-Factor App, schema validation Zod/Joi (`Crash-Fast at Boot`), cấm commit `.env`, `.env.example`, Redaction.
13. [13_test_strategy_rollback_runbook_rules.md](../rules/13_test_strategy_rollback_runbook_rules.md): Test Pyramid (60% Integration / 30% Unit / 10% E2E), Testcontainers (PostgreSQL & Redis thật), Contract Testing, Feature Flags & Kill-Switch (< 10s), Rollback Runbook (`RTO <= 15m, RPO = 0`), DoD & AI Output Human Gate.

---

## 2. Hệ Thống 42 Biểu Mẫu + 3 Hub Profile Modules (`templates/` — 45 Files)

### Nhóm 01 — Tài liệu Cốt lõi (`templates/01_core/`)
- [template_spec.md](../templates/01_core/template_spec.md): Đặc tả yêu cầu `01_spec.md` (Scope, OOTB vs Custom, Day-0 Greenfield, Actors, Screen Inventory có `Retired`, F-xx, BR-xx, EARS AC-xx).
- [template_wbs.md](../templates/01_core/template_wbs.md): WBS 2 tuyến `02_wbs.md` (Tuyến 1: Man-Days kỹ thuật; Tuyến 2: External Lead Time).
- [template_blueprint.md](../templates/01_core/template_blueprint.md): Blueprint gộp 12 chương `03_blueprint.md` (dành riêng cho Tier 1 Fast-Track < 20 MD).
- [template_executive_summary.md](../templates/01_core/template_executive_summary.md): `00_executive_summary.md` cho Client/PM phi kỹ thuật duyệt Gate 2.
- [template_project_agents_md.md](../templates/01_core/template_project_agents_md.md): `[Tier 2–3]` `AGENTS.md` đặt trong repo tài liệu/dự án đích (Source-of-Truth, Dev Operational Guardrails: `prefix` vs `codePrefix`, OOTB Boundary, Protected Files, Pragmatic Dev Doc-Sync, Reading Flows, Cross-Doc Sync Matrix).
- [template_project_config.json](../templates/01_core/template_project_config.json): `[Optional — Profile A/B/C]` Cấu hình máy đọc duy nhất `project.json` ở gốc repo cho scripts, CI và AI agents (`brand`, `platform`, `prefix`, `environment`, `pmTracker`, `budget`: `devHours` / `devCapPct`, `platformAdapter`).
- [template_client_blueprint_config.json](../templates/01_core/template_client_blueprint_config.json): `[Chặng 5]` Config xuất Client Sign-Off PDF tổng quát qua [build_blueprint_pdf.mjs](../scripts/build_blueprint_pdf.mjs).

### Nhóm 02 — Kiến trúc Module Hub-and-Spoke (`templates/02_modular_architecture/`)
- [template_master_architecture.md](../templates/02_modular_architecture/template_master_architecture.md): Lõi The Hub `architecture/00_master_architecture.md` (Invariants, C4 Context, Core ADR, RFC 7807, Domain Boundary Map) kèm 3 Profile Modules tách riêng:
  - [profiles/profile_a_backend_hub.md](../templates/02_modular_architecture/profiles/profile_a_backend_hub.md): Profile A (Container, Docker Compose, Production SQL DDL, Redis Lua & Idempotency).
  - [profiles/profile_b_storefront_hub.md](../templates/02_modular_architecture/profiles/profile_b_storefront_hub.md): Profile B (Storefront Container, SaaS App Authority, Custom Metadata & Structured Content Registry, Client Event Bus).
  - [profiles/profile_c_hybrid_hub.md](../templates/02_modular_architecture/profiles/profile_c_hybrid_hub.md): Profile C Hybrid (Storefront + Middleware Topology, Source-of-Truth Matrix, Webhook HMAC & Kill-Switch).
- [template_domain_spoke.md](../templates/02_modular_architecture/template_domain_spoke.md): The Spoke `architecture/domains/<domain_slug>.md` (Screens, Fields, 4 UI States, State Machine, Domain APIs, Concurrency).
- [template_shared_registry.md](../templates/02_modular_architecture/template_shared_registry.md): `architecture/contracts/shared_registry.md` (Universal DTOs, Shared UI, Headers, Event Envelopes).
- [template_codebase_scaffold.md](../templates/02_modular_architecture/template_codebase_scaffold.md): Cây thư mục mã nguồn (Modular Clean Architecture, Monorepo, Multi-Repo Inventory).

### Nhóm 03 — Thành phần Chi tiết (`templates/03_components/`)
- [template_quality_requirements.md](../templates/03_components/template_quality_requirements.md): `[Tier 2–3]` NFR có Target số + Cách đo (`QR-PF/AV/SC/PV/AX/OP-NN`, gồm Data Growth & Quota Guard).
- [template_data_migration.md](../templates/03_components/template_data_migration.md): `[Conditional — Migration / Transfer]` Guard `FORBIDDEN_STORES`/Dry-run, Field & ID Mapping, Cleansing, Two-Pass Delta Sync + Freeze Window, Reconciliation Checksums, `301` & Rollback.
- [template_screen_spec.md](../templates/03_components/template_screen_spec.md): Đặc tả màn hình chi tiết (Wireframe ASCII, Field Dictionary + Regex, 4 UI States, Copywriting).
- [template_section_customisation.md](../templates/03_components/template_section_customisation.md): Đặc tả Màn hình/Section kèm ảnh PNG từ thiết kế UI đã duyệt cho Client Sign-Off PDF (`03.01.xx`).
- [template_api_spec.md](../templates/03_components/template_api_spec.md): Hợp đồng API 2 chiều + RFC 7807 error matrix.
- [template_concurrency_spec.md](../templates/03_components/template_concurrency_spec.md): Tranh chấp tài nguyên, Khóa phân tán & Script Lua/SQL nguyên tử.
- [template_worker_spec.md](../templates/03_components/template_worker_spec.md): Worker & Queue (Event Envelope, Retry Backoff, DLQ, Idempotency).
- [template_third_party_integration.md](../templates/03_components/template_third_party_integration.md): Tích hợp bên thứ 3, HMAC, Replay Guard, Mock Contract, Vendor Cost Ledger.
- [template_multi_location_fulfilment.md](../templates/03_components/template_multi_location_fulfilment.md): `[Conditional]` Tồn kho đa điểm, Location ID mapping, Split Shipments, Click & Collect SLA.
- [template_seed_data_matrix.md](../templates/03_components/template_seed_data_matrix.md): Ma trận dữ liệu mồi & tài khoản kiểm thử chuẩn hóa.
- [template_adr.md](../templates/03_components/template_adr.md): Architecture Decision Record (`ADR-NNNN`).
- [template_edge_case_matrix.md](../templates/03_components/template_edge_case_matrix.md): Ma trận tình huống biên (>= 15–20 cases qua 5 chiều).
- [template_error_catalog.md](../templates/03_components/template_error_catalog.md): Danh mục mã lỗi chuẩn RFC 7807 (>= 15 mã lỗi).

### Nhóm 04 — Thẩm định, Làm rõ & Quản trị Biến động (`templates/04_review/`)
- [template_clarification_matrix.md](../templates/04_review/template_clarification_matrix.md): **Bước CLARIFY** trước Gate 1 (`Self-Verifiable First`, hỏi ngược 5 chiều biên, `[Blocking]` vs `[Non-blocking]`).
- [template_arb_critique.md](../templates/04_review/template_arb_critique.md): **Bước CHECKLIST** — Biên bản Dual ARB (`Lead BA` & `Principal SA`, 7 trục + 3 kịch bản đập phá).
- [template_consistency_audit.md](../templates/04_review/template_consistency_audit.md): **Bước ANALYZE** cuối Chặng 4 ([verify_backlog.py](../scripts/verify_backlog.py) + soát chéo ngữ nghĩa 4 chiều Spec ↔ Hub ↔ Spokes ↔ Tasks).
- [template_partner_blueprint_audit.md](../templates/04_review/template_partner_blueprint_audit.md): **Partner Blueprint Mode** — checklist đối soát 5 chiều (Blueprint ↔ SOW/Scope Delta, WBS/BID, Repo `main`, Open Items & Calendar, Tracker Parity).
- [template_scope_conflicts.md](../templates/04_review/template_scope_conflicts.md): **Partner / Multi-Party Mode** — sổ xung đột đa nguồn `tracking/scope_conflicts.md` (`CF-NN` giữa SOW/Charter, Canonical BID, Partner Docs, PM Tracker và Codebase).
- [template_change_request_delta.md](../templates/04_review/template_change_request_delta.md): Báo cáo biến động phạm vi (`CR-xx`, Before/After Diff, Blast Radius).
- [template_open_items.md](../templates/04_review/template_open_items.md): Sổ `tracking/open_items.md` (`OI-NN` / `OI-Cxx` / `OI-Pxx`, `WITH CLIENT`/`WITH PARTNER`/`WITH TEAM`/`DECIDED` — nghiệp vụ, phạm vi, dữ liệu).
- [template_design_flags.md](../templates/04_review/template_design_flags.md): `[Tier 2–3]` Sổ `tracking/design_flags.md` (`DF-NN` — tách riêng các điểm lệch UI/Figma khi dựng thật khỏi `OI-NN`, đánh số bất biến + `RESOLVED YYYY-MM-DD`).
- [template_risk_register.md](../templates/04_review/template_risk_register.md): `[Tier 2–3]` Sổ rủi ro `tracking/risk_register.md` (`R-NN`).
- [template_access_checklist.md](../templates/04_review/template_access_checklist.md): `[Tier 2–3]` Theo dõi quyền truy cập `tracking/access_checklist.md` (status-only, cấm secret).
- [template_release_rollback_runbook.md](../templates/04_review/template_release_rollback_runbook.md): Release Checklist, Feature Flags, Rollback Runbook (`RTO <= 15m, RPO = 0`).

### Nhóm 05 — Phân rã Thi công Thực địa (`templates/05_execution/`)
- [template_backlog.md](../templates/05_execution/template_backlog.md): `docs/tasks/backlog.md` (Bảng tiến độ, `Complexity`, `QA`, Mermaid Dependency Graph, Tracker Sync Hygiene).
- [template_task.md](../templates/05_execution/template_task.md): `docs/tasks/<TASK_ID>-<slug>.md` — biến thể `FULL` `> 3h` (`Complexity`, `Out of scope`, Micro-DDL, EARS, `V-01`/`V-02`, `Internal notes`; log thực thi optional khi dùng `process-task`).
- [template_task_lite.md](../templates/05_execution/template_task_lite.md): `docs/tasks/<TASK_ID>-<slug>.md` — biến thể `LITE` `1h–3h` cho config/app/static/onboarding (bỏ boilerplate SQLi/Micro-DDL).
- [template_qa_subtask.md](../templates/05_execution/template_qa_subtask.md): `docs/tasks/<QA_TASK_ID>-<slug>.md` — QA sub-ticket 1-1 cho Dev task có `QA > 0h` (ma trận browser/device `100%` / `~30%`).
- [template_tracker_scope_map.md](../templates/05_execution/template_tracker_scope_map.md): `[Partner Blueprint Mode]` `docs/tasks/tracker_scope_map.md` — bảng đối soát 3 cột (`Canonical BID` | `Current Tracker` | `Post-Baseline Rec.`), phân quyền `Ownership`, trần Build Cap vs `100%` UAT/Handover & ánh xạ 1-1 QA sub-ticket.
- [template_partner_ticket_spec.md](../templates/05_execution/template_partner_ticket_spec.md): `[Partner Blueprint Mode]` `docs/tasks/specs/<TICKET_ID>-<slug>.md` — spec thi công tinh gọn theo từng ticket (`Baseline Already Built`, `File Scope`, `Out of scope`, EARS AC, `V-01`/`V-02`).
- [template_admin_sop.md](../templates/05_execution/template_admin_sop.md): `[Non-Tech Client]` Hướng dẫn quản trị 1 trang theo `<PROJECT_LOCALE>` kèm ảnh.

---

## 3. Code Mẫu, Stack Adapters & Scripts (`examples/`, `adapters/`, `scripts/`)

### Examples (`examples/`)
- [ddl_production_sample.sql](../examples/code_samples/ddl_production_sample.sql) — PostgreSQL 16 (UUIDv7, 3NF, Snapshot, ESR Index, Soft delete).
- [redis_lua_concurrency.lua](../examples/code_samples/redis_lua_concurrency.lua) — Redis Lua lock, safe unlock, atomic decrement.
- [idempotency_table_schema.sql](../examples/code_samples/idempotency_table_schema.sql) — Bảng khóa Idempotency 24h TTL.
- [rfc7807_problem_details.json](../examples/code_samples/rfc7807_problem_details.json) — JSON lỗi RFC 7807 (409, 422, 503).
- [ecommerce_checkout_spoke_sample.md](../examples/domain_samples/ecommerce_checkout_spoke_sample.md) — Spoke mẫu Domain Checkout & Payment.
- [shopify_blueprint_config_sample.json](../examples/domain_samples/shopify_blueprint_config_sample.json) — Config Client Blueprint PDF mẫu cho Profile B Shopify.

### Stack Adapters (`adapters/`)
- [SHOPIFY_PLAYBOOK.md](../adapters/shopify/SHOPIFY_PLAYBOOK.md) — Playbook Shopify Profile B/C Hybrid (Pha 0 Live Admin Audit 9 mục, Multi-Currency Checkout vs Market `Catalogs` Pricing, 6 Live-Store Isolation Guardrails & Dev-Safe vs Cutover-Only Matrix, Greenfield Day-0, App Extension, Gadget.dev, Flow).
- [SHOPIFY_EXTENSIBILITY_AND_API.md](../adapters/shopify/SHOPIFY_EXTENSIBILITY_AND_API.md) — Kiến trúc chuyên sâu Production Shopify: Plan Capability Matrix, giới hạn WASM Shopify Functions (`256 KB` / `5 ms` / `0 I/O`), Checkout UI Sandbox, App Proxy HMAC, Admin GraphQL `productSet` (`2,048` variants), Bulk Ops (`1` query + `1` mutation/shop), Storefront API `Buyer-IP`, Webhook 19-fail auto-delete & `X-Shopify-Webhook-Id`, B2B Plus, `Translate & Adapt` Orphan Trap và Theme JSON Drift.
- [HORIZON_GOTCHAS.md](../adapters/shopify/HORIZON_GOTCHAS.md) — Sổ tay bẫy kỹ thuật Shopify Horizon & OS 2.0 Patterns (`@theme`/`@app`, `content_for 'block'`, `visible_if`, Color Schemes, bundler scoping, Section Rendering API cap 5 sections, GitHub Sync, Shopify CLI, Liquid/CSS/JS).
- [template_shopify_project_config.json](../adapters/shopify/template_shopify_project_config.json) — Preset `project.json` chuẩn Shopify (`platform: "shopify"`, `platformAdapter.shopify` gồm `storeDomain`, `plan`, `markets`, `baseTheme`, `liveThemeId`, `stagingThemeId`, `cliVersionPin`, `testProductTag`).
- [shopify_hybrid_blueprint_config_sample.json](../adapters/shopify/shopify_hybrid_blueprint_config_sample.json) — Preset PDF 3 cấp (`.toc-lvl-2`) cho Profile C Hybrid.

### References (`references/`)
- [catalog.md](./catalog.md) — Danh mục đầy đủ Rules, Templates, Examples & Scripts.
- [reasoning_slicing_rollout.md](./reasoning_slicing_rollout.md) — Phương pháp luận Tech Lead: Mechanism-First Trace, Ripple Analysis, Epistemic Tagging, Brownfield Grep Audit, Risk Triage, Vertical Slicing, ET Bottom-Up & 3-Phase Shared Live Store Rollout.

### CLI Scripts (`scripts/`)
- [figma_extract.py](../scripts/figma_extract.py): `scan` / `inspect-screen` / `export-png --auto-prototype` (ưu tiên `PROTOTYPE` > `DESIGN` > `WIREFRAME`).
- [audit_live_site.py](../scripts/audit_live_site.py): Hybrid Python + Playwright audit `/robots.txt`, `/sitemap.xml`, `/llms.txt`, GSC/GTM/JSON-LD, currency, Google Fonts `.woff2`.
- [verify_backlog.py](../scripts/verify_backlog.py): Kiểm tra toán học `backlog.md` **hoặc** Partner Mode `--partner-map tracker_scope_map.md` (3 cột `BID | Tracker | Post-Baseline Rec.`, trần Build Cap vs `100%` UAT/Handover, 4 lock files & `docs/tasks/specs/*.md`), `--profile A|B|C`, trần Dev Cap cấu hình tại `project.json` (cảnh báo lệch schema), `FE > 0h` cho task UI (trừ dòng `[non-ui]`), `Readiness`, đồng bộ `OI-*`/`CF-*` (`WITH CLIENT`/`WITH PARTNER`/`DECIDED`) xuyên suốt Hub + Spokes + Tasks, truy vết `F-xx`/`BR-xx`/`SCR-xx`, Hub DDL vs Micro-DDL, và JS Namespace/File drift (`--check-all`).
- [bootstrap_local_blueprint.py](../scripts/bootstrap_local_blueprint.py): Khởi tạo **In-Repo Local Blueprint Workspace** phi nền tảng trực tiếp ngay trong root project (`<repo>/tasks/_blueprint/`) và khóa cục bộ qua `.git/info/exclude` (không tách 2 project, không symlink, không đụng `.gitignore`; tự kiểm chứng `git status --porcelain` rỗng): sinh `project.json` chuẩn, 4 file lock kỹ thuật, `open_items.md`, `scope_conflicts.md`, `tracker_scope_map.md`, `PM_TASK_GUIDE.md` và `DEV_QA_GUIDE.md`.
- [build_blueprint_pdf.mjs](../scripts/build_blueprint_pdf.mjs): Xuất Client Sign-Off Blueprint PDF chuẩn A4 qua Headless Chrome (`Skia/PDF`).
- [audit_shopify_theme.py](../scripts/audit_shopify_theme.py): `[Adapter: Shopify]` Audit App Embeds, Metafields/Metaobjects, Markets, SEO.
- [audit_shopify_catalog.py](../scripts/audit_shopify_catalog.py): `[Adapter: Shopify]` Thống kê Option/SKU distribution (CSV hoặc `/products.json`) để quyết định Stitching.
- [bootstrap_horizon_dx.py](../scripts/bootstrap_horizon_dx.py): `[Adapter: Shopify Horizon]` Dựng `.shopifyignore`, `.theme-check.yml`, `eslint.config.mjs`, `.prettierrc.json`, `.prettierignore`, `.github/workflows/ci-pr.yml`, `project.json` (tùy chọn `--with-package-json`), `HORIZON-VENDOR-DELTA.md`, `check-horizon-guard.sh` (tự nhận feature branch, check JSONC `settings_schema.json` + `locales/*.json`, whitelist `templates/robots.txt.liquid`, trần `HORIZON_DELTA_MAX_LINES`), `check-horizon-conventions.py` (check `<prefix>-*` block/doc/url/range/lifecycle/listener/`lint-allow` & JSON GID), Husky hooks.

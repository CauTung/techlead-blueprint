# Tech Lead Blueprint Engine (`techlead-blueprint` v2.12.0)

> **Skill thiết kế kiến trúc & phân rã thi công phần mềm chuẩn Spec-Driven (Domain-Agnostic & Tech-Stack Adaptive).**  
> Chuyển hóa Brief / Figma / Legacy dump → Spec + Clarification Matrix → Kiến trúc Hub-and-Spoke → Dual ARB Gate → Task Thi công (`docs/tasks/`) + Consistency Audit → Client Sign-Off PDF.

> [!NOTE]
> - **Phạm vi tác nghiệp:** Dùng cho thiết kế hệ thống mới, In-Place Rebuild hoặc Migration từ Brief/Figma/Legacy (`01_spec.md` → Hub-and-Spoke → Dual ARB → `docs/tasks/` + Consistency Audit).
> - **Ranh giới Skill:** Không dùng cho định giá presales RFP/SOW/BID (`project-et`) hoặc implement/fix từng sprint ticket riêng lẻ (`process-task`).

---

## 1. Điểm Nổi Bật Cốt Lõi

1. **Đủ 6 bước Spec-Driven Blueprinting**: `SPECIFY` (`01_spec.md`) → `CLARIFY` (5 chiều biên, GIGO Brake) → `PLAN` (Hub-and-Spoke) → `CHECKLIST` (Dual ARB: Lead BA & Principal SA) → `TASKS` (Project Dev Cap + `V-01`/`V-02`) → `ANALYZE` ([verify_backlog.py](./scripts/verify_backlog.py) + Soát chéo ngữ nghĩa 4 chiều).
2. **Chống tài liệu nguyên khối & cạn token**: Tách `00_master_architecture.md` (Hub), `contracts/shared_registry.md`, và `domains/<domain>.md` (Spokes), kèm `AGENTS.md` điều hướng cho dự án đích.
3. **Phân hạng linh hoạt theo quy mô & hình thái**:
   - **Complexity Tiering**: Tier 1 Fast-Track (`< 20 MD`), Tier 2 Standard (`20–80 MD`), Tier 3 Enterprise (`> 80 MD`).
   - **Archetype Profiles**: `Profile A` (Full-Stack/BE), `Profile B` (Storefront/Theme), `Profile C` (Hybrid Commerce + Middleware/ERP).
4. **Tách riêng Stack Adapters & CLI Automation**: Toàn bộ scripts tổng quát ([figma_extract.py](./scripts/figma_extract.py), [audit_live_site.py](./scripts/audit_live_site.py), [verify_backlog.py](./scripts/verify_backlog.py), [bootstrap_local_blueprint.py](./scripts/bootstrap_local_blueprint.py), [build_blueprint_pdf.mjs](./scripts/build_blueprint_pdf.mjs)) và adapter Shopify ([SHOPIFY_PLAYBOOK.md](./adapters/shopify/SHOPIFY_PLAYBOOK.md), [SHOPIFY_EXTENSIBILITY_AND_API.md](./adapters/shopify/SHOPIFY_EXTENSIBILITY_AND_API.md), [HORIZON_GOTCHAS.md](./adapters/shopify/HORIZON_GOTCHAS.md)) hoạt động độc lập không phụ thuộc npm ngoài.

---

## 2. Cấu Trúc Thư Mục

```text
techlead-blueprint/
├── SKILL.md                  # Bộ điều phối chính cho AI Agent (Progressive Disclosure)
├── README.md                 # Tài liệu giới thiệu, cài đặt & hướng dẫn nhanh
├── AGENTS.md                 # Quy ước cho contributor & AI maintainer của repo skill
├── CHANGELOG.md              # Lịch sử phiên bản & thay đổi của skill
├── .gitignore                # Loại trừ cache, artifact nội bộ & file runtime cục bộ
├── .gitattributes            # Chuẩn hóa LF line endings cho code & markdown
├── references/
│   ├── catalog.md            # Danh mục 13 Rules, 45 Files Biểu mẫu, Examples & Scripts
│   └── reasoning_slicing_rollout.md # Suy luận logic, ET Anchor, Vertical Slicing & Rollout
├── rules/                    # 13 Sổ tay quy chuẩn kỹ thuật (01..13)
├── templates/                # 45 Files (42 Biểu mẫu + 3 Hub Profile Modules)
├── adapters/shopify/         # Stack Adapter Shopify (Playbook, Extensibility/API, Horizon Gotchas, Presets)
├── scripts/                  # 8 CLI tools tự động hóa khảo sát, local blueprint workspace, verify & xuất PDF
├── tests/                    # Bộ regression test cố định cho scripts & templates
└── examples/                 # Code mẫu SQL/Lua/RFC 7807 & Spoke/Config tham khảo
```

Xem danh mục chi tiết toàn bộ file tại [references/catalog.md](./references/catalog.md), quy trình vận hành đầy đủ tại [SKILL.md](./SKILL.md), quy ước bảo trì repo tại [AGENTS.md](./AGENTS.md), và lịch sử thay đổi tại [CHANGELOG.md](./CHANGELOG.md).

---

## 3. Kích Hoạt Theo Ngữ Cảnh Tự Nhiên

Người dùng không cần gõ slash command; skill tự kích hoạt theo ý định:

| Ngữ cảnh người dùng | Chặng / Mô-đun kích hoạt |
|---|---|
| *"Thiết kế kiến trúc / viết blueprint từ brief này"* | Pha 0 Self-Audit → Complexity Tiering → `01_spec.md` + [template_clarification_matrix.md](./templates/04_review/template_clarification_matrix.md) |
| *"Kiểm tra xem bản kiến trúc ổn chưa"* | Dual-Review ARB (`Lead BA` + `Principal SA`) → [template_arb_critique.md](./templates/04_review/template_arb_critique.md) |
| *"Chia task cho team dev bắt đầu code"* | `docs/tasks/backlog.md` + [template_task.md](./templates/05_execution/template_task.md) → [verify_backlog.py](./scripts/verify_backlog.py) + [template_consistency_audit.md](./templates/04_review/template_consistency_audit.md) |
| *"Soát chéo xem spec, DDL, API và task có khớp không"* | Cổng `ANALYZE` ([verify_backlog.py](./scripts/verify_backlog.py) `--check-all` + [template_consistency_audit.md](./templates/04_review/template_consistency_audit.md)) |
| *"Khách gửi file spec mới / đổi ý"* | [Rule 09](./rules/09_change_request_evolution_rules.md) CR Evolution → `markitdown` + Semantic Diff + [template_change_request_delta.md](./templates/04_review/template_change_request_delta.md) |
| *"Đang code bị lệch blueprint / deadlock"* | [Rule 07](./rules/07_field_execution_discrepancy_rules.md) `ADR Delta` → cô lập blast radius & đồng bộ ngược Hub/Spoke |
| *"Review / lọc lại blueprint của đối tác cho đúng scope"* | Partner Blueprint Mode → [bootstrap_local_blueprint.py](./scripts/bootstrap_local_blueprint.py) + [template_partner_blueprint_audit.md](./templates/04_review/template_partner_blueprint_audit.md) + [template_scope_conflicts.md](./templates/04_review/template_scope_conflicts.md) + [template_tracker_scope_map.md](./templates/05_execution/template_tracker_scope_map.md) + Cold-Start Dual ARB |
| *"Xuất PDF blueprint gửi khách ký"* | Chặng 5 → [figma_extract.py](./scripts/figma_extract.py) `export-png` + [build_blueprint_pdf.mjs](./scripts/build_blueprint_pdf.mjs) |

---

## 4. Cài Đặt Như Portable Agent Skill & Yêu Cầu Môi Trường

Skill tuân thủ chuẩn **Agent Skills** (`SKILL.md` + `rules/`, `templates/`, `scripts/`, `references/`, không phụ thuộc SDK riêng), sử dụng được cho **Antigravity, Gemini CLI, Claude Code, OpenAI Codex CLI, Cursor**:

```bash
# Gemini CLI / Antigravity:
git clone git@github.com:CauTung/techlead-blueprint.git ~/.gemini/config/skills/techlead-blueprint

# Chuẩn chung Agent Skills / OpenAI Codex:
# git clone git@github.com:CauTung/techlead-blueprint.git ~/.agents/skills/techlead-blueprint
# git clone git@github.com:CauTung/techlead-blueprint.git ~/.codex/skills/techlead-blueprint

# Claude Code:
# git clone git@github.com:CauTung/techlead-blueprint.git ~/.claude/skills/techlead-blueprint
```

### Yêu Cầu Môi Trường
- **Bắt buộc:** `python3` (≥ 3.10), `node` (≥ 18), `git`, `bash` (toàn bộ core scripts chạy trên Python stdlib & Node built-ins, không cần `npm install`).
- **Tùy chọn theo tác vụ:**
  - `google-chrome` hoặc `chromium` (cho [build_blueprint_pdf.mjs](./scripts/build_blueprint_pdf.mjs) xuất Client Sign-Off PDF A4).
  - Python `playwright` (cho probe JS Console / Uncaught Error nâng cao trong [audit_live_site.py](./scripts/audit_live_site.py); bỏ qua sạch sẽ nếu chưa cài).
  - Biến môi trường `FIGMA_TOKEN` (cho [figma_extract.py](./scripts/figma_extract.py)).

---

## 5. Bộ Công Cụ CLI & Kiểm Thử Hồi Quy (`scripts/` & `tests/`)

```bash
# 1. Cổng ANALYZE & Living Reconcile (Backlog chuẩn hoặc Partner Scope Map 3 cột)
python3 scripts/verify_backlog.py --backlog docs/tasks/backlog.md --profile B --repo-root . --check-all
python3 scripts/verify_backlog.py --partner-map tasks/_blueprint/tasks/tracker_scope_map.md --profile B --repo-root . --check-all

# 1b. Khởi tạo In-Repo Local Blueprint Workspace ngay trong root project (tasks/_blueprint/ + .git/info/exclude)
python3 scripts/bootstrap_local_blueprint.py --repo . --prefix acme --dev-budget 120

# 2. Pha 0: khảo sát Figma & export PNG từ page PROTOTYPE
python3 scripts/figma_extract.py inspect-screen --file-key <FIGMA_KEY> --page PROTOTYPE --depth 4
python3 scripts/figma_extract.py export-png --file-key <FIGMA_KEY> --auto-prototype --out docs/blueprint/images

# 3. Pha 0: audit live site, SEO, tracking & Google Fonts
python3 scripts/audit_live_site.py --url https://example.com --fonts "Inter"

# 4. Adapter Shopify: audit theme, catalog options/SKU & khởi tạo Horizon DX guardrails
python3 scripts/audit_shopify_theme.py --theme-dir /path/to/theme
python3 scripts/audit_shopify_catalog.py --url https://example.com
python3 scripts/bootstrap_horizon_dx.py --target /path/to/repo --prefix acme --branch rebuild

# 5. Chặng 5: xuất Client Sign-Off Blueprint PDF chuẩn A4
node scripts/build_blueprint_pdf.mjs --dir /path/to/repo/docs/blueprint

# 6. Chạy bộ regression test của skill (21 tests)
python3 tests/test_skill_scripts.py
```

---

> Chi tiết quy chuẩn đóng góp và giữ đồng bộ cho repo skill xem tại [AGENTS.md](./AGENTS.md); lịch sử phiên bản xem tại [CHANGELOG.md](./CHANGELOG.md).

# Template: Project Documentation `AGENTS.md` (Bản Đồ Điều Hướng Cho AI Coding & Testing Agents)

> **ÁP DỤNG THEO QUY MÔ (COMPLEXITY TIERING)**:
> * **Tier 1 (< 20 Man-Days)**: Không bắt buộc (do chỉ có `01_spec.md` + `03_blueprint.md`).
> * **Tier 2 & Tier 3 (≥ 20 Man-Days)**: Bắt buộc xuất bản tại gốc bộ tài liệu (`AGENTS.md` hoặc `docs/AGENTS.md`) ở **Chặng 2**, để mọi AI Agent vào làm việc sau này đọc đúng file, đúng thẩm quyền và không bị ngợp token.

---

```markdown
# Project Documentation Agent Instructions — <TÊN_DỰ_ÁN>

Before working on this project:

1. Read `01_spec.md` (Scope, Actors, Screen Inventory, Business Rules `BR-*`) and `architecture/00_master_architecture.md` (The Hub).
2. Read **only** the Domain Spoke (`architecture/domains/<domain>.md`), Quality Requirements (`architecture/quality_requirements.md`), ADRs, and Task files (`docs/tasks/<TASK_ID>.md`) relevant to the current task — **do not load the entire documentation repository**.
3. Treat `01_spec.md` + `architecture/domains/` (and approved design) as the authoritative source for **product & screen truth**.
4. Treat `architecture/00_master_architecture.md` + `architecture/quality_requirements.md` as the authoritative source for **technical truth**.
5. Treat `architecture/decisions/ADR-NNNN-<slug>.md` as the historical record of significant architectural decisions.
6. Treat `02_wbs.md` and `docs/tasks/` as **implementation planning, not product truth**.
7. Treat `docs/tracking/` (`open_items.md`, `design_flags.md`, `risk_register.md`, `access_checklist.md`) as **internal operational trackers** (excluded from client-facing deliverables).
8. **Code is evidence, not authority.** Do not infer undocumented business rules from existing code or tests to overwrite spec. If code and spec disagree, register/cite an `OI-NN` open item and ask before changing behaviour.
9. **Never store credentials**, API keys, passwords, tokens, or private secrets in documentation (`access_checklist.md` tracks status and holder only).
10. **Confidentiality & relative links.** Never include local filesystem paths (`/var/www/...`, `/home/...`, `file:///...`) or external/unrelated client project names inside repository files. Use relative links (`./...`, `../...`) between docs.
11. **Project team terminology.** Follow project roles defined in root `AGENTS.md` (e.g. `Project Lead` + `PM`, PM tool `ClickUp` / `Jira`) consistently across specs, tasks, and commit rules.

## Writing & Sync Rules

1. **Current state only.** `01_spec.md`, `00_master_architecture.md`, and `domains/*.md` describe active behaviour only. Do not leave `[SUPERSEDED]` or obsolete prose inline where AI coding agents can misread it; keep before/after history in `docs/change_requests/CR-xx-*.md` and mark superseded ADRs as `SUPERSEDED` while creating a new ADR.
2. **One home per fact, link everywhere else.** Business rules live in `01_spec.md` §6 (or `platform_business_rules.md`), NFRs in `architecture/quality_requirements.md`, open items in `docs/tracking/open_items.md`, and operating costs in one infrastructure section. **Single Env Source:** Keep mutable environment hosts, store domains, deploy branches, and theme/instance IDs in `project.json` and `docs/tracking/access_checklist.md` only — reference `project.json` symbolically across Spec, Hub, Spokes, and task files to avoid 20-file domino edits when UAT/staging targets change. Other files cite by ID.
3. **Open items & Provisional behaviour.** Register every undecided item once in `docs/tracking/open_items.md` as `OI-NN` (with Owner, Done When, Status). Affected specs state `Provisional: <current behaviour> (OI-NN)` — never invent values to close a gap.
4. **Cross-Doc Sync Matrix.** Whenever a shared fact changes, update every synchronized projection in the same turn:
   - `OI-NN` status / count changes in `docs/tracking/open_items.md` -> sync `docs/00_executive_summary.md` & Client Blueprint Open Items (`docs/blueprint/09-open-items.md` or `08-open-items.md`).
   - Screen Media/Aspect ratios or Section structure changes in `docs/blueprint/03.01.xx-*.md` -> sync `docs/01_spec.md` Media Matrix & Domain Spokes (`docs/architecture/domains/*.md`) & Task Scope (`docs/tasks/`).
   - Task hours/status changes in `docs/tasks/*.md` -> sync `docs/tasks/backlog.md` and run `verify_backlog.py --backlog docs/tasks/backlog.md --profile <A|B|C> --check-all` *(or `verify_backlog.py --docs-root docs --check-hygiene --check-sync` for doc-only checks)*.
5. **Immutable IDs.** Screen IDs (`SCR-NN` or `<AREA>-NN`), Business Rule IDs (`BR-*`), Quality IDs (`QR-*`), `OI-NN`, `DF-NN`, `R-NN`, and `ADR-NNNN` are never renumbered or reused. Dropped items stay listed as `Retired`.
6. **Client decision provenance.** Record date, channel, and whether a client decision is `Written` or `Verbal (written confirmation pending)`.
7. **Downstream stale check.** When an approved change or implementation updates documented behaviour:
   - Update the affected `01_spec.md` / `domains/*.md` / `architecture/00_master_architecture.md`, add an ADR if architectural, and log the delta in `docs/change_requests/`.
   - **List all downstream files in source-code or testing repositories that become stale** and notify the user; do not edit other repositories without explicit confirmation.

## Suggested Reading Flows

### Coding Agent
```text
AGENTS.md
→ 01_spec.md (Scope, BR-* relevant to task)
→ docs/tasks/<TASK_ID>-<slug>.md (Micro-DDL & Scope)
→ architecture/00_master_architecture.md (only referenced tables/invariants)
→ architecture/domains/<domain_slug>.md (only the affected Spoke)
→ architecture/contracts/shared_registry.md (if shared DTO/UI)
→ relevant ADR (only if referenced)
→ source code
```

### Testing / QA Agent
```text
AGENTS.md
→ 01_spec.md (relevant F-xx, BR-xx, EARS AC-xx)
→ architecture/domains/<domain_slug>.md (Screen specs, 4 UI states, Edge cases)
→ architecture/quality_requirements.md (QR-* numeric targets & measurement methods)
→ docs/tracking/open_items.md (for any `(OI-NN)` item → mark `NEEDS_CLARIFICATION (OI-NN)`, never guess)
→ relevant ADR (only if it affects expected behaviour)
→ generate/execute test specification
```
```

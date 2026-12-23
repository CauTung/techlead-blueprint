# AGENTS.md — Contributor & AI Maintainer Guide (`techlead-blueprint`)

> **Scope Notice:** This file governs modifications to the **`techlead-blueprint` skill repository** itself.  
> It is **NOT** the template copied into target client projects — use [templates/01_core/template_project_agents_md.md](./templates/01_core/template_project_agents_md.md) when scaffolding `docs/AGENTS.md` for a target project.

---

## 1. Repository Architecture & Source-of-Truth Map

- [SKILL.md](./SKILL.md): Main AI Agent orchestrator using **Progressive Disclosure**. **Hard constraint:** keep `< 20,000` bytes (enforced by `test_01_skill_size_and_template_count`). Place detailed rules, tables, and checklists in `references/`, `rules/`, or `adapters/`.
- [references/catalog.md](./references/catalog.md): Complete index of all rules, templates, examples, adapters, and scripts.
- [references/reasoning_slicing_rollout.md](./references/reasoning_slicing_rollout.md): Core methodology (Mechanism-First Trace, Ripple Analysis, Epistemic Tagging, ET Anchor, Vertical Slicing, Rollout).
- `rules/` (`01`..`13`): Platform-neutral technical rulebooks. Explicitly mark `Profile A` / `Profile B` / `Profile C` applicability where relevant.
- `templates/` (`01_core`..`05_execution`): **42 files** (39 templates + 3 Hub profile modules). Keep 100% platform-neutral — never hardcode vendor-specific SaaS schemas, client domains, or static credentials.
- `adapters/shopify/`: Platform-specific playbooks, gotchas, API/extensibility limits, and config presets for Shopify / Horizon. Keep vendor-specific knowledge isolated under `adapters/`.
- `examples/`: Reference SQL/Lua/RFC 7807 code samples and sanitized domain/config samples.
- `scripts/`: Standalone CLI tools written in **Python 3.10+ stdlib** and **Node.js 18+ built-ins** (Playwright / Headless Chrome are optional runtime extras for live-site JS probing and PDF export).
- [tests/test_skill_scripts.py](./tests/test_skill_scripts.py) & `tests/fixtures/`: Persistent regression suite covering script execution, link integrity, schema parity, and confidentiality hygiene.

---

## 2. Mandatory Invariants Before Any Edit

1. **Confidentiality Iron Law:** Never commit machine-specific absolute paths, credentials/tokens, internal agency identifiers, or real client/project names anywhere in the repository. Always use relative Markdown links (`./...`, `../...`).
2. **Cross-File Sync:** Whenever adding, renaming, or removing rules, templates, adapters, or scripts, update [references/catalog.md](./references/catalog.md), [README.md](./README.md), [CHANGELOG.md](./CHANGELOG.md), and `test_01_skill_size_and_template_count` (if template count changes).
3. **Link & Anchor Integrity:** Every relative Markdown link across root docs, `references/`, `rules/`, `adapters/`, and `templates/`, plus internal `#anchor` links in core templates, must resolve cleanly (`test_03` and `test_11`).
4. **Zero Unnecessary Dependencies:** Core CLI scripts in `scripts/` must run on plain Python 3 stdlib and Node built-ins without requiring `npm install` or third-party `pip` packages.
5. **Skill Boundary Discipline:** Keep `techlead-blueprint` focused on Spec-Driven system design, Hub-and-Spoke architecture, Dual ARB review, and execution task breakdown. Do not duplicate presales pricing (`project-et`) or sprint ticket execution (`process-task`).

---

## 3. Verification Commands

Run the full regression suite before committing any change:

```bash
python3 tests/test_skill_scripts.py
```

Quick syntax checks for scripts:

```bash
python3 -m py_compile scripts/*.py
node --check scripts/build_blueprint_pdf.mjs
```

All 16+ tests in [tests/test_skill_scripts.py](./tests/test_skill_scripts.py) must pass with zero failures or skipped assertions.

---

## 4. Git & Release Hygiene

- **Default branch:** `main`.
- **Commit style:** Use Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`).
- **Release notes:** Document user-visible changes, new scripts, or template updates in [CHANGELOG.md](./CHANGELOG.md).
- **Never commit:** `__pycache__/`, `*.pyc`, `node_modules/`, `.env`, `tasks/`, `.gemini/`, `.ai/`, `scratch/`, or generated `.pdf` outputs.

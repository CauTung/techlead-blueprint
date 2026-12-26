#!/usr/bin/env python3
"""
Persistent regression test suite for /techlead-blueprint skill scripts, templates, and doc hygiene.
Run: python3 tests/test_skill_scripts.py
"""
import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest


SKILL_ROOT = pathlib.Path(__file__).resolve().parent.parent
VERIFY_BACKLOG = SKILL_ROOT / "scripts" / "verify_backlog.py"
BOOTSTRAP_HORIZON = SKILL_ROOT / "scripts" / "bootstrap_horizon_dx.py"
BOOTSTRAP_LOCAL_BP = SKILL_ROOT / "scripts" / "bootstrap_local_blueprint.py"
FIXTURES = SKILL_ROOT / "tests" / "fixtures"


class TestTechleadBlueprintSkill(unittest.TestCase):
    def test_01_skill_size_and_template_count(self):
        skill_sz = (SKILL_ROOT / "SKILL.md").stat().st_size
        self.assertLess(skill_sz, 20000, f"SKILL.md too large ({skill_sz} bytes)")
        template_files = [p for p in (SKILL_ROOT / "templates").rglob("*") if p.is_file()]
        self.assertEqual(len(template_files), 45, f"Expected 45 template files, found {len(template_files)}")
        self.assertTrue((SKILL_ROOT / "templates/05_execution/template_task_lite.md").is_file())
        self.assertTrue((SKILL_ROOT / "templates/05_execution/template_qa_subtask.md").is_file())
        self.assertTrue((SKILL_ROOT / "templates/04_review/template_partner_blueprint_audit.md").is_file())
        self.assertTrue((SKILL_ROOT / "templates/04_review/template_scope_conflicts.md").is_file())
        self.assertTrue((SKILL_ROOT / "templates/05_execution/template_tracker_scope_map.md").is_file())
        self.assertTrue((SKILL_ROOT / "templates/05_execution/template_partner_ticket_spec.md").is_file())
        self.assertTrue(BOOTSTRAP_LOCAL_BP.is_file())
        self.assertTrue((SKILL_ROOT / "adapters/shopify/HORIZON_GOTCHAS.md").is_file())
        cfg_path = SKILL_ROOT / "templates/01_core/template_project_config.json"
        self.assertTrue(cfg_path.is_file())
        cfg_raw = cfg_path.read_text(encoding="utf-8")
        self.assertNotIn("myshopify", cfg_raw.lower())
        cfg = json.loads(cfg_raw)
        self.assertIn("budget", cfg)
        self.assertIn("devCapPct", cfg["budget"])
        self.assertTrue((SKILL_ROOT / "templates/04_review/template_design_flags.md").is_file())

    def test_02_python_scripts_compile(self):
        for py in sorted((SKILL_ROOT / "scripts").glob("*.py")):
            res = subprocess.run(["python3", "-m", "py_compile", str(py)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"py_compile failed on {py.name}: {res.stderr}")

    def test_03_markdown_relative_links(self):
        md_files = [
            SKILL_ROOT / "SKILL.md",
            SKILL_ROOT / "README.md",
            SKILL_ROOT / "AGENTS.md",
            SKILL_ROOT / "CHANGELOG.md",
            *sorted((SKILL_ROOT / "references").glob("*.md")),
            *sorted((SKILL_ROOT / "rules").glob("*.md")),
            *sorted((SKILL_ROOT / "adapters").rglob("*.md")),
            *sorted((SKILL_ROOT / "templates").rglob("*.md")),
        ]
        # Templates contain illustrative relative links meant for the target project's docs/ tree
        template_project_placeholders = (
            "images/",
            "../decisions/",
            "../01_spec.md",
            "../02_wbs.md",
            "../architecture/",
            "./ID-slug.md",
            "specs/",
            "../../VENDOR-DELTA.md",
            "../../architecture/",
        )
        broken = []
        for f in md_files:
            is_template = "templates" in f.parts
            raw = re.sub(r"```.*?```", "", f.read_text(encoding="utf-8"), flags=re.DOTALL)
            for m in re.finditer(r"\]\(([^)#]+)(?:#[^)]+)?\)", raw):
                target = m.group(1).strip()
                if not target or target.startswith(("http", "<", "mailto:")) or "<" in target:
                    continue
                if is_template and any(target.startswith(p) for p in template_project_placeholders):
                    continue
                if not (f.parent / target).resolve().exists():
                    broken.append(f"{f.relative_to(SKILL_ROOT)} -> {target}")
        self.assertEqual(broken, [], f"Broken relative links found: {broken}")

    def test_04_template_backlog_compatibility(self):
        """Ensure templates/05_execution/template_backlog.md parses cleanly with verify_backlog.py after placeholder fill."""
        tpl_backlog = (SKILL_ROOT / "templates/05_execution/template_backlog.md").read_text(encoding="utf-8")
        filled = tpl_backlog
        for i in range(1, 8):
            filled = filled.replace(f"<TASK_ID_0{i}>", f"T-0{i}")
        filled = (
            filled.replace("<P0 Spike nếu có Tầng Đỏ [SPIKE_REQUIRED]>", "P0 Spike")
            .replace("<P0 Foundation: Repo, Lint, CI/DX Guardrails>", "P0 Foundation")
            .replace("<Core Domain / Schema / API Slice>", "Core Domain")
            .replace("<Feature / Integration Slice phụ thuộc Spike>", "Feature Slice")
            .replace("<UI Shell / Design System / Tokens>", "UI Shell")
            .replace("<Screen / Flow Slice phụ thuộc Open Item>", "Screen Flow")
            .replace("<Cutover, SEO Parity & 3-Phase Rollback>", "Cutover")
            .replace("<SCR_LIST>", "SCR-01")
            .replace("<BE_H>h / <FE_H>h", "4h / 4h")
            .replace("<slug>", "task")
        )
        row_re = re.compile(
            r'\|\s*\*\*`([A-Z0-9_-]+)`\*\*\s*\|[^|]+\|[^|]+\|[^|]+\|[^|]+\|\s*`(\d+(?:\.\d+)?)h\s*/\s*(\d+(?:\.\d+)?)h`\s*\|[^|]+\|[^|]+\|[^|]+\|[^|]+\|\s*\[[^\]]+\]\(([^)]+)\)\s*\|'
        )
        rows = row_re.findall(filled)
        self.assertEqual(len(rows), 7, f"Expected 7 sample rows in template_backlog.md, got {len(rows)}")

        with tempfile.TemporaryDirectory() as tmp:
            docs = pathlib.Path(tmp) / "docs"
            (docs / "tasks").mkdir(parents=True)
            (docs / "tracking").mkdir(parents=True)
            (docs / "architecture").mkdir(parents=True)
            (docs / "01_spec.md").write_text("| `F-01` | Core | Active |\n", encoding="utf-8")
            (docs / "tracking/open_items.md").write_text("| `OI-01` | Spec open | PM | Confirm | `WITH CLIENT` | `T-06` |\n", encoding="utf-8")
            (docs / "architecture/00_master_architecture.md").write_text("Ref: F-01\n", encoding="utf-8")
            (docs / "tasks/backlog.md").write_text(filled, encoding="utf-8")

            for task_id, be_h, fe_h, link in rows:
                target = (docs / "tasks" / link).resolve()
                target.write_text(
                    f"# {task_id}\n**Readiness:** DRAFT\n**Effort:** BE `{be_h}h`, FE `{fe_h}h`\n"
                    f"## Acceptance criteria\n- {task_id}-AC1: F-01\n## Verification\nV-01 / V-02\n",
                    encoding="utf-8",
                )

            res = subprocess.run(
                [
                    "python3",
                    str(VERIFY_BACKLOG),
                    "--backlog",
                    str(docs / "tasks/backlog.md"),
                    "--profile",
                    "A",
                    "--dev-budget",
                    "100",
                    "--check-all",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_05_valid_profile_b_fixture(self):
        backlog = FIXTURES / "valid_profile_b/docs/tasks/backlog.md"
        res = subprocess.run(
            [
                "python3",
                str(VERIFY_BACKLOG),
                "--backlog",
                str(backlog),
                "--profile",
                "B",
                "--dev-budget",
                "5",
                "--prefix",
                "acme",
                "--check-all",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_06_broken_profile_b_fixture_catches_all_defects(self):
        backlog = FIXTURES / "broken_profile_b/docs/tasks/backlog.md"
        res = subprocess.run(
            [
                "python3",
                str(VERIFY_BACKLOG),
                "--backlog",
                str(backlog),
                "--profile",
                "B",
                "--dev-budget",
                "3.2",
                "--max-cap-pct",
                "95",
                "--prefix",
                "acme",
                "--check-all",
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(res.returncode, 0, "Expected broken fixture to fail")
        expected_errors = [
            "Scope creates/modifies UI/frontend files",
            "Readiness is READY while Dependencies table still has blocking/WITH CLIENT gate",
            "exceeds project.json configured cap 85% without --cap-waiver-reason",
            "OI sync mismatch: OI-01 is DECIDED",
            "Gate 1 split-brain",
            "Spec traceability gap: active ID F-02",
            "DDL column drift: 'orders.wrong_col'",
            "DDL table drift: table 'ghost_tbl'",
            "JS API drift: 'AcmeCart.add()'",
            "File reference drift: Reuse path 'snippets/acme-price.liquid'",
        ]
        for expected in expected_errors:
            self.assertIn(expected, res.stdout, f"Missing expected error '{expected}' in:\n{res.stdout}")

    def test_07_horizon_guard_ci_diff(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            (repo / "config").mkdir()
            (repo / "sections").mkdir()
            (repo / "config/settings_schema.json").write_text('[{"theme_name": "Horizon"}]', encoding="utf-8")
            (repo / "sections/header.liquid").write_text("base", encoding="utf-8")
            subprocess.run(
                ["python3", str(BOOTSTRAP_HORIZON), "--target", str(repo), "--prefix", "acme", "--branch", "rebuild"],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "base"], cwd=repo, check=True)
            (repo / "sections/header.liquid").write_text("modified vendor", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "pr change"], cwd=repo, check=True)
            guard = subprocess.run(
                ["bash", "scripts/check-horizon-guard.sh", "HEAD~1"],
                cwd=repo,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(guard.returncode, 0, "Horizon guard failed to catch vendor edit against HEAD~1")
            self.assertIn("sections/header.liquid", guard.stdout)

    def test_08_project_configurable_dev_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "proj"
            shutil.copytree(FIXTURES / "valid_profile_b", repo)
            backlog = repo / "docs/tasks/backlog.md"
            pj = repo / "project.json"

            # 1. project.json configures 100% cap & devHours=3 (3h/3h = 100%) without CLI flags
            pj.write_text(json.dumps({"prefix": "acme", "budget": {"devHours": 3, "devCapPct": 100}}), encoding="utf-8")
            res1 = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(backlog), "--profile", "B", "--check-all"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res1.returncode, 0, res1.stdout + res1.stderr)
            self.assertIn("[project.json]", res1.stdout)

            # 2. project.json strict 75% cap rejects 80.00% allocation (3h / 3.75h)
            pj.write_text(json.dumps({"prefix": "acme", "budget": {"devHours": 3.75, "devCapPct": 75}}), encoding="utf-8")
            res2 = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(backlog), "--profile", "B", "--check-all"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("Total allocation 80.00% exceeds cap 75%", res2.stdout)

            # 3. Overriding project.json cap (75% -> 90%) requires waiver, succeeds when provided
            res3a = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(backlog), "--profile", "B", "--max-cap-pct", "90", "--check-all"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res3a.returncode, 0)
            self.assertIn("exceeds project.json configured cap 75% without --cap-waiver-reason", res3a.stdout)

            res3b = subprocess.run(
                [
                    "python3",
                    str(VERIFY_BACKLOG),
                    "--backlog",
                    str(backlog),
                    "--profile",
                    "B",
                    "--max-cap-pct",
                    "90",
                    "--cap-waiver-reason",
                    "Separate bugfix budget",
                    "--check-all",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res3b.returncode, 0, res3b.stdout + res3b.stderr)
            self.assertIn("Waiver: Separate bugfix budget", res3b.stdout)

            # 4. Without project.json, CLI --max-cap-pct 96 succeeds without requiring a waiver
            pj.unlink()
            res4 = subprocess.run(
                [
                    "python3",
                    str(VERIFY_BACKLOG),
                    "--backlog",
                    str(backlog),
                    "--profile",
                    "B",
                    "--dev-budget",
                    "3.2",
                    "--max-cap-pct",
                    "96",
                    "--prefix",
                    "acme",
                    "--check-all",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res4.returncode, 0, res4.stdout + res4.stderr)
            self.assertIn("[cli]", res4.stdout)

            # 5. Invalid cap > 100% is rejected
            res5 = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(backlog), "--profile", "B", "--dev-budget", "3.2", "--max-cap-pct", "110", "--prefix", "acme"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res5.returncode, 0)
            self.assertIn("Invalid budget cap 110%: must be within (0, 100]", res5.stdout)

    def test_09_confidentiality_and_js_syntax(self):
        # 1. Verify Node script syntax cleanly
        pdf_script = SKILL_ROOT / "scripts" / "build_blueprint_pdf.mjs"
        chk = subprocess.run(["node", "--check", str(pdf_script)], capture_output=True, text=True)
        self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)

        # 2. Scan repo for internal agency, personal, credential path, or client-prefix leaks
        forbidden_tokens = [
            "@wgentech",
            "@wgtcore",
            "@rock.et",
            "WITH WGT",
            "badge-wgt",
            "tungpt_token",
            "/var/www/html/credentials",
            "JK-01-foundation",
        ]
        scan_roots = [
            SKILL_ROOT / "SKILL.md",
            SKILL_ROOT / "README.md",
            SKILL_ROOT / "AGENTS.md",
            *[p for d in ("scripts", "rules", "templates", "adapters", "examples", "references") for p in sorted((SKILL_ROOT / d).rglob("*")) if p.is_file()],
        ]
        leaks = []
        for f in scan_roots:
            txt = f.read_text(encoding="utf-8", errors="ignore")
            for tok in forbidden_tokens:
                if tok in txt:
                    leaks.append(f"{f.relative_to(SKILL_ROOT)}: {tok}")
        self.assertEqual(leaks, [], f"Confidentiality leaks found: {leaks}")

    def test_10_p0_script_fixes(self):
        # A. verify_backlog.py: hygiene/sync without --backlog, PROVISIONAL CONFIRMED, DECIDED vs prose, UI .html/.js
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            docs = root / "docs"
            (docs / "architecture").mkdir(parents=True)
            (docs / "tracking").mkdir(parents=True)
            (docs / "tasks").mkdir(parents=True)

            (docs / "01_spec.md").write_text("| `F-01` | Core | Active |\n", encoding="utf-8")
            (docs / "architecture/00_master_architecture.md").write_text(
                "Ref: F-01 | `PROVISIONAL CONFIRMED (OI-01)`\n", encoding="utf-8"
            )
            (docs / "tracking/open_items.md").write_text(
                "| Mã OI-NN | Vấn đề | Chủ sở hữu | Trạng thái | Ghi chú |\n"
                "|---|---|---|---|---|\n"
                "| `OI-01` | Earlier `WITH CLIENT` mention in prose | PM | `DECIDED` | Ok |\n",
                encoding="utf-8",
            )
            (docs / "clarification_matrix.md").write_text(
                "| `OI-01` | Earlier `WITH CLIENT` mention | PM | `DECIDED` |\n", encoding="utf-8"
            )

            res_sync = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--docs-root", str(docs), "--check-hygiene", "--check-sync"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_sync.returncode, 0, res_sync.stdout + res_sync.stderr)

            # UI_SCOPE_RE catches .html and src/*.js with FE=0h
            (docs / "tasks/backlog.md").write_text(
                "| **`T-01`** | Web page | A | `SCR-01` | `4h / 0h` | None | `READY` | `[ ]` | [T-01](./T-01-web.md) |\n",
                encoding="utf-8",
            )
            (docs / "tasks/T-01-web.md").write_text(
                "# T-01\n**Readiness:** `READY`\n**Effort:** BE `4h`, FE `0h`\n"
                "| Action | Path | Purpose |\n|---|---|---|\n| Create | `src/app.js` | UI |\n"
                "## Acceptance criteria\n- T-01-AC1: F-01\n## Verification\nV-01\n",
                encoding="utf-8",
            )
            res_ui = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(docs / "tasks/backlog.md"), "--profile", "A"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_ui.returncode, 0)
            self.assertIn("FE=0h", res_ui.stdout)

        # B. bootstrap_horizon_dx.py: A...B CI diff, staging push allowed, neutral email allowed, canonical project.json
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "dev@client-company.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Client Dev"], cwd=repo, check=True)
            (repo / "config").mkdir()
            (repo / "sections").mkdir()
            (repo / "config/settings_schema.json").write_text('[{"theme_name": "Horizon"}]', encoding="utf-8")
            (repo / "sections/header.liquid").write_text("base", encoding="utf-8")
            subprocess.run(
                ["python3", str(BOOTSTRAP_HORIZON), "--target", str(repo), "--prefix", "acme", "--branch", "staging"],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            pj = json.loads((repo / "project.json").read_text(encoding="utf-8"))
            self.assertEqual(pj.get("platform"), "shopify")
            self.assertIn("environment", pj)
            self.assertIn("platformAdapter", pj)
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "acme-01: base"], cwd=repo, check=True)
            (repo / "sections/header.liquid").write_text("modified vendor", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "acme-02: pr change"], cwd=repo, check=True)
            guard = subprocess.run(
                ["bash", "scripts/check-horizon-guard.sh", "HEAD~1...HEAD"],
                cwd=repo,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(guard.returncode, 0, "Horizon guard failed on A...B diff")
            self.assertIn("sections/header.liquid", guard.stdout)
            # validate-push on configured staging branch should not self-block
            subprocess.run(["git", "checkout", "-q", "-b", "staging"], cwd=repo, check=True)
            push_chk = subprocess.run(
                ["sh", ".husky/scripts/validate-push.sh"],
                cwd=repo,
                input="refs/heads/staging HEAD refs/heads/staging 0000000000000000000000000000000000000000\n",
                capture_output=True,
                text=True,
            )
            self.assertEqual(push_chk.returncode, 0, push_chk.stdout + push_chk.stderr)

        # C. audit_shopify_theme.py: JSONC CSS preserved, *-group.json detected, no local abs path leak
        with tempfile.TemporaryDirectory() as tmp:
            tdir = pathlib.Path(tmp) / "theme-sample"
            (tdir / "config").mkdir(parents=True)
            (tdir / "sections").mkdir(parents=True)
            (tdir / "config/settings_schema.json").write_text('[{"theme_name": "Horizon"}]', encoding="utf-8")
            (tdir / "config/settings_data.json").write_text(
                '// comment\n{"current":{"custom_css":"/* keep */ body{}","blocks":{"b1":{"type":"shopify://apps/klaviyo/blocks/form/1"}}}}',
                encoding="utf-8",
            )
            (tdir / "sections/header-group.json").write_text(
                '{"sections":{"hdr":{"blocks":{"blk":{"type":"shopify://apps/search/blocks/bar/2","disabled":false}}}}}',
                encoding="utf-8",
            )
            audit_script = SKILL_ROOT / "scripts" / "audit_shopify_theme.py"
            res_theme = subprocess.run(
                ["python3", str(audit_script), "--theme-dir", str(tdir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_theme.returncode, 0, res_theme.stdout + res_theme.stderr)
            self.assertNotIn(str(tdir), res_theme.stdout)
            self.assertIn("klaviyo", res_theme.stdout)
            self.assertIn("sections/header-group.json", res_theme.stdout)

    def test_11_p1_anchors_locale_and_schemas(self):
        def github_slug(heading: str) -> str:
            txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
            txt = txt.replace("`", "").strip().lower()
            txt = re.sub(r"[^\w\s-]", "", txt)
            return txt.replace(" ", "-")

        # 1. Self #anchor links in key templates resolve to real headings
        for rel in (
            "templates/01_core/template_blueprint.md",
            "templates/04_review/template_open_items.md",
            "templates/02_modular_architecture/template_master_architecture.md",
        ):
            raw = (SKILL_ROOT / rel).read_text(encoding="utf-8")
            body = re.sub(r"```.*?```", "", raw, flags=re.DOTALL)
            headings = {
                github_slug(m.group(1))
                for m in re.finditer(r"^#{1,6}\s+(.+)$", body, flags=re.MULTILINE)
            }
            for am in re.finditer(r"\]\(#([^)]+)\)", body):
                slug = am.group(1).strip().lower()
                self.assertIn(slug, headings, f"Broken anchor '#{slug}' in {rel}")

        # 2. project.json schema includes environment.locale
        cfg = json.loads((SKILL_ROOT / "templates/01_core/template_project_config.json").read_text(encoding="utf-8"))
        self.assertIn("locale", cfg.get("environment", {}))

        # 3. Clarification matrix §2 has Trạng thái column
        cm_txt = (SKILL_ROOT / "templates/04_review/template_clarification_matrix.md").read_text(encoding="utf-8")
        self.assertRegex(cm_txt, r"\|\s*Chủ sở hữu\s*\|\s*Trạng thái\s*\|\s*Mã `OI-NN`\s*\|")

        # 4. Task template links docs-relative ../01_spec.md (not ../../01_spec.md)
        task_tpl = (SKILL_ROOT / "templates/05_execution/template_task.md").read_text(encoding="utf-8")
        self.assertIn("(../01_spec.md)", task_tpl)
        self.assertNotIn("(../../01_spec.md)", task_tpl)

        # 5. Seed data matrix contains no hardcoded default password or .local accounts
        seed_tpl = (SKILL_ROOT / "templates/03_components/template_seed_data_matrix.md").read_text(encoding="utf-8")
        self.assertNotIn("DevPass@123", seed_tpl)
        self.assertNotIn("@system.local", seed_tpl)

    def test_12_shopify_adapter_completeness(self):
        # 1. Shopify preset JSON aligns with canonical template_project_config schema + platformAdapter.shopify
        sh_cfg_path = SKILL_ROOT / "adapters/shopify/template_shopify_project_config.json"
        self.assertTrue(sh_cfg_path.is_file())
        sh_cfg = json.loads(sh_cfg_path.read_text(encoding="utf-8"))
        self.assertEqual(sh_cfg.get("platform"), "shopify")
        self.assertIn("locale", sh_cfg.get("environment", {}))
        self.assertIn("devCapPct", sh_cfg.get("budget", {}))
        sp = sh_cfg.get("platformAdapter", {}).get("shopify", {})
        for k in ("storeDomain", "plan", "liveThemeId", "stagingThemeId"):
            self.assertIn(k, sp)

        # 2. SHOPIFY_EXTENSIBILITY_AND_API.md covers core enterprise production topics
        ext_path = SKILL_ROOT / "adapters/shopify/SHOPIFY_EXTENSIBILITY_AND_API.md"
        self.assertTrue(ext_path.is_file())
        ext_txt = ext_path.read_text(encoding="utf-8")
        for needle in (
            "Plan Capability",
            "Shopify Functions",
            "App Proxy",
            "Bulk Operations",
            "X-Shopify-Webhook-Id",
            "Translate & Adapt",
            "Theme JSON Drift",
        ):
            self.assertIn(needle, ext_txt)

        # 3. HORIZON_GOTCHAS.md includes OS 2.0 blueprint patterns & 5-section cap
        hg_txt = (SKILL_ROOT / "adapters/shopify/HORIZON_GOTCHAS.md").read_text(encoding="utf-8")
        self.assertIn("Section Rendering API", hg_txt)
        self.assertIn("5 section ID", hg_txt)
        self.assertIn("content_for 'block'", hg_txt)

        # 4. SHOPIFY_PLAYBOOK.md places Brownfield Liquid audit under Section 0 (item 9) cleanly
        pb_txt = (SKILL_ROOT / "adapters/shopify/SHOPIFY_PLAYBOOK.md").read_text(encoding="utf-8")
        self.assertIn("9. **Brownfield Liquid Snippet Callers", pb_txt)
        self.assertNotIn("7. **Brownfield Liquid Snippet Callers", pb_txt)

    def test_13_horizon_guard_feature_branch_and_fragment_patterns(self):
        # 1. Feature branch auto-detects merge-base with deployBranch even when no base arg is passed
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            subprocess.run(["git", "init", "-q", "-b", "rebuild"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test Dev"], cwd=repo, check=True)
            (repo / "config").mkdir()
            (repo / "sections").mkdir()
            (repo / "templates").mkdir()
            (repo / "config/settings_schema.json").write_text('[{"theme_name": "Horizon"}]', encoding="utf-8")
            (repo / "sections/header.liquid").write_text("base", encoding="utf-8")
            subprocess.run(
                ["python3", str(BOOTSTRAP_HORIZON), "--target", str(repo), "--prefix", "acme", "--branch", "rebuild"],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "acme-01: base"], cwd=repo, check=True)

            # Branch off rebuild and commit an unallowed templates/product.acme-m2m.liquid
            # Use >70KB settings_schema.json to ensure pipefail + grep -q never triggers SIGPIPE false-skip
            (repo / "config/settings_schema.json").write_text(
                '[{"theme_name": "Horizon"}, {"name": "Filler", "pad": "' + ("x" * 75000) + '"}]',
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "--amend", "--no-edit"], cwd=repo, check=True)
            subprocess.run(["git", "checkout", "-q", "-b", "acme-02-feature"], cwd=repo, check=True)
            (repo / "templates/product.acme-m2m.liquid").write_text("{% layout none %}", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "acme-02: alt liquid template"], cwd=repo, check=True)

            guard = subprocess.run(
                ["bash", "scripts/check-horizon-guard.sh"],
                cwd=repo,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(guard.returncode, 0, "Auto-base guard failed to catch committed violation on feature branch")
            self.assertIn("templates/product.acme-m2m.liquid", guard.stdout)

            # Adding trailing acme_ group to config/settings_schema.json passes
            subprocess.run(["git", "reset", "--hard", "rebuild", "-q"], cwd=repo, check=True)
            (repo / "config/settings_schema.json").write_text(
                '[{"theme_name": "Horizon"}, {"name": "Filler", "pad": "' + ("x" * 75000) + '"}, {"name": "Acme", "settings": [{"id": "acme_flag", "type": "checkbox"}]}]',
                encoding="utf-8",
            )
            (repo / "sections/acme-modal.liquid").write_text("<div></div>", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "acme-03: section + settings"], cwd=repo, check=True)
            guard_ok = subprocess.run(
                ["bash", "scripts/check-horizon-guard.sh"],
                cwd=repo,
                capture_output=True,
                text=True,
            )
            self.assertEqual(guard_ok.returncode, 0, guard_ok.stdout + guard_ok.stderr)

        # 2. Docs cover cross-page Section Rendering + drawer/portal showModal/trapFocus handoff
        hg_txt = (SKILL_ROOT / "adapters/shopify/HORIZON_GOTCHAS.md").read_text(encoding="utf-8")
        self.assertIn("Cross-Page Fragment Fetching", hg_txt)
        self.assertIn("showModal()", hg_txt)
        self.assertIn("trapFocus", hg_txt)
        pb_hub = (SKILL_ROOT / "templates/02_modular_architecture/profiles/profile_b_storefront_hub.md").read_text(encoding="utf-8")
        self.assertIn("Modal / Drawer Stacking & Cross-Page Fragment Contract", pb_hub)

    def test_14_horizon_guard_real_fidelity_and_scaffolds(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            subprocess.run(["git", "init", "-q", "-b", "rebuild"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test Dev"], cwd=repo, check=True)
            (repo / "config").mkdir()
            (repo / "locales").mkdir()
            (repo / "layout").mkdir()
            (repo / "templates").mkdir()
            (repo / "config/settings_schema.json").write_text('[{"theme_name": "Horizon"}]', encoding="utf-8")
            (repo / "locales/en.default.json").write_text(
                '/*\n * Auto-generated comment\n */\n{\n  "docs_url": "https://example.com",\n  "general": {\n    "ok": "OK"\n  }\n}\n',
                encoding="utf-8",
            )
            (repo / "layout/theme.liquid").write_text("<html>\n<head>\n</head>\n<body></body>\n</html>\n", encoding="utf-8")

            subprocess.run(
                [
                    "python3",
                    str(BOOTSTRAP_HORIZON),
                    "--target",
                    str(repo),
                    "--prefix",
                    "acme",
                    "--branch",
                    "rebuild",
                    "--with-package-json",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )

            # 1. Scaffolded DX configs exist and are syntactically valid
            for rel in (
                ".theme-check.yml",
                "eslint.config.mjs",
                ".prettierrc.json",
                ".prettierignore",
                ".github/workflows/ci-pr.yml",
                "package.json",
            ):
                self.assertTrue((repo / rel).is_file(), f"Missing scaffolded file: {rel}")

            json.loads((repo / ".prettierrc.json").read_text(encoding="utf-8"))
            pkg = json.loads((repo / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["name"], "acme-shopify-theme")
            self.assertIn("acme-*.js", pkg["scripts"]["lint"])

            mjs_chk = subprocess.run(["node", "--check", str(repo / "eslint.config.mjs")], capture_output=True, text=True)
            self.assertEqual(mjs_chk.returncode, 0, mjs_chk.stdout + mjs_chk.stderr)

            ci_txt = (repo / ".github/workflows/ci-pr.yml").read_text(encoding="utf-8")
            self.assertIn("${{ github.base_ref }}", ci_txt)
            self.assertNotIn("${{{{", ci_txt)
            self.assertIn("- rebuild", ci_txt)

            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "acme-01: base"], cwd=repo, check=True)

            # 2. JSONC locales check
            subprocess.run(["git", "checkout", "-q", "-b", "acme-02-locales"], cwd=repo, check=True)
            (repo / "locales/en.default.json").write_text(
                '/*\n * Auto-generated comment\n */\n{\n  "docs_url": "https://example.com",\n  "general": {\n    "ok": "OK"\n  },\n  "acme": {\n    "hello": "Hi"\n  }\n}\n',
                encoding="utf-8",
            )
            (repo / "locales/vi.json").write_text('{"acme": {"hello": "Chao"}}', encoding="utf-8")
            res_loc_ok = subprocess.run(["bash", "scripts/check-horizon-guard.sh"], cwd=repo, capture_output=True, text=True)
            self.assertEqual(res_loc_ok.returncode, 0, res_loc_ok.stdout + res_loc_ok.stderr)

            (repo / "locales/en.default.json").write_text(
                '/*\n * Auto-generated comment\n */\n{\n  "docs_url": "https://example.com",\n  "general": {\n    "ok": "Changed"\n  },\n  "acme": {\n    "hello": "Hi"\n  }\n}\n',
                encoding="utf-8",
            )
            res_loc_fail = subprocess.run(["bash", "scripts/check-horizon-guard.sh"], cwd=repo, capture_output=True, text=True)
            self.assertNotEqual(res_loc_fail.returncode, 0)
            self.assertIn("locales/en.default.json", res_loc_fail.stdout)

            # 3. templates/robots.txt.liquid allowed vs alternate templates/*.liquid blocked with Section Rendering hint
            subprocess.run(["git", "reset", "--hard", "rebuild", "-q"], cwd=repo, check=True)
            (repo / "templates/robots.txt.liquid").write_text("User-agent: *\n", encoding="utf-8")
            subprocess.run(["git", "add", "templates/robots.txt.liquid"], cwd=repo, check=True)
            res_robots = subprocess.run(["bash", "scripts/check-horizon-guard.sh"], cwd=repo, capture_output=True, text=True)
            self.assertEqual(res_robots.returncode, 0, res_robots.stdout + res_robots.stderr)

            (repo / "templates/product.acme-view.liquid").write_text("{% layout none %}", encoding="utf-8")
            subprocess.run(["git", "add", "templates/product.acme-view.liquid"], cwd=repo, check=True)
            res_alt = subprocess.run(["bash", "scripts/check-horizon-guard.sh"], cwd=repo, capture_output=True, text=True)
            self.assertNotEqual(res_alt.returncode, 0)
            self.assertIn("templates/product.acme-view.liquid", res_alt.stdout)
            self.assertIn("Section Rendering API", res_alt.stdout)

            # 4. HORIZON-VENDOR-DELTA.md insertion cap (<= 40 passes, > 40 fails)
            subprocess.run(["git", "reset", "--hard", "rebuild", "-q"], cwd=repo, check=True)
            (repo / "docs/HORIZON-VENDOR-DELTA.md").write_text(
                "| File | Reason | Task |\n|---|---|---|\n| `layout/theme.liquid` | Head hook | T-01 |\n",
                encoding="utf-8",
            )
            (repo / "layout/theme.liquid").write_text(
                "<html>\n<head>\n{% render 'acme-head' %}\n</head>\n<body></body>\n</html>\n",
                encoding="utf-8",
            )
            res_cap_ok = subprocess.run(["bash", "scripts/check-horizon-guard.sh"], cwd=repo, capture_output=True, text=True)
            self.assertEqual(res_cap_ok.returncode, 0, res_cap_ok.stdout + res_cap_ok.stderr)

            extra_lines = "\n".join(f"<!-- line {i} -->" for i in range(50))
            (repo / "layout/theme.liquid").write_text(
                f"<html>\n<head>\n{extra_lines}\n</head>\n<body></body>\n</html>\n",
                encoding="utf-8",
            )
            res_cap_fail = subprocess.run(["bash", "scripts/check-horizon-guard.sh"], cwd=repo, capture_output=True, text=True)
            self.assertNotEqual(res_cap_fail.returncode, 0)
            self.assertIn("exceeds insertion cap", res_cap_fail.stdout)

    def test_15_v28_web_dev_first_and_field_backports(self):
        # 1. verify_backlog.py parses flexible header-mapped backlog tables (7 cols, reordered, no backticks) + ALTER TABLE ADD COLUMN
        with tempfile.TemporaryDirectory() as tmp:
            docs = pathlib.Path(tmp) / "docs"
            (docs / "architecture").mkdir(parents=True)
            (docs / "tasks").mkdir(parents=True)
            (docs / "01_spec.md").write_text("| `F-01` | Core Migration | Active |\n", encoding="utf-8")
            (docs / "architecture/00_master_architecture.md").write_text(
                "Ref: F-01\n```sql\n"
                "CREATE TABLE orders (id BIGINT PRIMARY KEY);\n"
                "ALTER TABLE orders ADD COLUMN deleted_at TIMESTAMPTZ, ADD COLUMN IF NOT EXISTS external_ref VARCHAR(64);\n"
                "```\n",
                encoding="utf-8",
            )
            (docs / "tasks/backlog.md").write_text(
                "| Task ID | Title | Spec File | Effort (BE / FE) | Readiness | Status | Group |\n"
                "|---|---|---|---|---|---|---|\n"
                "| **`T-01`** | Alter orders | [T-01](./T-01-alter.md) | 4h / 0h | `READY` | `[ ]` | A |\n",
                encoding="utf-8",
            )
            (docs / "tasks/T-01-alter.md").write_text(
                "# T-01\n**Readiness:** `READY`\n**Effort:** BE `4h`, FE `0h`\n"
                "```sql\nCREATE TABLE orders (id BIGINT, deleted_at TIMESTAMPTZ, external_ref VARCHAR(64));\n```\n"
                "## Acceptance criteria\n- T-01-AC1: F-01\n## Verification\nV-01 / V-02\n",
                encoding="utf-8",
            )
            res_ok = subprocess.run(
                [
                    "python3",
                    str(VERIFY_BACKLOG),
                    "--backlog",
                    str(docs / "tasks/backlog.md"),
                    "--profile",
                    "A",
                    "--dev-budget",
                    "10",
                    "--check-all",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)

            # Verify unknown column NOT in CREATE/ALTER still fails DDL drift
            (docs / "tasks/T-01-alter.md").write_text(
                "# T-01\n**Readiness:** `READY`\n**Effort:** BE `4h`, FE `0h`\n"
                "```sql\nALTER TABLE orders ADD COLUMN ghost_col TEXT;\n```\n"
                "## Acceptance criteria\n- T-01-AC1: F-01\n## Verification\nV-01 / V-02\n",
                encoding="utf-8",
            )
            res_drift = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(docs / "tasks/backlog.md"), "--profile", "A", "--check-consistency"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_drift.returncode, 0)
            self.assertIn("DDL column drift: 'orders.ghost_col'", res_drift.stdout)

        # 2. v2.8.0 docs & field backports parity checks
        mig_tpl = (SKILL_ROOT / "templates/03_components/template_data_migration.md").read_text(encoding="utf-8")
        for needle in ("FORBIDDEN_STORES", "Delta Sync", "RECONCILIATION MATRIX", "301"):
            self.assertIn(needle, mig_tpl)

        r02 = (SKILL_ROOT / "rules/02_database_data_integrity_rules.md").read_text(encoding="utf-8")
        r06 = (SKILL_ROOT / "rules/06_security_compliance_rules.md").read_text(encoding="utf-8")
        self.assertIn("QR-PV-02", r02)
        self.assertIn("Anonymization", r06)
        self.assertIn("Crypto-shredding", r06)

        qr_tpl = (SKILL_ROOT / "templates/03_components/template_quality_requirements.md").read_text(encoding="utf-8")
        self.assertIn("QR-PF-04", qr_tpl)
        self.assertIn("QR-PF-05", qr_tpl)

        bp_tpl = (SKILL_ROOT / "templates/01_core/template_blueprint.md").read_text(encoding="utf-8")
        ag_tpl = (SKILL_ROOT / "templates/01_core/template_project_agents_md.md").read_text(encoding="utf-8")
        self.assertIn("Profile-Aware Pruning", bp_tpl)
        self.assertIn("Single Env Source", ag_tpl)

        pb_txt = (SKILL_ROOT / "adapters/shopify/SHOPIFY_PLAYBOOK.md").read_text(encoding="utf-8")
        hg_txt = (SKILL_ROOT / "adapters/shopify/HORIZON_GOTCHAS.md").read_text(encoding="utf-8")
        bs_txt = (SKILL_ROOT / "scripts/bootstrap_horizon_dx.py").read_text(encoding="utf-8")
        self.assertIn("Unlisted", pb_txt)
        self.assertIn("ValidSettingsKey", hg_txt)
        self.assertIn("config/settings_data.json", hg_txt)
        self.assertIn("templates/**/*.json", bs_txt)

    def test_16_horizon_conventions_validator_and_agents_guardrails(self):
        # 1. Scaffolded check-horizon-conventions.py catches violations and honors lint-allow
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            (repo / "config").mkdir()
            (repo / "sections").mkdir()
            (repo / "templates").mkdir()
            (repo / "assets").mkdir()
            (repo / "config/settings_schema.json").write_text('[{"theme_name": "Horizon"}]', encoding="utf-8")
            subprocess.run(
                [
                    "python3",
                    str(BOOTSTRAP_HORIZON),
                    "--target",
                    str(repo),
                    "--prefix",
                    "acme",
                    "--branch",
                    "rebuild",
                    "--with-package-json",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            conv_script = repo / "scripts/check-horizon-conventions.py"
            self.assertTrue(conv_script.is_file())
            pkg = json.loads((repo / "package.json").read_text(encoding="utf-8"))
            self.assertIn("horizon:conventions", pkg["scripts"])
            self.assertIn("horizon:conventions", pkg["scripts"]["quality"])

            # Bad section + bad JS + bad JSON template GID
            (repo / "sections/acme-bad.liquid").write_text(
                "{%- doc -%}bad in section{%- enddoc -%}\n"
                "{% for block in section.blocks %}{{ block.id }}{% endfor %}\n"
                "{% schema %}\n"
                '{"name": "This Name Is Far Longer Than 25 Chars", "settings": [{"id": "bad_range", "type": "range", "min": 0, "max": 200, "step": 1}, {"id": "bad_url", "type": "url", "default": "/"}]}'
                "\n{% endschema %}\n",
                encoding="utf-8",
            )
            (repo / "assets/acme-bad.js").write_text(
                "class AcmeEl extends HTMLElement { connectedCallback() { window.addEventListener('resize', () => {}); } }\n",
                encoding="utf-8",
            )
            (repo / "templates/index.json").write_text(
                '/* auto */\n{"sections":{"s":{"settings":{"item":"gid://shopify/Product/123"}}}}\n',
                encoding="utf-8",
            )
            res_bad = subprocess.run(["python3", str(conv_script)], capture_output=True, text=True)
            self.assertNotEqual(res_bad.returncode, 0)
            for err_tok in (
                "{% doc %}",
                "section.blocks",
                "exceeds 25 chars",
                "steps (> 100 limit)",
                "must not define 'default'",
                "connectedCallback without disconnectedCallback",
                "addEventListener without",
                "stores GID",
            ):
                self.assertIn(err_tok, res_bad.stdout, f"Missing '{err_tok}' in:\n{res_bad.stdout}")

            # Clean files + lint-allow pass
            (repo / "sections/acme-bad.liquid").write_text(
                "{%- comment -%}ok{%- endcomment -%}\n"
                "{% content_for 'blocks' %}\n"
                "{% stylesheet %}.x { color: red !important; /* lint-allow: important - third party override */ }{% endstylesheet %}\n"
                "{% schema %}\n"
                '{"name": "Acme Hero", "settings": [{"id": "acme_gap", "type": "range", "min": 0, "max": 100, "step": 1}]}'
                "\n{% endschema %}\n",
                encoding="utf-8",
            )
            (repo / "assets/acme-bad.js").write_text(
                "/* lint-allow: listener - document lifetime */\n"
                "class AcmeEl extends HTMLElement { connectedCallback() { window.addEventListener('resize', () => {}); } disconnectedCallback() {} }\n",
                encoding="utf-8",
            )
            (repo / "templates/index.json").write_text(
                '/* auto */\n{"sections":{"s":{"settings":{"item":"handle-only"}}}}\n',
                encoding="utf-8",
            )
            res_ok = subprocess.run(["python3", str(conv_script)], capture_output=True, text=True)
            self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)

        # 2. template_project_agents_md.md & Rule 09 include Dev guardrails & pragmatic doc-sync
        ag_tpl = (SKILL_ROOT / "templates/01_core/template_project_agents_md.md").read_text(encoding="utf-8")
        for needle in ("Dev Operational Guardrails", "codePrefix", "Pragmatic Dev Doc-Sync Rule", "Current state only"):
            self.assertIn(needle, ag_tpl)
        r09 = (SKILL_ROOT / "rules/09_change_request_evolution_rules.md").read_text(encoding="utf-8")
        self.assertIn("Code Comments = Current State Only", r09)

    def test_17_v282_shopify_catalogue_markets_and_templates(self):
        pb_txt = (SKILL_ROOT / "adapters/shopify/SHOPIFY_PLAYBOOK.md").read_text(encoding="utf-8")
        for needle in (
            "Native-First Rule",
            "Catalogue-Only",
            "custom.markets",
            "Shopify Forms + Shopify Flow",
            "FAQPage",
        ):
            self.assertIn(needle, pb_txt)

        hg_txt = (SKILL_ROOT / "adapters/shopify/HORIZON_GOTCHAS.md").read_text(encoding="utf-8")
        for needle in (
            "Structured Data Override",
            "FAQPage",
            "Country Selector Placement",
            "Dev-Store Free Plan",
        ):
            self.assertIn(needle, hg_txt)

        spec_txt = (SKILL_ROOT / "templates/01_core/template_spec.md").read_text(encoding="utf-8")
        self.assertIn("Scope Changes vs SOW Delta", spec_txt)

        hub_b_txt = (SKILL_ROOT / "templates/02_modular_architecture/profiles/profile_b_storefront_hub.md").read_text(encoding="utf-8")
        self.assertIn("Pre-Transfer Gate", hub_b_txt)

        scr_txt = (SKILL_ROOT / "templates/03_components/template_screen_spec.md").read_text(encoding="utf-8")
        self.assertIn("Client Configurability", scr_txt)

        mig_txt = (SKILL_ROOT / "templates/03_components/template_data_migration.md").read_text(encoding="utf-8")
        self.assertIn("hreflang", mig_txt)
        self.assertIn("External & Physical Asset Continuity", mig_txt)

        rel_txt = (SKILL_ROOT / "templates/04_review/template_release_rollback_runbook.md").read_text(encoding="utf-8")
        self.assertIn("Approver, Holiday & Transfer Readiness Gate", rel_txt)

        # Ensure templates stay platform-neutral (no vendor-specific additions leaked)
        for txt in (spec_txt, hub_b_txt, scr_txt, mig_txt, rel_txt):
            self.assertNotIn("BoomGate", txt)
            self.assertNotIn("Shopify Forms", txt)

    def test_18_v290_task_variants_qa_subtask_and_complexity(self):
        full_tpl = (SKILL_ROOT / "templates/05_execution/template_task.md").read_text(encoding="utf-8")
        lite_tpl = (SKILL_ROOT / "templates/05_execution/template_task_lite.md").read_text(encoding="utf-8")
        qa_tpl = (SKILL_ROOT / "templates/05_execution/template_qa_subtask.md").read_text(encoding="utf-8")
        bp_ref = (SKILL_ROOT / "references/reasoning_slicing_rollout.md").read_text(encoding="utf-8")

        for needle in ("**Variant:** FULL", "**Complexity:**", "## Out of scope", "## Internal notes (Do not send to client)", "process-task"):
            self.assertIn(needle, full_tpl)
        for needle in ("**Variant:** LITE", "**Complexity:**", "## Out of scope", "## Internal notes (Do not send to client)"):
            self.assertIn(needle, lite_tpl)
        for needle in ("**Variant:** QA", "**Parent Task:**", "## Test matrix", "100%", "~30%", "## Internal notes (Do not send to client)"):
            self.assertIn(needle, qa_tpl)
        for needle in ("Partner Blueprint Mode", "Tracker Sync Parity", "1-1 QA sub-ticket"):
            self.assertIn(needle, bp_ref)

        # Ensure zero agency/client leaks in new/edited templates
        for txt in (full_tpl, lite_tpl, qa_tpl, bp_ref):
            for banned in ("wgtcore", "wgentech", "30 seconds", "3ssm", "overdose"):
                self.assertNotIn(banned, txt.lower())

        # verify_backlog.py: LITE 1.5h passes, invalid Complexity fails, QA total prints
        with tempfile.TemporaryDirectory() as tmp:
            docs = pathlib.Path(tmp) / "docs"
            (docs / "tasks").mkdir(parents=True)
            (docs / "tasks/T-01-config.md").write_text(
                "# T-01 · Config\n"
                "**Variant:** LITE\n"
                "**Complexity:** 2 - Low\n"
                "**Readiness:** READY\n"
                "**Effort:** BE `1.5h`, FE `0h`, QA `0.5h`\n"
                "## Acceptance criteria\n- T-01-AC1: ok\n"
                "## Verification\n- V-01/V-02 ok\n",
                encoding="utf-8",
            )
            (docs / "tasks/backlog.md").write_text(
                "| Mã Task | Tiêu đề | Complexity | Effort (`BE / FE`) | File |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| **`T-01`** | Config | `2 - Low` | `1.5h / 0h` | [T-01](./T-01-config.md) |\n",
                encoding="utf-8",
            )
            res_ok = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(docs / "tasks/backlog.md"), "--profile", "B", "--dev-budget", "10"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)
            self.assertIn("QA=0.5h", res_ok.stdout)

            # Invalid Complexity should fail
            (docs / "tasks/T-01-config.md").write_text(
                "# T-01 · Config\n"
                "**Variant:** LITE\n"
                "**Complexity:** Extreme\n"
                "**Readiness:** READY\n"
                "**Effort:** BE `1.5h`, FE `0h`\n"
                "## Acceptance criteria\n- T-01-AC1: ok\n"
                "## Verification\n- V-01/V-02 ok\n",
                encoding="utf-8",
            )
            res_bad = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(docs / "tasks/backlog.md"), "--profile", "B"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_bad.returncode, 0)
            self.assertIn("invalid Complexity", res_bad.stdout + res_bad.stderr)

    def test_19_v210_slice_cap_ai_boundary_and_partner_audit(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("verify_backlog", VERIFY_BACKLOG)
        vb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vb)

        self.assertEqual(vb.parse_screen_codes("SCR-05/07/08/09"), ["SCR-05", "SCR-07", "SCR-08", "SCR-09"])
        self.assertEqual(vb.parse_screen_codes("SCR-01..03, SCR-05"), ["SCR-01", "SCR-02", "SCR-03", "SCR-05"])

        audit_tpl = (SKILL_ROOT / "templates/04_review/template_partner_blueprint_audit.md").read_text(encoding="utf-8")
        bp_ref = (SKILL_ROOT / "references/reasoning_slicing_rollout.md").read_text(encoding="utf-8")
        self.assertIn("Partner Blueprint Audit", audit_tpl)
        self.assertIn("AI-Discount Boundary", bp_ref)
        self.assertIn("15%", bp_ref)
        for banned in ("wgtcore", "wgentech", "30 seconds", "3ssm", "overdose"):
            self.assertNotIn(banned, audit_tpl.lower())

        with tempfile.TemporaryDirectory() as tmp:
            docs = pathlib.Path(tmp) / "docs"
            (docs / "tasks").mkdir(parents=True)
            (docs / "tracking").mkdir(parents=True)
            (docs / "tracking/open_items.md").write_text(
                "| ID | Topic | Status |\n| --- | --- | --- |\n| `OI-01` | Copy | `DECIDED` |\n",
                encoding="utf-8",
            )
            # 1) 4 static 2-Low pages PASS with Reserve Pool
            (docs / "tasks/T-01-static.md").write_text(
                "# T-01 · Static\n**Variant:** FULL\n**Complexity:** 2 - Low\n**Readiness:** READY\n"
                "**Effort:** BE `0h`, FE `6h`\n**Screens:** SCR-05/07/08/09\n"
                "## Out of scope\n- Extra\n## Acceptance criteria\n- T-01-AC1: ok\n"
                "## Verification\n- V-02\n## Internal notes (Do not send to client)\n- WBS 1\n",
                encoding="utf-8",
            )
            (docs / "tasks/backlog.md").write_text(
                "Quỹ dự phòng Dev: 2h\n\n"
                "| Mã Task | Title | Effort (`BE / FE`) | File |\n| --- | --- | --- | --- |\n"
                "| **`T-01`** | Static | `0h / 6h` | [T-01](./T-01-static.md) |\n",
                encoding="utf-8",
            )
            ok = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(docs / "tasks/backlog.md"), "--profile", "B", "--check-packaging"],
                capture_output=True, text=True,
            )
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

            # 2) 3 Medium screens without waiver + DRAFT pointing to DECIDED OI-01 + missing Reserve/UAT must FAIL
            (docs / "tasks/T-01-static.md").write_text(
                "# T-01 · Complex\n**Variant:** FULL\n**Complexity:** 3 - Medium\n**Readiness:** DRAFT (OI-01)\n"
                "**Effort:** BE `0h`, FE `6h`\n**Screens:** SCR-01, SCR-02, SCR-03\n"
                "## Acceptance criteria\n- T-01-AC1: ok\n## Verification\n- V-02\n",
                encoding="utf-8",
            )
            (docs / "tasks/backlog.md").write_text(
                "| Mã Task | Title | Effort (`BE / FE`) | File |\n| --- | --- | --- | --- |\n"
                "| **`T-01`** | Complex | `0h / 6h` | [T-01](./T-01-static.md) |\n",
                encoding="utf-8",
            )
            bad = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(docs / "tasks/backlog.md"), "--profile", "B", "--check-packaging"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(bad.returncode, 0)
            out = bad.stdout + bad.stderr
            self.assertIn("exceeds slice cap 2", out)
            self.assertIn("missing '## Out of scope'", out)
            self.assertIn("missing '## Internal notes'", out)
            self.assertIn("already DECIDED", out)
            self.assertIn("missing both a documented Reserve Pool", out)

            # 3) Adding Slice-Waiver clears the slice cap error
            (docs / "tasks/T-01-static.md").write_text(
                "# T-01 · Complex\n**Variant:** FULL\n**Complexity:** 3 - Medium\n**Readiness:** READY\n"
                "**Slice-Waiver:** Shared single-template layout\n"
                "**Effort:** BE `0h`, FE `6h`\n**Screens:** SCR-01, SCR-02, SCR-03\n"
                "## Out of scope\n- Extra\n## Acceptance criteria\n- T-01-AC1: ok\n"
                "## Verification\n- V-02\n## Internal notes (Do not send to client)\n- WBS 1\n",
                encoding="utf-8",
            )
            (docs / "tasks/backlog.md").write_text(
                "Reserve Pool: 2h\n\n| Mã Task | Title | Effort (`BE / FE`) | File |\n| --- | --- | --- | --- |\n"
                "| **`T-01`** | Complex | `0h / 6h` | [T-01](./T-01-static.md) |\n",
                encoding="utf-8",
            )
            ok2 = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(docs / "tasks/backlog.md"), "--profile", "B", "--check-packaging"],
                capture_output=True, text=True,
            )
            self.assertEqual(ok2.returncode, 0, ok2.stdout + ok2.stderr)

    def test_20_v211_companion_workspace_cold_arb_and_horizon_gotchas(self):
        skill_path = SKILL_ROOT / "SKILL.md"
        skill_txt = skill_path.read_text(encoding="utf-8")
        self.assertLessEqual(len(skill_txt.splitlines()), 120, "SKILL.md exceeded 120 lines")
        self.assertLess(skill_path.stat().st_size, 20000, "SKILL.md exceeded 20KB")
        for needle in ("cold-start", "githooks", "In-Repo Local Blueprint Workspace", "--out", "100% UAT/Handover"):
            self.assertIn(needle, skill_txt)

        hg_txt = (SKILL_ROOT / "adapters/shopify/HORIZON_GOTCHAS.md").read_text(encoding="utf-8")
        for needle in (
            "theme-check-baseline.json",
            "Stylesheet Subsetting",
            "product.url",
            "Global Catalogue Leak Guard",
            "variant-picker.js",
            "context.<market>.json",
        ):
            self.assertIn(needle, hg_txt)

        bp_ref = (SKILL_ROOT / "references/reasoning_slicing_rollout.md").read_text(encoding="utf-8")
        for needle in (
            "Cold-Start Subagent Enforcement",
            ".husky/",
            "In-Repo Local Blueprint Workspace",
            ".git/info/exclude",
            "Canonical BID",
            "100%",
        ):
            self.assertIn(needle, bp_ref)

        audit_tpl = (SKILL_ROOT / "templates/04_review/template_partner_blueprint_audit.md").read_text(encoding="utf-8")
        for needle in ("Implementation-Ready", "VENDOR-DELTA.md", ".git/info/exclude", "githooks"):
            self.assertIn(needle, audit_tpl)

        changelog_txt = (SKILL_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## `v2.11.0`", changelog_txt)

        # Ensure zero agency/client leaks in updated files
        for name, txt in (
            ("SKILL.md", skill_txt),
            ("HORIZON_GOTCHAS.md", hg_txt),
            ("reasoning_slicing_rollout.md", bp_ref),
            ("template_partner_blueprint_audit.md", audit_tpl),
            ("CHANGELOG.md", changelog_txt),
        ):
            low = txt.lower()
            for banned in ("wgtcore", "wgentech", "30 seconds", "3ssm", "overdose", "jennyktran", "jenyktran"):
                self.assertNotIn(banned, low, f"Confidentiality leak '{banned}' in {name}")

    def test_21_v212_partner_map_in_repo_local_blueprint_and_neutrality(self):
        # 1. Strict neutrality check: zero project/agency leaks anywhere, and zero vendor/stack lock-in in neutral templates/scaffolder
        neutral_core_files = [
            BOOTSTRAP_LOCAL_BP,
            VERIFY_BACKLOG,
            SKILL_ROOT / "templates/04_review/template_scope_conflicts.md",
            SKILL_ROOT / "templates/05_execution/template_tracker_scope_map.md",
            SKILL_ROOT / "templates/05_execution/template_partner_ticket_spec.md",
            SKILL_ROOT / "templates/04_review/template_open_items.md",
            SKILL_ROOT / "templates/04_review/template_access_checklist.md",
            SKILL_ROOT / "templates/03_components/template_data_migration.md",
            SKILL_ROOT / "rules/05_frontend_ux_state_rules.md",
            SKILL_ROOT / "rules/06_security_compliance_rules.md",
            SKILL_ROOT / "rules/07_field_execution_discrepancy_rules.md",
        ]
        banned_project_tokens = (
            "wgtcore",
            "wgentech",
            "30 seconds",
            "3ssm",
            "overdose",
            "jennyktran",
            "jenyktran",
            "divine",
            "boomgate",
            "swym",
            "bucks",
        )
        for p in neutral_core_files + [
            SKILL_ROOT / "adapters/shopify/SHOPIFY_PLAYBOOK.md",
            SKILL_ROOT / "adapters/shopify/HORIZON_GOTCHAS.md",
            SKILL_ROOT / "CHANGELOG.md",
        ]:
            low = p.read_text(encoding="utf-8").lower()
            for tok in banned_project_tokens:
                self.assertNotIn(tok, low, f"Project/agency leak '{tok}' found in {p.relative_to(SKILL_ROOT)}")

        # Ensure the 3 new Partner Mode templates & local blueprint scaffolder stay 100% stack- and tracker-neutral
        for p in (
            BOOTSTRAP_LOCAL_BP,
            SKILL_ROOT / "templates/04_review/template_scope_conflicts.md",
            SKILL_ROOT / "templates/05_execution/template_tracker_scope_map.md",
            SKILL_ROOT / "templates/05_execution/template_partner_ticket_spec.md",
        ):
            low = p.read_text(encoding="utf-8").lower()
            for stack_tok in ("myshopify", "liquid", "horizon", "metafield", "metaobject", "clickup", "teamwork", "jira"):
                self.assertNotIn(stack_tok, low, f"Stack/tracker coupling '{stack_tok}' leaked into neutral {p.name}")

        # 2. bootstrap_local_blueprint.py scaffolds directly inside root project (tasks/_blueprint/) with 0 git leak & 0 .gitignore edit
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "partner-app"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Dev"], cwd=repo, check=True)
            orig_gitignore = "node_modules/\n"
            (repo / ".gitignore").write_text(orig_gitignore, encoding="utf-8")
            (repo / "docs").mkdir()
            (repo / "docs/EXISTING.md").write_text("# Partner Tracked Doc\n", encoding="utf-8")
            subprocess.run(["git", "add", ".gitignore", "docs/EXISTING.md"], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

            # Fail-closed check: attempting to exclude an already git-tracked folder (docs/) must be rejected
            bad_scaf = subprocess.run(
                ["python3", str(BOOTSTRAP_LOCAL_BP), "--repo", str(repo), "--blueprint-dir", "docs"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad_scaf.returncode, 0)
            self.assertIn("already contains git-tracked files", bad_scaf.stderr)

            # Standard in-repo scaffold (tasks/_blueprint/) inside the single project root
            scaf = subprocess.run(
                [
                    "python3",
                    str(BOOTSTRAP_LOCAL_BP),
                    "--repo",
                    str(repo),
                    "--brand",
                    "Acme Portal",
                    "--platform",
                    "custom-fullstack",
                    "--prefix",
                    "acm",
                    "--dev-budget",
                    "120",
                    "--dev-cap-pct",
                    "80",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(scaf.returncode, 0, scaf.stdout + scaf.stderr)
            bp_dir = repo / "tasks/_blueprint"
            self.assertTrue(bp_dir.is_dir())
            self.assertFalse(bp_dir.is_symlink(), "In-repo blueprint should be a real directory, not a symlink")
            self.assertEqual((repo / ".gitignore").read_text(encoding="utf-8"), orig_gitignore)
            excl = (repo / ".git/info/exclude").read_text(encoding="utf-8")
            self.assertIn("tasks/", excl)

            # Git status inside repo root must stay 100% clean (0 untracked files leaked)
            git_st = subprocess.run(
                ["git", "-C", str(repo), "status", "--porcelain"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(git_st.stdout.strip(), "", f"Local blueprint leaked into git status: {git_st.stdout}")

            # Freshly scaffolded in-repo blueprint passes verify_backlog.py --partner-map --check-all
            pm_ok = subprocess.run(
                [
                    "python3",
                    str(VERIFY_BACKLOG),
                    "--partner-map",
                    str(bp_dir / "tasks/tracker_scope_map.md"),
                    "--repo-root",
                    str(repo),
                    "--profile",
                    "A",
                    "--check-all",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(pm_ok.returncode, 0, pm_ok.stdout + pm_ok.stderr)
            self.assertIn("2 OI-NN item(s), 1 CF-* conflict(s) verified", pm_ok.stdout)
            self.assertIn("PARTNER SCOPE MAP VERIFICATION PASSED", pm_ok.stdout)

            # 3. Negative checks in Partner Mode: >80% build cap, <100% UAT bucket, READY on open OI-P01/CF-01, stale Spoke OI, bad project.json
            (bp_dir / "project.json").write_text(
                json.dumps({"brand": "Acme", "canonicalBid": {"totalHours": 120}}),
                encoding="utf-8",
            )
            (bp_dir / "tracking/open_items.md").write_text(
                "## 1. Blocking — WITH PARTNER\n| ID | Item | Status |\n|---|---|---|\n| `OI-P01` | Hook ID | `WITH PARTNER` |\n"
                "## 2. Decided\n| ID | Decision | Date |\n|---|---|---|\n| `OI-C01` | Logo | `DECIDED` |\n",
                encoding="utf-8",
            )
            (bp_dir / "architecture/domains/01_core.md").write_text(
                "Provisional: waiting on client logo (OI-C01).\n",
                encoding="utf-8",
            )
            (bp_dir / "tasks/tracker_scope_map.md").write_text(
                "| Tracker ID | Title | Ownership | Canonical BID (`d/t`) | Current Tracker (`d/t`) | Post-Baseline Rec. (`d/t`) | Readiness | Spec / Flags |\n"
                "| --- | --- | --- | :---: | :---: | :---: | --- | --- |\n"
                "| `T-101` | Core Feature | **Delivery** | `10 / 2` | `12 / 2` | `9.5 / 2` | `READY` | [T-101](specs/T-101-sample.md), `OI-P01`, `CF-01` |\n"
                "| `T-901` | Customer UAT | **Delivery** | `7 / 3` | `7 / 3` | `5 / 3` | `DRAFT` | Fixed |\n",
                encoding="utf-8",
            )
            pm_bad = subprocess.run(
                [
                    "python3",
                    str(VERIFY_BACKLOG),
                    "--partner-map",
                    str(bp_dir / "tasks/tracker_scope_map.md"),
                    "--repo-root",
                    str(repo),
                    "--profile",
                    "A",
                    "--max-cap-pct",
                    "80",
                    "--check-all",
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(pm_bad.returncode, 0)
            bad_out = pm_bad.stdout + pm_bad.stderr
            self.assertIn("project.json schema drift", bad_out)
            self.assertIn("T-101: Post-Baseline Rec. dev 9.5h / 10h = 95.0% exceeds build cap 80%", bad_out)
            self.assertIn("T-901: Fixed UAT/Handover bucket (5/3) must stay at 100% of Canonical BID (7/3)", bad_out)
            self.assertIn("T-101: marked READY in tracker_scope_map.md while referencing open OI-P01 (WITH PARTNER)", bad_out)
            self.assertIn("Partner spec T-101-sample.md: Readiness DRAFT references OI-C01 which is already DECIDED", bad_out)
            self.assertIn("OI sync mismatch: OI-C01 is DECIDED in open_items.md but still marked pending/provisional in 01_core.md:1", bad_out)

        # 4. Standard backlog mode: [non-ui] Scope row allows FE=0h for metadata/analytics tasks
        with tempfile.TemporaryDirectory() as tmp:
            docs = pathlib.Path(tmp) / "docs"
            (docs / "tasks").mkdir(parents=True)
            (docs / "tasks/backlog.md").write_text(
                "| Task ID | Title | Effort (`BE / FE`) | File |\n|---|---|---|---|\n"
                "| **`T-17`** | Telemetry & Cutover | `4h / 0h` | [T-17](./T-17-ops.md) |\n",
                encoding="utf-8",
            )
            (docs / "tasks/T-17-ops.md").write_text(
                "# T-17 · Ops\n**Readiness:** READY\n**Effort:** BE `4h`, FE `0h`\n"
                "| Action | Path | Purpose |\n|---|---|---|\n"
                "| Create | `assets/telemetry.js` | [non-ui] Event schema emitter |\n"
                "## Acceptance criteria\n- T-17-AC1: ok\n## Verification\n- V-01/V-02\n",
                encoding="utf-8",
            )
            res_non_ui = subprocess.run(
                ["python3", str(VERIFY_BACKLOG), "--backlog", str(docs / "tasks/backlog.md"), "--profile", "B"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_non_ui.returncode, 0, res_non_ui.stdout + res_non_ui.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

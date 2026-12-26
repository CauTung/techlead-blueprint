#!/usr/bin/env python3
"""
Stage 4 Dev Backlog Verification Gate for /techlead-blueprint.
Verifies:
  1. Every task row in backlog.md links to an existing task .md file (0 broken links).
  2. BE / FE hours in backlog.md match the Effort header inside each task file 1-to-1.
  3. Individual task effort stays within profile-aware [min-task-h, max-task-h]
     (Profile A: 4-16h, Profile B: 3-10h, Profile C: 3-16h).
  4. Total Dev allocated effort does not exceed project-configured budget.devCapPct (project.json)
     or --max-cap-pct (fallback default 80%%) of --dev-budget / budget.devHours; raising --max-cap-pct
     above project.json's configured budget.devCapPct requires --cap-waiver-reason.
  5. Every task includes Acceptance Criteria (EARS) and Verification (V-01 & V-02) sections,
     and tasks touching frontend/UI files in Scope must allocate FE > 0h.
  6. Readiness sanity: tasks marked READY cannot declare a blocking/WITH CLIENT OI-NN dependency.
  7. Optional (--check-hygiene): Blocks local machine paths (file:///, /var/www/html, /home/...) and forbidden terms.
  8. Optional (--check-sync): Verifies blueprint PNG links and bidirectional OI-NN statuses (Tier 1 & Tier 2-3).
  9. Optional (--check-consistency): Cross-checks active Spec IDs (F-xx, BR-xx, SCR-xx) against downstream docs,
     verifies Hub SQL DDL tables/columns match task Micro-DDL, and verifies custom JS namespace methods.
"""
import argparse
import json
import pathlib
import re
import sys


ROW_RE = re.compile(
    r'\|\s*\*\*`?([A-Z0-9_-]+)`?\*\*\s*\|[^|]+\|[^|]+\|[^|]+\|\s*`(\d+(?:\.\d+)?)h\s*/\s*(\d+(?:\.\d+)?)h`\s*\|[^|]+\|[^|]+\|[^|]+\|\s*\[[^\]]+\]\((?:file://)?([^)]+)\)\s*\|'
)
EFFORT_CELL_RE = re.compile(r'`?\*?\*?(\d+(?:\.\d+)?)h\s*/\s*(\d+(?:\.\d+)?)h\*?\*?`?')
LINK_CELL_RE = re.compile(r'\[[^\]]+\]\((?:file://)?([^)]+)\)')
TASK_ID_CELL_RE = re.compile(r'^[`*\s]*([A-Z0-9][A-Z0-9_-]*)[`*\s]*$')
EFFORT_RE = re.compile(
    r'\*\*Effort:\*\*\s*BE\s*`?(\d+(?:\.\d+)?)h`?,\s*FE\s*`?(\d+(?:\.\d+)?)h`?(?:,\s*QA\s*`?(\d+(?:\.\d+)?)h`?)?'
)
VARIANT_RE = re.compile(r'\*\*Variant:\*\*\s*`?(FULL|LITE|QA)`?', re.IGNORECASE)
COMPLEXITY_RE = re.compile(r'\*\*Complexity:\*\*\s*`?([^|\n`]+?)`?\s*$', re.MULTILINE)
SCREENS_RE = re.compile(r'\*\*Screens:\*\*\s*([^\n]+)')
SLICE_WAIVER_RE = re.compile(r'\*\*Slice-Waiver:\*\*\s*`?([^|\n`]+?)`?\s*$', re.MULTILINE)
VALID_COMPLEXITY = {
    "1 - Trivial",
    "2 - Low",
    "3 - Medium",
    "4 - High",
    "5 - Very High",
}
SIMPLE_COMPLEXITY = {"1 - Trivial", "2 - Low"}
LITE_HOURS = (1.0, 3.0)
READINESS_RE = re.compile(r'\*\*Readiness:\*\*\s*`?([A-Z0-9_-]+)(?:\s*\(([^)]+)\))?`?')
LOCAL_LEAK_RE = re.compile(r'(file:///|/var/www/html|/home/[A-Za-z0-9._-]+/|/Users/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\)')
IMG_LINK_RE = re.compile(r'!\[[^\]]*\]\((images/[^)]+)\)')
OI_CODE_RE = re.compile(r'\bOI-(?:[A-Z0-9]+-)?[A-Z]?\d+\b')
CF_CODE_RE = re.compile(r'\bCF-(?:[A-Z0-9]+-)?\d+\b')
PARTNER_ID_CELL_RE = re.compile(r'^[`*\s]*<?([A-Za-z0-9][A-Za-z0-9_-]*)>?[`*\s]*$')
DT_PAIR_RE = re.compile(r'(\d+(?:\.\d+)?)\s*h?\s*/\s*(\d+(?:\.\d+)?)\s*h?', re.IGNORECASE)
NON_UI_MARKER_RE = re.compile(r'\[non-ui\]', re.IGNORECASE)
SQL_FENCE_RE = re.compile(r'```(?:sql|postgres|postgresql|mysql)\b(.*?)```', re.IGNORECASE | re.DOTALL)
JS_FENCE_RE = re.compile(r'```(?:js|javascript|ts|typescript)\b(.*?)```', re.IGNORECASE | re.DOTALL)
CREATE_TABLE_RE = re.compile(
    r'\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:["`]?[A-Za-z_][A-Za-z0-9_]*["`]?\.)?["`]?([A-Za-z_][A-Za-z0-9_]*)["`]?\s*\(',
    re.IGNORECASE,
)
ALTER_TABLE_RE = re.compile(
    r'\bALTER\s+TABLE\s+(?:IF\s+EXISTS\s+)?(?:["`]?[A-Za-z_][A-Za-z0-9_]*["`]?\.)?["`]?([A-Za-z_][A-Za-z0-9_]*)["`]?\s+([^;]+)',
    re.IGNORECASE | re.DOTALL,
)
ADD_COL_RE = re.compile(
    r'\bADD\s+(?:COLUMN\s+)?(?:IF\s+NOT\s+EXISTS\s+)?'
    r'(?!CONSTRAINT\b|PRIMARY\b|UNIQUE\b|FOREIGN\b|CHECK\b|INDEX\b|KEY\b|EXCLUDE\b|FULLTEXT\b|SPATIAL\b|PARTITION\b)'
    r'["`]?([A-Za-z_][A-Za-z0-9_]*)["`]?\s+[A-Za-z_]',
    re.IGNORECASE,
)
SPEC_ID_DEF_RE = re.compile(
    r'^(?:\|\s*[*`]*|\#{2,4}\s+[*`]*|[-*]\s+[*`]*)((?:F|SCR)-\d{2,}|BR-(?:[A-Z0-9]+-)?\d{2,})\b'
)
UI_SCOPE_RE = re.compile(
    r'\|\s*(?:Create|Modify)(?:\s*\*?\([^)]*\)\*?)?\s*\|\s*`?([^|\n`]+\.(?:liquid|tsx|jsx|vue|svelte|css|scss|sass|less|html|htm|astro|blade\.php|erb|twig)|(?:assets|src|components|pages|app|frontend|web|views)/[^|\n`]+\.(?:js|mjs))`?\s*\|',
    re.IGNORECASE,
)
SCOPE_ROW_RE = re.compile(
    r'^\|\s*(Create|Modify|Reuse|Remove)(?:\s*\*?\([^)]*\)\*?)?\s*\|\s*([^|\n]+)\|',
    re.IGNORECASE | re.MULTILINE,
)
ARCH_PATH_RE = re.compile(
    r'\b((?:sections|snippets|assets|blocks|templates|config|layout|locales|src|app|packages|components|pages|lib|modules|services|api|extensions|public|styles|views|frontend|backend|workers)/[A-Za-z0-9_./-]+\.(?:liquid|js|mjs|ts|tsx|jsx|vue|svelte|css|scss|html|json|sql|py|php|go|rb|graphql|yaml|yml))\b'
)
NS_DEF_RE = re.compile(
    r'(?:window\.)?([A-Z][A-Za-z0-9_]*(?:\.[A-Z][A-Za-z0-9_]*)*)\s*=\s*\{',
)
METHOD_DEF_RE = re.compile(r'(?:async\s+)?([a-zA-Z_][A-Za-z0-9_]*)\s*(?:\([^)]*\)\s*\{|:\s*(?:async\s*)?function\b)')
SQL_CONSTRAINT_KEYWORDS = {
    "primary", "foreign", "constraint", "unique", "check", "exclude", "index", "key", "like", "fulltext", "spatial"
}
PROFILE_HOURS = {
    "A": (4.0, 16.0),
    "B": (3.0, 10.0),
    "C": (3.0, 16.0),
}


def resolve_spec_path(docs_root: pathlib.Path) -> pathlib.Path | None:
    for cand in [docs_root / "01_spec.md", docs_root / "blueprint" / "01_spec.md"]:
        if cand.exists():
            return cand
    return None


def resolve_blueprint_files(docs_root: pathlib.Path) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for cand in [docs_root / "03_blueprint.md", docs_root / "blueprint" / "03_blueprint.md"]:
        if cand.exists():
            files.append(cand)
    arch_dir = docs_root / "architecture"
    if arch_dir.exists():
        files.extend(sorted(arch_dir.rglob("*.md")))
    return files


def _split_md_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_backlog_rows(text: str) -> list[tuple[str, str, str, str]]:
    """Parse task rows from backlog.md using header column names (any column count/order) with ROW_RE fallback."""
    lines = text.splitlines()
    sep_re = re.compile(r"^[\s|:-]+$")
    rows: list[tuple[str, str, str, str]] = []
    task_col: int | None = None
    effort_col: int | None = None
    link_col: int | None = None
    in_task_table = False

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("|"):
            in_task_table = False
            task_col = effort_col = link_col = None
            continue
        if sep_re.match(stripped):
            continue

        cells = _split_md_row(stripped)
        if not cells:
            continue

        if idx + 1 < len(lines) and sep_re.match(lines[idx + 1].strip()):
            hdrs = [re.sub(r"[`*_]", "", c).strip().upper() for c in cells]
            t_idx = next(
                (i for i, h in enumerate(hdrs) if h in ("ID", "TASK ID", "MÃ TASK", "TASK_ID") or "MÃ TASK" in h or "TASK ID" in h),
                None,
            )
            if t_idx is None:
                t_idx = next((i for i, h in enumerate(hdrs) if "TASK" in h), None)
            e_idx = next((i for i, h in enumerate(hdrs) if "EFFORT" in h or "BE / FE" in h or "BE/FE" in h), None)
            l_idx = next((i for i, h in enumerate(hdrs) if any(k in h for k in ("FILE", "CHI TIẾT", "ĐẶC TẢ", "SPEC", "LINK"))), None)
            if t_idx is not None and e_idx is not None:
                task_col, effort_col, link_col = t_idx, e_idx, l_idx
                in_task_table = True
            else:
                in_task_table = False
                task_col = effort_col = link_col = None
            continue

        if not in_task_table or task_col is None or effort_col is None:
            continue
        if max(task_col, effort_col) >= len(cells):
            continue

        tid_m = TASK_ID_CELL_RE.match(cells[task_col])
        eff_m = EFFORT_CELL_RE.search(cells[effort_col])
        link_cell = cells[link_col] if (link_col is not None and link_col < len(cells)) else " ".join(cells)
        lnk_m = LINK_CELL_RE.search(link_cell) or LINK_CELL_RE.search(" ".join(cells))
        if tid_m and eff_m and lnk_m:
            rows.append((tid_m.group(1), eff_m.group(1), eff_m.group(2), lnk_m.group(1)))

    if rows:
        return rows
    return ROW_RE.findall(text)


def parse_screen_codes(raw: str) -> list[str]:
    """Expand compact SCR lists like 'SCR-05/07/08/09', 'SCR-01..04', or 'SCR-03, SCR-04'."""
    if not raw:
        return []
    found: list[str] = []
    seen: set[str] = set()

    def _add(num: int):
        code = f"SCR-{num:02d}"
        if code not in seen:
            seen.add(code)
            found.append(code)

    for m in re.finditer(r'\bSCR-(\d+)(?:\s*\.\.\s*(?:SCR-)?(\d+)|((?:/\d+)+))?', raw, re.IGNORECASE):
        start_n = int(m.group(1))
        if m.group(2):
            end_n = int(m.group(2))
            if end_n >= start_n and (end_n - start_n) <= 50:
                for n in range(start_n, end_n + 1):
                    _add(n)
            else:
                _add(start_n)
        elif m.group(3):
            _add(start_n)
            for part in m.group(3).split("/"):
                if part.strip().isdigit():
                    _add(int(part.strip()))
        else:
            _add(start_n)
    return found


def check_backlog_tasks(backlog_path: pathlib.Path, args, errors: list[str], docs_root: pathlib.Path | None = None):
    text = backlog_path.read_text(encoding="utf-8")
    rows = parse_backlog_rows(text)
    if not rows:
        print(f"ERROR: No task rows parsed in {backlog_path}", file=sys.stderr)
        sys.exit(1)

    oi_truth: dict[str, str] = {}
    if docs_root:
        oi_tracker = docs_root / "tracking" / "open_items.md"
        if oi_tracker.exists():
            oi_truth = parse_open_items_status(oi_tracker)
        cf_tracker = docs_root / "tracking" / "scope_conflicts.md"
        if cf_tracker.exists():
            oi_truth.update(parse_open_items_status(cf_tracker, code_re=CF_CODE_RE))

    total_be = 0.0
    total_fe = 0.0
    total_qa = 0.0
    has_uat_or_cutover = False

    for task_id, b_be_s, b_fe_s, link_target in rows:
        b_be, b_fe = float(b_be_s), float(b_fe_s)
        p = pathlib.Path(link_target)
        if not p.is_absolute():
            p = (backlog_path.parent / p).resolve()
        if not p.exists():
            errors.append(f"{task_id}: linked file missing -> {link_target}")
            continue
        content = p.read_text(encoding="utf-8")
        if re.search(r'\b(uat|cutover|handover|go-live|golive)\b', f"{p.name}\n{content[:300]}", re.IGNORECASE):
            has_uat_or_cutover = True
        vm = VARIANT_RE.search(content)
        variant = vm.group(1).upper() if vm else "FULL"
        cm = COMPLEXITY_RE.search(content)
        cval = ""
        if cm:
            cval = cm.group(1).strip()
            if cval not in VALID_COMPLEXITY:
                errors.append(
                    f"{task_id}: invalid Complexity '{cval}' (expected one of {sorted(VALID_COMPLEXITY)})"
                )
        m = EFFORT_RE.search(content)
        if not m:
            errors.append(f"{task_id}: missing '**Effort:** BE `Xh`, FE `Yh`' line in {p.name}")
        else:
            f_be, f_fe = float(m.group(1)), float(m.group(2))
            f_qa = float(m.group(3)) if m.group(3) else 0.0
            total_qa += f_qa
            if (b_be, b_fe) != (f_be, f_fe):
                errors.append(f"{task_id}: backlog ({b_be}h/{b_fe}h) != file ({f_be}h/{f_fe}h)")
            if f_fe == 0.0:
                has_unwaived_ui = any(
                    UI_SCOPE_RE.search(line) and not NON_UI_MARKER_RE.search(line)
                    for line in content.splitlines()
                )
                if has_unwaived_ui:
                    errors.append(f"{task_id}: Scope creates/modifies UI/frontend files (.liquid/.css/.js) but FE=0h")

        t = b_be + b_fe
        min_h, max_h = LITE_HOURS if variant == "LITE" else (args.min_task_h, args.max_task_h)
        if not (min_h <= t <= max_h):
            errors.append(f"{task_id}: total {t:g}h outside [{min_h:g}h, {max_h:g}h] (variant={variant})")

        if "## Acceptance criteria" not in content and "## Acceptance Criteria" not in content:
            errors.append(f"{task_id}: missing '## Acceptance criteria' section")
        if "## Verification" not in content:
            errors.append(f"{task_id}: missing '## Verification' section")

        rm = READINESS_RE.search(content)
        if rm and rm.group(1) == "READY":
            dep_block = re.search(r'## Dependencies and readiness(.*?)(?:\n## |\Z)', content, re.DOTALL)
            if dep_block:
                for dep_line in dep_block.group(1).splitlines():
                    upper_dep = dep_line.upper()
                    if dep_line.startswith("|") and (
                        "WITH CLIENT" in upper_dep or "WITH PARTNER" in upper_dep or "BLOCKED" in upper_dep
                    ):
                        errors.append(
                            f"{task_id}: Readiness is READY while Dependencies table still has blocking/WITH CLIENT gate"
                        )
                        break

        if (args.check_packaging or args.check_sync or args.check_all) and rm and rm.group(1) == "DRAFT" and rm.group(2) and oi_truth:
            for code in OI_CODE_RE.findall(rm.group(2)) + CF_CODE_RE.findall(rm.group(2)):
                st = oi_truth.get(code)
                if st is None:
                    errors.append(f"{task_id}: Readiness DRAFT references unknown {code} (missing in tracking register)")
                elif st == "DECIDED":
                    errors.append(f"{task_id}: Readiness DRAFT references {code} which is already DECIDED")

        if args.check_packaging:
            if not cval:
                errors.append(f"{task_id}: missing '**Complexity:**' (required under --check-packaging)")
            if variant in ("FULL", "LITE") and "## Out of scope" not in content and "## Out of Scope" not in content:
                errors.append(f"{task_id}: missing '## Out of scope' section (required under --check-packaging)")
            if "## Internal notes" not in content:
                errors.append(f"{task_id}: missing '## Internal notes' section (required under --check-packaging)")
            if variant == "QA":
                if "**Parent Task:**" not in content:
                    errors.append(f"{task_id}: QA task missing '**Parent Task:**'")
                if "## Test matrix" not in content:
                    errors.append(f"{task_id}: QA task missing '## Test matrix'")

            # Complexity-aware Vertical Slice Cap (2 for complex, 4 for simple/static OOTB)
            sm = SCREENS_RE.search(content)
            screens = parse_screen_codes(sm.group(1)) if sm else []
            cap = 4 if cval in SIMPLE_COMPLEXITY else 2
            wm = SLICE_WAIVER_RE.search(content)
            has_waiver = bool(wm and wm.group(1).strip() and not wm.group(1).strip().startswith("<"))
            if len(screens) > cap and not has_waiver:
                errors.append(
                    f"{task_id}: {len(screens)} screens ({','.join(screens)}) exceeds slice cap {cap} for Complexity '{cval or 'UNSET'}' without **Slice-Waiver:**"
                )

        total_be += b_be
        total_fe += b_fe

    if args.check_packaging:
        has_reserve = bool(re.search(r'(quỹ dự phòng|reserve\s*pool|reserved\s*pool)', text, re.IGNORECASE))
        if not has_uat_or_cutover and not has_reserve:
            errors.append(
                "Backlog packaging gap: missing both a documented Reserve Pool and any UAT/Cutover/Handover task"
            )

    total = total_be + total_fe
    qa_suffix = f" | QA={total_qa:g}h" if total_qa > 0 else ""
    print(f"Tasks parsed: {len(rows)} | BE={total_be:g}h | FE={total_fe:g}h | TOTAL={total:g}h{qa_suffix}")
    if not (0.0 < args.max_cap_pct <= 100.0):
        errors.append(f"Invalid budget cap {args.max_cap_pct:g}%: must be within (0, 100]")
    elif (
        args.configured_cap_pct is not None
        and args.max_cap_pct > args.configured_cap_pct + 1e-9
        and not args.cap_waiver_reason
    ):
        errors.append(
            f"Budget cap {args.max_cap_pct:g}% exceeds project.json configured cap "
            f"{args.configured_cap_pct:g}% without --cap-waiver-reason"
        )
    if args.dev_budget:
        pct = (total / args.dev_budget) * 100.0
        reserve = args.dev_budget - total
        waiver_note = f" | Waiver: {args.cap_waiver_reason}" if args.cap_waiver_reason else ""
        print(
            f"Budget check: {total:g}h / {args.dev_budget:g}h = {pct:.2f}% "
            f"(Cap <= {args.max_cap_pct:g}% [{args.cap_source}], Reserve = {reserve:g}h / {100-pct:.2f}%{waiver_note})"
        )
        if pct > args.max_cap_pct + 1e-9:
            errors.append(f"Total allocation {pct:.2f}% exceeds cap {args.max_cap_pct:g}%")


def check_hygiene(docs_root: pathlib.Path, forbidden_csv: str | None, errors: list[str]):
    files = sorted(docs_root.rglob("*.md"))
    extra_candidates = [
        docs_root / "project.json",
        docs_root / "blueprint" / "blueprint.config.json",
    ]
    if docs_root.name == "docs":
        extra_candidates.extend([docs_root.parent / "AGENTS.md", docs_root.parent / "project.json"])
    seen_files = {f.resolve() for f in files}
    for extra in extra_candidates:
        if extra.exists() and extra.resolve() not in seen_files:
            files.append(extra)
            seen_files.add(extra.resolve())

    forbidden_terms = [t.strip() for t in (forbidden_csv or "").split(",") if t.strip()]
    forbidden_re = re.compile("|".join(re.escape(t) for t in forbidden_terms), re.IGNORECASE) if forbidden_terms else None

    checked = 0
    for f in files:
        if "evidence" in f.parts:
            continue
        checked += 1
        for lineno, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            m = LOCAL_LEAK_RE.search(line)
            if m:
                errors.append(f"Hygiene leak ({m.group(0)}) in {f.relative_to(docs_root.parent)}:{lineno}")
            if forbidden_re:
                fm = forbidden_re.search(line)
                if fm:
                    errors.append(f"Forbidden term ({fm.group(0)}) in {f.relative_to(docs_root.parent)}:{lineno}")
    print(f"Hygiene check: {checked} file(s) scanned")


def _parse_oi_status_cell(cell: str) -> str:
    cleaned = re.sub(r"[`*_]", "", cell).strip().upper()
    if not cleaned:
        return ""
    if cleaned.startswith("DECIDED") or cleaned.startswith("RESOLVED") or "PROVISIONAL CONFIRMED" in cleaned:
        return "DECIDED"
    if cleaned.startswith("WITH CLIENT"):
        return "WITH CLIENT"
    if cleaned.startswith("WITH TEAM") or cleaned.startswith("WITH TECHLEAD"):
        return "WITH TEAM"
    if cleaned.startswith("WITH PARTNER") or re.match(r"^WITH\s+[A-Z0-9][A-Z0-9_-]{1,20}$", cleaned):
        return "WITH PARTNER"
    if cleaned == "OPEN" or cleaned.startswith("OPEN "):
        return "OPEN"
    return ""


def parse_open_items_status(path: pathlib.Path, code_re: re.Pattern = OI_CODE_RE) -> dict[str, str]:
    statuses: dict[str, str] = {}
    section_status = ""
    status_col_idx: int | None = None
    oi_col_idx: int | None = None
    sep_re = re.compile(r"^[\s|:-]+$")

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            upper = line.upper()
            status_col_idx = None
            oi_col_idx = None
            if "WITH CLIENT" in upper:
                section_status = "WITH CLIENT"
            elif "DECIDED" in upper or "CLOSED" in upper or "VERIFIED" in upper or "RESOLVED" in upper:
                section_status = "DECIDED"
            elif "WITH TEAM" in upper or "WITH TECHLEAD" in upper:
                section_status = "WITH TEAM"
            elif "WITH PARTNER" in upper or re.search(r"\bWITH\s+[A-Z][A-Z0-9_-]{1,20}\b", upper):
                section_status = "WITH PARTNER"
            else:
                section_status = ""
            continue
        if not line.lstrip().startswith("|") or sep_re.match(line):
            continue

        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells:
            continue

        # Detect header row column positions when present
        upper_cells = [re.sub(r"[`*_]", "", c).strip().upper() for c in cells]
        if any(h in upper_cells for h in ("STATUS", "TRẠNG THÁI")) and not code_re.search(line):
            for idx, hdr in enumerate(upper_cells):
                if hdr in ("STATUS", "TRẠNG THÁI") or "STATUS" in hdr or "TRẠNG THÁI" in hdr:
                    status_col_idx = idx
                elif hdr in ("ID", "MÃ", "MÃ OI", "OI", "MÃ OI-NN", "CF") or "OI-" in hdr or "CF-" in hdr:
                    if oi_col_idx is None:
                        oi_col_idx = idx
            continue

        oi_code = ""
        if oi_col_idx is not None and oi_col_idx < len(cells):
            m = code_re.search(cells[oi_col_idx])
            if m:
                oi_code = m.group(0)
        if not oi_code:
            for c in cells:
                c_clean = re.sub(r"[`*_]", "", c).strip()
                if code_re.fullmatch(c_clean):
                    oi_code = c_clean
                    break
        if not oi_code:
            codes = code_re.findall(cells[0])
            if codes:
                oi_code = codes[0]
        if not oi_code:
            continue

        row_status = ""
        if status_col_idx is not None and status_col_idx < len(cells):
            row_status = _parse_oi_status_cell(cells[status_col_idx])
        if not row_status:
            found_statuses = [st for c in cells if (st := _parse_oi_status_cell(c))]
            for cand in ("DECIDED", "WITH CLIENT", "WITH PARTNER", "WITH TEAM", "OPEN"):
                if cand in found_statuses:
                    row_status = cand
                    break
        if not row_status:
            row_status = section_status
        if row_status:
            statuses[oi_code] = row_status
    return statuses


def check_sync(docs_root: pathlib.Path, errors: list[str]):
    bp_dir = docs_root / "blueprint"
    img_checked = 0
    if bp_dir.exists():
        for md in sorted(bp_dir.glob("*.md")):
            for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
                for rel_img in IMG_LINK_RE.findall(line):
                    img_checked += 1
                    if not (bp_dir / rel_img).exists():
                        errors.append(f"Missing blueprint image '{rel_img}' referenced in {md.name}:{lineno}")

    # Resolve primary OI source of truth: Tier 2-3 tracking/open_items.md OR Tier 1 01_spec.md
    oi_tracker = docs_root / "tracking" / "open_items.md"
    cf_tracker = docs_root / "tracking" / "scope_conflicts.md"
    spec_path = resolve_spec_path(docs_root)
    primary_oi = oi_tracker if oi_tracker.exists() else spec_path

    oi_checked = 0
    cf_checked = 0
    cf_truth: dict[str, str] = {}
    if cf_tracker.exists():
        cf_truth = parse_open_items_status(cf_tracker, code_re=CF_CODE_RE)
        cf_checked = len(cf_truth)

    if primary_oi and primary_oi.exists():
        truth = parse_open_items_status(primary_oi)
        external_open = {"WITH CLIENT", "WITH PARTNER", "OPEN"}
        client_truth = {k for k, v in truth.items() if v in external_open}
        decided_truth = {k for k, v in truth.items() if v == "DECIDED"}
        oi_checked = len(truth)

        # Secondary projections to cross-verify bidirectionally
        projections: list[pathlib.Path] = []
        if bp_dir.exists():
            projections.extend(sorted(bp_dir.glob("*open-items*.md")))
            for cand in [bp_dir / "clarification_matrix.md", bp_dir / "03_blueprint.md"]:
                if cand.exists() and cand.resolve() != primary_oi.resolve():
                    projections.append(cand)
        for cand in [docs_root / "clarification_matrix.md", docs_root / "03_blueprint.md"]:
            if cand.exists() and cand.resolve() != primary_oi.resolve():
                projections.append(cand)

        for proj in projections:
            proj_status = parse_open_items_status(proj)
            if not proj_status:
                continue
            for code in client_truth:
                if code in proj_status and proj_status[code] not in external_open:
                    errors.append(
                        f"OI sync mismatch: {code} is {truth[code]} in {primary_oi.name} but '{proj_status[code]}' in {proj.name}"
                    )
            for code in decided_truth:
                if proj_status.get(code) in external_open:
                    errors.append(
                        f"OI sync mismatch: {code} is DECIDED in {primary_oi.name} but still '{proj_status[code]}' in {proj.name}"
                    )
            # Reverse check: reject phantom OI-NN invented only in projections
            if oi_tracker.exists() and "open-items" in proj.name:
                for code in proj_status:
                    if code not in truth:
                        errors.append(
                            f"OI split-brain: {code} exists in {proj.name} but is missing from {oi_tracker.name}"
                        )

        # Ensure Gate 1 status is not contradictory when clarification_matrix.md exists
        for cm in [docs_root / "clarification_matrix.md", bp_dir / "clarification_matrix.md"]:
            if cm.exists() and spec_path and spec_path.exists():
                cm_txt = cm.read_text(encoding="utf-8")
                sp_txt = spec_path.read_text(encoding="utf-8")
                if "GIGO BRAKE ACTIVE" in cm_txt and "GATE 1 PASSED" in sp_txt:
                    errors.append(
                        f"Gate 1 split-brain: {cm.name} still declares GIGO BRAKE ACTIVE while {spec_path.name} says GATE 1 PASSED"
                    )

        # Ensure DECIDED items/conflicts are not left marked Open/Pending/Provisional in Hub, ExecSummary, or Spokes
        decided_all = decided_truth | {k for k, v in cf_truth.items() if v == "DECIDED"}
        arch_docs = [docs_root / "00_executive_summary.md", docs_root / "architecture" / "00_master_architecture.md"]
        domains_dir = docs_root / "architecture" / "domains"
        if domains_dir.exists():
            arch_docs.extend(sorted(domains_dir.glob("*.md")))
        for doc in arch_docs:
            if doc.exists():
                for lineno, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
                    upper = line.upper()
                    has_stale_provisional = "PROVISIONAL" in upper and "PROVISIONAL CONFIRMED" not in upper
                    if (
                        "WITH CLIENT" in upper
                        or "WITH PARTNER" in upper
                        or "PENDING" in upper
                        or has_stale_provisional
                    ):
                        for code in OI_CODE_RE.findall(line) + CF_CODE_RE.findall(line):
                            if code in decided_all:
                                errors.append(
                                    f"OI sync mismatch: {code} is DECIDED in {primary_oi.name} but still marked pending/provisional in {doc.name}:{lineno}"
                                )

    # Prevent silent 0-item pass if OI codes exist in docs
    if oi_checked == 0:
        all_oi_mentions = any(
            OI_CODE_RE.search(f.read_text(encoding="utf-8", errors="ignore"))
            for f in docs_root.rglob("*.md")
            if "evidence" not in f.parts and "reference" not in f.parts
        )
        if all_oi_mentions:
            errors.append(
                "Sync check parsed 0 OI-* rows despite OI-* references existing in docs (check tracking/open_items.md or 01_spec.md table format)"
            )

    cf_suffix = f", {cf_checked} CF-* conflict(s)" if cf_checked > 0 else ""
    print(f"Sync check: {img_checked} image link(s), {oi_checked} OI-NN item(s){cf_suffix} verified")


def _strip_sql_comments(sql: str) -> str:
    sql = re.sub(r'/\*.*?\*/', ' ', sql, flags=re.DOTALL)
    sql = re.sub(r'--[^\n]*', '', sql)
    return sql


def parse_sql_tables(markdown_text: str) -> dict[str, set[str]]:
    """Extract {table_name_lower: {col_name_lower, ...}} from SQL fenced blocks."""
    tables: dict[str, set[str]] = {}
    for fence in SQL_FENCE_RE.findall(markdown_text):
        cleaned = _strip_sql_comments(fence)
        for m in CREATE_TABLE_RE.finditer(cleaned):
            table = m.group(1).lower()
            idx = m.end()
            depth = 1
            buf: list[str] = []
            while idx < len(cleaned) and depth > 0:
                ch = cleaned[idx]
                if ch == '(':
                    depth += 1
                    buf.append(ch)
                elif ch == ')':
                    depth -= 1
                    if depth > 0:
                        buf.append(ch)
                else:
                    buf.append(ch)
                idx += 1
            body = "".join(buf)
            entries: list[str] = []
            cur: list[str] = []
            pdepth = 0
            for ch in body:
                if ch == '(':
                    pdepth += 1
                    cur.append(ch)
                elif ch == ')':
                    pdepth = max(0, pdepth - 1)
                    cur.append(ch)
                elif ch == ',' and pdepth == 0:
                    entries.append("".join(cur).strip())
                    cur = []
                else:
                    cur.append(ch)
            if cur:
                entries.append("".join(cur).strip())
            cols = tables.setdefault(table, set())
            for entry in entries:
                if not entry:
                    continue
                first_tok = entry.split()[0].strip('"`').lower()
                if not first_tok or first_tok in SQL_CONSTRAINT_KEYWORDS:
                    continue
                if re.match(r'^[a-z_][a-z0-9_]*$', first_tok):
                    cols.add(first_tok)
        for am in ALTER_TABLE_RE.finditer(cleaned):
            table = am.group(1).lower()
            alter_body = am.group(2)
            for cm in ADD_COL_RE.finditer(alter_body):
                col = cm.group(1).lower()
                if col not in SQL_CONSTRAINT_KEYWORDS:
                    tables.setdefault(table, set()).add(col)
    return tables


def _extract_braced_block(text: str, open_brace_idx: int) -> str:
    depth = 1
    idx = open_brace_idx + 1
    out: list[str] = []
    while idx < len(text) and depth > 0:
        ch = text[idx]
        if ch == '{':
            depth += 1
            out.append(ch)
        elif ch == '}':
            depth -= 1
            if depth > 0:
                out.append(ch)
        else:
            out.append(ch)
        idx += 1
    return "".join(out)


def check_js_namespace_contracts(blueprint_files: list[pathlib.Path], task_files: list[pathlib.Path], errors: list[str]) -> int:
    """Verify custom JS namespace method calls across docs match methods defined in Hub/Blueprint/Tasks."""
    defined_ns: dict[str, set[str]] = {}
    all_docs = blueprint_files + task_files
    for f in all_docs:
        txt = f.read_text(encoding="utf-8")
        for fence in JS_FENCE_RE.findall(txt):
            for m in NS_DEF_RE.finditer(fence):
                ns = m.group(1)
                body = _extract_braced_block(fence, m.end() - 1)
                methods = set(METHOD_DEF_RE.findall(body))
                if methods:
                    defined_ns.setdefault(ns, set()).update(methods)

    for ns, methods in defined_ns.items():
        call_re = re.compile(rf'(?:window\.)?\b{re.escape(ns)}\.([a-zA-Z_][A-Za-z0-9_]*)\s*\(')
        for f in all_docs:
            txt = f.read_text(encoding="utf-8")
            for lineno, line in enumerate(txt.splitlines(), 1):
                for called in call_re.findall(line):
                    if called not in methods:
                        errors.append(
                            f"JS API drift: '{ns}.{called}()' in {f.name}:{lineno} is not in defined methods {sorted(methods)}"
                        )
    return len(defined_ns)


def check_file_references(
    blueprint_files: list[pathlib.Path],
    task_files: list[pathlib.Path],
    repo_root: pathlib.Path | None,
    prefix: str | None,
    errors: list[str],
) -> int:
    """Verify Reuse Scope rows and custom-prefixed theme file references exist in tasks, architecture, or repo."""
    created_files: set[str] = set()
    for tf in task_files:
        for action, raw_path in SCOPE_ROW_RE.findall(tf.read_text(encoding="utf-8")):
            if action.lower() == "create":
                found = ARCH_PATH_RE.findall(raw_path)
                if found:
                    created_files.update(found)
                else:
                    for part in raw_path.split(","):
                        clean = part.strip().strip("`").lstrip("./")
                        if clean and "<" not in clean and "*" not in clean and " " not in clean:
                            created_files.add(clean)

    arch_files: set[str] = set()
    for bf in blueprint_files:
        arch_files.update(ARCH_PATH_RE.findall(bf.read_text(encoding="utf-8")))

    known_files = created_files | arch_files
    checked = 0
    prefixed_re = (
        re.compile(
            rf'\b((?:sections|snippets|assets|blocks)/_?{re.escape(prefix)}-[A-Za-z0-9_.-]+\.(?:liquid|js|css|scss|json))\b'
        )
        if prefix
        else None
    )

    for tf in task_files:
        txt = tf.read_text(encoding="utf-8")
        # 1. Reuse rows must resolve to created_files, arch_files, or existing file on repo_root
        for action, raw_path in SCOPE_ROW_RE.findall(txt):
            if action.lower() != "reuse":
                continue
            reuse_paths = ARCH_PATH_RE.findall(raw_path)
            if not reuse_paths:
                reuse_paths = [
                    p.strip().strip("`").lstrip("./")
                    for p in raw_path.split(",")
                    if p.strip().strip("`").lstrip("./")
                ]
            for clean in reuse_paths:
                if not clean or "<" in clean or "*" in clean or " " in clean:
                    continue
                checked += 1
                exists_on_disk = bool(repo_root and (repo_root / clean).exists())
                if clean not in known_files and not exists_on_disk:
                    errors.append(
                        f"File reference drift: Reuse path '{clean}' in {tf.name} is neither created by tasks, declared in architecture/blueprint, nor found in repo"
                    )

        # 2. Custom-prefixed theme files referenced anywhere in task must be known or exist on disk
        if prefixed_re:
            seen_in_task: set[str] = set()
            for p in prefixed_re.findall(txt):
                if p in seen_in_task:
                    continue
                seen_in_task.add(p)
                checked += 1
                exists_on_disk = bool(repo_root and (repo_root / p).exists())
                if p not in known_files and not exists_on_disk:
                    errors.append(
                        f"File reference drift: prefixed path '{p}' in {tf.name} is neither created by tasks, declared in architecture/blueprint, nor found in repo"
                    )
    return checked


def check_consistency(
    docs_root: pathlib.Path,
    backlog_path: pathlib.Path,
    repo_root: pathlib.Path | None,
    prefix: str | None,
    errors: list[str],
):
    # 1. Spec ID traceability (active F-xx / BR-xx / SCR-xx in 01_spec.md -> downstream docs)
    spec_path = resolve_spec_path(docs_root)
    spec_ids_checked = 0
    if not spec_path:
        errors.append("Consistency check failed: 01_spec.md not found in docs/ or docs/blueprint/")
    else:
        active_ids: list[str] = []
        seen: set[str] = set()
        for line in spec_path.read_text(encoding="utf-8").splitlines():
            if "retired" in line.lower():
                continue
            m = SPEC_ID_DEF_RE.match(line.strip())
            if m:
                code = m.group(1)
                if code not in seen:
                    seen.add(code)
                    active_ids.append(code)
        downstream_files = resolve_blueprint_files(docs_root)
        tasks_dir = backlog_path.parent
        task_md_files = sorted(tasks_dir.glob("*.md"))
        downstream_files.extend(task_md_files)
        downstream_blob = "\n".join(
            f.read_text(encoding="utf-8") for f in downstream_files if f.exists()
        )
        spec_ids_checked = len(active_ids)
        if spec_ids_checked == 0:
            errors.append(f"Consistency check failed: parsed 0 Spec IDs (F-xx/BR-xx/SCR-xx) from {spec_path.name}")
        elif downstream_files:
            for code in active_ids:
                if not re.search(rf'\b{re.escape(code)}\b', downstream_blob):
                    errors.append(
                        f"Spec traceability gap: active ID {code} in {spec_path.name} is not referenced in architecture/blueprint or tasks/"
                    )

    # 2. SQL DDL table & column consistency (Hub DDL vs task Micro-DDL)
    bp_files = resolve_blueprint_files(docs_root)
    hub_tables: dict[str, set[str]] = {}
    for hp in bp_files:
        for tbl, cols in parse_sql_tables(hp.read_text(encoding="utf-8")).items():
            hub_tables.setdefault(tbl, set()).update(cols)

    task_files = [f for f in sorted(backlog_path.parent.glob("*.md")) if f.resolve() != backlog_path.resolve()]
    ddl_tasks_checked = 0
    if hub_tables:
        for task_file in task_files:
            task_tables = parse_sql_tables(task_file.read_text(encoding="utf-8"))
            if not task_tables:
                continue
            ddl_tasks_checked += 1
            for tbl, cols in task_tables.items():
                if tbl not in hub_tables:
                    errors.append(
                        f"DDL table drift: table '{tbl}' in {task_file.name} is not defined in Hub DDL"
                    )
                    continue
                unknown_cols = sorted(cols - hub_tables[tbl])
                for col in unknown_cols:
                    errors.append(
                        f"DDL column drift: '{tbl}.{col}' in {task_file.name} is not defined in Hub DDL"
                    )

    # 3. JS Namespace contract consistency (Profile B/C storefront contracts)
    ns_checked = check_js_namespace_contracts(bp_files, task_files, errors)

    # 4. File reference drift check (Reuse rows & prefixed theme paths)
    files_checked = check_file_references(bp_files, task_files, repo_root, prefix, errors)

    print(
        f"Consistency check: {spec_ids_checked} spec ID(s), {len(hub_tables)} hub SQL table(s), "
        f"{ddl_tasks_checked} Micro-DDL task(s), {ns_checked} JS namespace(s), {files_checked} file ref(s) verified"
    )


def _parse_dt_pair(cell: str) -> tuple[float, float] | None:
    cleaned = re.sub(r"[`*_]", "", cell).strip()
    cleaned = re.sub(r"\([^)]*\)", "", cleaned).strip()
    m = DT_PAIR_RE.search(cleaned)
    if not m:
        return None
    return float(m.group(1)), float(m.group(2))


def parse_partner_map_rows(text: str) -> list[dict]:
    """Parse 3-column Partner Blueprint Mode tracker scope map tables (BID | Current Tracker | Post-Baseline Rec.)."""
    lines = text.splitlines()
    sep_re = re.compile(r"^[\s|:-]+$")
    rows: list[dict] = []
    cols: dict[str, int | None] = {}
    in_table = False

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("|"):
            in_table = False
            cols = {}
            continue
        if sep_re.match(stripped):
            continue

        cells = _split_md_row(stripped)
        if not cells:
            continue

        if idx + 1 < len(lines) and sep_re.match(lines[idx + 1].strip()):
            hdrs = [re.sub(r"[`*_]", "", c).strip().upper() for c in cells]
            id_col = next(
                (i for i, h in enumerate(hdrs) if h in ("ID", "TRACKER ID", "TASK ID", "TICKET ID") or h.endswith(" ID")),
                None,
            )
            bid_col = next((i for i, h in enumerate(hdrs) if "BID" in h or h.startswith("WBS") or "CANONICAL" in h), None)
            cur_col = next(
                (
                    i
                    for i, h in enumerate(hdrs)
                    if i != id_col and i != bid_col and any(k in h for k in ("CURRENT", "PLANNED", "TRACKER"))
                ),
                None,
            )
            rec_col = next(
                (i for i, h in enumerate(hdrs) if any(k in h for k in ("POST-", "REC.", "RECOMMENDED"))),
                None,
            )
            if id_col is not None and bid_col is not None and rec_col is not None:
                cols = {
                    "id": id_col,
                    "title": next((i for i, h in enumerate(hdrs) if "TITLE" in h or "TIÊU ĐỀ" in h), None),
                    "status": next((i for i, h in enumerate(hdrs) if "STATUS" in h or "TRẠNG THÁI" in h), None),
                    "owner": next((i for i, h in enumerate(hdrs) if "OWNER" in h or "SỞ HỮU" in h), None),
                    "bid": bid_col,
                    "cur": cur_col,
                    "rec": rec_col,
                    "readiness": next((i for i, h in enumerate(hdrs) if "READINESS" in h), None),
                    "flags": next(
                        (i for i, h in enumerate(hdrs) if any(k in h for k in ("SPEC", "FLAG", "CONFLICT", "LINK"))),
                        None,
                    ),
                }
                in_table = True
            else:
                in_table = False
                cols = {}
            continue

        if not in_table:
            continue
        req_max = max(c for c in (cols["id"], cols["bid"], cols["rec"]) if c is not None)
        if req_max >= len(cells):
            continue

        id_m = PARTNER_ID_CELL_RE.match(cells[cols["id"]])
        if not id_m:
            continue

        def _cell(key: str) -> str:
            c_idx = cols.get(key)
            return cells[c_idx].strip() if (c_idx is not None and c_idx < len(cells)) else ""

        rows.append(
            {
                "id": id_m.group(1),
                "title": _cell("title"),
                "status": _cell("status"),
                "owner": _cell("owner"),
                "bid_raw": _cell("bid"),
                "cur_raw": _cell("cur"),
                "rec_raw": _cell("rec"),
                "readiness": _cell("readiness"),
                "flags": _cell("flags"),
                "row_blob": " | ".join(cells),
            }
        )
    return rows


def check_partner_map(
    partner_map_path: pathlib.Path,
    args,
    errors: list[str],
    docs_root: pathlib.Path,
    repo_root: pathlib.Path | None,
    prefix: str | None,
):
    text = partner_map_path.read_text(encoding="utf-8")
    rows = parse_partner_map_rows(text)
    if not rows:
        print(f"ERROR: No partner scope-map rows parsed in {partner_map_path}", file=sys.stderr)
        sys.exit(1)

    oi_truth: dict[str, str] = {}
    oi_tracker = docs_root / "tracking" / "open_items.md"
    if oi_tracker.exists():
        oi_truth.update(parse_open_items_status(oi_tracker))
    cf_tracker = docs_root / "tracking" / "scope_conflicts.md"
    if cf_tracker.exists():
        oi_truth.update(parse_open_items_status(cf_tracker, code_re=CF_CODE_RE))
    external_open = {"WITH CLIENT", "WITH PARTNER", "OPEN"}

    build_bid_d = build_rec_d = build_rec_t = 0.0
    fixed_bid_d = fixed_rec_d = fixed_rec_t = 0.0
    excluded_owners = {
        o.strip().upper()
        for o in (args.exclude_owners or "PARTNER,OUT OF SCOPE").split(",")
        if o.strip()
    }

    # Verify all markdown links in partner_map_path (e.g. specs/*.md)
    for lineno, line in enumerate(text.splitlines(), 1):
        for lnk in LINK_CELL_RE.findall(line):
            if lnk.startswith(("http://", "https://", "#", "mailto:")) or "<" in lnk:
                continue
            clean_lnk = lnk.split("#", 1)[0]
            if not clean_lnk:
                continue
            resolved = (partner_map_path.parent / clean_lnk).resolve()
            if not resolved.exists():
                errors.append(f"Partner map broken link '{clean_lnk}' at {partner_map_path.name}:{lineno}")

    for r in rows:
        tid = r["id"]
        owner_clean = re.sub(r"[`*_]", "", r["owner"]).strip().upper()
        # Strip trailing parenthetical annotations like '*(check only)*' for primary owner match
        owner_primary = re.sub(r"\([^)]*\)", "", owner_clean).strip()
        status_clean = re.sub(r"[`*_]", "", r["status"]).strip().upper()
        bid_dt = _parse_dt_pair(r["bid_raw"])
        rec_dt = _parse_dt_pair(r["rec_raw"])

        is_excluded_owner = any(ex in owner_primary for ex in excluded_owners)
        is_closed = status_clean in {"CLOSE", "CLOSED", "CANCELLED", "RESOLVE", "RESOLVED"}
        if is_excluded_owner or (is_closed and (rec_dt is None or rec_dt[0] == 0.0)):
            continue
        if bid_dt is None:
            continue

        bid_d, bid_t = bid_dt
        is_fixed_bucket = bool(
            re.search(r"\b(uat|regression|handover|cutover)\b", f"{r['title']} {r['flags']}", re.IGNORECASE)
        )
        has_row_waiver = bool(re.search(r"\[?cap-waiver\]?", r["row_blob"], re.IGNORECASE))

        if is_fixed_bucket:
            fixed_bid_d += bid_d
            if rec_dt is None:
                errors.append(f"{tid}: Fixed UAT/Handover row missing Post-Baseline Rec. d/t (must retain 100% of {bid_d:g}/{bid_t:g})")
            else:
                rec_d, rec_t = rec_dt
                fixed_rec_d += rec_d
                fixed_rec_t += rec_t
                if abs(rec_d - bid_d) > 1e-6 or abs(rec_t - bid_t) > 1e-6:
                    errors.append(
                        f"{tid}: Fixed UAT/Handover bucket ({rec_d:g}/{rec_t:g}) must stay at 100% of Canonical BID ({bid_d:g}/{bid_t:g})"
                    )
        else:
            build_bid_d += bid_d
            if rec_dt is None:
                continue
            rec_d, rec_t = rec_dt
            build_rec_d += rec_d
            build_rec_t += rec_t
            if bid_d > 0 and not has_row_waiver:
                row_pct = (rec_d / bid_d) * 100.0
                if row_pct > args.max_cap_pct + 1e-6:
                    errors.append(
                        f"{tid}: Post-Baseline Rec. dev {rec_d:g}h / {bid_d:g}h = {row_pct:.1f}% exceeds build cap {args.max_cap_pct:g}% (add [cap-waiver] if approved)"
                    )

        # Row-level readiness vs open OI/CF check when Readiness column is present
        rd_upper = re.sub(r"[`*_]", "", r["readiness"]).strip().upper()
        if rd_upper == "READY" and oi_truth:
            for code in OI_CODE_RE.findall(r["row_blob"]) + CF_CODE_RE.findall(r["row_blob"]):
                if oi_truth.get(code) in external_open:
                    errors.append(f"{tid}: marked READY in {partner_map_path.name} while referencing open {code} ({oi_truth[code]})")

    if build_bid_d > 0:
        agg_pct = (build_rec_d / build_bid_d) * 100.0
        print(
            f"Partner map parsed: {len(rows)} row(s) | Build Dev={build_rec_d:g}h/{build_bid_d:g}h ({agg_pct:.1f}%, cap <= {args.max_cap_pct:g}%) "
            f"| Fixed 100% Dev={fixed_rec_d:g}h/{fixed_bid_d:g}h | Total QA={build_rec_t + fixed_rec_t:g}h"
        )
        if agg_pct > args.max_cap_pct + 1e-6:
            errors.append(f"Partner map aggregate build allocation {agg_pct:.1f}% exceeds cap {args.max_cap_pct:g}%")
    else:
        print(f"Partner map parsed: {len(rows)} row(s)")

    # Validate per-ticket specs under specs/ when directory exists
    specs_dir = partner_map_path.parent / "specs"
    spec_files = sorted(specs_dir.glob("*.md")) if specs_dir.is_dir() else []
    known_ids = {r["id"] for r in rows}
    for sf in spec_files:
        s_txt = sf.read_text(encoding="utf-8")
        # Check ID mapping
        tid_m = re.search(r"\*\*(?:[A-Za-z0-9_-]+\s+)?ID:\*\*\s*`?([A-Za-z0-9_-]+)`?", s_txt, re.IGNORECASE)
        spec_tid = tid_m.group(1) if tid_m else sf.stem.split("-", 1)[0]
        if known_ids and spec_tid not in known_ids:
            errors.append(f"Partner spec {sf.name}: ID '{spec_tid}' not found in {partner_map_path.name}")
        if "## File Scope" not in s_txt and "## Scope" not in s_txt:
            errors.append(f"Partner spec {sf.name}: missing '## File Scope' / '## Scope' section")
        if (
            "## Out of scope" not in s_txt
            and "## Out of Scope" not in s_txt
            and "## Do NOT Build" not in s_txt
        ):
            errors.append(f"Partner spec {sf.name}: missing '## Out of scope' / '## Do NOT Build' section")
        if "## Acceptance Criteria" not in s_txt and "## Acceptance criteria" not in s_txt:
            errors.append(f"Partner spec {sf.name}: missing '## Acceptance Criteria' section")
        if "## Verification" not in s_txt:
            errors.append(f"Partner spec {sf.name}: missing '## Verification' section")

        rm = READINESS_RE.search(s_txt)
        if rm and oi_truth:
            r_state = rm.group(1).upper()
            r_paren = rm.group(2) or ""
            header_slice = s_txt.split("\n## ", 1)[0]
            if r_state == "READY":
                for code in OI_CODE_RE.findall(header_slice) + CF_CODE_RE.findall(header_slice):
                    if oi_truth.get(code) in external_open:
                        errors.append(f"Partner spec {sf.name}: Readiness READY references open {code} ({oi_truth[code]})")
            elif r_state in ("DRAFT", "BLOCKED", "BLOCKED_BY_CLIENT", "BLOCKED_BY_PARTNER") and r_paren:
                for code in OI_CODE_RE.findall(r_paren) + CF_CODE_RE.findall(r_paren):
                    st = oi_truth.get(code)
                    if st is None:
                        errors.append(f"Partner spec {sf.name}: Readiness {r_state} references unknown {code}")
                    elif st == "DECIDED":
                        errors.append(f"Partner spec {sf.name}: Readiness {r_state} references {code} which is already DECIDED")

    if args.check_packaging or args.check_all:
        # Enforce 4 mandatory Partner Blueprint Mode lock files
        arb_report = docs_root / "architecture" / "arb_review_report.md"
        shared_reg = docs_root / "architecture" / "contracts" / "shared_registry.md"
        qual_req = docs_root / "architecture" / "quality_requirements.md"
        vendor_deltas = list(docs_root.glob("*VENDOR-DELTA.md"))
        if not arb_report.is_file():
            errors.append(f"Partner Mode lock missing: {docs_root.name}/architecture/arb_review_report.md")
        if not vendor_deltas:
            errors.append(f"Partner Mode lock missing: {docs_root.name}/VENDOR-DELTA.md (or *VENDOR-DELTA.md)")
        if not shared_reg.is_file():
            errors.append(f"Partner Mode lock missing: {docs_root.name}/architecture/contracts/shared_registry.md")
        if not qual_req.is_file():
            errors.append(f"Partner Mode lock missing: {docs_root.name}/architecture/quality_requirements.md")
        if not spec_files:
            errors.append(f"Partner Mode lock missing: zero per-ticket specs found under {docs_root.name}/tasks/specs/")

    if (args.check_consistency or args.check_all) and spec_files:
        bp_files = resolve_blueprint_files(docs_root)
        ns_checked = check_js_namespace_contracts(bp_files, spec_files, errors)
        files_checked = check_file_references(bp_files, spec_files, repo_root, prefix, errors)
        print(f"Partner consistency check: {len(spec_files)} spec(s), {ns_checked} JS namespace(s), {files_checked} file ref(s) verified")


def main():
    parser = argparse.ArgumentParser(description="Verify Stage 4 Dev backlog math, hygiene, doc sync, and consistency.")
    parser.add_argument("--backlog", required=False, help="Path to docs/tasks/backlog.md (required unless using --partner-map or running --check-hygiene / --check-sync only)")
    parser.add_argument("--partner-map", required=False, help="Path to Partner Blueprint Mode 3-column tracker_scope_map.md")
    parser.add_argument("--exclude-owners", default="PARTNER,OUT OF SCOPE", help="Comma-separated non-delivery Ownership labels excluded from delivery cap in --partner-map")
    parser.add_argument("--profile", choices=["A", "B", "C"], help="System profile (sets default task hour bounds: A=4..16, B=3..10, C=3..16)")
    parser.add_argument("--dev-budget", type=float, help="Total contractual Dev hours (overrides project.json budget.devHours)")
    parser.add_argument("--max-cap-pct", type=float, default=None, help="Max %% of Dev budget allocated to build tasks (overrides project.json budget.devCapPct; fallback default 80)")
    parser.add_argument("--cap-waiver-reason", help="Required justification when overriding --max-cap-pct above project.json budget.devCapPct")
    parser.add_argument("--min-task-h", type=float, default=None, help="Min hours per task (default: 3 for Profile B/C, 4 for A)")
    parser.add_argument("--max-task-h", type=float, default=None, help="Max hours per task (default: 10 for Profile B, 16 for A/C)")
    parser.add_argument("--docs-root", help="Path to docs/ directory (defaults to parent of backlog parent)")
    parser.add_argument("--repo-root", help="Optional target repo root to verify existing files and read project.json")
    parser.add_argument("--prefix", help="Optional custom file prefix (e.g. acme) for prefixed theme file drift checks")
    parser.add_argument("--check-hygiene", action="store_true", help="Scan docs for local paths or forbidden terms")
    parser.add_argument("--forbidden", help="Comma-separated forbidden project/client terms for hygiene check")
    parser.add_argument("--check-sync", action="store_true", help="Verify blueprint image links and OI-NN cross-doc sync")
    parser.add_argument(
        "--check-consistency",
        action="store_true",
        help="Verify active 01_spec.md IDs traceability, Hub DDL vs task Micro-DDL, JS namespaces, and file refs",
    )
    parser.add_argument(
        "--check-packaging",
        action="store_true",
        help="Enforce v2.9/v2.10 task packaging: Complexity, Out of scope, Internal notes, complexity-aware SCR slice cap, DRAFT OI sanity, and Reserve/UAT presence",
    )
    parser.add_argument(
        "--check-all",
        action="store_true",
        help="Run all optional gates (--check-hygiene --check-sync --check-consistency)",
    )
    args = parser.parse_args()

    default_min, default_max = PROFILE_HOURS.get(args.profile or "A", (4.0, 16.0))
    if args.min_task_h is None:
        args.min_task_h = default_min
    if args.max_task_h is None:
        args.max_task_h = default_max

    backlog_path: pathlib.Path | None = None
    partner_map_path: pathlib.Path | None = None
    if args.backlog:
        backlog_path = pathlib.Path(args.backlog).resolve()
        if not backlog_path.exists():
            print(f"ERROR: backlog not found: {backlog_path}", file=sys.stderr)
            sys.exit(1)
    if args.partner_map:
        partner_map_path = pathlib.Path(args.partner_map).resolve()
        if not partner_map_path.exists():
            print(f"ERROR: partner scope map not found: {partner_map_path}", file=sys.stderr)
            sys.exit(1)
    if not backlog_path and not partner_map_path:
        if args.check_all or args.check_consistency or not (args.check_hygiene or args.check_sync):
            print("ERROR: --backlog or --partner-map is required unless running --check-hygiene / --check-sync only.", file=sys.stderr)
            sys.exit(1)

    anchor_task_file = backlog_path or partner_map_path
    docs_root = (
        pathlib.Path(args.docs_root).resolve()
        if args.docs_root
        else (anchor_task_file.parent.parent if anchor_task_file else pathlib.Path("docs").resolve())
    )
    repo_root = pathlib.Path(args.repo_root).resolve() if args.repo_root else None
    errors: list[str] = []
    project_cfg: dict = {}
    pj_candidates: list[pathlib.Path] = [docs_root]
    if repo_root:
        pj_candidates.append(repo_root)
    pj_candidates.append(docs_root.parent)
    seen_pj: set[pathlib.Path] = set()
    for pj_parent in pj_candidates:
        resolved_parent = pj_parent.resolve()
        if resolved_parent in seen_pj:
            continue
        seen_pj.add(resolved_parent)
        pj = resolved_parent / "project.json"
        if pj.exists():
            try:
                loaded = json.loads(pj.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    project_cfg = loaded
                    break
            except Exception as exc:
                errors.append(f"Failed to parse {pj}: {exc}")
                break

    prefix = args.prefix or ((project_cfg.get("prefix") or project_cfg.get("codePrefix") or "").lower() or None)

    cfg_budget = project_cfg.get("budget") if isinstance(project_cfg.get("budget"), dict) else {}
    non_canonical_budget_keys = sorted(
        k for k in ("canonicalBid", "totalHours", "estimation", "wbsHours") if k in project_cfg
    )
    if project_cfg and not cfg_budget and non_canonical_budget_keys:
        errors.append(
            f"project.json schema drift: missing canonical 'budget' block ({{'devHours', 'devCapPct'}}); found non-standard {non_canonical_budget_keys}"
        )
    cfg_dev_hours = cfg_budget.get("devHours")
    cfg_cap_pct = cfg_budget.get("devCapPct")
    cfg_waiver = str(cfg_budget.get("capWaiverReason") or "").strip() or None

    if args.dev_budget is None and isinstance(cfg_dev_hours, (int, float)) and cfg_dev_hours > 0:
        args.dev_budget = float(cfg_dev_hours)
    if not args.cap_waiver_reason and cfg_waiver:
        args.cap_waiver_reason = cfg_waiver

    args.configured_cap_pct = float(cfg_cap_pct) if isinstance(cfg_cap_pct, (int, float)) else None
    if args.max_cap_pct is not None:
        args.cap_source = "cli"
    elif args.configured_cap_pct is not None:
        args.max_cap_pct = args.configured_cap_pct
        args.cap_source = "project.json"
    else:
        args.max_cap_pct = 80.0
        args.cap_source = "default"

    if backlog_path:
        check_backlog_tasks(backlog_path, args, errors, docs_root=docs_root)
    if partner_map_path:
        check_partner_map(partner_map_path, args, errors, docs_root=docs_root, repo_root=repo_root, prefix=prefix)
    if args.check_all or args.check_hygiene:
        check_hygiene(docs_root, args.forbidden, errors)
    if args.check_all or args.check_sync:
        check_sync(docs_root, errors)
    if backlog_path and (args.check_all or args.check_consistency):
        check_consistency(docs_root, backlog_path, repo_root, prefix, errors)

    if errors:
        print("\nFAILED:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    if partner_map_path and not backlog_path:
        print("✓ PARTNER SCOPE MAP VERIFICATION PASSED")
    elif backlog_path:
        print("✓ BACKLOG VERIFICATION PASSED")
    else:
        print("✓ DOCS HYGIENE / SYNC CHECK PASSED")


if __name__ == "__main__":
    main()

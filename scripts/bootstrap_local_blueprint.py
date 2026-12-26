#!/usr/bin/env python3
"""
Platform-neutral In-Repo Local Blueprint Workspace scaffolder for /techlead-blueprint.
Creates a self-contained blueprint directory directly inside the target project root
(default: <repo>/tasks/_blueprint/) and excludes it locally via .git/info/exclude so:
  - No second sibling repository or fragile symlinks are needed.
  - Nothing inside the local blueprint directory appears in git status or gets pushed.
  - The repository's tracked .gitignore is never modified.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys


def _sanitize_ident(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", raw.strip().lower())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    if not cleaned:
        return "app"
    if cleaned[0].isdigit():
        return f"p_{cleaned}"
    return cleaned


def _write_if_needed(path: pathlib.Path, content: str, force: bool) -> bool:
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def _ensure_local_git_exclude(repo_root: pathlib.Path, rel_bp_dir: pathlib.Path, extra_excludes: list[str]) -> bool:
    git_dir = repo_root / ".git"
    if not git_dir.exists():
        return False

    # Fail-closed: refuse to mark a directory local-only if git already tracks files inside it
    tracked = subprocess.run(
        ["git", "-C", str(repo_root), "ls-files", str(rel_bp_dir)],
        capture_output=True,
        text=True,
    )
    if tracked.returncode == 0 and tracked.stdout.strip():
        raise RuntimeError(
            f"Refusing to exclude '{rel_bp_dir}': directory already contains git-tracked files. "
            "Use an untracked in-repo path such as 'tasks/_blueprint'."
        )

    top_part = rel_bp_dir.parts[0]
    primary_rule = f"{top_part}/" if len(rel_bp_dir.parts) >= 1 else f"{rel_bp_dir.as_posix()}/"
    # If top_part itself contains tracked files (e.g. docs/tracked.md when using docs/_blueprint),
    # exclude the exact relative blueprint directory instead of the shared parent folder.
    top_tracked = subprocess.run(
        ["git", "-C", str(repo_root), "ls-files", top_part],
        capture_output=True,
        text=True,
    )
    if top_tracked.returncode == 0 and top_tracked.stdout.strip():
        primary_rule = f"{rel_bp_dir.as_posix().strip('/')}/"

    patterns = [
        primary_rule,
        ".browser/",
        "*.xlsx",
        "*.docx",
        "*.pdf",
        "*.zip",
    ]
    for item in extra_excludes:
        if item and item not in patterns:
            patterns.append(item)

    # Resolve actual git info dir (supports standard .git/ dirs and git worktrees)
    git_path_res = subprocess.run(
        ["git", "-C", str(repo_root), "rev-parse", "--git-path", "info/exclude"],
        capture_output=True,
        text=True,
    )
    if git_path_res.returncode == 0 and git_path_res.stdout.strip():
        exclude_path = pathlib.Path(git_path_res.stdout.strip())
        if not exclude_path.is_absolute():
            exclude_path = (repo_root / exclude_path).resolve()
    else:
        exclude_path = git_dir / "info" / "exclude"

    exclude_path.parent.mkdir(parents=True, exist_ok=True)
    existing_lines = (
        exclude_path.read_text(encoding="utf-8").splitlines()
        if exclude_path.exists()
        else []
    )
    existing_set = {line.strip() for line in existing_lines}
    appended = [p for p in patterns if p not in existing_set]
    if appended:
        prefix_nl = "\n" if (existing_lines and existing_lines[-1] != "") else ""
        with exclude_path.open("a", encoding="utf-8") as fh:
            if prefix_nl:
                fh.write("\n")
            for p in appended:
                fh.write(f"{p}\n")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold an In-Repo Local Blueprint Workspace (<repo>/tasks/_blueprint/) excluded from git push via .git/info/exclude."
    )
    parser.add_argument("--repo", default=".", help="Path to the target project root directory (default: current directory)")
    parser.add_argument(
        "--blueprint-dir",
        default="tasks/_blueprint",
        help="Repo-relative directory for local unpushed blueprint artifacts (default: tasks/_blueprint)",
    )
    parser.add_argument("--brand", default="Project", help="Neutral brand/system display name")
    parser.add_argument("--platform", default="custom-fullstack", help="Target platform (e.g. custom-fullstack, shopify, headless-cms)")
    parser.add_argument("--prefix", default="app", help="Short lowercase file/resource prefix")
    parser.add_argument("--code-prefix", help="Valid identifier prefix for variables/namespaces (defaults to sanitized --prefix)")
    parser.add_argument("--deploy-branch", default="main", help="Integration or protected deployment branch in code repo")
    parser.add_argument("--tracker", default="pm-tracker", help="Primary PM issue tracker name")
    parser.add_argument("--ticket-prefix", default="TASK", help="Ticket ID prefix")
    parser.add_argument("--dev-budget", type=float, default=0.0, help="Contractual total Dev hours (BE + FE)")
    parser.add_argument("--dev-cap-pct", type=float, default=80.0, help="Max %% of Dev build budget allocated before reserve (default 80)")
    parser.add_argument("--locale", default="en-US", help="Target project locale (e.g. en-US, vi-VN)")
    parser.add_argument("--base-currency", default="USD", help="ISO-4217 base currency")
    parser.add_argument("--delta-file", default="VENDOR-DELTA.md", help="Upstream/vendor frozen-baseline delta filename")
    parser.add_argument("--extra-exclude", default="", help="Comma-separated extra patterns for .git/info/exclude")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files inside --blueprint-dir")
    args = parser.parse_args()

    repo_root = pathlib.Path(args.repo).resolve()
    if not repo_root.is_dir():
        print(f"ERROR: Target repository root does not exist: {repo_root}", file=sys.stderr)
        return 1

    bp_candidate = pathlib.Path(args.blueprint_dir)
    bp_root = (bp_candidate if bp_candidate.is_absolute() else (repo_root / bp_candidate)).resolve()
    try:
        rel_bp_dir = bp_root.relative_to(repo_root)
    except ValueError:
        print(
            f"ERROR: --blueprint-dir must reside inside --repo ({repo_root}), got: {bp_root}",
            file=sys.stderr,
        )
        return 1
    if not rel_bp_dir.parts:
        print("ERROR: --blueprint-dir must be a subdirectory inside --repo, not the repo root itself.", file=sys.stderr)
        return 1

    extra_excludes = [x.strip() for x in args.extra_exclude.split(",") if x.strip()]
    try:
        git_configured = _ensure_local_git_exclude(repo_root, rel_bp_dir, extra_excludes)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    prefix = args.prefix.strip().lower()
    code_prefix = args.code_prefix.strip() if args.code_prefix else _sanitize_ident(prefix)
    rel_bp_posix = rel_bp_dir.as_posix()

    project_cfg = {
        "brand": args.brand,
        "platform": args.platform,
        "prefix": prefix,
        "codePrefix": code_prefix,
        "environment": {
            "liveUrl": "https://www.example.com",
            "stagingUrl": "https://staging.example.com",
            "deployBranch": args.deploy_branch,
            "baseCurrency": args.base_currency,
            "locale": args.locale,
            "devPort": 3000,
        },
        "pmTracker": {
            "tool": args.tracker,
            "ticketPrefix": args.ticket_prefix,
        },
        "budget": {
            "devHours": args.dev_budget,
            "devCapPct": args.dev_cap_pct,
            "capWaiverReason": "",
        },
        "platformAdapter": {},
    }

    (bp_root / "architecture" / "domains").mkdir(parents=True, exist_ok=True)
    (bp_root / "tasks" / "specs").mkdir(parents=True, exist_ok=True)
    (bp_root / "reference").mkdir(parents=True, exist_ok=True)

    files_to_write: list[tuple[pathlib.Path, str]] = [
        (
            bp_root / "project.json",
            json.dumps(project_cfg, indent=2, ensure_ascii=False) + "\n",
        ),
        (
            bp_root / "README.md",
            f"# {args.brand} — In-Repo Local Blueprint Workspace\n\n"
            f"> **Local Delivery Documentation (`{rel_bp_posix}/`) — Excluded via `.git/info/exclude` (never pushed to project Git, `.gitignore` untouched).**\n\n"
            "## Ownership Legend\n\n"
            "| Label | Meaning |\n| --- | --- |\n"
            "| **Delivery** | Built and verified by the delivery team within agreed contract scope. |\n"
            "| **Partner** | Owned and executed by the partner/client engineering team. |\n"
            "| **Shared** | Split responsibility with explicit handoff boundary per row. |\n"
            "| **Out of Scope** | Excluded unless approved in writing via a formal Change Request. |\n\n"
            "## Git Safety Rules\n\n"
            f"- Keep all internal architecture, conflict logs, and ticket specs inside `{rel_bp_posix}/`.\n"
            f"- Never run `git add -f {rel_bp_posix}`; `.git/info/exclude` keeps `git status` clean without altering `.gitignore`.\n",
        ),
        (
            bp_root / args.delta_file,
            f"# Upstream & Baseline Delta Ledger (`{args.delta_file}`)\n\n"
            "List frozen lint/baseline files that must not experience line shifts, followed by approved insertion-only hooks.\n\n"
            "## 1. Frozen Baseline Files (Do Not Mutate Directly)\n\n"
            "| File | Frozen Constraint / Baseline Rule | Safe Extension Alternative |\n"
            "| --- | --- | --- |\n"
            "| `<path/to/frozen_file>` | `<Exact baseline rule or line lock>` | `<Adjacent module/hook>` |\n\n"
            "## 2. Approved Insertion-Only Vendor Hooks\n\n"
            "| File | Insertion Reason | Ticket ID |\n"
            "| --- | --- | --- |\n",
        ),
        (
            bp_root / "architecture" / "arb_review_report.md",
            f"# Dual-Review ARB Evaluation Report — {args.brand}\n\n"
            "- **Review Mode:** Cold-Start Dual ARB (2 independent subagents: Principal SA on live codebase + Lead BA/QA on raw source)\n"
            "- **Verdict:** `PENDING`\n\n"
            "## Blocker Remediation Log\n\n"
            "| ID | Reviewer | Severity | Verified Evidence (`file:line`) | Remediation | Status |\n"
            "| --- | --- | :---: | --- | --- | :---: |\n",
        ),
        (
            bp_root / "architecture" / "contracts" / "shared_registry.md",
            f"# Shared Contracts & Tracker Mapping — {args.brand}\n\n"
            "## 1. Shared Data, Event & UI Behavioral Contracts\n\n"
            f"- Define shared helpers, event payloads, locale namespace (`{code_prefix}`), and pass/fail UI contracts.\n\n"
            "## 2. Internal ↔ Partner Tracker ID Mapping\n\n"
            "| Internal Tracker ID | External / Commit Hook ID | Scope Summary |\n"
            "| --- | --- | --- |\n",
        ),
        (
            bp_root / "architecture" / "quality_requirements.md",
            f"# Quality Requirements & Verification Fixtures — {args.brand}\n\n"
            "| ID | Category | Numeric Target | Verification Method |\n"
            "| --- | --- | --- | --- |\n"
            "| `QR-01` | Performance / Bundle | `<Numeric threshold>` | `<Automated / Browser check>` |\n",
        ),
        (
            bp_root / "tracking" / "open_items.md",
            f"# Open Items Register — {args.brand}\n\n"
            "## 1. Blocking Delivery — `WITH CLIENT`\n\n"
            "| ID | Item | Impacted Ticket(s) | Status |\n"
            "| --- | --- | --- | --- |\n"
            "| `OI-C01` | `<Client asset or business decision>` | `<TICKET_ID>` | `WITH CLIENT` |\n\n"
            "## 2. Blocking Delivery — `WITH PARTNER`\n\n"
            "| ID | Item | Impacted Ticket(s) | Status |\n"
            "| --- | --- | --- | --- |\n"
            "| `OI-P01` | `<Partner technical dependency or commit ID mapping>` | `<TICKET_ID>` | `WITH PARTNER` |\n\n"
            "## 3. Decided\n\n"
            "| ID | Decision | Provenance & Date |\n"
            "| --- | --- | --- |\n",
        ),
        (
            bp_root / "tracking" / "scope_conflicts.md",
            f"# Scope & Contract Conflicts Register — {args.brand}\n\n"
            "| ID | Severity | Topic | Action Owner | Status |\n"
            "| --- | :---: | --- | --- | --- |\n"
            "| `CF-01` | `HIGH` | `<Conflict between Partner Docs, Canonical BID, Tracker, or Repo Baseline>` | `<PM / Partner>` | `OPEN` |\n",
        ),
        (
            bp_root / "tasks" / "tracker_scope_map.md",
            f"# Tracker Scope & 3-Column Effort Reconciliation Map — {args.brand}\n\n"
            f"- **Canonical Dev Budget:** `{args.dev_budget:g}h` · **Build Cap:** `<= {args.dev_cap_pct:g}%` *(UAT & Handover stay at `100%`)*\n\n"
            "## 1. Delivery & Partner Ticket Inventory\n\n"
            "| Tracker ID | Title (WBS) | Ownership | Canonical BID (`d/t`) | Current Tracker (`d/t`) | Post-Baseline Rec. (`d/t`) | Baseline Built | Readiness | Spec / Flags |\n"
            "| --- | --- | --- | :---: | :---: | :---: | :---: | --- | --- |\n"
            "| `T-101` | `<Core Feature Slice>` | **Delivery** | `10 / 2` | `8 / 1.8` | `7.5 / 1.8` | `0%` | `DRAFT (OI-C01)` | [T-101](specs/T-101-sample.md) |\n"
            "| `T-901` | `Cross-Feature Regression & UAT` | **Delivery** | `7 / 3` | `7 / 3` | `7 / 3` | `—` | `DRAFT` | `100%` Fixed Bucket |\n"
            "| `T-902` | `Release Handover & Cutover Support` | **Shared** | `1 / 1` | `1 / 1` | `1 / 1` | `—` | `DRAFT` | `100%` Fixed Bucket |\n",
        ),
        (
            bp_root / "tasks" / "specs" / "T-101-sample.md",
            "# `T-101` — Sample Per-Ticket Implementation Spec\n\n"
            "**Tracker ID:** `T-101` · **External Commit ID:** `[TBD — OI-P01]`  \n"
            "**Ownership:** Delivery · **Complexity:** `3 - Medium` · **Readiness:** `DRAFT (OI-C01)`  \n"
            "**Effort (Canonical BID / Current Tracker / Post-Baseline Rec.):** `10/2` · `8/1.8` · `7.5/1.8`\n\n"
            "## Goal\nImplement `<feature>` within the agreed delivery boundary.\n\n"
            "## Baseline Already Built\n- `NONE`\n\n"
            "## File Scope & Micro-Schema\n"
            "| Action | Path | Purpose |\n"
            "| --- | --- | --- |\n"
            f"| Create | `src/{prefix}-sample.js` | Sample module |\n\n"
            "## Out of scope\n- Partner-owned modules and unapproved prototype extras.\n\n"
            "## Acceptance Criteria (EARS)\n"
            "- **T-101-AC1:** `WHEN` `<trigger>`, `THE SYSTEM SHALL` `<expected outcome>`.\n\n"
            "## Verification (`V-01` & `V-02`)\n"
            "- **V-01:** Run project quality gate -> exit `0`.\n"
            "- **V-02:** Verify responsive behavior across `375px`, `768px`, and `1440px`.\n\n"
            "## Internal notes (Do not send to client)\n"
            "- Source WBS row and tracker reconciliation notes.\n",
        ),
        (
            bp_root / "guides" / "PM_TASK_GUIDE.md",
            f"# PM Tracker Alignment Workflow — {args.brand}\n\n"
            "1. **Close P0 Conflicts (`CF-*`) & Commit Hook Blockers (`OI-P*`)** before marking affected tickets `READY`.\n"
            f"2. **Enforce Build Cap vs 100% Stabilization:** Keep build tasks `<= {args.dev_cap_pct:g}%` of Canonical BID to retain a PM reserve; keep **UAT** and **Handover** at **`100%`**.\n"
            "3. **Populate Structured Tracker Fields:** Set numeric `Time estimate`, `Complexity (1-5)`, `Assignee`, and `Start..Due` dates — never leave effort only as plain prose.\n"
            "4. **Apply Honest Readiness Tags:** `READY`, `BLOCKED_BY_CLIENT`, `BLOCKED_BY_PARTNER`, or `DRAFT`.\n",
        ),
        (
            bp_root / "guides" / "DEV_QA_GUIDE.md",
            f"# Dev & QA Execution Quickstart — {args.brand}\n\n"
            f"1. All blueprint artifacts live in-repo at `{rel_bp_posix}/` and are excluded locally via `.git/info/exclude` (never edit `.gitignore` or force-add `{rel_bp_posix}/`).\n"
            f"2. Before coding, check `{rel_bp_posix}/{args.delta_file}`, `{rel_bp_posix}/architecture/contracts/shared_registry.md`, and your ticket spec under `{rel_bp_posix}/tasks/specs/`.\n"
            "3. Verify commit hook rules (commit ID format, author email, filename prefix) before the first commit.\n"
            f"4. Complete both `V-01` (lint/typecheck/guard) and `V-02` (`375px` / `768px` / `1440px` + edge cases in `{rel_bp_posix}/architecture/quality_requirements.md`).\n",
        ),
    ]

    created: list[str] = []
    for fpath, body in files_to_write:
        if _write_if_needed(fpath, body, args.force):
            created.append(str(fpath.relative_to(repo_root)))

    if git_configured:
        st = subprocess.run(
            ["git", "-C", str(repo_root), "status", "--porcelain", "--", str(rel_bp_dir)],
            capture_output=True,
            text=True,
        )
        if st.returncode == 0 and st.stdout.strip():
            print(
                f"ERROR: Git still sees files under '{rel_bp_posix}/' (check negations in .gitignore):\n{st.stdout}",
                file=sys.stderr,
            )
            return 1

    excl_note = "excluded via .git/info/exclude" if git_configured else "no .git detected"
    print(f"Local blueprint workspace ready: {rel_bp_posix}/ ({len(created)} file(s) written; {excl_note})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

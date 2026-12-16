#!/usr/bin/env python3
"""
Shopify Horizon DX & Guardrail Scaffolder for /techlead-blueprint.
Generates parameterized:
  - .shopifyignore
  - .theme-check.yml
  - eslint.config.mjs, .prettierrc.json, .prettierignore
  - .github/workflows/ci-pr.yml
  - project.json (and optional package.json via --with-package-json)
  - docs/HORIZON-VENDOR-DELTA.md
  - scripts/check-horizon-guard.sh
  - scripts/check-horizon-conventions.py
  - .husky/pre-commit, commit-msg, pre-push + .husky/scripts/*
Does NOT run git add/commit/push — prints clean 2-commit baseline instructions.
"""
import argparse
import json
import pathlib
import re
import stat


def write_file(path: pathlib.Path, content: str, executable: bool = False, overwrite: bool = False):
    if path.exists() and not overwrite:
        print(f"  skip (exists): {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    if executable:
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print(f"  wrote: {path}")


def main():
    parser = argparse.ArgumentParser(description="Scaffold Shopify Horizon DX guardrails & Husky hooks.")
    parser.add_argument("--target", required=True, help="Target repo root directory")
    parser.add_argument("--prefix", required=True, help="Short lowercase prefix (e.g. acme, brand)")
    parser.add_argument("--branch", required=True, help="Integration rebuild branch (e.g. rebuild-phase2)")
    parser.add_argument("--ticket-prefix", help="Ticket ID prefix for commit-msg (default: uppercase of --prefix)")
    parser.add_argument("--pm-tool", choices=["clickup", "jira", "teamwork"], default="clickup", help="PM tracker format for commit-msg hook (default: clickup)")
    parser.add_argument("--brand", default="", help="Optional brand display name for project.json")
    parser.add_argument("--store", default="", help="Optional *.myshopify.com domain for project.json")
    parser.add_argument("--live-theme-id", default="", help="Optional live Shopify theme ID (read-only guard)")
    parser.add_argument("--staging-theme-id", default="", help="Optional unpublished staging theme ID")
    parser.add_argument("--dev-budget", type=float, default=0, help="Optional contractual Dev hours for project.json (budget.devHours)")
    parser.add_argument("--dev-cap-pct", type=float, default=80, help="Optional per-project Dev allocation cap %% for project.json (default: 80)")
    parser.add_argument("--allowed-email-domains", default="", help="Optional comma-separated git user.email domains allowed in commit-msg hook")
    parser.add_argument("--with-package-json", action="store_true", help="Also scaffold parameterized package.json (lint, format, theme:check, horizon:guard, quality)")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing files")
    args = parser.parse_args()

    root = pathlib.Path(args.target).resolve()
    prefix = args.prefix.lower().strip("-_")
    tprefix = (args.ticket_prefix or prefix.upper()).strip("-")
    branch = args.branch.strip()
    pm_tool = args.pm_tool

    print(f"Scaffolding Horizon DX in {root} (prefix={prefix}, branch={branch}, ticket={tprefix}, pm={pm_tool})...")

    write_file(
        root / "project.json",
        json.dumps(
            {
                "brand": args.brand,
                "platform": "shopify",
                "prefix": prefix,
                "codePrefix": prefix,
                "environment": {
                    "liveUrl": "",
                    "stagingUrl": "",
                    "deployBranch": branch,
                    "baseCurrency": "",
                    "devPort": 9292,
                },
                "pmTracker": {
                    "tool": pm_tool,
                    "ticketPrefix": tprefix,
                },
                "budget": {
                    "devHours": args.dev_budget,
                    "devCapPct": args.dev_cap_pct,
                    "capWaiverReason": "",
                },
                "platformAdapter": {
                    "shopify": {
                        "storeDomain": args.store,
                        "baseTheme": "Shopify Horizon",
                        "liveThemeId": args.live_theme_id,
                        "stagingThemeId": args.staging_theme_id,
                    }
                },
            },
            indent=2,
        ) + "\n",
        overwrite=args.overwrite,
    )

    write_file(
        root / ".shopifyignore",
        """# Internal docs, tooling, raw specs & AI folders — never push to Shopify
.git/*
.github/*
.husky/*
.gemini/*
.ai/*
.claude/*
.agents/*
.browser/*
node_modules/*
docs/*
tasks/*
scripts/*
tests/*
*.md
*.xlsx
*.xls
*.docx
*.doc
*.pdf
*.pptx
.env*
package.json
package-lock.json
project.json
eslint.config.mjs
.prettierrc.json
.prettierignore
.theme-check.yml

# Optional store-managed JSON ignores (uncomment during UAT/Transfer freeze or post-Go-Live):
# config/settings_data.json
# config/markets.json
# sections/*.json
# templates/*.json
# templates/**/*.json
# blocks/ai_gen_block*
# /locales\\/(?!.*\\.schema\\.json$).*\\.json/
""",
        overwrite=args.overwrite,
    )

    write_file(
        root / "docs/HORIZON-VENDOR-DELTA.md",
        f"""# Horizon Vendor Delta Ledger

Mọi chỉnh sửa vào file gốc của **Shopify Horizon** chỉ được phép là **INSERTION-ONLY (`0` dòng bị xóa, tối đa `HORIZON_DELTA_MAX_LINES=40` dòng chèn thêm)** và bắt buộc đăng ký vào bảng dưới đây để `scripts/check-horizon-guard.sh` cho phép đi qua.

- `config/settings_schema.json` (nhóm cuối có setting ID bắt đầu bằng `{prefix}_`) và `locales/*.json` (chỉ thêm/sửa subtree top-level `"{prefix}"`) được guard kiểm tra tự động, không cần khai báo vào bảng dưới.

| File | Mục đích chèn (Insertion-Only) | Task / ADR |
|---|---|---|
""",
        overwrite=args.overwrite,
    )

    guard_script = r"""#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

PREFIX=$(python3 -c 'import json; print(json.load(open("project.json")).get("prefix",""))' 2>/dev/null || echo "")
CODE_PREFIX=$(python3 -c 'import json; print(json.load(open("project.json")).get("codePrefix",""))' 2>/dev/null || echo "")
if [[ -z "$PREFIX" || -z "$CODE_PREFIX" ]]; then
  echo "✗ horizon guard: project.json needs 'prefix' and 'codePrefix'."
  exit 1
fi

BASE_REF="${1:-${HORIZON_GUARD_BASE:-}}"
if [[ -z "$BASE_REF" ]]; then
  DEPLOY_BRANCH=$(python3 -c 'import json; d=json.load(open("project.json")); print((d.get("environment") or {}).get("deployBranch") or (d.get("theme") or {}).get("rebuildBranch") or "")' 2>/dev/null || echo "")
  CUR_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")
  if [[ -n "$DEPLOY_BRANCH" && -n "$CUR_BRANCH" && "$CUR_BRANCH" != "HEAD" && "$CUR_BRANCH" != "$DEPLOY_BRANCH" ]]; then
    if git rev-parse --verify "origin/${DEPLOY_BRANCH}" >/dev/null 2>&1; then
      BASE_REF="origin/${DEPLOY_BRANCH}"
    elif git rev-parse --verify "${DEPLOY_BRANCH}" >/dev/null 2>&1; then
      BASE_REF="${DEPLOY_BRANCH}"
    else
      BASE_REF="HEAD"
    fi
  else
    BASE_REF="HEAD"
  fi
fi

BASE_TREE="${BASE_REF%%...*}"
BASE_TREE="${BASE_TREE%%..*}"

if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
  echo "✓ horizon guard (no commit yet)"
  exit 0
fi

has_horizon_theme() {
  local ref="$1"
  local schema
  schema=$(git show "${ref}:config/settings_schema.json" 2>/dev/null || true)
  grep -q '"theme_name": "Horizon"' <<<"$schema"
}

if ! has_horizon_theme "$BASE_TREE" && ! has_horizon_theme HEAD; then
  echo "✓ horizon guard (base is still legacy theme — guard activates automatically after Commit 1 Horizon base)"
  exit 0
fi

if [[ "$BASE_REF" == "HEAD" ]]; then
  DIFF_BASE="HEAD"
elif [[ "$BASE_REF" == *"..."* ]]; then
  LEFT="${BASE_REF%%...*}"
  RIGHT="${BASE_REF#*...}"
  DIFF_BASE="$(git merge-base "$LEFT" "${RIGHT:-HEAD}")"
else
  if ! git rev-parse --verify "$BASE_REF" >/dev/null 2>&1; then
    echo "✗ horizon guard: base ref '$BASE_REF' not found."
    exit 1
  fi
  DIFF_BASE="$(git merge-base "$BASE_REF" HEAD)"
fi

allowed="^((assets|sections|snippets|blocks)/_?${PREFIX}-"
allowed+="|assets/icon-${PREFIX}-"
allowed+='|templates/([^/]+/)?[^/]+\.json$'
allowed+='|templates/robots\.txt\.liquid$'
allowed+='|sections/[^/]+-group\.json$'
allowed+='|config/settings_data\.json$'
allowed+='|docs/|scripts/|tests/|\.github/|\.husky/'
allowed+='|AGENTS\.md$|CLAUDE\.md$|README\.md$|CHANGELOG\.md$'
allowed+='|project\.json$|package\.json$|package-lock\.json$'
allowed+='|eslint\.config\.mjs$|\.theme-check\.yml$|\.gitignore$|\.shopifyignore$|\.prettierrc\.json$|\.prettierignore$)'

violations=$(git diff --name-only "$DIFF_BASE" -- | grep -Ev "$allowed" || true)

if grep -qx 'config/settings_schema.json' <<<"$violations"; then
  if CODE_PREFIX="$CODE_PREFIX" DIFF_BASE="$DIFF_BASE" python3 - <<'PY'
import json, os, re, subprocess, sys
MARK = os.environ["CODE_PREFIX"] + "_"
DIFF_BASE = os.environ["DIFF_BASE"]
def strip_jsonc(text):
    return re.sub(r'"(?:\\.|[^"\\])*"|/\*[\s\S]*?\*/|//[^\n]*', lambda m: m.group(0) if m.group(0).startswith('"') else "", text)
def horizon_prefix(groups):
    def is_project(group):
        ids = [s["id"] for s in group.get("settings", []) if "id" in s]
        return bool(ids) and all(i.startswith(MARK) for i in ids)
    i = len(groups)
    while i > 0 and is_project(groups[i - 1]):
        i -= 1
    return groups[:i]
head_raw = subprocess.run(["git", "show", f"{DIFF_BASE}:config/settings_schema.json"], capture_output=True, text=True, check=True).stdout
head = json.loads(strip_jsonc(head_raw))
work = json.loads(strip_jsonc(open("config/settings_schema.json", encoding="utf-8").read()))
sys.exit(0 if horizon_prefix(work) == horizon_prefix(head) else 1)
PY
  then
    violations=$(grep -vx 'config/settings_schema.json' <<<"$violations" || true)
  fi
fi

locale_files=$(grep -E '^locales/[^/]+\.json$' <<<"$violations" || true)
for loc_file in $locale_files; do
  if ! git cat-file -e "${DIFF_BASE}:${loc_file}" 2>/dev/null; then
    violations=$(grep -vx "$loc_file" <<<"$violations" || true)
  elif PREFIX="$PREFIX" DIFF_BASE="$DIFF_BASE" LOC_FILE="$loc_file" python3 - <<'PY'
import json, os, re, subprocess, sys
PREFIX = os.environ["PREFIX"]
DIFF_BASE = os.environ["DIFF_BASE"]
LOC_FILE = os.environ["LOC_FILE"]
def strip_jsonc(text):
    return re.sub(r'"(?:\\.|[^"\\])*"|/\*[\s\S]*?\*/|//[^\n]*', lambda m: m.group(0) if m.group(0).startswith('"') else "", text)
base_raw = subprocess.run(["git", "show", f"{DIFF_BASE}:{LOC_FILE}"], capture_output=True, text=True, check=True).stdout
base = json.loads(strip_jsonc(base_raw))
work = json.loads(strip_jsonc(open(LOC_FILE, encoding="utf-8").read()))
if not isinstance(base, dict) or not isinstance(work, dict):
    sys.exit(1)
base_vendor = {k: v for k, v in base.items() if k != PREFIX}
work_vendor = {k: v for k, v in work.items() if k != PREFIX}
sys.exit(0 if work_vendor == base_vendor else 1)
PY
  then
    violations=$(grep -vx "$loc_file" <<<"$violations" || true)
  fi
done

MAX_DELTA_LINES="${HORIZON_DELTA_MAX_LINES:-40}"
ledger_files=$(grep -oE '^\| `((assets|blocks|config|layout|locales|sections|snippets|templates)/[^`]+)` \|' docs/HORIZON-VENDOR-DELTA.md 2>/dev/null | sed -E 's/^\| `([^`]+)` \|$/\1/' || true)
for file in $ledger_files; do
  if grep -qx "$file" <<<"$violations"; then
    read -r added deleted < <(git diff --numstat "$DIFF_BASE" -- "$file" | awk '{print $1, $2}')
    if [[ -n "$deleted" && "$deleted" == "0" ]]; then
      if [[ "$added" =~ ^[0-9]+$ ]] && (( added <= MAX_DELTA_LINES )); then
        violations=$(grep -vx "$file" <<<"$violations" || true)
      else
        echo "✗ Horizon guard: '$file' exceeds insertion cap ($added > $MAX_DELTA_LINES lines; move logic into a ${PREFIX}- file or set HORIZON_DELTA_MAX_LINES)."
      fi
    fi
  fi
done

if [[ -n "$violations" ]]; then
  echo "✗ Horizon guard: vendor files modified (use ${PREFIX}- files or register insertion-only delta in docs/HORIZON-VENDOR-DELTA.md):"
  echo "$violations"
  if grep -qE '^templates/.*\.liquid$' <<<"$violations"; then
    echo "  Hint: For cross-page fragments, use sections/${PREFIX}-<feature>.liquid with Section Rendering API (?section_id=${PREFIX}-<feature>) instead of alternate templates/*.liquid."
  fi
  exit 1
fi
echo "✓ horizon guard"
"""

    write_file(
        root / "scripts/check-horizon-guard.sh",
        guard_script,
        executable=True,
        overwrite=args.overwrite,
    )

    conventions_script = r'''#!/usr/bin/env python3
"""
Horizon Conventions & Schema Validator for custom <prefix>-* / _<prefix>-* files and JSON templates.
Zero external dependencies (Python 3 stdlib only). Supports /* lint-allow: <token> - <reason> */ markers.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA_RE = re.compile(r"\{%-?\s*schema\s*-?%\}(.*?)\{%-?\s*endschema\s*-?%\}", re.DOTALL)
JS_TAG_RE = re.compile(r"\{%-?\s*javascript\s*-?%\}(.*?)\{%-?\s*endjavascript\s*-?%\}", re.DOTALL)
SETTING_ID_RE = re.compile(r"^[a-z][a-z0-9_-]*$")


def strip_jsonc(text: str) -> str:
    return re.sub(
        r'"(?:\\.|[^"\\])*"|/\*[\s\S]*?\*/|//[^\n]*',
        lambda m: m.group(0) if m.group(0).startswith('"') else "",
        text,
    )


def has_allow(content: str, token: str) -> bool:
    return bool(re.search(rf"lint-allow:\s*{re.escape(token)}\b", content, re.IGNORECASE))


def check_settings_list(rel: str, settings: list, errors: list[str]):
    for s in settings:
        if not isinstance(s, dict):
            continue
        sid = s.get("id")
        if isinstance(sid, str) and not SETTING_ID_RE.match(sid):
            errors.append(f"{rel}: setting id '{sid}' must match ^[a-z][a-z0-9_-]*$")
        stype = s.get("type")
        if stype == "url" and "default" in s:
            errors.append(f"{rel}: url setting '{sid or '?'}' must not define 'default' (Shopify sync rejects it)")
        if stype == "range":
            mn, mx, step = s.get("min"), s.get("max"), s.get("step", 1)
            if isinstance(mn, (int, float)) and isinstance(mx, (int, float)) and isinstance(step, (int, float)) and step > 0:
                steps = (mx - mn) / step
                if steps > 100 + 1e-9:
                    errors.append(f"{rel}: range setting '{sid or '?'}' has {steps:g} steps (> 100 limit)")


def scan_for_gid(obj, rel: str, errors: list[str]):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and v.startswith("gid://shopify/"):
                errors.append(f"{rel}: setting '{k}' stores GID '{v}' (use handle instead)")
            else:
                scan_for_gid(v, rel, errors)
    elif isinstance(obj, list):
        for item in obj:
            scan_for_gid(item, rel, errors)


def main() -> int:
    pj = ROOT / "project.json"
    if not pj.exists():
        print("✗ horizon conventions: missing project.json")
        return 1
    prefix = (json.loads(pj.read_text(encoding="utf-8")).get("prefix") or "").strip()
    if not prefix:
        print("✗ horizon conventions: project.json missing 'prefix'")
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    files: list[pathlib.Path] = []
    for folder, patterns in (
        ("sections", (f"{prefix}-*.liquid",)),
        ("blocks", (f"{prefix}-*.liquid", f"_{prefix}-*.liquid")),
        ("snippets", (f"{prefix}-*.liquid",)),
        ("assets", (f"{prefix}-*.js", f"{prefix}-*.css")),
    ):
        d = ROOT / folder
        if d.exists():
            for pat in patterns:
                files.extend(sorted(d.glob(pat)))

    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        txt = p.read_text(encoding="utf-8")

        if p.suffix in {".liquid", ".css"}:
            if "!important" in txt:
                if has_allow(txt, "important"):
                    warnings.append(f"{rel}: '!important' allowed via lint-allow")
                else:
                    errors.append(f"{rel}: '!important' forbidden (use specificity or lint-allow: important)")

        if p.suffix == ".liquid":
            if re.search(r"<style[ >]", txt):
                if has_allow(txt, "style"):
                    warnings.append(f"{rel}: '<style>' tag allowed via lint-allow")
                else:
                    errors.append(f"{rel}: raw '<style>' tag forbidden (use {{% stylesheet %}} / {{% style %}})")
            if re.search(r"\|\s*within:\s*collection\b", txt):
                errors.append(f"{rel}: '| within: collection' forbidden (causes duplicate product URLs)")
            if re.search(r"\bfor\s+\w+\s+in\s+section\.blocks\b", txt) and not has_allow(txt, "block-loop"):
                errors.append(f"{rel}: 'for ... in section.blocks' forbidden (use {{% content_for 'blocks' %}})")
            if p.parent.name == "sections" and re.search(r"\{%-?\s*doc\s*-?%\}", txt):
                errors.append(f"{rel}: '{{% doc %}}' is invalid inside sections/ (use {{% comment %}})")

            for js_blk in JS_TAG_RE.findall(txt):
                if "announcement-bar" in js_blk and not has_allow(txt, "bundler"):
                    errors.append(f"{rel}: '{{% javascript %}}' contains 'announcement-bar' bundler-collision string")

            sm = SCHEMA_RE.search(txt)
            if sm:
                try:
                    schema = json.loads(sm.group(1))
                except json.JSONDecodeError as exc:
                    errors.append(f"{rel}: invalid schema JSON ({exc})")
                    schema = None
                if isinstance(schema, dict):
                    name = schema.get("name")
                    if isinstance(name, str) and not name.startswith("t:") and len(name) > 25:
                        errors.append(f"{rel}: schema name '{name}' exceeds 25 chars ({len(name)})")
                    if isinstance(schema.get("settings"), list):
                        check_settings_list(rel, schema["settings"], errors)
                    for blk in schema.get("blocks") or []:
                        if isinstance(blk, dict) and isinstance(blk.get("settings"), list):
                            check_settings_list(rel, blk["settings"], errors)

        if p.suffix == ".js" or "{% javascript" in txt or "<script" in txt:
            if "connectedCallback" in txt and "disconnectedCallback" not in txt and not has_allow(txt, "lifecycle"):
                errors.append(f"{rel}: connectedCallback without disconnectedCallback (or lint-allow: lifecycle)")
            if "addEventListener" in txt:
                has_cleanup = any(tok in txt for tok in ("removeEventListener", "AbortController", "{ signal", "{signal"))
                if not has_cleanup:
                    if has_allow(txt, "listener"):
                        warnings.append(f"{rel}: addEventListener without cleanup allowed via lint-allow")
                    else:
                        errors.append(f"{rel}: addEventListener without removeEventListener/AbortController (or lint-allow: listener)")

    json_targets: list[pathlib.Path] = []
    tdir = ROOT / "templates"
    if tdir.exists():
        json_targets.extend(sorted(tdir.rglob("*.json")))
    sdir = ROOT / "sections"
    if sdir.exists():
        json_targets.extend(sorted(sdir.glob("*-group.json")))

    for jp in json_targets:
        rel = jp.relative_to(ROOT).as_posix()
        try:
            data = json.loads(strip_jsonc(jp.read_text(encoding="utf-8")))
        except Exception as exc:
            errors.append(f"{rel}: invalid JSON template ({exc})")
            continue
        scan_for_gid(data, rel, errors)

    for w in warnings:
        print(f"! {w}")
    if errors:
        print("✗ horizon conventions failed:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"✓ horizon conventions ({len(files)} custom file(s), {len(json_targets)} JSON template(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''
    write_file(
        root / "scripts/check-horizon-conventions.py",
        conventions_script,
        executable=True,
        overwrite=args.overwrite,
    )

    write_file(
        root / ".husky/pre-commit",
        'sh "$(dirname "$0")/scripts/validate-pre-commit.sh" || exit 1\nbash "$(dirname "$0")/../scripts/check-horizon-guard.sh" || exit 1\nif [ -f scripts/check-horizon-conventions.py ]; then\n  python3 scripts/check-horizon-conventions.py || exit 1\nfi\nif [ -f package.json ] && grep -q \'"lint-staged"\' package.json; then\n  npx lint-staged\nfi\n',
        executable=True,
        overwrite=args.overwrite,
    )
    write_file(
        root / ".husky/commit-msg",
        'sh "$(dirname "$0")/scripts/validate-commit-msg.sh" "$1"\n',
        executable=True,
        overwrite=args.overwrite,
    )
    write_file(
        root / ".husky/pre-push",
        'sh "$(dirname "$0")/scripts/validate-push.sh"\n',
        executable=True,
        overwrite=args.overwrite,
    )
    write_file(
        root / ".husky/scripts/validate-pre-commit.sh",
        """#!/usr/bin/env sh
staged="$(git diff --cached --name-only --diff-filter=ACMR)"
blocked="$(echo "$staged" | grep -E '^(tasks/|\\.gemini/|\\.ai/|\\.claude/|\\.agents/|\\.browser/|\\.env)|(\\.(xlsx|xls|docx|doc|pdf|pptx)$)' || true)"
if [ -n "$blocked" ]; then
  echo "ERROR: Forbidden internal or raw ET/spec files staged:"
  echo "$blocked"
  exit 1
fi
exit 0
""",
        executable=True,
        overwrite=args.overwrite,
    )
    branch_prefix = branch.split("-")[0] if "-" in branch else branch
    prefix_alt = f"^{re.escape(tprefix)}-[A-Za-z0-9_-]+"
    if branch_prefix and branch_prefix != tprefix:
        prefix_alt += f"|^{re.escape(branch_prefix)}-[A-Za-z0-9_-]+"

    if pm_tool == "jira":
        msg_regex = f"{prefix_alt}|https?://|#[0-9]+"
        msg_hint = f"Expected '{tprefix}-123: <summary>', '{branch}: <summary>', or ticket URL."
    elif pm_tool == "teamwork":
        msg_regex = f"{prefix_alt}|#[0-9]+|https?://"
        msg_hint = f"Expected '#<task_id>: <summary>', '{branch}: <summary>', or Teamwork task URL."
    else:
        msg_regex = f"{prefix_alt}|#[a-z0-9]{{5,}}|^[a-z0-9]*[0-9][a-z0-9]{{4,}}:|https?://|#[0-9]+"
        msg_hint = f"Expected ClickUp ID '#z93r0bahut: <summary>', '{branch}: <summary>', '{tprefix}-01: <summary>', or ticket URL."

    allowed_domains = [d.strip().lstrip("@").lower() for d in (args.allowed_email_domains or "").split(",") if d.strip()]
    if allowed_domains:
        domain_patterns = "|".join(f"*@{d}" for d in allowed_domains)
        email_check_block = f"""case "$committer_email" in
  {domain_patterns}) ;;
  *)
    echo "ERROR: git user.email is '$committer_email' (expected domain: {', '.join(allowed_domains)})."
    exit 1
    ;;
esac"""
    else:
        email_check_block = """case "$committer_email" in
  *@*.*) ;;
  *)
    echo "ERROR: git user.email is missing or invalid ('$committer_email'). Configure git user.email first."
    exit 1
    ;;
esac"""

    write_file(
        root / ".husky/scripts/validate-commit-msg.sh",
        f"""#!/usr/bin/env sh
commit_msg_file="$1"
msg="$(head -n1 "$commit_msg_file")"
committer_email="$(git config user.email || true)"
{email_check_block}
case "$msg" in
  "Merge "*|"Revert "*|fixup!*|squash!*|"Update from Shopify for theme"*) exit 0 ;;
esac
if ! echo "$msg" | grep -qE '{msg_regex}'; then
  echo "ERROR: Invalid commit message format ($msg)."
  echo "{msg_hint}"
  exit 1
fi
exit 0
""",
        executable=True,
        overwrite=args.overwrite,
    )

    protected_branches = [b for b in ("master", "main", "staging", "development") if b != branch]
    protected_regex = f"^({'|'.join(protected_branches)})$"
    write_file(
        root / ".husky/scripts/validate-push.sh",
        f"""#!/usr/bin/env sh
protected_regex='{protected_regex}'

while read -r local_ref local_sha remote_ref remote_sha; do
  remote_branch="$(echo "$remote_ref" | sed -E 's#^refs/heads/##')"
  if echo "$remote_branch" | grep -qE "$protected_regex"; then
    echo "ERROR: Direct push to protected branch '$remote_branch' is blocked. Use '{branch}' or '{tprefix}-<ID>-<slug>'."
    exit 1
  fi
done

if [ -f scripts/check-horizon-guard.sh ]; then
  bash scripts/check-horizon-guard.sh || exit 1
fi
if [ -f scripts/check-horizon-conventions.py ]; then
  python3 scripts/check-horizon-conventions.py || exit 1
fi
if [ -f package.json ] && grep -q '"quality"' package.json; then
  if [ -d node_modules ]; then
    npm run quality || exit 1
  else
    echo "WARN: node_modules missing — run 'npm ci' to enable full quality gate on pre-push."
  fi
fi
exit 0
""",
        executable=True,
        overwrite=args.overwrite,
    )

    write_file(
        root / ".theme-check.yml",
        f"""extends: theme-check:recommended

# English is authoritative; inherited Horizon translations are vendor-owned and not maintained.
MatchingTranslations:
  enabled: false

ignore:
  - node_modules/**
  - docs/**
  - tasks/**
  - scripts/**
  - tests/**
  - dev/**
  - design-exports/**
  - .husky/**
  - .github/**

# Upstream Shopify Horizon v4.5.0 vendor-owned patterns.
# Scoped strictly to untouched Horizon files so all custom `{prefix}-*` / `_{prefix}-*` files remain 100% checked.
CaptureOnContentForBlock:
  ignore:
    - blocks/_collection-card.liquid
    - blocks/_collection-link.liquid
    - blocks/_featured-blog-posts-card.liquid
    - blocks/_featured-product.liquid
    - blocks/collection-card.liquid
    - blocks/contact-form.liquid
    - blocks/product-recommendations.liquid
    - sections/collection-links.liquid
    - sections/collection-list.liquid
    - sections/featured-blog-posts.liquid
    - sections/featured-product-information.liquid
    - sections/featured-product.liquid
    - sections/header.liquid
    - sections/main-cart.liquid
    - sections/main-collection-list.liquid
    - sections/main-collection.liquid
    - sections/product-information.liquid
    - sections/product-list.liquid
    - sections/product-recommendations.liquid
    - sections/search-results.liquid

UniqueStaticBlockId:
  ignore:
    - sections/collection-links.liquid
    - sections/header.liquid
    - sections/main-cart.liquid
    - sections/product-list.liquid

UnknownFilter:
  ignore:
    - blocks/disclosures.liquid
    - snippets/cart-disclosure-tooltip.liquid

RemoteAsset:
  ignore:
    - snippets/view-transition-opt-in.liquid

UnclosedHTMLElement:
  ignore:
    - snippets/bento-grid.liquid

ValidDocParamNames:
  ignore:
    - snippets/background-media.liquid
    - snippets/blog-comment-form.liquid
    - snippets/card-gallery.liquid
    - snippets/collection-card.liquid
    - snippets/gift-card-recipient-form.liquid
    - snippets/group.liquid
    - snippets/header-actions.liquid
    - snippets/header-drawer.liquid
    - snippets/image.liquid
    - snippets/mega-menu-list.liquid
    - snippets/pagination-controls.liquid
    - snippets/product-grid.liquid
    - snippets/product-media-gallery-content.liquid
    - snippets/resource-card.liquid
    - snippets/search.liquid
    - snippets/section.liquid
    - snippets/slideshow-controls.liquid
    - snippets/slideshow-slide.liquid
    - snippets/slideshow.liquid
    - snippets/util-product-grid-card-size.liquid
    - snippets/util-product-media-sizes-attr.liquid
    - snippets/variant-main-picker.liquid
""",
        overwrite=args.overwrite,
    )

    write_file(
        root / "eslint.config.mjs",
        f"""import shopify from '@shopify/eslint-plugin';
import compat from 'eslint-plugin-compat';
import globals from 'globals';

export default [
  {{
    ignores: [
      'node_modules/**',
      'docs/**',
      'tasks/**',
      'scripts/**',
      '.husky/**',
      'assets/!({prefix}-*.js)',
    ],
  }},
  ...shopify.configs.esnext,
  ...shopify.configs.prettier,
  {{
    files: ['assets/{prefix}-*.js'],
    plugins: {{
      compat,
    }},
    languageOptions: {{
      globals: {{
        ...globals.browser,
        Shopify: 'readonly',
      }},
    }},
    rules: {{
      'sort-class-members/sort-class-members': 'off',
      '@shopify/strict-component-boundaries': 'off',
      'no-console': 'warn',
    }},
  }},
];
""",
        overwrite=args.overwrite,
    )

    write_file(
        root / ".prettierrc.json",
        json.dumps(
            {
                "plugins": ["@shopify/prettier-plugin-liquid"],
                "printWidth": 100,
                "singleQuote": True,
                "overrides": [{"files": "*.liquid", "options": {"printWidth": 120}}],
            },
            indent=2,
        ) + "\n",
        overwrite=args.overwrite,
    )

    write_file(
        root / ".prettierignore",
        """node_modules/
docs/
tasks/
scripts/
templates/
sections/*-group.json
config/settings_data.json
locales/
.husky/
package-lock.json
""",
        overwrite=args.overwrite,
    )

    ci_pr_yml = r"""name: PR Quality Gate

on:
  pull_request:
    branches:
      - __BRANCH__
      - main
      - master
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: pr-quality-${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  quality:
    name: Lint, Format, Theme Check & Horizon Guard
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '22'
          cache: npm

      - name: Install project dependencies
        run: npm ci

      - name: Install Shopify CLI
        run: npm install -g @shopify/cli

      - name: ESLint (assets/__PREFIX__-*.js)
        run: npm run lint

      - name: Prettier check (__PREFIX__-* / ___PREFIX__-*)
        run: npm run format:check

      - name: Shopify Theme Check
        run: npm run theme:check

      - name: Horizon Vendor Guard
        env:
          PR_BASE_REF: ${{ github.base_ref }}
        run: |
          if [ -n "$PR_BASE_REF" ]; then
            HORIZON_GUARD_BASE="origin/$PR_BASE_REF" npm run horizon:guard
          else
            npm run horizon:guard
          fi

      - name: Horizon Conventions & Schema Check
        run: npm run horizon:conventions

      - name: Write job summary
        if: always()
        run: |
          {
            echo "### PR Quality Gate Summary"
            echo "- Event: \`${{ github.event_name }}\`"
            echo "- Ref: \`${{ github.ref_name }}\`"
            echo "- Checks: ESLint, Prettier, Shopify Theme Check, Horizon Vendor Guard"
          } >> "$GITHUB_STEP_SUMMARY"
""".replace("__BRANCH__", branch).replace("__PREFIX__", prefix)

    write_file(
        root / ".github/workflows/ci-pr.yml",
        ci_pr_yml,
        overwrite=args.overwrite,
    )

    if args.with_package_json:
        pkg_json = {
            "name": f"{prefix}-shopify-theme",
            "version": "1.0.0",
            "private": True,
            "description": f"{args.brand or prefix.upper()} Storefront built on Shopify Horizon",
            "engines": {"node": ">=22"},
            "scripts": {
                "prepare": "husky",
                "format": f'prettier --write --no-error-on-unmatched-pattern "sections/{prefix}-*.liquid" "snippets/{prefix}-*.liquid" "blocks/{prefix}-*.liquid" "blocks/_{prefix}-*.liquid" "assets/{prefix}-*.{{js,css}}"',
                "format:check": f'prettier --check --no-error-on-unmatched-pattern "sections/{prefix}-*.liquid" "snippets/{prefix}-*.liquid" "blocks/{prefix}-*.liquid" "blocks/_{prefix}-*.liquid" "assets/{prefix}-*.{{js,css}}"',
                "lint": f'eslint --no-error-on-unmatched-pattern "assets/{prefix}-*.js"',
                "lint:fix": f'eslint --no-error-on-unmatched-pattern "assets/{prefix}-*.js" --fix',
                "theme:check": "shopify theme check",
                "horizon:guard": "bash scripts/check-horizon-guard.sh",
                "horizon:conventions": "python3 scripts/check-horizon-conventions.py",
                "quality": "npm run lint && npm run format:check && npm run theme:check && npm run horizon:guard && npm run horizon:conventions",
            },
            "devDependencies": {
                "@shopify/eslint-plugin": "^50.0.0",
                "@shopify/prettier-plugin-liquid": "^1.11.0",
                "eslint": "^9.39.5",
                "eslint-plugin-compat": "^7.0.2",
                "globals": "^17.11.0",
                "husky": "^9.1.7",
                "lint-staged": "^17.3.0",
                "prettier": "^3.9.6",
            },
            "lint-staged": {
                f"assets/{prefix}-*.js": ["eslint --fix"],
                f"{{sections,snippets,blocks,assets}}/{{{prefix}-,_{prefix}-}}*.{{liquid,css,json}}": ["prettier --write"],
            },
            "browserslist": ["defaults", "not IE 11", "not op_mini all"],
        }
        write_file(
            root / "package.json",
            json.dumps(pkg_json, indent=2) + "\n",
            overwrite=args.overwrite,
        )

    print("\nNext manual steps (2-Commit Clean Baseline — never auto-committed):")
    print("  # Commit 1: Clean vanilla Horizon base (activates Horizon Vendor Guard)")
    print("  git add -A assets blocks config layout locales sections snippets templates")
    print(f'  git commit -m "{branch}: replace legacy theme with clean Shopify Horizon base"')
    print("  # Commit 2: DX tooling, Husky hooks & Blueprint docs")
    print("  git add .gitignore .shopifyignore .theme-check.yml eslint.config.mjs .prettierrc.json .prettierignore project.json .github .husky scripts docs")
    if args.with_package_json:
        print("  git add package.json")
    print(f'  git commit -m "{branch}: add DX quality gate, Horizon vendor guard and blueprint docs"')


if __name__ == "__main__":
    main()

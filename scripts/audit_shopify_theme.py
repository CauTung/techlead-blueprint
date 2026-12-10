#!/usr/bin/env python3
"""
Phase 0 Legacy Shopify Theme Forensic Auditor.
Extracts active App Embeds/Blocks, Metafields (namespace.key), Metaobjects,
Shopify Markets contexts, and SEO/Tracking baseline (GSC, GTM, GA4, Clarity,
JSON-LD, robots.txt, llms.txt) from any Shopify theme directory.
"""
import argparse
import json
import pathlib
import re
import sys


_JSONC_RE = re.compile(r'"(?:\\.|[^"\\])*"|/\*[\s\S]*?\*/|//[^\n]*')


def strip_json_comments(raw: str) -> str:
    return _JSONC_RE.sub(lambda m: m.group(0) if m.group(0).startswith('"') else "", raw)


def load_json_relaxed(path: pathlib.Path):
    if not path.exists():
        return None
    try:
        return json.loads(strip_json_comments(path.read_text(encoding='utf-8', errors='ignore')))
    except Exception as exc:
        print(f"WARNING: Failed to parse JSON {path.name}: {exc}", file=sys.stderr)
        return None


def audit_theme(theme_dir: pathlib.Path) -> str:
    lines = [
        "# Phase 0 Legacy Shopify Theme Audit (Auto-Extracted)",
        "",
        f"- **Target Theme Folder**: `{theme_dir.name}`",
    ]

    # 1. Theme identity from settings_schema.json
    schema_raw = (theme_dir / "config/settings_schema.json").read_text(encoding='utf-8', errors='ignore') if (theme_dir / "config/settings_schema.json").exists() else ""
    m_name = re.search(r'"theme_name"\s*:\s*"([^"]+)"', schema_raw)
    m_ver = re.search(r'"theme_version"\s*:\s*"([^"]+)"', schema_raw)
    lines.append(f"- **Detected Base Theme**: `{m_name.group(1) if m_name else 'Unknown'}` v`{m_ver.group(1) if m_ver else 'Unknown'}`")
    lines.append("")

    # 2. App Embeds & App Blocks from config/settings_data.json + templates/*.json
    settings_data = load_json_relaxed(theme_dir / "config/settings_data.json") or {}
    current = settings_data.get("current", {}) if isinstance(settings_data, dict) else {}
    blocks = current.get("blocks", {}) if isinstance(current, dict) else {}

    app_embeds = []
    for bid, bval in blocks.items():
        if isinstance(bval, dict) and "shopify://apps/" in str(bval.get("type", "")):
            app_embeds.append((bval.get("type", ""), not bool(bval.get("disabled", False)), bid))

    json_sources: list[pathlib.Path] = []
    if (theme_dir / "templates").exists():
        json_sources.extend(sorted((theme_dir / "templates").rglob("*.json")))
    if (theme_dir / "sections").exists():
        json_sources.extend(sorted((theme_dir / "sections").glob("*-group.json")))

    app_blocks_in_templates = []
    for tf in json_sources:
        tdata = load_json_relaxed(tf)
        if not isinstance(tdata, dict):
            continue
        sections_obj = tdata.get("sections") if isinstance(tdata.get("sections"), dict) else {}
        found_in_file: set[tuple[str, bool]] = set()
        for sec in sections_obj.values():
            if not isinstance(sec, dict):
                continue
            sec_disabled = bool(sec.get("disabled", False))
            blocks_obj = sec.get("blocks") if isinstance(sec.get("blocks"), dict) else {}
            for bval in blocks_obj.values():
                if isinstance(bval, dict) and "shopify://apps/" in str(bval.get("type", "")):
                    found_in_file.add((str(bval["type"]), sec_disabled or bool(bval.get("disabled", False))))
        if not found_in_file:
            raw_t = json.dumps(tdata)
            for m in sorted(set(re.findall(r'shopify://apps/[^"]+', raw_t))):
                found_in_file.add((m, False))
        for m, is_dis in sorted(found_in_file):
            app_blocks_in_templates.append((str(tf.relative_to(theme_dir)), m, not is_dis))

    lines.append("## 1. Active App Embeds & Template App Blocks")
    lines.append("")
    if app_embeds:
        lines.append("| App Embed Type | Enabled? | Block ID |")
        lines.append("|---|:---:|---|")
        for t, en, bid in sorted(app_embeds):
            lines.append(f"| `{t}` | {'**YES**' if en else 'disabled'} | `{bid}` |")
    else:
        lines.append("_No `shopify://apps/` embeds found in `config/settings_data.json`._")
    lines.append("")
    if app_blocks_in_templates:
        lines.append("| Template / Group File | App Block | Enabled? |")
        lines.append("|---|---|:---:|")
        for f, t, en in app_blocks_in_templates:
            lines.append(f"| `{f}` | `{t}` | {'**YES**' if en else 'disabled'} |")
        lines.append("")

    # 3. Metafields & Metaobjects scan
    mf_hits = {}
    mo_hits = {}
    mf_re = re.compile(r'metafields\.([a-zA-Z0-9_-]+)\.([a-zA-Z0-9_-]+)')
    mo_re = re.compile(r'metaobjects\.([a-zA-Z0-9_-]+)')
    for ext in ("*.liquid", "*.json"):
        for f in theme_dir.rglob(ext):
            if any(part in f.parts for part in (".git", "node_modules")):
                continue
            txt = f.read_text(encoding='utf-8', errors='ignore')
            rel = str(f.relative_to(theme_dir))
            for ns, key in mf_re.findall(txt):
                mf_hits.setdefault(f"{ns}.{key}", set()).add(rel)
            for handle in mo_re.findall(txt):
                mo_hits.setdefault(handle, set()).add(rel)

    lines.append("## 2. Metafields & Metaobjects Found (Must-Keep Candidates)")
    lines.append("")
    if mf_hits:
        lines.append("| Metafield (`namespace.key`) | Referenced In |")
        lines.append("|---|---|")
        for k, files in sorted(mf_hits.items()):
            sample = ", ".join(f"`{x}`" for x in sorted(files)[:5])
            extra = f" (+{len(files)-5} more)" if len(files) > 5 else ""
            lines.append(f"| `{k}` | {sample}{extra} |")
    else:
        lines.append("_No custom `metafields.<ns>.<key>` references detected._")
    lines.append("")
    if mo_hits:
        lines.append("| Metaobject Handle | Referenced In |")
        lines.append("|---|---|")
        for k, files in sorted(mo_hits.items()):
            sample = ", ".join(f"`{x}`" for x in sorted(files)[:5])
            lines.append(f"| `{k}` | {sample} |")
        lines.append("")

    # 4. Shopify Markets contexts
    ctx_files = sorted(theme_dir.glob("templates/*.context.*.json")) + sorted(theme_dir.glob("sections/*.context.*.json"))
    markets = sorted(set(re.findall(r'\.context\.([^.]+)\.json$', "\n".join(str(x) for x in ctx_files), flags=re.M)))
    lines.append("## 3. Shopify Markets Contexts Detected")
    lines.append("")
    if markets:
        lines.append(f"- **Market Handles**: {', '.join(f'`{m}`' for m in markets)}")
        for cf in ctx_files:
            lines.append(f"  - `{cf.relative_to(theme_dir)}`")
    else:
        lines.append("_No `*.context.<market>.json` files found._")
    lines.append("")

    # 5. SEO & Tracking Baseline
    theme_liquid = (theme_dir / "layout/theme.liquid").read_text(encoding='utf-8', errors='ignore') if (theme_dir / "layout/theme.liquid").exists() else ""
    all_snippets = "\n".join(
        f.read_text(encoding='utf-8', errors='ignore')
        for f in (theme_dir / "snippets").glob("*.liquid")
    ) if (theme_dir / "snippets").exists() else ""
    combined = theme_liquid + "\n" + all_snippets

    gsc = sorted(set(re.findall(r'google-site-verification["\']\s+content=["\']([^"\']+)["\']', combined)))
    gtm = sorted(set(re.findall(r'GTM-[A-Z0-9]+', combined)))
    ga4 = sorted(set(re.findall(r'G-[A-Z0-9]{6,}', combined)))
    jsonld_files = sorted(
        str(f.relative_to(theme_dir))
        for f in theme_dir.rglob("*.liquid")
        if "application/ld+json" in f.read_text(encoding='utf-8', errors='ignore')
    )
    has_robots = (theme_dir / "templates/robots.txt.liquid").exists()
    has_llms = any(theme_dir.rglob("*llms*"))

    lines.append("## 4. SEO & Tracking Baseline")
    lines.append("")
    lines.append("| Signal | Detected Value / Status |")
    lines.append("|---|---|")
    lines.append(f"| Google Search Console (`google-site-verification`) | {', '.join(f'`{c}`' for c in gsc) if gsc else 'None'} |")
    lines.append(f"| Google Tag Manager (`GTM-*`) | {', '.join(f'`{c}`' for c in gtm) if gtm else 'None'} |")
    lines.append(f"| Google Analytics 4 (`G-*`) | {', '.join(f'`{c}`' for c in ga4) if ga4 else 'None'} |")
    has_canonical = 'rel="canonical"' in combined or "rel='canonical'" in combined
    lines.append(f'| Canonical (`rel="canonical"`) | {"Present in `theme.liquid` / snippets" if has_canonical else "Check meta-tags snippet"} |')
    lines.append(f"| JSON-LD (`application/ld+json`) files | {', '.join(f'`{x}`' for x in jsonld_files) if jsonld_files else 'None (check structured_data filter)'} |")
    lines.append(f"| Custom `templates/robots.txt.liquid` | {'YES (Must review)' if has_robots else 'No (Shopify Platform-native default)'} |")
    lines.append(f"| `llms.txt` | {'Present' if has_llms else 'Not present (Platform OOTB Baseline -> OI-NN)'} |")
    lines.append("")

    # 6. Custom non-standard files (AI blocks / EComposer / etc.)
    ai_blocks = sorted(str(f.relative_to(theme_dir)) for f in theme_dir.glob("blocks/ai_gen_block_*.liquid"))
    ecom_files = sorted(str(f.relative_to(theme_dir)) for f in theme_dir.rglob("ecom*.liquid"))
    if ai_blocks or ecom_files:
        lines.append("## 5. Legacy Technical Debt Signals (AI Blocks / Page Builders)")
        lines.append("")
        if ai_blocks:
            lines.append(f"- **AI-generated blocks ({len(ai_blocks)})**: " + ", ".join(f"`{x}`" for x in ai_blocks[:10]))
        if ecom_files:
            lines.append(f"- **EComposer files ({len(ecom_files)})**: " + ", ".join(f"`{x}`" for x in ecom_files[:10]))
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Audit a legacy Shopify theme directory for Phase 0 Blueprint.")
    parser.add_argument("--theme-dir", required=True, help="Path to legacy Shopify theme root")
    parser.add_argument("--out", help="Optional output Markdown file path (prints to stdout if omitted)")
    args = parser.parse_args()

    theme_dir = pathlib.Path(args.theme_dir).resolve()
    if not theme_dir.exists():
        print(f"ERROR: theme directory not found: {theme_dir}", file=sys.stderr)
        sys.exit(1)

    report = audit_theme(theme_dir)
    if args.out:
        out_path = pathlib.Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report, encoding="utf-8")
        print(f"✓ Wrote Phase 0 Shopify audit to {out_path}")
    else:
        print(report)


if __name__ == "__main__":
    main()

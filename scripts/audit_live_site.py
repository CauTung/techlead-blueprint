#!/usr/bin/env python3
"""
Hybrid Pha 0 Live Website & Google Fonts Self-Audit Tool for /techlead-blueprint.

SCOPE NOTICE:
  - Intended for Brownfield Migration & In-Place Storefront Rebuild projects that ALREADY
    have a live site. For pure Greenfield (new from scratch) projects, skip live site
    route checks and pass only `--fonts` if verifying Figma fonts on Google Fonts CDN.

MODES (Hybrid):
  1. Zero-dependency Python stdlib probe (always runs):
     HTTP status of key URLs (/robots.txt, /sitemap.xml, /llms.txt, Shopify endpoints),
     GSC/GTM/Pixel tags, JSON-LD @type counts (detecting duplicates), currency/theme hints,
     and Google Fonts CSS + Vietnamese .woff2 availability check.
  2. Optional Playwright JS Console / Uncaught Error probe (auto-runs if Python Playwright
     with Chromium is available on the machine; skipped cleanly otherwise).
"""
import argparse
import html.parser
import json
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request


UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


class MetaAndLdParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.gsc_codes: list[str] = []
        self.ld_types: list[str] = []
        self._in_ld = False
        self._ld_buf: list[str] = []

    def handle_starttag(self, tag, attrs):
        amap = dict(attrs)
        if tag == "meta" and amap.get("name", "").lower() == "google-site-verification":
            if amap.get("content"):
                self.gsc_codes.append(amap["content"])
        elif tag == "script" and (amap.get("type") or "").lower() == "application/ld+json":
            self._in_ld = True
            self._ld_buf = []

    def handle_data(self, data):
        if self._in_ld:
            self._ld_buf.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._in_ld:
            self._in_ld = False
            raw = "".join(self._ld_buf).strip()
            try:
                parsed = json.loads(raw)
                queue = list(parsed if isinstance(parsed, list) else [parsed])
                while queue:
                    item = queue.pop(0)
                    if not isinstance(item, dict):
                        continue
                    if isinstance(item.get("@graph"), list):
                        queue.extend(item["@graph"])
                    if "@type" in item:
                        t = item["@type"]
                        self.ld_types.extend(t if isinstance(t, list) else [str(t)])
            except Exception:
                pass


def fetch(url: str, timeout: int = 15, extra_headers: dict[str, str] | None = None):
    headers = {"User-Agent": UA}
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, dict(resp.headers), resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="replace") if err.fp else ""
        return err.code, dict(err.headers or {}), body
    except Exception as exc:
        return 0, {}, str(exc)


def check_google_fonts(fonts_spec: str) -> list[str]:
    lines = ["## Google Fonts & Subset Availability (CDN Self-Check)", ""]
    lines.append("| Font Spec | Google Fonts CSS | Vietnamese `.woff2` Subset | Status |")
    lines.append("|---|:---:|:---:|---|")
    for raw in [s.strip() for s in fonts_spec.split(";") if s.strip()]:
        family, weights = (raw.split(":", 1) + ["400"])[:2]
        family_q = urllib.parse.quote(family.strip()).replace("%20", "+")
        raw_weights = [w.strip() for w in weights.split(",") if w.strip()]
        sorted_weights = sorted(raw_weights, key=lambda w: (0, int(w)) if w.isdigit() else (1, w))
        weights_q = ";".join(sorted_weights)
        css_url = f"https://fonts.googleapis.com/css2?family={family_q}:wght@{weights_q}&display=swap"
        status, _, body = fetch(css_url)
        has_vn = "vietnamese" in body.lower() and ".woff2" in body.lower()
        verdict = "READY (Google Fonts / Self-Host)" if status == 200 else f"HTTP {status} (Manual `.woff2` check)"
        lines.append(f"| `{family.strip()}` (`{weights_q}`) | HTTP `{status}` | {'YES' if has_vn else 'no'} | {verdict} |")
    lines.append("")
    return lines


def run_browser_probe(url: str, extra_paths: list[str], max_routes: int = 4) -> list[str]:
    lines = ["## Headless Browser Console & JS Error Probe (Auto-Detected)", ""]
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        lines.append("_Skipped: Python `playwright` package not installed in this environment (HTTP stdlib checks above still completed cleanly)._")
        lines.append("")
        return lines

    base = url.rstrip("/")
    targets = [base + "/"] + [base + (p if p.startswith("/") else "/" + p) for p in extra_paths]
    console_errors: list[str] = []
    page_errors: list[str] = []
    probe_targets = targets[:max_routes]

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(viewport={"width": 1440, "height": 900}, user_agent=UA)
            page = ctx.new_page()
            state = {"route": "/"}
            page.on(
                "console",
                lambda msg: console_errors.append(f"[{state['route']}] {msg.text}") if msg.type == "error" else None,
            )
            page.on(
                "pageerror",
                lambda err: page_errors.append(f"[{state['route']}] {err}"),
            )
            for target in probe_targets:
                state["route"] = target.replace(base, "") or "/"
                try:
                    page.goto(target, wait_until="domcontentloaded", timeout=20000)
                    page.wait_for_timeout(1200)
                except Exception as exc:
                    page_errors.append(f"[{state['route']}] Navigation failed: {exc}")
            browser.close()
    except Exception as exc:
        lines.append(f"_Playwright probe unavailable or failed cleanly ({exc})._")
        lines.append("")
        return lines

    if not console_errors and not page_errors:
        lines.append(f"- Checked {len(probe_targets)} route(s): **0 console errors / 0 uncaught JS exceptions**.")
    else:
        for err in (page_errors + console_errors)[:20]:
            lines.append(f"- `JS_ERR` {err[:220]}")
    lines.append("")
    return lines


def audit_site(args) -> str:
    lines = [f"# Pha 0 Live Site & External Resource Self-Audit", ""]
    if args.mode == "greenfield":
        lines.append("- **Project Mode**: `Greenfield` (New build — existing live storefront route audit skipped by design).")
        lines.append("")
        if args.fonts:
            lines.extend(check_google_fonts(args.fonts))
        return "\n".join(lines)

    if not args.url:
        print("ERROR: --url is required unless --mode greenfield", file=sys.stderr)
        sys.exit(1)

    base = args.url.rstrip("/")
    lines.append(f"- **Target Live URL**: {base}")
    lines.append(f"- **Audit Mode**: `{args.mode}`")
    lines.append("")

    # 1. Core HTML Signals
    status, headers, home_html = fetch(base + "/")
    parser = MetaAndLdParser()
    if home_html:
        parser.feed(home_html)

    gtm_ids = sorted(set(re.findall(r'GTM-[A-Z0-9]+', home_html)))
    hdr_lower = {k.lower(): v for k, v in headers.items()}
    is_shopify = "Shopify" in hdr_lower.get("server", "") or "Shopify.theme" in home_html or "cdn.shopify.com" in home_html
    currency_m = re.search(r'"active_currency"\s*:\s*"([A-Z]{3})"|Shopify\.currency\s*=\s*\{"active":"([A-Z]{3})"', home_html)
    active_currency = (currency_m.group(1) or currency_m.group(2)) if currency_m else "Unknown"
    theme_m = re.search(r'Shopify\.theme\s*=\s*\{[^}]*"name"\s*:\s*"([^"]+)"', home_html)
    theme_name = theme_m.group(1) if theme_m else "Unknown"

    ld_counts: dict[str, int] = {}
    for t in parser.ld_types:
        ld_counts[t] = ld_counts.get(t, 0) + 1
    dup_ld = [f"{k} (x{v})" for k, v in ld_counts.items() if v > 1]

    lines.append("## Live Storefront & Tracking Signals")
    lines.append("")
    lines.append(f"- **Home HTTP Status**: `{status}` | **Platform Detected**: `{'Shopify' if is_shopify else 'Custom/Other'}`")
    if is_shopify:
        lines.append(f"- **Live Theme**: `{theme_name}` | **Active Currency**: `{active_currency}`")
    lines.append(f"- **GSC Verification Tags**: {', '.join(f'`{c}`' for c in parser.gsc_codes) if parser.gsc_codes else 'None detected'}")
    lines.append(f"- **GTM Container IDs**: {', '.join(f'`{g}`' for g in gtm_ids) if gtm_ids else 'None detected'}")
    lines.append(f"- **JSON-LD Types on Home**: {', '.join(f'`{k}` (x{v})' for k, v in sorted(ld_counts.items())) or 'None'}")
    if dup_ld:
        lines.append(f"- **WARNING (Duplicate JSON-LD)**: {', '.join(dup_ld)}")
    lines.append("")

    # 2. Key Route & Machine-Readable Checks
    default_paths = ["/robots.txt", "/sitemap.xml", "/llms.txt"]
    if is_shopify:
        default_paths.append("/collections.json?limit=50")
    extra_paths = [p.strip() for p in (args.paths or "").split(",") if p.strip()]
    all_paths = list(dict.fromkeys(default_paths + extra_paths))

    lines.append("## Route & Endpoint Probes")
    lines.append("")
    lines.append("| Path | HTTP Status | Content-Type / Notes |")
    lines.append("|---|:---:|---|")
    for p in all_paths:
        path = p if p.startswith("/") else "/" + p
        st, hdrs, body = fetch(base + path)
        ctype = hdrs.get("Content-Type", hdrs.get("content-type", "")).split(";")[0]
        note = ctype
        if path.startswith("/collections.json") and st == 200:
            try:
                cols = json.loads(body).get("collections", [])
                note = f"{len(cols)} collection(s) returned"
            except Exception:
                pass
        lines.append(f"| `{path}` | `{st}` | {note} |")
    lines.append("")

    # 3. Google Fonts check
    if args.fonts:
        lines.extend(check_google_fonts(args.fonts))

    # 4. Optional Browser JS Console probe
    if not args.no_browser:
        probe_routes = [p for p in extra_paths if not p.endswith((".txt", ".xml", ".json"))]
        lines.extend(run_browser_probe(base, probe_routes, max_routes=args.max_browser_routes))

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Hybrid Pha 0 live site & Google Fonts self-audit (skip route probes on Greenfield)."
    )
    parser.add_argument("--url", help="Live site base URL (e.g. https://example.com)")
    parser.add_argument(
        "--mode",
        choices=["in-place-rebuild", "migration", "greenfield"],
        default="in-place-rebuild",
        help="Project mode (default: in-place-rebuild; use greenfield for --fonts only)",
    )
    parser.add_argument("--paths", help="Comma-separated extra paths to probe (e.g. /products/sample,/pages/stockist)")
    parser.add_argument("--fonts", help='Semicolon-separated Google Fonts check (e.g. "Zalando Sans:400,500;Spectral:300")')
    parser.add_argument("--no-browser", action="store_true", help="Skip optional Playwright JS console probe")
    parser.add_argument("--max-browser-routes", type=int, default=4, help="Max routes inspected in Playwright probe (default: 4)")
    parser.add_argument("--out", help="Optional Markdown output path")
    args = parser.parse_args()

    report = audit_site(args)
    if args.out:
        out_p = pathlib.Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(report, encoding="utf-8")
        print(f"✓ Saved live audit report to {out_p}")
    else:
        print(report)


if __name__ == "__main__":
    main()

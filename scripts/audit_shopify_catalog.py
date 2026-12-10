#!/usr/bin/env python3
"""
Shopify Adapter: Product Catalog & Option Distribution Auditor for /techlead-blueprint.
Zero external dependencies (Python stdlib).

Usage:
  # Audit from Shopify Admin Product Export CSV:
  python3 scripts/audit_shopify_catalog.py --csv products_export.csv [--out report.md]

  # Audit from live public storefront /products.json (paginated):
  python3 scripts/audit_shopify_catalog.py --url https://example.com [--max-pages 10] [--out report.md]
"""
import argparse
import collections
import csv
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request


UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"


def load_from_csv(csv_path: pathlib.Path) -> list[dict]:
    products: dict[str, dict] = {}
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            handle = (row.get("Handle") or "").strip()
            if not handle:
                continue
            prod = products.setdefault(
                handle,
                {
                    "handle": handle,
                    "title": (row.get("Title") or "").strip(),
                    "product_type": (row.get("Type") or "").strip(),
                    "vendor": (row.get("Vendor") or "").strip(),
                    "opt_names": [],
                    "opt_map": {},
                    "opt_values": collections.defaultdict(set),
                    "variants": 0,
                },
            )
            if not prod["title"] and row.get("Title"):
                prod["title"] = row["Title"].strip()
            if not prod["product_type"] and row.get("Type"):
                prod["product_type"] = row["Type"].strip()

            if not prod["opt_map"]:
                for idx in (1, 2, 3):
                    oname = (row.get(f"Option{idx} Name") or "").strip()
                    if oname and oname.lower() != "title":
                        prod["opt_map"][idx] = oname
                        prod["opt_names"].append(oname)

            has_variant_data = (
                any((row.get(f"Option{i} Value") or "").strip() for i in (1, 2, 3))
                or bool((row.get("Variant SKU") or "").strip())
                or bool((row.get("Variant Price") or "").strip())
            )
            if has_variant_data:
                prod["variants"] += 1
                for idx in (1, 2, 3):
                    oname = (row.get(f"Option{idx} Name") or "").strip() or prod["opt_map"].get(idx, "")
                    oval = (row.get(f"Option{idx} Value") or "").strip()
                    if oname and oname.lower() != "title" and oval and oval.lower() != "default title":
                        prod["opt_values"][oname].add(oval)
    return list(products.values())


def fetch_products_page(url: str) -> dict:
    for attempt in range(3):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                ctype = (resp.headers.get("Content-Type") or "").lower()
                raw = resp.read().decode("utf-8", errors="replace")
                if "html" in ctype or raw.lstrip().startswith("<!"):
                    print(
                        "ERROR: Storefront returned HTML instead of JSON (store may be password-protected); use --csv export instead.",
                        file=sys.stderr,
                    )
                    sys.exit(1)
                return json.loads(raw)
        except urllib.error.HTTPError as err:
            if err.code == 429 and attempt < 2:
                wait_s = float(err.headers.get("Retry-After") or (2 ** (attempt + 1)))
                time.sleep(min(wait_s, 10.0))
                continue
            raise
    return {}


def load_from_url(base_url: str, max_pages: int) -> list[dict]:
    base = base_url.rstrip("/")
    all_prods: list[dict] = []
    truncated = False
    for page in range(1, max_pages + 1):
        if page > 1:
            time.sleep(0.8)
        url = f"{base}/products.json?limit=250&page={page}"
        data = fetch_products_page(url)
        batch = data.get("products") or []
        if not batch:
            break
        for p in batch:
            opt_names = []
            opt_values = collections.defaultdict(set)
            for opt in p.get("options") or []:
                oname = (opt.get("name") or "").strip()
                vals = [str(v).strip() for v in (opt.get("values") or []) if str(v).strip()]
                if oname.lower() == "title" and vals == ["Default Title"]:
                    continue
                if oname:
                    opt_names.append(oname)
                    opt_values[oname].update(vals)
            all_prods.append(
                {
                    "handle": p.get("handle", ""),
                    "title": p.get("title", ""),
                    "product_type": (p.get("product_type") or "").strip(),
                    "vendor": (p.get("vendor") or "").strip(),
                    "opt_names": opt_names,
                    "opt_values": opt_values,
                    "variants": len(p.get("variants") or []),
                }
            )
        if len(batch) < 250:
            break
        if page == max_pages:
            truncated = True
    if truncated:
        print(
            f"WARNING: Reached --max-pages={max_pages} ({len(all_prods)} products); additional products may be truncated. Re-run with higher --max-pages or --csv.",
            file=sys.stderr,
        )
    return all_prods


def build_report(products: list[dict], source_label: str) -> str:
    total = len(products)
    total_variants = sum(p["variants"] for p in products)
    max_variants = max((p["variants"] for p in products), default=0)
    pattern_counts = collections.Counter()
    type_counts = collections.Counter()
    single_color_multi_other = 0
    over_100_variants = 0

    for p in products:
        names = p["opt_names"]
        pattern = " + ".join(names) if names else "Default Title (No Options)"
        pattern_counts[pattern] += 1
        type_counts[p["product_type"] or "(Uncategorized)"] += 1
        if p["variants"] > 100:
            over_100_variants += 1
        color_key = next((n for n in names if n.lower() in ("color", "colour", "màu", "màu sắc")), None)
        if color_key and len(p["opt_values"].get(color_key, set())) == 1:
            single_color_multi_other += 1

    lines = [
        "# Shopify Catalog & Option Structure Audit",
        "",
        f"- **Source**: `{source_label}`",
        f"- **Total Products**: `{total}` | **Total Variants**: `{total_variants}` | **Max Variants / Product**: `{max_variants}`",
        f"- **Products with > 100 Variants**: `{over_100_variants}`",
        f"- **Single-Value Colour Candidates (Product Stitching Signal)**: `{single_color_multi_other}` / `{total}`",
        "",
        "## 1. Option Structure Breakdown",
        "",
        "| Option Pattern | Products | Share |",
        "|---|---:|---:|",
    ]
    for pat, cnt in pattern_counts.most_common():
        pct = (cnt / total * 100) if total else 0
        lines.append(f"| `{pat}` | {cnt} | {pct:.1f}% |")

    lines.extend(["", "## 2. Top Product Types", "", "| Product Type | Count |", "|---|---:|"])
    for ptype, cnt in type_counts.most_common(20):
        lines.append(f"| `{ptype}` | {cnt} |")
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Audit Shopify Product Catalog option distribution from CSV or /products.json.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--csv", help="Path to Shopify Products Export CSV")
    group.add_argument("--url", help="Public storefront URL (reads /products.json)")
    parser.add_argument("--max-pages", type=int, default=10, help="Max 250-item pages to fetch from /products.json (default 10)")
    parser.add_argument("--out", help="Optional Markdown output path")
    args = parser.parse_args()

    if args.csv:
        p = pathlib.Path(args.csv).resolve()
        if not p.exists():
            print(f"ERROR: CSV not found: {p}", file=sys.stderr)
            sys.exit(1)
        products = load_from_csv(p)
        src = p.name
    else:
        try:
            products = load_from_url(args.url, args.max_pages)
        except urllib.error.HTTPError as err:
            print(
                f"ERROR: {args.url.rstrip('/')}/products.json returned HTTP {err.code} "
                f"(rate-limited or restricted). Export Products CSV from Shopify Admin and re-run with --csv <file>.",
                file=sys.stderr,
            )
            sys.exit(1)
        src = args.url.rstrip("/") + "/products.json"

    report = build_report(products, src)
    if args.out:
        out_p = pathlib.Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(report, encoding="utf-8")
        print(f"✓ Saved Shopify catalog audit ({len(products)} products) to {out_p}")
    else:
        print(report)


if __name__ == "__main__":
    main()

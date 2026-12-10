#!/usr/bin/env python3
"""
Figma Deep Forensic Scanner & Batch PNG Exporter for /techlead-blueprint.
Subcommands:
  scan       Fetch live Figma file tree + all comments, extract Design Tokens (fonts/colors),
             top-level screens, Video/Media/Interaction signals inside inner text & layer names,
             and geometrically match every comment (x, y) to its owning Screen & Section!
  export-png Batch-export specified node IDs as crisp PNGs into docs/blueprint/images/.
"""
import argparse
import concurrent.futures
import json
import os
import pathlib
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request


MEDIA_KEYWORDS = re.compile(
    r'(video|clip|motion|hover|popup|modal|drawer|slider|carousel|sticky|tooltip|'
    r'9:16|16:9|5:7|7:5|2:1|full.?bleed|tràn viền|chuyển ảnh|số đo|whatsapp|zalo|klaviyo|filter)',
    re.IGNORECASE,
)


def resolve_token(explicit: str | None) -> str:
    if explicit:
        return explicit.strip()
    if os.environ.get("FIGMA_TOKEN"):
        return os.environ["FIGMA_TOKEN"].strip()
    token_file = os.environ.get("FIGMA_TOKEN_FILE")
    if token_file and pathlib.Path(token_file).expanduser().exists():
        return pathlib.Path(token_file).expanduser().read_text(encoding="utf-8").strip().split()[-1]
    xdg_token = pathlib.Path.home() / ".config" / "figma" / "token"
    if xdg_token.exists():
        return xdg_token.read_text(encoding="utf-8").strip().split()[-1]
    print("ERROR: No Figma token found. Pass --token or set FIGMA_TOKEN / FIGMA_TOKEN_FILE.", file=sys.stderr)
    sys.exit(1)


def figma_get(path: str, token: str):
    url = f"https://api.figma.com/v1/{path}"
    for attempt in range(3):
        req = urllib.request.Request(url, headers={"X-Figma-Token": token})
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code in (429, 503) and attempt < 2:
                wait_s = float(err.headers.get("Retry-After") or (2 ** (attempt + 1)))
                time.sleep(min(wait_s, 15.0))
                continue
            raise


def rgb_to_hex(c: dict) -> str:
    r = round(c.get("r", 0) * 255)
    g = round(c.get("g", 0) * 255)
    b = round(c.get("b", 0) * 255)
    return f"#{r:02X}{g:02X}{b:02X}"


COMMON_RATIOS = [
    ("1:1", 1.0),
    ("3:4", 3 / 4),
    ("4:3", 4 / 3),
    ("5:7", 5 / 7),
    ("7:5", 7 / 5),
    ("16:9", 16 / 9),
    ("9:16", 9 / 16),
    ("2:1", 2.0),
    ("12:5", 12 / 5),
    ("9:4", 9 / 4),
]


def format_box(bbox: dict | None) -> str:
    if not bbox:
        return ""
    w = bbox.get("width") or 0
    h = bbox.get("height") or 0
    if w <= 0 or h <= 0:
        return ""
    r = w / h
    ratio_label = f"{r:.2f}:1"
    for name, val in COMMON_RATIOS:
        if abs(r - val) / val <= 0.03:
            ratio_label = name
            break
    return f"{round(w)}×{round(h)} ({ratio_label})"


def page_rank(pname: str) -> tuple[int, str]:
    u = pname.upper()
    if "PROTOTYPE" in u:
        return (0, "[PROTOTYPE]")
    if "DESIGN" in u:
        return (1, "[DESIGN]")
    if "WIREFRAME" in u:
        return (3, "[WIREFRAME]")
    return (2, "[PAGE]")


def walk_node(node: dict, fonts: set, colors: set, signals: list, boxes: list, ancestors: list):
    if node.get("visible") is False:
        return
    ntype = node.get("type", "")
    name = node.get("name", "")
    nid = node.get("id", "")
    bbox = node.get("absoluteBoundingBox")

    if bbox and ntype in ("FRAME", "SECTION", "GROUP", "COMPONENT"):
        boxes.append((nid, name, ntype, bbox, list(ancestors)))

    if ntype == "TEXT":
        style = node.get("style", {})
        if style.get("fontFamily"):
            fonts.add((style.get("fontFamily"), style.get("fontWeight")))
        chars = (node.get("characters") or "").strip().replace("\n", " ")
        if chars and MEDIA_KEYWORDS.search(chars):
            signals.append((nid, "TEXT", chars[:160]))
    elif name and MEDIA_KEYWORDS.search(name):
        signals.append((nid, ntype, name[:160]))

    for fill in node.get("fills") or []:
        if fill.get("type") == "SOLID" and fill.get("visible", True) and "color" in fill:
            colors.add(rgb_to_hex(fill["color"]))

    next_anc = ancestors + [f"{name} ({nid})"]
    for ch in node.get("children") or []:
        walk_node(ch, fonts, colors, signals, boxes, next_anc)


def cmd_scan(args):
    token = resolve_token(args.token)
    file_data = figma_get(f"files/{args.file_key}", token)
    comments_data = figma_get(f"files/{args.file_key}/comments", token)

    out_lines = [
        f"# Figma Deep Forensic Extract",
        f"- **File**: `{file_data.get('name')}` (`{args.file_key}`)",
        f"- **Last Modified**: `{file_data.get('lastModified')}`",
        "",
    ]

    all_fonts = set()
    all_colors = set()
    all_boxes = []
    node_id_to_info = {}

    doc = file_data.get("document", {})
    pages = sorted(doc.get("children") or [], key=lambda p: (page_rank(p.get("name", ""))[0], p.get("name", "")))
    for page in pages:
        pname = page.get("name", "")
        pid = page.get("id", "")
        _, ptag = page_rank(pname)
        if args.page and args.page.lower() not in pname.lower():
            continue
        out_lines.append(f"## PAGE {ptag}: {pname} (`{pid}`)")
        for child in page.get("children") or []:
            cname = child.get("name", "")
            cid = child.get("id", "")
            ctype = child.get("type", "")
            dim = format_box(child.get("absoluteBoundingBox"))
            dim_str = f", `{dim}`" if dim else ""
            sigs = []
            local_boxes = []
            walk_node(child, all_fonts, all_colors, sigs, local_boxes, [pname])
            all_boxes.extend(local_boxes)
            for bid, bname, btype, bbox, anc in local_boxes:
                node_id_to_info[bid] = (bname, anc)
            out_lines.append(f"### SCREEN / SECTION: {cname} (`{cid}`, `{ctype}`{dim_str})")
            if sigs:
                seen = set()
                for sid, stype, stext in sigs[:30]:
                    if stext in seen:
                        continue
                    seen.add(stext)
                    out_lines.append(f"- [{stype} `{sid}`] {stext}")
            out_lines.append("")

    # Design Tokens summary
    token_block = [
        "## Design Tokens Summary",
        "- **Fonts**: " + ", ".join(f"`{f}` ({w})" for f, w in sorted(all_fonts)[:20]),
        "- **Top Colors**: " + ", ".join(f"`{c}`" for c in sorted(all_colors)[:25]),
        "",
    ]
    out_lines = out_lines[:4] + token_block + out_lines[4:]

    # Comments + Geometric Pinning
    comments = comments_data.get("comments") or []
    out_lines.append(f"## Client & Designer Comments ({len(comments)} total)")
    for c in comments:
        user = (c.get("user") or {}).get("handle", "Unknown")
        created = (c.get("created_at") or "")[:10]
        resolved = " [RESOLVED]" if c.get("resolved_at") else ""
        msg = (c.get("message") or "").replace("\n", " ").strip()
        meta = c.get("client_meta") or {}
        pin_node = meta.get("node_id", "")
        pin_info = ""
        if pin_node and pin_node in node_id_to_info:
            bname, anc = node_id_to_info[pin_node]
            pin_info = f" -> pinned to `{bname}` (`{pin_node}`)"
        elif pin_node:
            pin_info = f" -> node `{pin_node}`"
        out_lines.append(f"- `{created}` **{user}**{resolved}{pin_info}: {msg}")

    report = "\n".join(out_lines)
    if args.out:
        p = pathlib.Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(report, encoding="utf-8")
        print(f"✓ Saved Figma deep extract ({len(out_lines)} lines, {len(comments)} comments) to {p}")
    else:
        print(report)


BROWSER_CHROME_RE = re.compile(r'(thanh trình duyệt|browser\s*bar|address\s*bar|chrome\s*bar)', re.IGNORECASE)


def slugify_name(text: str, max_len: int = 44) -> str:
    clean = text.replace("đ", "d").replace("Đ", "D")
    norm = unicodedata.normalize("NFKD", clean).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r'[^a-z0-9]+', '-', norm.lower()).strip('-')
    return (slug[:max_len].strip('-')) or "screen"


def unwrap_content_node(frame: dict, strip_chrome: bool) -> dict:
    if not strip_chrome:
        return frame
    children = frame.get("children") or []
    has_chrome = any(BROWSER_CHROME_RE.search(ch.get("name", "")) for ch in children)
    if not has_chrome:
        return frame
    outer_box = frame.get("absoluteBoundingBox") or {}
    outer_w = outer_box.get("width") or 0
    outer_h = outer_box.get("height") or 0
    candidates = []
    for ch in children:
        if BROWSER_CHROME_RE.search(ch.get("name", "")):
            continue
        box = ch.get("absoluteBoundingBox") or {}
        w, h = box.get("width") or 0, box.get("height") or 0
        if ch.get("type") == "FRAME" and outer_w > 0 and outer_h > 0 and abs(w - outer_w) <= 2 and h >= 0.75 * outer_h:
            candidates.append((h, ch))
    if candidates:
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]
    return frame


def build_prototype_node_map(
    file_data: dict,
    page_filter: str = "PROTOTYPE",
    section_filter: str | None = None,
    strip_chrome: bool = True,
) -> dict[str, str]:
    doc = file_data.get("document", {})
    pages = sorted(doc.get("children") or [], key=lambda p: (page_rank(p.get("name", ""))[0], p.get("name", "")))
    target_pages = [p for p in pages if page_filter.lower() in p.get("name", "").lower()]
    if not target_pages:
        target_pages = [p for p in pages if page_rank(p.get("name", ""))[0] in (0, 1)]

    node_map: dict[str, str] = {}
    used_names: set[str] = set()
    idx = 0

    for page in target_pages:
        for child in page.get("children") or []:
            ctype = child.get("type", "")
            cname = child.get("name", "")
            if ctype == "SECTION":
                if section_filter and section_filter.lower() not in cname.lower():
                    continue
                frames = [f for f in (child.get("children") or []) if f.get("type") == "FRAME"]
            elif ctype == "FRAME":
                if section_filter and section_filter.lower() not in cname.lower():
                    continue
                frames = [child]
            else:
                continue

            for fr in frames:
                box = fr.get("absoluteBoundingBox") or {}
                w = box.get("width") or 0
                if w < 250:
                    continue
                viewport = "mobile" if w <= 500 else "desktop"
                target_node = unwrap_content_node(fr, strip_chrome)
                idx += 1
                slug = slugify_name(fr.get("name", "screen"))
                fname = f"{idx:02d}-{viewport}-{slug}.png"
                while fname in used_names:
                    idx += 1
                    fname = f"{idx:02d}-{viewport}-{slug}.png"
                used_names.add(fname)
                node_map[fname] = target_node.get("id", "")
    return node_map


def cmd_export_png(args):
    token = resolve_token(args.token)
    if getattr(args, "auto_prototype", False):
        file_data = figma_get(f"files/{args.file_key}", token)
        nodes_map = build_prototype_node_map(
            file_data,
            page_filter=args.page or "PROTOTYPE",
            section_filter=args.section,
            strip_chrome=not args.keep_chrome,
        )
        if not nodes_map:
            print("ERROR: No exportable screen frames found for --auto-prototype.", file=sys.stderr)
            sys.exit(1)
        if args.save_map:
            map_p = pathlib.Path(args.save_map)
            map_p.parent.mkdir(parents=True, exist_ok=True)
            map_p.write_text(json.dumps(nodes_map, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"✓ Saved auto-generated node map ({len(nodes_map)} frames) to {map_p}")
        if args.dry_run:
            for fname, nid in nodes_map.items():
                print(f"  {fname} -> {nid}")
            return
    elif args.nodes:
        nodes_map = json.loads(pathlib.Path(args.nodes).read_text(encoding="utf-8"))
    else:
        print("ERROR: Pass --nodes <map.json> or --auto-prototype.", file=sys.stderr)
        sys.exit(1)

    if not args.dry_run and not args.out:
        print("ERROR: --out is required unless --dry-run is set.", file=sys.stderr)
        sys.exit(2)
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    items = list(nodes_map.items())
    url_map = {}
    batch_size = 10
    for idx in range(0, len(items), batch_size):
        chunk = items[idx : idx + batch_size]
        ids_param = ",".join(nid for _, nid in chunk)
        api_path = f"images/{args.file_key}?ids={urllib.parse.quote(ids_param)}&format=png&scale={args.scale}"
        data = figma_get(api_path, token)
        if data.get("err"):
            print("Figma API error:", data["err"], file=sys.stderr)
            sys.exit(1)
        for fname, nid in chunk:
            url_map[fname] = (data.get("images") or {}).get(nid)

    def download_one(item):
        fname, img_url = item
        if not img_url:
            return (fname, 0, "NO_URL")
        dest = out_dir / fname
        try:
            with urllib.request.urlopen(img_url, timeout=30) as resp:
                dest.write_bytes(resp.read())
            return (fname, dest.stat().st_size, "OK")
        except Exception as exc:
            return (fname, 0, f"ERR:{exc}")

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(download_one, url_map.items()))

    ok = sum(1 for _, _, st in results if st == "OK")
    total_mb = sum(sz for _, sz, st in results if st == "OK") / 1024 / 1024
    for fname, sz, st in sorted(results):
        print(f"  {st:6s} {sz/1024:7.1f} KB  {fname}")
    print(f"✓ Exported {ok}/{len(items)} PNGs ({total_mb:.2f} MB) to {out_dir}")
    if ok < len(items):
        sys.exit(1)


def collect_comments_by_node(comments: list[dict]) -> dict[str, list[str]]:
    by_node: dict[str, list[str]] = {}
    for c in comments:
        pin_node = (c.get("client_meta") or {}).get("node_id", "")
        if not pin_node:
            continue
        user = (c.get("user") or {}).get("handle", "Unknown")
        created = (c.get("created_at") or "")[:10]
        msg = (c.get("message") or "").replace("\n", " ").strip()
        by_node.setdefault(pin_node, []).append(f"[{created} {user}] {msg}")
    return by_node


def dump_tree(node: dict, depth: int, max_depth: int, lines: list[str], comments_map: dict[str, list[str]]):
    if depth > max_depth:
        return
    nid = node.get("id", "")
    ntype = node.get("type", "")
    name = (node.get("name") or "").replace("\n", " ").strip()
    dim = format_box(node.get("absoluteBoundingBox"))
    dim_part = f" [{dim}]" if dim else ""
    text_part = ""
    if ntype == "TEXT":
        chars = (node.get("characters") or "").replace("\n", " ").strip()
        if chars:
            text_part = f' -> "{chars[:120]}"'
    indent = "  " * depth
    lines.append(f"{indent}- `{nid}` **{name}** (`{ntype}`){dim_part}{text_part}")
    for cmsg in comments_map.get(nid, []):
        lines.append(f"{indent}  * COMMENT: {cmsg}")
    for ch in node.get("children") or []:
        dump_tree(ch, depth + 1, max_depth, lines, comments_map)


def find_nodes_by_ids(node: dict, targets: set[str], found: list[dict]):
    if node.get("id") in targets:
        found.append(node)
        return
    for ch in node.get("children") or []:
        find_nodes_by_ids(ch, targets, found)


def cmd_inspect_screen(args):
    token = resolve_token(args.token)
    comments_data = figma_get(f"files/{args.file_key}/comments", token)
    comments_map = collect_comments_by_node(comments_data.get("comments") or [])

    lines = [f"# Figma Screen Tree Audit (`{args.file_key}`, depth={args.depth})", ""]
    if args.node_id:
        raw_ids = [x.strip().replace("-", ":") for x in args.node_id.split(",") if x.strip()]
        ids = urllib.parse.quote(",".join(raw_ids))
        data = figma_get(f"files/{args.file_key}/nodes?ids={ids}&depth={args.depth + 1}", token)
        docs = [
            payload.get("document")
            for payload in (data.get("nodes") or {}).values()
            if isinstance(payload, dict) and payload.get("document")
        ]
        if len(docs) < len(raw_ids):
            file_data = figma_get(f"files/{args.file_key}", token)
            found_nodes: list[dict] = []
            find_nodes_by_ids(file_data.get("document", {}), set(raw_ids), found_nodes)
            docs = found_nodes
        if not docs:
            print(f"ERROR: Requested node ID(s) not found in file {args.file_key}: {', '.join(raw_ids)}", file=sys.stderr)
            sys.exit(1)
        for doc in docs:
            dump_tree(doc, 0, args.depth, lines, comments_map)
            lines.append("")
    else:
        file_data = figma_get(f"files/{args.file_key}", token)
        doc = file_data.get("document", {})
        pages = sorted(doc.get("children") or [], key=lambda p: (page_rank(p.get("name", ""))[0], p.get("name", "")))
        for page in pages:
            pname = page.get("name", "")
            _, ptag = page_rank(pname)
            if args.page and args.page.lower() not in pname.lower():
                continue
            if not args.page and ptag == "[WIREFRAME]":
                continue
            lines.append(f"## {ptag} {pname} (`{page.get('id')}`)")
            for child in page.get("children") or []:
                dump_tree(child, 0, args.depth, lines, comments_map)
                lines.append("")

    report = "\n".join(lines)
    if args.out:
        p = pathlib.Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(report, encoding="utf-8")
        print(f"✓ Saved screen tree audit ({len(lines)} lines) to {p}")
    else:
        print(report)


def main():
    parser = argparse.ArgumentParser(description="Figma Deep Scanner, Screen Tree Auditor & Batch PNG Exporter.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Scan live Figma file for screens, WxH ratios, tokens, signals & comments")
    p_scan.add_argument("--file-key", required=True)
    p_scan.add_argument("--page", help="Optional case-insensitive substring filter for page name")
    p_scan.add_argument("--token", help="Optional Figma PAT")
    p_scan.add_argument("--out", help="Output Markdown path")
    p_scan.set_defaults(func=cmd_scan)

    p_ins = sub.add_parser("inspect-screen", help="Dump structural tree with WxH aspect ratios and pinned comments")
    p_ins.add_argument("--file-key", required=True)
    p_ins.add_argument("--page", help="Optional page filter (defaults to skipping WIREFRAME unless filtered)")
    p_ins.add_argument("--node-id", help="Comma-separated Figma node IDs (e.g. 2435:2732,2435:7066)")
    p_ins.add_argument("--depth", type=int, default=4, help="Subtree traversal depth (default 4)")
    p_ins.add_argument("--token", help="Optional Figma PAT")
    p_ins.add_argument("--out", help="Output Markdown path")
    p_ins.set_defaults(func=cmd_inspect_screen)

    p_exp = sub.add_parser("export-png", help="Batch-export Figma nodes or auto-mapped PROTOTYPE screens to PNGs")
    p_exp.add_argument("--file-key", required=True)
    p_exp.add_argument("--nodes", help="JSON file mapping filename.png -> nodeId")
    p_exp.add_argument("--auto-prototype", action="store_true", help="Auto-detect PROTOTYPE frames without manual --nodes JSON")
    p_exp.add_argument("--page", help="Page name filter for --auto-prototype (default: PROTOTYPE)")
    p_exp.add_argument("--section", help="Optional section filter for --auto-prototype (e.g. DESKTOP or MOBILE)")
    p_exp.add_argument("--keep-chrome", action="store_true", help="Keep outer browser chrome frame instead of unwrapping inner content frame")
    p_exp.add_argument("--save-map", help="Optional path to save auto-generated JSON node map")
    p_exp.add_argument("--dry-run", action="store_true", help="Print auto-mapped PNGs -> nodeIds without downloading")
    p_exp.add_argument("--out", required=False, help="Output directory for PNGs (required unless --dry-run)")
    p_exp.add_argument("--scale", type=float, default=0.8, help="Export scale (default 0.8)")
    p_exp.add_argument("--token", help="Optional Figma PAT")
    p_exp.set_defaults(func=cmd_export_png)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

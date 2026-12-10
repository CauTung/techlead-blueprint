#!/usr/bin/env node
/**
 * Generic Client Sign-Off A4 Blueprint PDF Builder for /techlead-blueprint.
 * Reads <dir>/blueprint.config.json + <dir>/*.md + <dir>/images/*.png
 * and renders an A4 print-ready PDF using system Headless Chrome (Skia/PDF).
 * Domain-agnostic: supports both Profile A (API/SQL/Code blocks) and Profile B (Theme/Figma PNGs).
 *
 * Usage:
 *   node scripts/build_blueprint_pdf.mjs --dir <repo>/docs/blueprint [--out <path/to/out.pdf>]
 */
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith('--')) {
      const k = argv[i].slice(2);
      const v = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : 'true';
      args[k] = v;
    }
  }
  return args;
}

const cli = parseArgs(process.argv);
if (!cli.dir) {
  console.error('Usage: node build_blueprint_pdf.mjs --dir <docs/blueprint> [--out <output.pdf>]');
  process.exit(1);
}

const BLUEPRINT_DIR = path.resolve(cli.dir);
const CONFIG_PATH = path.join(BLUEPRINT_DIR, 'blueprint.config.json');
if (!fs.existsSync(CONFIG_PATH)) {
  console.error(`ERROR: Missing ${CONFIG_PATH}. Copy from templates/01_core/template_client_blueprint_config.json.`);
  process.exit(1);
}

const cfg = JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf8'));
const OUT_PDF = cli.out
  ? path.resolve(cli.out)
  : path.resolve(BLUEPRINT_DIR, '..', '..', cfg.outputPdf || 'Technical-Blueprint.pdf');
const TMP_HTML = path.join(BLUEPRINT_DIR, '.blueprint-render.html');
const ACCENT = cfg.accentColor || '#2563EB';
const INK = cfg.inkColor || '#111113';

function escapeHtml(s) {
  return String(s)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

function renderInline(text) {
  let out = String(text)
    .replace(/\$\\le\s*([^$]+)\$/g, '≤ $1')
    .replace(/\$\\ge\s*([^$]+)\$/g, '≥ $1')
    .replace(/\$<\s*([^$]+)\$/g, '< $1')
    .replace(/\$([^$]+)\\text\{([^}]+)\}\$/g, '$1$2');

  const codeSlots = [];
  out = out.replace(/`([^`]+)`/g, (_, code) => {
    const idx = codeSlots.length;
    const trimmed = code.trim();
    const badgeMap = {
      'WITH CLIENT': '<span class="badge badge-client">WITH CLIENT</span>',
      'WITH TEAM': '<span class="badge badge-team">WITH TEAM</span>',
      'DECIDED': '<span class="badge badge-decided">DECIDED</span>',
      'IN SCOPE': '<span class="badge badge-decided">IN SCOPE</span>',
      'OUT OF SCOPE': '<span class="badge badge-client">OUT OF SCOPE</span>',
      'OOTB': '<span class="badge badge-ootb">OOTB</span>',
      'CUSTOMISED': '<span class="badge badge-custom">CUSTOMISED</span>',
      'CUSTOM': '<span class="badge badge-custom">CUSTOM</span>',
      'APP': '<span class="badge badge-app">APP</span>',
      'INTEGRATION': '<span class="badge badge-app">INTEGRATION</span>',
    };
    codeSlots.push(badgeMap[trimmed] || `<code>${escapeHtml(code)}</code>`);
    return `\u0000CODE${idx}\u0000`;
  });

  out = escapeHtml(out);
  out = out.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2">$1</a>');
  out = out.replace(/\*\*\*([^*]+)\*\*\*/g, '<strong><em>$1</em></strong>');
  out = out.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  out = out.replace(/(?<!\*)\*([^*]+)\*(?!\*)/g, '<em>$1</em>');
  out = out.replace(/\u0000CODE(\d+)\u0000/g, (_, idx) => codeSlots[Number(idx)]);
  return out;
}

function parseTableRow(line) {
  const s = line.trim().replace(/^\|/, '').replace(/\|$/, '');
  const cells = [];
  let cur = '';
  let inCode = false;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === '`') {
      inCode = !inCode;
      cur += ch;
    } else if (ch === '\\' && s[i + 1] === '|') {
      cur += '|';
      i++;
    } else if (ch === '|' && !inCode) {
      cells.push(cur.trim());
      cur = '';
    } else {
      cur += ch;
    }
  }
  cells.push(cur.trim());
  return cells;
}

function markdownToHtml(md, chapterId) {
  const lines = md.replace(/\r\n/g, '\n').split('\n');
  const html = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) { i++; continue; }
    if (/^---+$/.test(line.trim())) { html.push('<hr>'); i++; continue; }

    // Fenced code blocks (SQL, JSON, YAML, ASCII Wireframes, Mermaid source)
    if (line.trim().startsWith('```')) {
      const lang = line.trim().slice(3).trim();
      i++;
      const codeLines = [];
      while (i < lines.length && !lines[i].trim().startsWith('```')) {
        codeLines.push(lines[i]);
        i++;
      }
      if (i < lines.length) i++;
      const langBadge = lang ? `<div class="code-lang">${escapeHtml(lang)}</div>` : '';
      html.push(`<div class="code-block">${langBadge}<pre><code>${escapeHtml(codeLines.join('\n'))}</code></pre></div>`);
      continue;
    }

    if (/^!\[([^\]]*)\]\(([^)]+)\)\s*$/.test(line.trim())) {
      const imgs = [];
      while (i < lines.length && /^!\[([^\]]*)\]\(([^)]+)\)\s*$/.test(lines[i].trim())) {
        const m = lines[i].trim().match(/^!\[([^\]]*)\]\(([^)]+)\)\s*$/);
        const rawRef = m[2].trim();
        const src = /^(https?:|data:|file:)/i.test(rawRef)
          ? rawRef
          : pathToFileURL(path.resolve(BLUEPRINT_DIR, rawRef)).href;
        imgs.push({ alt: m[1], src });
        i++;
      }
      const colsClass = imgs.length === 1 ? 'fig-grid-1' : 'fig-grid-2';
      html.push(`<div class="fig-grid ${colsClass}">`);
      for (const img of imgs) {
        html.push(`<figure class="figma-figure"><div class="figma-frame"><img src="${img.src}" alt="${escapeHtml(img.alt)}"></div><figcaption>${escapeHtml(img.alt)}</figcaption></figure>`);
      }
      html.push('</div>');
      continue;
    }

    const hMatch = line.match(/^(#{1,6})\s+(.*)$/);
    if (hMatch) {
      const lvl = hMatch[1].length;
      const idAttr = lvl === 1 ? ` id="${chapterId}"` : '';
      html.push(`<h${lvl}${idAttr}>${renderInline(hMatch[2].trim())}</h${lvl}>`);
      i++;
      continue;
    }

    if (line.trim().startsWith('>')) {
      const bq = [];
      while (i < lines.length && lines[i].trim().startsWith('>')) {
        bq.push(lines[i].replace(/^\s*>\s?/, ''));
        i++;
      }
      html.push(`<blockquote class="callout">${markdownToHtml(bq.join('\n'), `${chapterId}-bq`)}</blockquote>`);
      continue;
    }

    if (line.trim().startsWith('|') && i + 1 < lines.length && /^\|[\s:|-]+\|$/.test(lines[i + 1].trim())) {
      const headers = parseTableRow(line);
      const aligns = parseTableRow(lines[i + 1]).map((c) => (c.startsWith(':') && c.endsWith(':') ? 'center' : c.endsWith(':') ? 'right' : 'left'));
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith('|')) { rows.push(parseTableRow(lines[i])); i++; }
      html.push('<table><thead><tr>');
      headers.forEach((h, idx) => html.push(`<th style="text-align:${aligns[idx] || 'left'}">${renderInline(h)}</th>`));
      html.push('</tr></thead><tbody>');
      for (const r of rows) {
        html.push('<tr>');
        headers.forEach((_, idx) => html.push(`<td style="text-align:${aligns[idx] || 'left'}">${renderInline(r[idx] || '')}</td>`));
        html.push('</tr>');
      }
      html.push('</tbody></table>');
      continue;
    }

    if (/^\s*([-*]|\d+\.)\s+/.test(line)) {
      const tag = /^\s*\d+\.\s+/.test(line) ? 'ol' : 'ul';
      html.push(`<${tag}>`);
      while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) {
        const cur = lines[i];
        const indent = cur.match(/^(\s*)/)[1].length;
        const content = cur.replace(/^\s*([-*]|\d+\.)\s+/, '');
        if (indent >= 2 && html.length > 0 && html[html.length - 1].endsWith('</li>')) {
          const prev = html.pop().slice(0, -5);
          const sub = [];
          while (i < lines.length && /^\s{2,}([-*]|\d+\.)\s+/.test(lines[i])) {
            sub.push(`<li>${renderInline(lines[i].replace(/^\s*([-*]|\d+\.)\s+/, ''))}</li>`);
            i++;
          }
          html.push(`${prev}<ul>${sub.join('')}</ul></li>`);
          continue;
        }
        html.push(`<li>${renderInline(content)}</li>`);
        i++;
      }
      html.push(`</${tag}>`);
      continue;
    }

    const para = [];
    while (
      i < lines.length && lines[i].trim() &&
      !lines[i].trim().startsWith('```') &&
      !/^#{1,4}\s/.test(lines[i]) && !/^---+$/.test(lines[i].trim()) &&
      !lines[i].trim().startsWith('>') && !lines[i].trim().startsWith('|') &&
      !/^\s*([-*]|\d+\.)\s+/.test(lines[i]) && !/^!\[([^\]]*)\]\(([^)]+)\)\s*$/.test(lines[i].trim())
    ) { para.push(lines[i].trim()); i++; }
    html.push(`<p>${renderInline(para.join(' '))}</p>`);
  }
  return html.join('\n');
}

const renderedChapters = (cfg.chapters || []).map((ch) => {
  const fullPath = path.join(BLUEPRINT_DIR, ch.file);
  const raw = fs.readFileSync(fullPath, 'utf8');
  const titleMatch = raw.match(/^#\s+(.+)$/m);
  return { ...ch, title: titleMatch ? titleMatch[1].trim() : ch.file, bodyHtml: markdownToHtml(raw, ch.id) };
});

const tocItems = renderedChapters
  .map((ch) => `<li class="toc-item toc-lvl-${ch.level || 0}"><a href="#${ch.id}">${renderInline(ch.title)}</a></li>`)
  .join('\n');

const coverMetaRows = (cfg.coverMeta || [])
  .map(([k, v]) => `<tr><td>${escapeHtml(k)}</td><td>${renderInline(v)}</td></tr>`)
  .join('\n');

const chapterSections = renderedChapters
  .map(
    (ch) => `<section class="chapter" id="sec-${ch.id}">
      <div class="chapter-meta">${escapeHtml(cfg.runningHeaderLeft || cfg.title)} &nbsp;·&nbsp; <code>${escapeHtml(ch.file)}</code></div>
      ${ch.bodyHtml}
    </section>`,
  )
  .join('\n');

const fullHtml = `<!DOCTYPE html>
<html lang="${escapeHtml(cfg.lang || 'vi')}">
<head>
<meta charset="utf-8">
<title>${escapeHtml(cfg.title || 'Technical Blueprint')}</title>
<style>
  @page {
    size: A4 portrait;
    margin: 18mm 15mm 18mm 15mm;
    @top-left { content: "${(cfg.runningHeaderLeft || '').replaceAll('"', '\\"')}"; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 7.5pt; letter-spacing: 0.08em; color: #6C6F70; }
    @top-right { content: "${(cfg.runningHeaderRight || '').replaceAll('"', '\\"')}"; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 7.5pt; color: #6C6F70; }
    @bottom-left { content: "${(cfg.runningFooterLeft || '').replaceAll('"', '\\"')}"; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 7.5pt; color: #6C6F70; }
    @bottom-right { content: "Page " counter(page) " / " counter(pages); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 7.5pt; font-weight: 600; color: ${INK}; }
  }
  @page :first { margin: 0; @top-left { content: none; } @top-right { content: none; } @bottom-left { content: none; } @bottom-right { content: none; } }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans", sans-serif; font-size: 9.2pt; line-height: 1.52; color: #1F1F21; background: #FFF; }
  .cover { min-height: 297mm; width: 100%; padding: 30mm 22mm 24mm 22mm; display: flex; flex-direction: column; justify-content: space-between; background: #FFF; border-top: 8mm solid ${INK}; page-break-after: always; }
  .cover-brand { font-size: 10pt; letter-spacing: 0.28em; text-transform: uppercase; color: ${ACCENT}; font-weight: 600; margin-bottom: 14mm; }
  .cover-title { font-family: Georgia, "Times New Roman", serif; font-size: 32pt; font-weight: 400; line-height: 1.15; color: ${INK}; margin: 0 0 8mm 0; border: none; padding: 0; }
  .cover-subtitle { font-size: 12pt; color: #6C6F70; line-height: 1.5; max-width: 155mm; margin: 0 0 16mm 0; }
  .cover-rule { width: 48mm; height: 2px; background: ${ACCENT}; margin-bottom: 14mm; }
  .cover-meta { width: 100%; border-collapse: collapse; font-size: 9pt; }
  .cover-meta td { padding: 6px 10px 6px 0; border-bottom: 1px solid #E2DAD5; vertical-align: top; }
  .cover-meta td:first-child { width: 46mm; color: #6C6F70; text-transform: uppercase; font-size: 7.8pt; letter-spacing: 0.08em; font-weight: 600; }
  .cover-footer { border-top: 1px solid #CCCCCF; padding-top: 6mm; font-size: 8pt; color: #6C6F70; display: flex; justify-content: space-between; }
  .toc-page { page-break-after: always; }
  .toc-title { font-family: Georgia, "Times New Roman", serif; font-size: 19pt; font-weight: 400; color: ${INK}; margin: 0 0 6mm 0; padding-bottom: 3mm; border-bottom: 1.5px solid ${INK}; }
  .toc-list { list-style: none; padding: 0; margin: 0; }
  .toc-item { padding: 3.5px 0; border-bottom: 1px dotted #E2DAD5; }
  .toc-item a { color: ${INK}; text-decoration: none; }
  .toc-lvl-0 { font-weight: 600; font-size: 9.6pt; margin-top: 3px; }
  .toc-lvl-1 { padding-left: 14px; font-size: 8.8pt; color: #4A4D4E; }
  .toc-lvl-2 { padding-left: 28px; font-size: 8.2pt; color: #6C6F70; }
  .chapter { page-break-before: always; }
  .chapter-meta { font-size: 7.5pt; color: #6C6F70; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 3mm; }
  h1 { font-family: Georgia, "Times New Roman", serif; font-size: 18pt; font-weight: 400; color: ${INK}; margin: 0 0 4mm 0; padding-bottom: 2.5mm; border-bottom: 1.5px solid ${INK}; break-after: avoid; }
  h2 { font-size: 11.5pt; font-weight: 600; color: ${INK}; margin: 5.5mm 0 2.5mm 0; padding-bottom: 1mm; border-bottom: 1px solid #E2DAD5; break-after: avoid; }
  h3 { font-size: 9.8pt; font-weight: 600; color: ${ACCENT}; margin: 4mm 0 1.8mm 0; break-after: avoid; }
  p { margin: 0 0 2.5mm 0; }
  ul, ol { margin: 0 0 2.8mm 0; padding-left: 5.5mm; }
  li { margin-bottom: 1.2mm; }
  hr { border: none; border-top: 1px solid #E2DAD5; margin: 4mm 0; }
  a { color: ${ACCENT}; text-decoration: none; }
  code { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 8pt; background: #F4F2F0; padding: 0.5px 3.5px; border-radius: 2px; color: ${INK}; }
  .code-block { margin: 2.5mm 0 4mm 0; border: 1px solid #DCD6D1; background: #FAF9F8; break-inside: avoid; }
  .code-lang { font-size: 7pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #6C6F70; padding: 2px 8px; border-bottom: 1px solid #E5E1DD; background: #F2EFEA; }
  .code-block pre { margin: 0; padding: 7px 9px; overflow-x: hidden; white-space: pre-wrap; word-break: break-word; font-size: 7.7pt; line-height: 1.42; }
  .code-block pre code { background: transparent; padding: 0; font-size: 7.7pt; }
  .callout { margin: 3.5mm 0; padding: 3.5mm 4.5mm; background: #FAF8F6; border-left: 3px solid ${ACCENT}; border-top: 1px solid #E2DAD5; border-right: 1px solid #E2DAD5; border-bottom: 1px solid #E2DAD5; break-inside: avoid; }
  .callout p:last-child, .callout ul:last-child { margin-bottom: 0; }
  table { width: 100%; border-collapse: collapse; margin: 2.5mm 0 4mm 0; font-size: 8.3pt; line-height: 1.42; }
  thead { display: table-header-group; }
  tr { break-inside: avoid; }
  th { background: ${INK}; color: #FFF; font-weight: 600; padding: 5px 6.5px; border: 1px solid ${INK}; text-align: left; }
  td { padding: 4.5px 6.5px; border: 1px solid #DCD6D1; vertical-align: top; }
  tbody tr:nth-child(even) { background: #FAF9F8; }
  .badge { display: inline-block; font-size: 7pt; font-weight: 700; letter-spacing: 0.04em; padding: 1px 5px; border-radius: 3px; vertical-align: middle; white-space: nowrap; }
  .badge-client { background: #FCEAE7; color: #78291D; border: 1px solid #E5B4AC; }
  .badge-team { background: #EEF2FA; color: #1E3A8A; border: 1px solid #BFCFF3; }
  .badge-decided { background: #E9F5EE; color: #166534; border: 1px solid #B5DEC5; }
  .badge-ootb { background: #F0F0F1; color: #374151; border: 1px solid #D1D5DB; }
  .badge-custom { background: #F6ECE9; color: ${ACCENT}; border: 1px solid #DFC2BA; }
  .badge-app { background: #FEF6E4; color: #92400E; border: 1px solid #F3D99B; }
  .fig-grid { display: grid; gap: 4mm; margin: 3mm 0 4.5mm 0; }
  .fig-grid-1 { grid-template-columns: 1fr; }
  .fig-grid-2 { grid-template-columns: 1fr 1fr; }
  .figma-figure { margin: 0; padding: 2.5mm; background: #FAF9F8; border: 1px solid #DCD6D1; break-inside: avoid; text-align: center; }
  .figma-frame { display: flex; justify-content: center; align-items: flex-start; overflow: hidden; background: #FFF; border: 1px solid #ECEAE8; }
  .figma-frame img { max-width: 100%; max-height: 155mm; width: auto; height: auto; object-fit: contain; display: block; }
  .fig-grid-2 .figma-frame img { max-height: 138mm; }
  figcaption { margin-top: 2mm; font-size: 7.8pt; color: #6C6F70; font-style: italic; }
</style>
</head>
<body>
  <section class="cover">
    <div>
      <div class="cover-brand">${escapeHtml(cfg.brandHeader || '')}</div>
      <h1 class="cover-title">${
        cfg.coverTitle
          ? escapeHtml(cfg.coverTitle).replaceAll('&lt;br&gt;', '<br>').replaceAll('&lt;br/&gt;', '<br>').replaceAll('&lt;br /&gt;', '<br>')
          : escapeHtml(cfg.title || 'Technical Blueprint')
      }</h1>
      <p class="cover-subtitle">${escapeHtml(cfg.coverSubtitle || '')}</p>
      <div class="cover-rule"></div>
      <table class="cover-meta">${coverMetaRows}</table>
    </div>
    <div class="cover-footer">
      <span>${escapeHtml(cfg.coverFooterLeft || '')}</span>
      <span>${escapeHtml(cfg.coverFooterRight || '')}</span>
    </div>
  </section>
  <section class="toc-page">
    <h1 class="toc-title" style="margin-top:0;">${escapeHtml(cfg.tocTitle || 'Table of Contents')}</h1>
    <ul class="toc-list">${tocItems}</ul>
  </section>
  ${chapterSections}
</body>
</html>`;

fs.writeFileSync(TMP_HTML, fullHtml, 'utf8');
const chromeBin = [
  process.env.CHROME_BIN,
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
].find((p) => p && fs.existsSync(p));
if (!chromeBin) {
  if (fs.existsSync(TMP_HTML)) fs.unlinkSync(TMP_HTML);
  console.error('ERROR: No Chrome/Chromium binary found.');
  process.exit(1);
}

try {
  execFileSync(
    chromeBin,
    ['--headless=new', '--disable-gpu', '--no-sandbox', '--allow-file-access-from-files', '--no-pdf-header-footer', `--print-to-pdf=${OUT_PDF}`, pathToFileURL(TMP_HTML).href],
    { stdio: 'pipe' },
  );
} finally {
  if (fs.existsSync(TMP_HTML)) fs.unlinkSync(TMP_HTML);
}
const stats = fs.statSync(OUT_PDF);
console.log(`✓ Generated ${OUT_PDF} (${(stats.size / 1024 / 1024).toFixed(2)} MB)`);

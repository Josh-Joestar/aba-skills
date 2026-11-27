#!/usr/bin/env node
/**
 * md2docx.js — Markdown to a standard Word document
 *
 * Usage:
 *   node md2docx.js <input.md> <output.docx> [normal|compact] ["Doc Title"]
 *
 *   normal  — 10pt body / 0.75" margins, for reading and explainer docs
 *   compact —  9.5pt body / 0.55" margins, for page-constrained submissions
 *
 * Supports: # ## ###, **bold**, *italic*, `code`, tables, > quotes, - lists, 1. lists, ```code blocks```
 *
 * Fixed bug:
 *   Old version hardcoded column widths, crushing long-text columns into
 *   one-character-per-line strips. Widths are now derived from content length.
 */
const { Document, Packer, Paragraph, TextRun, AlignmentType, BorderStyle,
        Table, TableRow, TableCell, WidthType, ShadingType, LevelFormat } = require("docx");
const fs = require("fs");

// ── Layout constants ────────────────────────────────────────────
const NAVY = "1F3864", ACCENT = "2E5FA3", CODE = "A3372B", GREY = "595959", RULE = "C3C9D0";
const COMPACT = (process.argv[4] || "normal") === "compact";
const MARGIN  = COMPACT ? 792 : 1080;            // DXA, 1440 = 1 inch
const CW      = 12240 - 2 * MARGIN;              // content width
const BODY    = COMPACT ? 19   : 20;             // half-points: 19 = 9.5pt
const TBLSZ   = COMPACT ? 17   : 18;
const LINE    = COMPACT ? 248  : 282;

// Mixed CJK/Latin: Latin uses Calibri, CJK uses PingFang SC
const FONT = { ascii: "Calibri", hAnsi: "Calibri", eastAsia: "PingFang SC", cs: "PingFang SC" };
const MONO = { ascii: "Consolas", hAnsi: "Consolas", eastAsia: "PingFang SC", cs: "Consolas" };

// ── Inline markup ───────────────────────────────────────────
function runs(text, base = {}) {
  const out = [], re = /(\*\*[^*]+\*\*|\*[^*\n]+\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base, font: FONT }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), ...base, bold: true, font: FONT }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), ...base, font: MONO,
                                                      size: (base.size || BODY) - 1, color: base.color || CODE }));
    else out.push(new TextRun({ text: t.slice(1, -1), ...base, italics: true, font: FONT }));
    last = re.lastIndex;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base, font: FONT }));
  return out.length ? out : [new TextRun({ text: "", ...base, font: FONT })];
}

// Visual width: CJK glyphs count as 2 Latin characters
const visualWidth = s => {
  const plain = String(s).replace(/[*`]/g, "");
  const cjk = (plain.match(/[\u3000-\u9fff\uff00-\uffef]/g) || []).length;
  return plain.length + cjk;
};

/**
 * Allocate column widths from content length.
 *
 * Method:
 *   1. weight = max(header width, p75 of body-cell widths)
 *   2. sqrt damping so one long column cannot swallow the table
 *   3. clamp to [MIN_SHARE, MAX_SHARE] so narrow columns stay readable and wide ones stay in check
 *   4. normalize to the available width
 */
function columnWidths(rows) {
  const n = rows[0].length;
  const MIN_SHARE = 0.09, MAX_SHARE = 0.46;
  const p75 = arr => {
    if (!arr.length) return 1;
    const s = [...arr].sort((a, b) => a - b);
    return s[Math.min(s.length - 1, Math.floor(s.length * 0.75))];
  };
  const weights = [];
  for (let c = 0; c < n; c++) {
    const head = visualWidth(rows[0][c]);
    const body = rows.slice(1).map(r => visualWidth(r[c] ?? ""));
    weights.push(Math.sqrt(Math.max(head, p75(body), 3)));
  }
  const total = weights.reduce((a, b) => a + b, 0);
  let shares = weights.map(w => Math.min(MAX_SHARE, Math.max(MIN_SHARE, w / total)));
  const sum = shares.reduce((a, b) => a + b, 0);
  shares = shares.map(s => s / sum);                       // normalize
  const widths = shares.map(s => Math.round(CW * s));
  widths[n - 1] = CW - widths.slice(0, n - 1).reduce((a, b) => a + b, 0);  // absorb rounding error
  return widths;
}

const cell = (txt, w, o = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA },
  shading: o.fill ? { type: ShadingType.CLEAR, fill: o.fill, color: "auto" } : undefined,
  margins: { top: COMPACT ? 44 : 66, bottom: COMPACT ? 44 : 66, left: 88, right: 88 },
  children: [new Paragraph({ spacing: { after: 0, line: COMPACT ? 228 : 258 },
                             children: runs(txt, { size: TBLSZ, color: o.color, bold: o.bold }) })],
});

function buildTable(rows) {
  const w = columnWidths(rows);
  return new Table({
    columnWidths: w, width: { size: CW, type: WidthType.DXA },
    borders: { top:    { style: BorderStyle.SINGLE, size: 4, color: RULE },
               bottom: { style: BorderStyle.SINGLE, size: 4, color: RULE },
               left:   { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE },
               insideHorizontal: { style: BorderStyle.SINGLE, size: 2, color: "DFE3E8" },
               insideVertical:   { style: BorderStyle.NONE } },
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0,      // repeat header across pages
      cantSplit: true,           // keep each row intact across a page break
      children: r.map((c, j) => cell(c, w[j], i === 0
        ? { fill: NAVY, color: "FFFFFF", bold: true }
        : { fill: i % 2 === 0 ? "F3F5F8" : undefined })),
    })),
  });
}

// ── Main parse loop ───────────────────────────────────────────
const src = fs.readFileSync(process.argv[2], "utf8").split("\n");
const kids = [];
let i = 0, h1Count = 0;
const splitRow = l => l.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(s => s.trim());

while (i < src.length) {
  const L = src[i];
  if (!L.trim()) { i++; continue; }

  if (L.startsWith("```")) {                                        // fenced code
    i++; const buf = [];
    while (i < src.length && !src[i].startsWith("```")) { buf.push(src[i]); i++; }
    i++;
    buf.forEach(b => kids.push(new Paragraph({ spacing: { after: 0 },
      shading: { type: ShadingType.CLEAR, fill: "F3F5F8", color: "auto" },
      children: [new TextRun({ text: b || " ", size: TBLSZ - 1, font: MONO, color: NAVY })] })));
    kids.push(new Paragraph({ spacing: { after: 120 } })); continue;
  }
  if (/^\|/.test(L) && i + 1 < src.length && /^\|[\s:|-]+\|?\s*$/.test(src[i + 1])) {   // table
    const rows = [splitRow(L)]; i += 2;
    while (i < src.length && /^\|/.test(src[i])) { rows.push(splitRow(src[i])); i++; }
    kids.push(buildTable(rows));
    kids.push(new Paragraph({ spacing: { after: COMPACT ? 80 : 140 } })); continue;
  }
  if (/^---+\s*$/.test(L)) {                                        // horizontal rule
    if (!COMPACT) kids.push(new Paragraph({ spacing: { before: 150, after: 150 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: RULE, space: 2 } } }));
    i++; continue;
  }
  let m;
  if ((m = L.match(/^#\s+(.*)$/))) {
    h1Count++;
    kids.push(new Paragraph({ spacing: { before: h1Count === 1 ? 0 : (COMPACT ? 260 : 380), after: COMPACT ? 45 : 90 },
      keepNext: true, children: runs(m[1], { size: COMPACT ? 25 : 29, bold: true, color: NAVY }) }));
    i++; continue;
  }
  if ((m = L.match(/^##\s+(.*)$/))) {
    kids.push(new Paragraph({ spacing: { before: COMPACT ? 150 : 290, after: COMPACT ? 55 : 110 }, keepNext: true,
      border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: NAVY, space: 2 } },
      children: runs(m[1], { size: COMPACT ? 20 : 23, bold: true, color: NAVY }) }));
    i++; continue;
  }
  if ((m = L.match(/^###\s+(.*)$/))) {
    kids.push(new Paragraph({ spacing: { before: COMPACT ? 110 : 200, after: COMPACT ? 45 : 90 }, keepNext: true,
      children: runs(m[1], { size: COMPACT ? 18.5 : 20, bold: true, color: ACCENT }) }));
    i++; continue;
  }
  if ((m = L.match(/^>\s?(.*)$/))) {                                // blockquote
    const buf = [m[1]]; i++;
    while (i < src.length && /^>\s?/.test(src[i])) { buf.push(src[i].replace(/^>\s?/, "")); i++; }
    const clean = buf.filter(b => b.trim());
    clean.forEach((b, k) => kids.push(new Paragraph({
      spacing: { before: k === 0 ? 130 : 0, after: k === clean.length - 1 ? 130 : 50, line: LINE },
      indent: { left: 320 },
      border: { left: { style: BorderStyle.SINGLE, size: 16, color: ACCENT, space: 9 } },
      children: runs(b.replace(/^#+\s*/, ""), { size: BODY, color: NAVY, bold: true }) })));
    continue;
  }
  if ((m = L.match(/^[-*]\s+(.*)$/))) {
    kids.push(new Paragraph({ spacing: { after: COMPACT ? 72 : 85, line: LINE },
      numbering: { reference: "bullets", level: 0 }, children: runs(m[1], { size: BODY }) }));
    i++; continue;
  }
  if ((m = L.match(/^\d+\.\s+(.*)$/))) {
    kids.push(new Paragraph({ spacing: { after: COMPACT ? 72 : 85, line: LINE },
      numbering: { reference: "numbers", level: 0 }, children: runs(m[1], { size: BODY }) }));
    i++; continue;
  }
  if (i === 1) {                                                    // line 2 is treated as a meta line
    kids.push(new Paragraph({ spacing: { after: COMPACT ? 120 : 170 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: NAVY, space: 3 } },
      children: runs(L.trim(), { size: COMPACT ? 16 : 17, color: GREY }) }));
    i++; continue;
  }
  kids.push(new Paragraph({ spacing: { after: COMPACT ? 78 : 110, line: LINE },
    children: runs(L.trim(), { size: BODY }) }));
  i++;
}

const doc = new Document({
  creator: "Advanced Business Analytics 102",
  title: process.argv[5] || "Document",
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "▪",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 300, hanging: 210 } } } }] },
    { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 340, hanging: 250 } } } }] },
  ] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 },
    margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } }, children: kids }],
});

Packer.toBuffer(doc).then(b => {
  fs.writeFileSync(process.argv[3], b);
  console.log(`OK  ${process.argv[3]}  (${kids.length} blocks, ${COMPACT ? "compact" : "normal"})`);
});

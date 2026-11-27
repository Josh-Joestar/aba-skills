#!/usr/bin/env python3
"""
md2pdf.py — Markdown → HTML → PDF via headless Chrome

Usage:
    python3 md2pdf.py <in.md> <out.pdf> ["Title"]
    python3 md2pdf.py <in.html> <out.pdf>      # print ready-made HTML as-is

Also writes:
    <out>.html   — opens directly in a phone browser

Why this exists:
    On the machine these scripts were built on, LibreOffice could not render CJK glyphs:
    the characters reached the PDF but carried no usable glyph, and macOS's own renderer
    showed blanks too. A CJK document sent through md2docx.js → soffice produced a PDF
    that looked fine but had lost every CJK character. Chrome renders with system fonts
    and embeds them correctly; it is the reliable path for any PDF with CJK text.

    English documents can still use md2docx.js when a .docx deliverable is needed.

Requires:
    Google Chrome (macOS path below; change CHROME on Windows or Linux)
"""
import html as _html
import logging
import re
import subprocess
import sys
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
:root{--ink:#1a1a1a;--muted:#5a6270;--line:#d7dce3;--navy:#1F3864;--accent:#2E5FA3;
      --mark:#A3372B;--band:#f2f4f8;}
*{box-sizing:border-box}
body{margin:0;padding:26px 30px;color:var(--ink);background:#fff;
     font:15px/1.65 -apple-system,"PingFang SC","Heiti SC","Hiragino Sans GB",
     "Microsoft YaHei",Helvetica,Arial,sans-serif;}
h1{font-size:25px;color:var(--navy);margin:0 0 6px;line-height:1.3}
h2{font-size:19px;color:var(--navy);margin:26px 0 10px;padding-bottom:5px;
   border-bottom:2px solid var(--navy);page-break-after:avoid}
h3{font-size:16px;color:var(--accent);margin:18px 0 7px;page-break-after:avoid}
p{margin:7px 0}
ul,ol{margin:7px 0 7px 22px;padding:0}
li{margin:3px 0}
strong{font-weight:700}
code{font:13px/1.5 "SF Mono",Consolas,Menlo,monospace;color:var(--mark);
     background:var(--band);padding:1px 4px;border-radius:3px}
pre{background:var(--band);border-left:3px solid var(--accent);padding:10px 12px;
    overflow-x:auto;page-break-inside:auto;margin:10px 0;white-space:pre-wrap;overflow-wrap:anywhere}
pre code{background:none;padding:0;color:var(--navy);font-size:11.5px;line-height:1.45}
blockquote{margin:11px 0;padding:8px 13px;border-left:4px solid var(--accent);
           background:var(--band);color:var(--navy)}
blockquote p{margin:4px 0}
table{border-collapse:collapse;width:100%;margin:10px 0;font-size:13.5px;
      page-break-inside:auto}
tr{page-break-inside:avoid}
thead{display:table-header-group}
th{background:var(--navy);color:#fff;text-align:left;font-weight:600}
th,td{border:1px solid var(--line);padding:6px 9px;vertical-align:top}
tbody tr:nth-child(even){background:var(--band)}
hr{border:0;border-top:1px solid var(--line);margin:20px 0}
a{color:var(--navy);text-decoration:underline;overflow-wrap:anywhere}
.meta{color:var(--muted);font-size:13px;margin:0 0 14px;padding-bottom:10px;
      border-bottom:2px solid var(--navy)}
@page{size:Letter;margin:15mm 14mm}
@media print{h1,h2,h3{page-break-after:avoid}}
@media screen and (max-width:640px){body{padding:16px 14px;font-size:16px}
  table{font-size:13px}th,td{padding:5px 6px}}
figure{margin:18px 0;text-align:center;page-break-inside:avoid}
figure img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:4px}
figcaption{margin-top:7px;font-size:12.5px;color:var(--muted);text-align:center}
.imgmiss{color:var(--mark);font-style:italic}
"""


LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")


def inline(t: str) -> str:
    """Inline markup: **bold** *italic* `code` [text](https://…)
    Links are pulled out first so URL characters are not read as bold/italic/code. Links were unsupported before:
    the source column of the options memo printed raw URLs and pushed the table off the page (TW9)."""
    links = []

    def _keep(m):
        links.append((m.group(1), m.group(2)))
        return f"\x00{len(links) - 1}\x00"

    t = LINK_RE.sub(_keep, t)
    t = _html.escape(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    for i, (text, url) in enumerate(links):
        t = t.replace(f"\x00{i}\x00", f'<a href="{_html.escape(url, quote=True)}">{_html.escape(text)}</a>')
    return t


IMG_RE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$")


def embed_image(alt: str, src: str, base: Path) -> str:
    """![alt](path) → <figure> with the image inlined as base64, so the HTML is self-contained.
       Path resolves relative to the .md file's directory."""
    import base64, mimetypes
    f = (base / src).expanduser()
    if not f.exists():
        f = Path(src).expanduser()
    if not f.exists():
        return f'<p class="imgmiss">[image not found: {_html.escape(src)}]</p>'
    mime = mimetypes.guess_type(str(f))[0] or "image/png"
    b64 = base64.b64encode(f.read_bytes()).decode()
    cap = f'<figcaption>{inline(alt)}</figcaption>' if alt.strip() else ""
    return f'<figure><img src="data:{mime};base64,{b64}" alt="{_html.escape(alt)}">{cap}</figure>'


def convert(md: str, base: Path = Path(".")) -> str:
    lines = md.split("\n")
    out, i, n = [], 0, len(lines)
    while i < n:
        L = lines[i]

        m = IMG_RE.match(L)                                       # image
        if m:
            out.append(embed_image(m.group(1), m.group(2), base)); i += 1
            continue

        if L.startswith("```"):                                   # fenced code
            i += 1
            buf = []
            while i < n and not lines[i].startswith("```"):
                buf.append(_html.escape(lines[i])); i += 1
            i += 1
            out.append("<pre><code>" + "\n".join(buf) + "</code></pre>")
            continue

        if L.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|?\s*$", lines[i + 1]):
            cells = lambda s: [c.strip() for c in s.strip().strip("|").split("|")]
            head = cells(L); i += 2
            rows = []
            while i < n and lines[i].startswith("|"):
                rows.append(cells(lines[i])); i += 1
            t = ["<table><thead><tr>"]
            t += [f"<th>{inline(c)}</th>" for c in head]
            t.append("</tr></thead><tbody>")
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table>")
            out.append("".join(t))
            continue

        if re.match(r"^-{3,}\s*$", L):
            out.append("<hr>"); i += 1; continue

        m = re.match(r"^(#{1,4})\s+(.*)$", L)
        if m:
            lvl = min(len(m.group(1)), 3)
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>"); i += 1; continue

        if L.startswith(">"):                                     # blockquote
            buf = []
            while i < n and lines[i].startswith(">"):
                buf.append(re.sub(r"^>\s?", "", lines[i])); i += 1
            body = "".join(f"<p>{inline(b)}</p>" for b in buf if b.strip())
            out.append(f"<blockquote>{body}</blockquote>")
            continue

        if re.match(r"^[-*]\s+", L):                              # bullets
            buf = []
            while i < n and re.match(r"^[-*]\s+", lines[i]):
                buf.append(re.sub(r"^[-*]\s+", "", lines[i])); i += 1
            out.append("<ul>" + "".join(f"<li>{inline(b)}</li>" for b in buf) + "</ul>")
            continue

        if re.match(r"^\d+\.\s+", L):                             # numbered
            buf = []
            while i < n and re.match(r"^\d+\.\s+", lines[i]):
                buf.append(re.sub(r"^\d+\.\s+", "", lines[i])); i += 1
            out.append("<ol>" + "".join(f"<li>{inline(b)}</li>" for b in buf) + "</ol>")
            continue

        if L.strip():
            out.append(f"<p>{inline(L.strip())}</p>")
        i += 1
    return "\n".join(out)


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    title = sys.argv[3] if len(sys.argv) > 3 else src.stem

    htm = dst.with_suffix(".html")
    if src.suffix.lower() in (".html", ".htm"):                   # ready-made HTML is printed as-is
        htm = src                                                 # (e.g. a two-column bilingual layout)
    else:
        body = convert(src.read_text(encoding="utf8"), src.resolve().parent)
        page = (f'<!doctype html><html lang="zh"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1">'
                f"<title>{_html.escape(title)}</title><style>{CSS}</style></head>"
                f"<body>{body}</body></html>")
        htm.write_text(page, encoding="utf8")

    if not Path(CHROME).exists():
        sys.exit(f"Chrome not found: {CHROME}")
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={dst.resolve()}", htm.resolve().as_uri()],
                   capture_output=True, timeout=180)
    if not dst.exists():
        sys.exit("PDF generation failed")

    try:                                                          # report the page count
        import pdfplumber
        logging.getLogger("pdfminer").setLevel(logging.ERROR)   # Chrome PDFs make pdfminer print dozens of font warnings per page; keep errors only
        with pdfplumber.open(dst) as pdf:
            pages = len(pdf.pages)
            cjk = sum(1 for c in (pdf.pages[0].extract_text() or "")
                      if "\u4e00" <= c <= "\u9fff")
        print(f"→ {dst}   {pages} pages")
        print(f"→ {htm}   (opens directly in a phone browser)")
        if cjk:
            print(f"   {cjk} CJK characters on page 1")
    except ImportError:
        print(f"→ {dst}\n→ {htm}")

    print("\nIf the document has CJK text (macOS):")
    print("Render page 1 with qlmanage and open it with Read to confirm CJK survived:")
    print(f'   qlmanage -t -s 1400 -o <outdir> "{dst}"')


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
render_check.py — Render a Word/PDF file to images and report the page count, for visual layout review

Usage:
    python3 render_check.py <file.docx|file.pdf> [outdir]

Output:
    <outdir>/<name>.pdf        the converted PDF
    <outdir>/<name>-p1.png ... one image per page
    stdout: page count, paper size, text density per page, warnings for likely overflow

Why this exists:
    When a .docx is generated, its final layout is invisible: page count, squeezed
    table columns, overflowing text. This script supplies that missing eye: it converts
    to PDF with LibreOffice to get the real page breaks, then renders PNGs for a visual check.

Requires:
    LibreOffice (soffice), pdfplumber
"""
import logging
import subprocess
import sys
import shutil
from pathlib import Path

# LibreOffice may not be on PATH; try these in order
SOFFICE_CANDIDATES = [
    "soffice",
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    "/opt/homebrew/bin/soffice",
]
# above this many characters on one page, hint that the page is dense
DENSE_CHARS_PER_PAGE = 3200


def find_soffice() -> str:
    for c in SOFFICE_CANDIDATES:
        if shutil.which(c) or Path(c).exists():
            return c
    sys.exit("LibreOffice not found. On macOS run: brew install --cask libreoffice\n"
             "(or install it from libreoffice.org)")


def to_pdf(src: Path, outdir: Path) -> Path:
    """Convert Word to PDF; if it is already a PDF, just copy it."""
    if src.suffix.lower() == ".pdf":
        dst = outdir / src.name
        if src.resolve() != dst.resolve():
            shutil.copy(src, dst)
        return dst
    subprocess.run(
        [find_soffice(), "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(src)],
        capture_output=True, text=True, timeout=180,
    )
    pdf = outdir / (src.stem + ".pdf")
    if not pdf.exists():
        sys.exit(f"conversion failed, no PDF produced: {pdf}")
    return pdf


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).expanduser().resolve()
    if not src.exists():
        sys.exit(f"no such file: {src}")
    outdir = Path(sys.argv[2]).expanduser() if len(sys.argv) > 2 else src.parent / "_render"
    outdir.mkdir(parents=True, exist_ok=True)

    pdf = to_pdf(src, outdir)

    import pdfplumber
    logging.getLogger("pdfminer").setLevel(logging.ERROR)   # Chrome PDFs make pdfminer print dozens of font warnings per page; keep errors only
    with pdfplumber.open(pdf) as doc:
        pages = doc.pages
        w, h = pages[0].width, pages[0].height
        paper = "US Letter" if abs(w - 612) < 2 and abs(h - 792) < 2 else \
                "A4" if abs(w - 595) < 3 else f"{w:.0f}x{h:.0f}pt"
        print(f"file : {src.name}")
        print(f"pages: {len(pages)}")
        print(f"paper: {paper}  ({w:.0f} x {h:.0f} pt)")
        print()
        for n, page in enumerate(pages, 1):
            text = page.extract_text() or ""
            img = outdir / f"{src.stem}-p{n}.png"
            page.to_image(resolution=90).save(str(img))
            note = ""
            if n == len(pages) and len(text) < 900:
                note = "  ← sparse last page: compress the content or adjust page breaks"
            elif len(text) > DENSE_CHARS_PER_PAGE:
                note = "  ← dense"
            print(f"  p{n}: {len(text):>5} chars  → {img.name}{note}")
        print()
        print("The page count above is the real one; never estimate it.")
        print("Open the PNGs above with the Read tool to inspect layout.")


if __name__ == "__main__":
    main()

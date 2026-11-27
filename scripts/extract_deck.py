#!/usr/bin/env python3
"""
extract_deck.py — Extract text, speaker notes and images from .pptx / .pdf lecture decks

Usage:
    python3 extract_deck.py <deck.pptx|deck.pdf> [outdir]

Output:
    <outdir>/outline.md        per-slide text + speaker notes + image list
    <outdir>/img/sN_M.png      images of each slide, named by slide number

Why this exists:
    1) The deck's most important framework diagrams (4 Pillars, CRISP-DM, Data Proximity, ...)
       often exist only inside images; plain text extraction misses them, so they must be
       exported and read visually.
    2) Speaker notes carry the professor's exam hints (e.g. a note reading only
       "Confirmation bias and group think" was the answer to the in-class question),
       but they are invisible by default.

Next step:
    Read outline.md, find the slides marked [IMAGE], then open those PNGs with the Read tool.

Requires: pdfplumber (PDF); .pptx is unpacked with the standard-library zipfile, no python-pptx needed
"""
import html
import logging
import re
import sys
import zipfile
from pathlib import Path

MAX_IMG_BYTES = 200_000_000      # per-file unpack limit, guards against zip bombs
SKIP_IMG_EXT = {".wdp"}          # not viewable by the image reader and not convertible
# EMF/WMF cannot be read directly, but LibreOffice converts them to PNG.
# Key content such as the course roadmap is often embedded this way;
# skipping these files loses whole blocks of content.
CONVERT_EXT = {".emf", ".wmf"}
SOFFICE_CANDIDATES = ["soffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice"]


def _texts(xml: str) -> list[str]:
    """Pull the text out of <a:t> runs."""
    return [html.unescape(t).strip()
            for t in re.findall(r"<a:t>(.*?)</a:t>", xml, re.S) if t.strip()]


def _convert_vector(path: Path) -> Path | None:
    """EMF/WMF → PNG via LibreOffice. Returns None on failure."""
    import shutil as _sh
    import subprocess as _sp
    exe = next((c for c in SOFFICE_CANDIDATES if _sh.which(c) or Path(c).exists()), None)
    if exe is None:
        return None
    try:
        _sp.run([exe, "--headless", "--convert-to", "png", "--outdir", str(path.parent), str(path)],
                capture_output=True, timeout=120)
    except Exception:
        return None
    png = path.with_suffix(".png")
    if png.exists():
        path.unlink(missing_ok=True)      # drop the unreadable original
        return png
    return None


def from_pptx(src: Path, outdir: Path) -> list[str]:
    z = zipfile.ZipFile(src)
    imgdir = outdir / "img"
    imgdir.mkdir(parents=True, exist_ok=True)

    slides = sorted(
        (n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
        key=lambda n: int(re.search(r"(\d+)", n).group(1)),
    )
    lines = [f"# {src.name}", "", f"{len(slides)} slides", ""]

    for name in slides:
        idx = int(re.search(r"(\d+)", name).group(1))
        xml = z.read(name).decode("utf8", "ignore")
        body = " | ".join(_texts(xml))

        # related parts: images and speaker notes
        imgs, notes = [], ""
        try:
            rels = z.read(f"ppt/slides/_rels/slide{idx}.xml.rels").decode("utf8", "ignore")
        except KeyError:
            rels = ""
        for target in re.findall(r'Target="\.\./(media/[^"]+)"', rels):
            ext = Path(target).suffix.lower()
            if ext in SKIP_IMG_EXT:
                continue
            info = z.getinfo(f"ppt/{target}")
            if info.file_size > MAX_IMG_BYTES:
                continue
            dst = imgdir / f"s{idx}_{len(imgs)}{ext}"
            dst.write_bytes(z.read(f"ppt/{target}"))
            if ext in CONVERT_EXT:
                converted = _convert_vector(dst)
                if converted is None:
                    dst.unlink(missing_ok=True)     # drop it if it cannot be converted
                    continue
                dst = converted
            imgs.append(dst.name)
        m = re.search(r'Target="\.\./(notesSlides/notesSlide\d+\.xml)"', rels)
        if m:
            raw = [t for t in _texts(z.read("ppt/" + m.group(1)).decode("utf8", "ignore"))
                   if not t.isdigit()]           # drop page numbers
            notes = " ".join(raw).strip()

        lines.append(f"## Slide {idx}" + ("  [IMAGE]" if imgs else ""))
        if body:
            lines.append(body)
        if imgs:
            lines.append(f"**Images:** {', '.join(imgs)}")
        if notes:
            # speaker notes are highlighted on their own line: they often hold the exam point
            lines.append(f"> **SPEAKER NOTE:** {notes}")
        lines.append("")
    return lines


def from_pdf(src: Path, outdir: Path) -> list[str]:
    import pdfplumber
    from collections import Counter
    logging.getLogger("pdfminer").setLevel(logging.ERROR)   # Chrome PDFs make pdfminer print dozens of font warnings per page; keep errors only
    lines = [f"# {src.name}", ""]
    imgdir = outdir / "img"
    imgdir.mkdir(exist_ok=True)
    with pdfplumber.open(src) as pdf:
        lines.insert(2, f"{len(pdf.pages)} pages")
        lines.insert(3, "")
        # Template images (logo, background) sit on every page: the modal count is the baseline;
        # only pages with more images than that are marked [IMAGE]
        counts = [len(p.images) for p in pdf.pages]
        base = Counter(counts).most_common(1)[0][0] if counts else 0
        for n, page in enumerate(pdf.pages, 1):
            # Charts in a PDF are vector or embedded images that text extraction drops,
            # so every page is rendered to PNG
            try:
                page.to_image(resolution=110).save(imgdir / f"page{n:02d}.png")
            except Exception as e:  # a rendering failure must not block text extraction
                print(f"   page {n} render failed: {e}")
            flag = "  [IMAGE]" if len(page.images) > base else ""
            lines.append(f"## Page {n}{flag}")
            lines.append(page.extract_text() or "(no extractable text)")
            lines.append("")
    return lines


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).expanduser().resolve()
    if not src.exists():
        sys.exit(f"no such file: {src}")
    outdir = Path(sys.argv[2]).expanduser() if len(sys.argv) > 2 else src.parent / f"_extract_{src.stem}"
    outdir.mkdir(parents=True, exist_ok=True)

    ext = src.suffix.lower()
    if ext == ".pptx":
        lines = from_pptx(src, outdir)
    elif ext == ".pdf":
        lines = from_pdf(src, outdir)
    else:
        sys.exit(f"only .pptx and .pdf are supported, got: {ext}")

    out = outdir / "outline.md"
    out.write_text("\n".join(lines), encoding="utf8")

    imgs = sorted((outdir / "img").glob("*")) if (outdir / "img").exists() else []
    notes = sum(1 for l in lines if "SPEAKER NOTE" in l)
    print(f"→ {out}")
    print(f"   {len(imgs)} images"
          + (f"  ({outdir / 'img'})" if imgs else ""))
    print(f"   {notes} speaker notes")
    if imgs:
        print("\nEvery slide marked [IMAGE] must be read: frameworks that exist only as images are missed otherwise.")
        print("Next: read outline.md, then open the flagged PNGs with the Read tool.")


if __name__ == "__main__":
    main()

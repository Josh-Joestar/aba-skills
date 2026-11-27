# Helper scripts

Five small scripts do the jobs an AI chat can't do reliably on its own: run RapidMiner headless, pull every image out of a lecture deck, and produce PDF/Word files with a real page count. The skills work without them, but those steps then fall back to the AI doing them by hand.

All commands run from your project root, with the scripts in `.claude/scripts/`. Python 3.10+.

| Script | What it does | Needs | Skip it if… |
|---|---|---|---|
| `rapidminer.py` | write RapidMiner processes in code, check them, run them headless, explain them, hand them to the GUI | Python + pandas; `run`, `check`, `gui` also need Altair AI Studio (macOS path) | you never use RapidMiner |
| `extract_deck.py` | lecture deck (.pptx/.pdf) → `outline.md` with text, speaker notes and `[IMAGE]` markers, plus every image as PNG | Python; pdfplumber for PDF decks; LibreOffice to convert EMF/WMF images | you don't want lecture preview cards |
| `md2pdf.py` | Markdown → PDF + HTML via headless Chrome; the reliable route for Chinese, Japanese or Korean text | Google Chrome | Markdown is enough for you |
| `md2docx.js` | Markdown → Word (`compact` for page-limited submissions, `normal` for explainers) | Node.js + `npm install` in `.claude/scripts/` | you write Word files yourself |
| `render_check.py` | real page count + one PNG per page of a Word/PDF file | LibreOffice + pdfplumber | your submission has no page limit |

## rapidminer.py

Built and tested on Altair AI Studio 2026.0.5, Apple Silicon.

```bash
python3 .claude/scripts/rapidminer.py check                                   # find AI Studio, run a 3-row smoke test
python3 .claude/scripts/rapidminer.py lint <process.rmp>                      # XML, duplicate names, wiring, file paths
python3 .claude/scripts/rapidminer.py run <process.rmp> --work <dir-without-spaces> --expect <output.csv>
python3 .claude/scripts/rapidminer.py explain <process.rmp> --out <walkthrough.md>   # step table, wiring tree, where results go
python3 .claude/scripts/rapidminer.py gui <process.rmp> <task>                # copy into Local Repository/<task>/
```

- **A run counts as passed only if** the exit code is 0, the log says "Process finished successfully", and every `--expect` file was written during this run.
- **Spaces:** AI Studio's batch script breaks on paths with spaces, so `run` copies the process to `--work` first. CSV paths inside the process may have spaces.
- **Opening in the GUI:** `.rmp` files don't open by double-click; `gui` puts them in the Local Repository, then double-click them in the Repository panel.
- **lint knows 50 operator classes** that ran on 2026.0.5, plus every class in processes under your `02_Work/`. Port names and key parameters for each are in [`rapidminer_ports.md`](../skills/aba-assignment/references/rapidminer_ports.md).
- **Windows / Linux:** `lint` and `explain` work anywhere. `check`, `run` and `gui` look for `/Applications/AI Studio *.app`; on another OS, edit `find_app()`.

From Python:

```python
import sys; sys.path.insert(0, ".claude/scripts")
from pathlib import Path
import rapidminer as rm
data, out = Path("data.csv").resolve(), Path("segments.csv").resolve()   # absolute paths: RapidMiner runs from another folder
ops  = rm.read_csv("Read Data", data, 45, 85)
ops += rm.op("concurrency:k_means", "k-Means K3", '<parameter key="k" value="3"/>'
             '<parameter key="use_local_random_seed" value="true"/><parameter key="local_random_seed" value="2001"/>', 179, 85)
ops += rm.write_csv("Write Segments", out, 313, 85)
w    = rm.wire("Read Data", "output", "k-Means K3", "example set")
w   += rm.wire("k-Means K3", "clustered set", "Write Segments", "input")
rm.run(rm.wrap(ops, w), "kmeans_demo", work="/tmp/aba_rm", expect=[out])
```

## extract_deck.py

```bash
python3 .claude/scripts/extract_deck.py "00_Source/Lecture/<deck>.pptx" "01_Learn/_extract/Session03"
```

Writes `outline.md` (each slide's text, speaker notes, `[IMAGE]` on slides with pictures) and `img/`. Open every `[IMAGE]` slide's PNG: the course's key framework diagrams often exist only as images.

## md2pdf.py

```bash
python3 .claude/scripts/md2pdf.py notes.md notes.pdf "Title"
```

Also writes `notes.html`, which opens on a phone. Chrome path is the macOS one; on Windows or Linux edit `CHROME` at the top.

## md2docx.js

```bash
node .claude/scripts/md2docx.js report.md report.docx compact "Title"
```

Supports headings, bold, italics, code, tables, quotes and lists. Column widths follow the content.

## render_check.py

```bash
python3 .claude/scripts/render_check.py report.docx _render
```

Prints the real page count and writes one PNG per page. Never guess page counts; this is the number to trust.

#!/usr/bin/env python3
"""
validate.py — Repository checks, run on every push by .github/workflows/validate.yml (and locally before a release).

Usage (from the repo root):
    python3 tools/validate.py

Checks:
    1. every skills/*/SKILL.md has YAML frontmatter with name = folder name and a double-quoted description of 1,024 characters or less
    2. every relative link in every Markdown file points to a file that exists
    3. every Python script compiles; md2docx.js passes `node --check` (when Node is installed)
    4. rapidminer.py builds, lints and explains a small process without AI Studio, and knows every class it uses
    5. tools/build_release.py produces skill zips with the folder at the top level (skipped when the tree has uncommitted changes)
"""
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
FAIL = []


def check(ok, msg):
    if not ok:
        FAIL.append(msg)


def skills():
    for skill in sorted((ROOT / "skills").iterdir()):
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        head = text.split("---")[1]
        meta = yaml.safe_load(head)
        raw = next(l for l in head.splitlines() if l.startswith("description:"))
        check(meta.get("name") == skill.name, f"{skill.name}: frontmatter name must equal the folder name")
        check(raw.startswith('description: "') and raw.endswith('"'), f"{skill.name}: description must be in double quotes")
        check(0 < len(meta.get("description", "")) <= 1024, f"{skill.name}: description must be 1-1,024 characters")
    return len(list((ROOT / "skills").iterdir()))


def links():
    n = 0
    for md in ROOT.rglob("*.md"):
        if {".git", "dist", "node_modules"} & set(md.relative_to(ROOT).parts):
            continue
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", md.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            n += 1
            check((md.parent / target).exists(), f"{md.relative_to(ROOT)}: broken link {target}")
    return n


def scripts():
    for py in sorted((ROOT / "scripts").glob("*.py")) + sorted((ROOT / "tools").glob("*.py")):
        try:
            py_compile.compile(str(py), doraise=True)
        except py_compile.PyCompileError as e:
            check(False, f"{py.name}: does not compile: {e}")
    if shutil.which("node"):
        r = subprocess.run(["node", "--check", str(ROOT / "scripts/md2docx.js")], capture_output=True, text=True)
        check(r.returncode == 0, f"md2docx.js: {r.stderr.strip()[:200]}")


def rapidminer():
    sys.path.insert(0, str(ROOT / "scripts"))
    import rapidminer as rm
    with tempfile.TemporaryDirectory() as d:
        src, dst = Path(d) / "in.csv", Path(d) / "out.csv"
        src.write_text("id,x\n1,0.5\n2,1.5\n3,9.0\n", encoding="utf-8")
        ops = rm.read_csv("Read Data", src, 45, 85)
        ops += rm.op("blending:set_role", "Set ID", '<list key="set_roles"><parameter key="id" value="id"/></list>', 179, 85)
        ops += rm.op("concurrency:k_means", "k-Means K2", '<parameter key="k" value="2"/>'
                     '<parameter key="use_local_random_seed" value="true"/><parameter key="local_random_seed" value="2001"/>', 313, 85)
        ops += rm.write_csv("Write Segments", dst, 447, 85)
        w = rm.wire("Read Data", "output", "Set ID", "example set input") + rm.wire("Set ID", "example set output", "k-Means K2", "example set")
        w += rm.wire("k-Means K2", "clustered set", "Write Segments", "input")
        xml = rm.wrap(ops, w)
        check(rm.lint(xml) == [], f"rapidminer lint: {rm.lint(xml)}")
        check(rm.unseen_classes(xml) == [], f"rapidminer: unknown classes {rm.unseen_classes(xml)}")
        md = rm.explain(xml, "demo")
        check("| 3 | k-Means K2 | k-Means |" in md and "(to fill in)" in md, "rapidminer explain: step table missing")
        bad = rm.lint(xml.replace('to_op="Set ID"', 'to_op="Missing Op"'))
        check(any("not in this level" in p for p in bad), "rapidminer lint: a broken wire was not caught")


def release():
    if subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip():
        return "skipped (uncommitted changes)"
    r = subprocess.run([sys.executable, str(ROOT / "tools/build_release.py")], cwd=ROOT, capture_output=True, text=True)
    check(r.returncode == 0, f"build_release.py failed: {r.stderr.strip()[-300:]}")
    return "built"


def main():
    n_skills, n_links = skills(), links()
    scripts(); rapidminer(); rel = release()
    print(f"skills {n_skills} · links {n_links} · scripts compiled · rapidminer lint/explain ok · release {rel}")
    if FAIL:
        print("FAIL\n  - " + "\n  - ".join(FAIL)); sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    main()

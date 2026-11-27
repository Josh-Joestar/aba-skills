#!/usr/bin/env python3
"""
build_release.py — Build the download files for a GitHub release into dist/.

Usage (from the repo root, after committing):
    python3 tools/build_release.py

Output in dist/:
    aba-skills.zip             the whole repo at HEAD (git archive), top folder aba-skills/
    aba-assignment.zip         one skill, folder at the top level, full description (Agent Skills limit: 1,024 chars)
    aba-learn.zip              same for aba-learn
    aba-assignment-short.zip   same skill with a description of 200 characters or less, for apps that cap it there
    aba-learn-short.zip        same for aba-learn

Upload apps look for <skill-name>/SKILL.md inside the zip; a SKILL.md at the zip root is not recognized.
"""
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SHORT = {
    "aba-assignment": "Runs an ABA analytics assignment end to end: brief checklist, options memo, basis table, "
                      "numbers from RapidMiner/SAS exports, check script, submission and explainer.",
    "aba-learn": "Teaches ABA analytics: lecture previews, from-zero explanations on real data rows, RapidMiner "
                 "walkthroughs, presentation scripts, cue cards and likely professor questions.",
}


def skill_zip(name, short):
    src = ROOT / "skills" / name
    out = DIST / f"{name}{'-short' if short else ''}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(p for p in src.rglob("*") if p.is_file() and p.name != ".DS_Store"):
            data = f.read_text(encoding="utf-8")
            if short and f.name == "SKILL.md":
                data, n = re.subn(r'^description: ".*"$', f'description: "{SHORT[name]}"', data, count=1, flags=re.M)
                assert n == 1, f"{name}: description line not found"
            z.writestr(f"{name}/{f.relative_to(src).as_posix()}", data)
    with zipfile.ZipFile(out) as z:
        assert f"{name}/SKILL.md" in z.namelist(), f"{out.name}: {name}/SKILL.md must sit at the top level"
        desc = re.search(r'^description: "(.*)"$', z.read(f"{name}/SKILL.md").decode(), re.M).group(1)
    limit = 200 if short else 1024
    assert len(desc) <= limit, f"{out.name}: description {len(desc)} > {limit} characters"
    return out, len(desc)


def main():
    DIST.mkdir(exist_ok=True)
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    assert not dirty, "commit your changes first: the full zip is built from HEAD"
    full = DIST / "aba-skills.zip"
    subprocess.run(["git", "archive", "--format=zip", "--prefix=aba-skills/", "-o", str(full), "HEAD"], cwd=ROOT, check=True)
    print(f"{full.name}: {len(zipfile.ZipFile(full).namelist())} entries")
    for name in SHORT:
        for short in (False, True):
            out, n = skill_zip(name, short)
            print(f"{out.name}: description {n} characters")


if __name__ == "__main__":
    main()

"""Check the submission folder against the required structure, then build the zip.

Required (lecture slide "Part 1 deliverables"):
  Original/ (100)  Mooney/ (100)  Subset/Original (10)  Subset/Mooney (10)
  Result1/Original (100)  Result1/Mooney (100)  Result2/Original (100)  Result2/Mooney (100)
  + one .pptx file (placed at the zip root)

Usage:
  python check_submission.py                       # check only
  python check_submission.py --pptx slides.pptx --zip CompVP_Part1_Rifat.zip
"""
from __future__ import annotations

import argparse
import hashlib
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

FOLDERS = {
    "Original": 100, "Mooney": 100,
    "Subset/Original": 10, "Subset/Mooney": 10,
    "Result1/Original": 100, "Result1/Mooney": 100,
    "Result2/Original": 100, "Result2/Mooney": 100,
}
IGNORE = {".DS_Store"}


def files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.iterdir() if p.is_file() and p.name not in IGNORE)


def check(proj: Path) -> list[str]:
    errors = []
    stems = {}
    for rel, n in FOLDERS.items():
        d = proj / rel
        if not d.is_dir():
            errors.append(f"missing folder {rel}/")
            continue
        fs = files(d)
        stems[rel] = {p.stem for p in fs}
        status = "OK " if len(fs) == n else "BAD"
        print(f"  [{status}] {rel:18s} {len(fs):3d} / {n}")
        if len(fs) != n:
            errors.append(f"{rel}: {len(fs)} files, expected {n}")

    if errors:
        return errors
    base = stems["Original"]
    for rel in ("Mooney", "Result1/Original", "Result1/Mooney", "Result2/Original", "Result2/Mooney"):
        if stems[rel] != base:
            errors.append(f"{rel}: file stems differ from Original/ ({sorted(stems[rel] ^ base)[:5]} ...)")
    if stems["Subset/Original"] != stems["Subset/Mooney"]:
        errors.append("Subset/Original and Subset/Mooney contain different images")
    for kind in ("Original", "Mooney"):
        for p in files(proj / "Subset" / kind):
            if p.read_bytes() != (proj / kind / p.name).read_bytes():
                errors.append(f"Subset/{kind}/{p.name} is not identical to {kind}/{p.name}")
    for p in files(proj / "Mooney"):
        vals = set(np.unique(np.asarray(Image.open(p))).tolist())
        if not vals <= {0, 255}:
            errors.append(f"Mooney/{p.name} is not binary: values {sorted(vals)[:5]}")
    for p in files(proj / "Result2" / "Original") + files(proj / "Result2" / "Mooney"):
        if '"valid_json": false' in p.read_text():
            print(f"  [warn] {p.relative_to(proj)} has an invalid VLM answer (kept with raw text)")
    return errors


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_zip(proj: Path, pptx: Path, out: Path) -> None:
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in FOLDERS:
            for p in files(proj / rel):
                z.write(p, f"{rel}/{p.name}")
        z.write(pptx, pptx.name)
    print(f"\nZip: {out}  ({out.stat().st_size / 1e6:.1f} MB)")
    print(f"md5: {md5(out)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="project")
    ap.add_argument("--pptx", help="slides to put at the zip root")
    ap.add_argument("--zip", help="output zip file name")
    a = ap.parse_args()

    proj = Path(a.project)
    print(f"Checking {proj}/")
    errors = check(proj)
    if errors:
        print("\nFAILED:")
        for e in errors:
            print("  -", e)
        raise SystemExit(1)
    print("\nStructure OK.")
    if a.zip:
        if not a.pptx or not Path(a.pptx).is_file():
            raise SystemExit("A .pptx file is required to build the zip (--pptx).")
        build_zip(proj, Path(a.pptx), Path(a.zip))


if __name__ == "__main__":
    main()

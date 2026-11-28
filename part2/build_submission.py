"""Assemble, check and zip the Part 2 deliverable.

Required (Part 2 slides): Original/ (10), Mooney/ (10), Results/{SteadyState,RGBFirst,MooneyFirst}
with visualisations for all 20 images, a 1-minute mp4 with audio (VLC), a readme with team names.

Writes ../CompVP_Part2_Rifat.zip and ../CompVP_Part2_Rifat.zip.md5
"""
import hashlib
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ZIP = ROOT / "CompVP_Part2_Rifat.zip"
VIDEO = HERE / "video/CompVP_Part2_summary.mp4"
CONDITIONS = {"SteadyState": 20, "MooneyFirst": 20, "RGBFirst": 20}


def check(stage: Path) -> list[str]:
    err = []
    faces = sorted(p.stem for p in (stage / "Original").glob("*.png"))
    if len(faces) != 10:
        err.append(f"Original: {len(faces)} images, expected 10")
    if faces != sorted(p.stem for p in (stage / "Mooney").glob("*.png")):
        err.append("Original and Mooney names differ")
    for p in (stage / "Mooney").glob("*.png"):
        if not set(np.unique(np.asarray(Image.open(p).convert("L")))) <= {0, 255}:
            err.append(f"Mooney/{p.name} is not binary")
    for cond, n in CONDITIONS.items():
        files = sorted((stage / "Results" / cond).glob("*.png"))
        if len(files) != n:
            err.append(f"Results/{cond}: {len(files)} figures, expected {n}")
        for f in faces:                                   # every face appears twice per condition
            if sum(x.name.startswith(f + "_") for x in files) != 2:
                err.append(f"Results/{cond}: {f} does not have 2 figures")
    out = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", str(stage / VIDEO.name)],
                         capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).groups()
    dur = int(h) * 3600 + int(m) * 60 + float(s)
    if not (30 <= dur <= 60.5) or "Video: h264" not in out or "Audio: aac" not in out:
        err.append(f"video: {dur:.1f} s, h264={'Video: h264' in out}, aac={'Audio: aac' in out}")
    top = sorted(p.name for p in stage.iterdir())
    if top != sorted(["Original", "Mooney", "Results", "README.md", VIDEO.name]):
        err.append(f"unexpected top level: {top}")
    if sorted(p.name for p in (stage / "Results").iterdir()) != sorted(CONDITIONS):
        err.append("Results/ must contain exactly SteadyState, RGBFirst, MooneyFirst")
    readme = (stage / "README.md").read_text()
    if "Jakir Hussain Rifat" not in readme:
        err.append("README has no team member name")
    print(f"checked: {len(faces)} faces, video {dur:.1f} s, "
          + ", ".join(f"{c} {len(list((stage / 'Results' / c).glob('*.png')))}" for c in CONDITIONS))
    return err


def main():
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "CompVP_Part2_Rifat"
        for kind in ("Original", "Mooney"):
            shutil.copytree(ROOT / "project/Subset" / kind, stage / kind,
                            ignore=shutil.ignore_patterns(".DS_Store"))
        for cond in CONDITIONS:                       # exact format: only the three condition folders
            shutil.copytree(ROOT / "Results" / cond, stage / "Results" / cond,
                            ignore=shutil.ignore_patterns(".DS_Store"))
        shutil.copy(VIDEO, stage / VIDEO.name)
        shutil.copy(HERE / "readme_part2.md", stage / "README.md")

        errors = check(stage)
        if errors:
            raise SystemExit("NOT OK:\n  " + "\n  ".join(errors))

        with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(stage.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(stage))      # folders at the zip root, as in Part 1
    with zipfile.ZipFile(ZIP) as z:
        assert z.testzip() is None
        n = len(z.namelist())
    md5 = hashlib.md5(ZIP.read_bytes()).hexdigest()
    (ZIP.parent / (ZIP.name + ".md5")).write_text(f"{md5}  {ZIP.name}\n")
    print(f"OK: {ZIP.name}, {n} files, {ZIP.stat().st_size / 1e6:.1f} MB, md5 {md5}")


if __name__ == "__main__":
    main()

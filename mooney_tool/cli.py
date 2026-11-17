"""Command-line interface for the Mooney tool.

  python cli.py generate <src_dir> <project_dir> --blur 4 --white 16 [--size 512|0] [--invert]
  python cli.py sheet <folder> <out.jpg> [--cols 10] [--thumb 128]
  python cli.py subset <project_dir> face_003 face_011 ...
"""
from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path

from PIL import Image, ImageDraw
from tqdm import tqdm

from mooney import make_mooney, white_fraction
import numpy as np

EXTS = {".png", ".jpg", ".jpeg", ".pgm", ".bmp", ".tif", ".tiff", ".webp"}


def list_images(folder: Path) -> list[Path]:
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTS)


def cmd_generate(a):
    src, proj = Path(a.src), Path(a.project)
    (proj / "Original").mkdir(parents=True, exist_ok=True)
    (proj / "Mooney").mkdir(parents=True, exist_ok=True)
    files = list_images(src)
    log_rows = []
    for p in tqdm(files, desc="Mooney"):
        orig, moon = make_mooney(Image.open(p), a.blur, a.white, a.size, a.invert)
        orig.save(proj / "Original" / f"{p.stem}.png")
        moon.save(proj / "Mooney" / f"{p.stem}.png")
        log_rows.append([p.stem, a.blur, a.white, a.size, a.invert,
                         round(100 * white_fraction(np.asarray(moon)), 3)])
    with open(proj / "mooney_params.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["stem", "blur_sigma", "white_pct_target", "size", "invert", "white_pct_actual"])
        w.writerows(log_rows)
    print(f"Done: {len(files)} images -> {proj}")


def cmd_sheet(a):
    files = list_images(Path(a.folder))
    cols, t = a.cols, a.thumb
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * t, rows * (t + 16)), "white")
    draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(files):
        im = Image.open(p).convert("RGB")
        im.thumbnail((t, t))
        x, y = (i % cols) * t, (i // cols) * (t + 16)
        sheet.paste(im, (x + (t - im.width) // 2, y))
        draw.text((x + 3, y + t + 2), p.stem, fill="black")
    sheet.save(a.out, quality=90)
    print(f"Contact sheet with {len(files)} images -> {a.out}")


def cmd_subset(a):
    proj = Path(a.project)
    for kind in ("Original", "Mooney"):
        dst = proj / "Subset" / kind
        dst.mkdir(parents=True, exist_ok=True)
        for stem in a.stems:
            shutil.copy2(proj / kind / f"{stem}.png", dst / f"{stem}.png")
    print(f"Copied {len(a.stems)} stems into {proj / 'Subset'}")


def main():
    ap = argparse.ArgumentParser(description="Mooney image tool")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="batch-generate Mooney images")
    g.add_argument("src"); g.add_argument("project")
    g.add_argument("--blur", type=float, default=4.0, help="Gaussian blur sigma (px)")
    g.add_argument("--white", type=float, default=16.0, help="percentage of white pixels")
    g.add_argument("--size", type=int, default=512, help="longer side in px, 0 = keep")
    g.add_argument("--invert", action="store_true")
    g.set_defaults(func=cmd_generate)

    s = sub.add_parser("sheet", help="contact sheet for manual selection")
    s.add_argument("folder"); s.add_argument("out")
    s.add_argument("--cols", type=int, default=10); s.add_argument("--thumb", type=int, default=128)
    s.set_defaults(func=cmd_sheet)

    u = sub.add_parser("subset", help="copy the manually chosen top-10 into Subset/")
    u.add_argument("project"); u.add_argument("stems", nargs="+")
    u.set_defaults(func=cmd_subset)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()

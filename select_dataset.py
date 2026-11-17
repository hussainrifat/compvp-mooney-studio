"""Task 1: select 100 images from Extended Yale Face Database B (cropped).

Selection rule (decided by me, 2026-11-16):
  - candidates: |azimuth| 20..85 deg, elevation -20..+45 deg, no Ambient, no .bad files
  - all 38 subjects, 2-3 images each
  - 50 lit from one side (azimuth < 0), 50 from the other (azimuth > 0)
  - light strength bins: mild 20-35, medium 36-60, strong 61-85 (33 / 33 / 34 images)
  - fixed random seed (42) for reproducibility

Writes  data/selected/face_001.png ... face_100.png   (PNG, original 168x192)
        data/metadata.csv

Usage:  python select_dataset.py [--src data/raw/CroppedYale] [--out data] [--seed 42]
"""
from __future__ import annotations

import argparse
import random
import re
from collections import Counter
from pathlib import Path

import pandas as pd
from PIL import Image

RX = re.compile(r"yaleB(\d+)_P00A([+-]\d+)E([+-]\d+)\.pgm$")

# (strength bin, side) -> number of images; sums to 100, 50 per side, 33/33/34 per bin
CELLS = {
    ("mild", "neg"): 17, ("mild", "pos"): 16,
    ("medium", "neg"): 16, ("medium", "pos"): 17,
    ("strong", "neg"): 17, ("strong", "pos"): 17,
}


def strength(az: int) -> str | None:
    a = abs(az)
    if 20 <= a <= 35:
        return "mild"
    if 36 <= a <= 60:
        return "medium"
    if 61 <= a <= 85:
        return "strong"
    return None


def parse_dataset(src: Path) -> pd.DataFrame:
    """Filename -> subject, azimuth, elevation. Files ending in .bad do not match the regex."""
    rows = []
    for p in sorted(src.rglob("*.pgm")):
        m = RX.search(p.name)
        if m:
            s, az, el = map(int, m.groups())
            rows.append({"path": p, "subject": s, "azimuth": az, "elevation": el})
    return pd.DataFrame(rows)


def select(df: pd.DataFrame, seed: int) -> pd.DataFrame:
    df = df.copy()
    df["strength"] = df["azimuth"].map(strength)
    df["side"] = df["azimuth"].map(lambda a: "neg" if a < 0 else "pos")
    cand = df[df["strength"].notna() & df["elevation"].between(-20, 45)]

    rng = random.Random(seed)
    per_subject: Counter = Counter()
    picked: list[int] = []
    remaining = dict(CELLS)
    order = list(CELLS)
    # Round-robin over cells; in each cell take an image from a subject with the
    # fewest picks so far. This spreads images evenly over subjects (2-3 each).
    while any(remaining.values()):
        for cell in order:
            if not remaining[cell]:
                continue
            pool = cand[(cand["strength"] == cell[0]) & (cand["side"] == cell[1])
                        & ~cand.index.isin(picked)]
            least = min(per_subject[s] for s in pool["subject"].unique())
            subjects = sorted(s for s in pool["subject"].unique() if per_subject[s] == least)
            s = rng.choice(subjects)
            idx = rng.choice(list(pool[pool["subject"] == s].index))
            picked.append(idx)
            per_subject[s] += 1
            remaining[cell] -= 1
    out = cand.loc[picked].sort_values(["subject", "azimuth", "elevation"]).reset_index(drop=True)
    out.insert(0, "name", [f"face_{i:03d}" for i in range(1, len(out) + 1)])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="data/raw/CroppedYale")
    ap.add_argument("--out", default="data")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()

    sel = select(parse_dataset(Path(a.src)), a.seed)
    dst = Path(a.out) / "selected"
    dst.mkdir(parents=True, exist_ok=True)
    for r in sel.itertuples():
        Image.open(r.path).save(dst / f"{r.name}.png")
    sel["original_file"] = sel["path"].map(lambda p: Path(p).name)
    # Verified visually and numerically (100/100): azimuth > 0 -> image-left half is lit.
    sel["light_from_image"] = sel["azimuth"].map(lambda a: "left" if a > 0 else "right")
    sel[["name", "original_file", "subject", "azimuth", "elevation", "strength", "side",
         "light_from_image"]] \
        .to_csv(Path(a.out) / "metadata.csv", index=False)
    print(f"Selected {len(sel)} images -> {dst}")


if __name__ == "__main__":
    main()

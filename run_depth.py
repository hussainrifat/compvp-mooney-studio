"""Vision system 1: monocular depth estimation with Depth Anything V2 Small.

Reads   project/Original/*.png and project/Mooney/*.png
Writes  project/Result1/{Original,Mooney}/<stem>.png   (depth, 8-bit, near = bright)
        outputs_raw/depth/{Original,Mooney}/<stem>.npy (raw relative inverse depth, float32)

Usage:  python run_depth.py [--project project] [--raw outputs_raw/depth] [--force]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from tqdm import tqdm
from transformers import pipeline

MODEL_ID = "depth-anything/Depth-Anything-V2-Small-hf"
KINDS = ("Original", "Mooney")


def to_uint8(depth: np.ndarray) -> np.ndarray:
    """Min-max normalize one depth map to 0..255 (per image, since depth is only relative)."""
    lo, hi = float(depth.min()), float(depth.max())
    if hi - lo < 1e-8:
        return np.zeros_like(depth, dtype=np.uint8)
    return ((depth - lo) / (hi - lo) * 255).round().astype(np.uint8)


def predict(pipe, img: Image.Image) -> np.ndarray:
    """Return raw depth as float32 array with the same height/width as the input image."""
    out = pipe(img.convert("RGB"))          # Mooney is 1-channel -> replicate to RGB
    d = out["predicted_depth"]
    if d.dim() == 2:
        d = d[None, None]
    elif d.dim() == 3:
        d = d[None]
    if tuple(d.shape[-2:]) != (img.height, img.width):
        d = F.interpolate(d.float(), size=(img.height, img.width), mode="bicubic", align_corners=False)
    return d.squeeze().float().cpu().numpy().astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="project")
    ap.add_argument("--raw", default="outputs_raw/depth")
    ap.add_argument("--force", action="store_true", help="recompute even if output exists")
    a = ap.parse_args()

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"Loading {MODEL_ID} on {device}")
    pipe = pipeline("depth-estimation", model=MODEL_ID, device=device)

    proj, raw = Path(a.project), Path(a.raw)
    for kind in KINDS:
        src = proj / kind
        dst_png, dst_npy = proj / "Result1" / kind, raw / kind
        dst_png.mkdir(parents=True, exist_ok=True)
        dst_npy.mkdir(parents=True, exist_ok=True)
        files = sorted(src.glob("*.png"))
        todo = [p for p in files if a.force or not (dst_png / p.name).exists()]
        print(f"{kind}: {len(files)} images, {len(files) - len(todo)} already done")
        for p in tqdm(todo, desc=f"Depth {kind}"):
            depth = predict(pipe, Image.open(p))
            np.save(dst_npy / f"{p.stem}.npy", depth)
            Image.fromarray(to_uint8(depth)).save(dst_png / p.name)


if __name__ == "__main__":
    main()

"""Task 3, step 1: turn the 10 selected faces (original + Mooney) into fly-eye input.

Each image is
  1. read as grayscale and scaled to 0..1 (Mooney: exactly 0 or 1),
  2. centre-cropped to a square (168 x 168) so the face is not stretched,
  3. rendered with flyvis' BoxEye onto the 721 hexagonal photoreceptor columns
     (each column = mean luminance of a 13 x 13 pixel box, as in tutorial 7).

Writes  stimuli/rendered.npz  (names, kinds, hex arrays of shape (20, 721))
        stimuli/preview.png   (square image vs. what the fly eye receives)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from PIL import Image

import flyvis
from flyvis.datasets.rendering import BoxEye
from flyvis.analysis.visualization import plots

SUBSET = Path(__file__).resolve().parent.parent / "project" / "Subset"
OUT = Path(__file__).resolve().parent / "stimuli"


def load_square(path: Path) -> np.ndarray:
    img = np.asarray(Image.open(path).convert("L"), dtype=np.float32) / 255.0
    h, w = img.shape
    s = min(h, w)
    top, left = (h - s) // 2, (w - s) // 2
    return img[top:top + s, left:left + s]


def main():
    OUT.mkdir(exist_ok=True)
    names = sorted(p.stem for p in (SUBSET / "Original").glob("*.png"))
    eye = BoxEye(extent=15, kernel_size=13)

    squares, kinds, labels = [], [], []
    for kind in ("Original", "Mooney"):
        for n in names:
            squares.append(load_square(SUBSET / kind / f"{n}.png"))
            kinds.append(kind)
            labels.append(n)
    frames = torch.tensor(np.stack(squares), device=flyvis.device)[:, None]  # (20, 1, H, W)
    hexes = eye(frames).cpu().numpy().reshape(len(squares), -1)               # (20, 721)
    # BoxEye pads the frame with zeros, so boxes at the border average in black.
    # Dividing by the render of an all-ones frame (the in-frame coverage of each box)
    # turns every value into the mean over in-frame pixels only; interior columns are unchanged.
    coverage = eye(torch.ones_like(frames[:1])).cpu().numpy().reshape(-1)
    hexes = np.clip(hexes / coverage, 0.0, 1.0)
    print("border columns corrected:", int((coverage < 0.999).sum()), "of", coverage.size)

    np.savez(OUT / "rendered.npz", hexes=hexes, names=np.array(labels), kinds=np.array(kinds),
             squares=np.stack(squares))
    print("rendered:", hexes.shape, "range", float(hexes.min()), "-", float(hexes.max()))

    # preview: 3 faces, square image vs. fly-eye input, original and Mooney
    show = [0, 3, 7]
    fig, axes = plt.subplots(2, 6, figsize=(12, 4.4))
    for col, i in enumerate(show):
        for row, k in enumerate((0, 10)):
            idx = i + k
            axes[row, 2 * col].imshow(squares[idx], cmap="gray", vmin=0, vmax=1)
            axes[row, 2 * col].set_title(f"{labels[idx]} {kinds[idx]}", fontsize=8)
            axes[row, 2 * col].axis("off")
            plots.quick_hex_scatter(hexes[idx], vmin=0, vmax=1, cbar=False, fig=fig,
                                    ax=axes[row, 2 * col + 1], fontsize=6)
            axes[row, 2 * col + 1].set_title("fly eye (721 columns)", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "preview.png", dpi=150)
    print("preview:", OUT / "preview.png")


if __name__ == "__main__":
    main()

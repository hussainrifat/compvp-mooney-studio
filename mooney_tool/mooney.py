"""Core Mooney image generation.

Pipeline (same idea as Egger et al., Paper 1):
    image -> grayscale -> Gaussian blur (sigma) -> threshold -> binary image
The threshold is not hand-tuned: it is found by binary search so that a
fixed percentage of pixels ends up white.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageOps
from scipy.ndimage import gaussian_filter


def prepare(img: Image.Image, size: int = 512) -> Image.Image:
    """Fix EXIF rotation, convert to RGB, resize so the longer side == size.

    size=0 keeps the original resolution.
    """
    img = ImageOps.exif_transpose(img).convert("RGB")
    if size and max(img.size) != size:
        scale = size / max(img.size)
        new_size = (round(img.width * scale), round(img.height * scale))
        img = img.resize(new_size, Image.LANCZOS)
    return img


def white_fraction(binary: np.ndarray) -> float:
    """Fraction of white (non-zero) pixels in a binary image."""
    return float(np.count_nonzero(binary)) / binary.size


def find_threshold(gray: np.ndarray, white_pct: float, iters: int = 50) -> float:
    """Binary search for threshold t such that mean(gray > t) ~= white_pct / 100.

    Raising t makes fewer pixels white, so the white fraction is monotone
    in t and a binary search converges.
    """
    target = white_pct / 100.0
    lo, hi = float(gray.min()), float(gray.max())
    for _ in range(iters):
        mid = (lo + hi) / 2.0
        if np.mean(gray > mid) > target:
            lo = mid   # too many white pixels -> raise threshold
        else:
            hi = mid   # too few white pixels -> lower threshold
    return (lo + hi) / 2.0


def make_mooney(
    img: Image.Image,
    blur_sigma: float = 4.0,
    white_pct: float = 16.0,
    size: int = 512,
    invert: bool = False,
) -> tuple[Image.Image, Image.Image]:
    """Return (prepared RGB original, binary Mooney image in mode 'L' with values 0/255)."""
    original = prepare(img, size)
    gray = np.asarray(original.convert("L"), dtype=np.float64)
    blurred = gaussian_filter(gray, sigma=blur_sigma) if blur_sigma > 0 else gray
    t = find_threshold(blurred, white_pct)
    binary = blurred > t
    if invert:
        binary = ~binary
    mooney = Image.fromarray(binary.astype(np.uint8) * 255)  # uint8 2-D -> mode "L"
    return original, mooney

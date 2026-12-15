#!/usr/bin/env python3
"""Generate the slate background and the chalk-grain overlay from random noise.

Only needed if you want to change the look of the board. Run from anywhere:

    uv run --with pillow --with numpy python3 tools/generate_assets.py
"""

from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "chalky" / "assets"


def box_blur_2d(arr: np.ndarray, radius: int = 1) -> np.ndarray:
    """Fast separable box blur using numpy."""
    if radius <= 0:
        return arr
    k = 2 * radius + 1
    padded = np.pad(arr, ((radius, radius), (radius, radius)), mode="reflect")
    # Horizontal pass
    csum = np.cumsum(padded, axis=1, dtype=np.float32)
    csum = np.pad(csum, ((0, 0), (1, 0)), mode="constant")
    horiz = (csum[:, k:] - csum[:, :-k]) / k
    # Vertical pass
    csum_v = np.cumsum(horiz, axis=0, dtype=np.float32)
    csum_v = np.pad(csum_v, ((1, 0), (0, 0)), mode="constant")
    vert = (csum_v[k:, :] - csum_v[:-k, :]) / k
    return vert


def generate_background() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out_jpg = ASSETS_DIR / "chalky-slate.jpg"
    w, h = 1920, 1080
    rng = np.random.default_rng(42)

    # Slate color, darker toward the corners
    yy, xx = np.mgrid[0:h, 0:w]
    r2 = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    vignette = np.clip(1.0 - 0.35 * r2, 0.55, 1.0)
    base = np.array([17.0, 21.0, 20.0], dtype=np.float32) * np.ones((h, w, 1), dtype=np.float32)
    base *= vignette[:, :, None]

    # Fine grain
    base += rng.normal(0.0, 2.2, (h, w))[:, :, None]

    # Blurred low-resolution noise: chalk-dust smudges, then eraser streaks
    def clouds(shape: tuple[int, int], contrast: float, blur: float) -> np.ndarray:
        small = np.clip(rng.normal(0.0, 1.0, shape) * contrast + 128, 0, 255).astype(np.uint8)
        img = Image.fromarray(small).resize((w, h), resample=Image.Resampling.BICUBIC)
        img = img.filter(ImageFilter.GaussianBlur(radius=blur))
        return np.asarray(img, dtype=np.float32) - 128.0

    dust = 0.14 * clouds((h // 24, w // 24), 28, 38) + 0.08 * clouds((h // 10, w // 80), 20, 14)
    base += dust[:, :, None] * np.array([1.0, 1.02, 0.96], dtype=np.float32)

    img = Image.fromarray(np.clip(base, 6, 48).astype(np.uint8))
    img.save(out_jpg, format="JPEG", quality=92, subsampling=0, optimize=True)
    print(f"Wrote {out_jpg} ({out_jpg.stat().st_size / 1024:.1f} KB)")


def generate_chalk_grain() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out_png = ASSETS_DIR / "chalky-grain.png"
    height, width = 1080, 1920
    rng = np.random.default_rng(20261206)

    # Three-scale dry-chalk noise balanced between subtle fine dust and powdery speckles
    fine = rng.normal(0.0, 1.0, size=(height, width)).astype(np.float32)
    med = box_blur_2d(rng.normal(0.0, 1.0, size=(height, width)).astype(np.float32), radius=1)
    med /= np.std(med) + 1e-6
    coarse = box_blur_2d(rng.normal(0.0, 1.0, size=(height, width)).astype(np.float32), radius=2)
    coarse /= np.std(coarse) + 1e-6

    combined = 0.48 * fine + 0.34 * med + 0.18 * coarse

    # ~26.5% coverage right between subtle (22%) and heavy (32% stacked)
    thresh = float(np.quantile(combined, 0.735))
    mask = combined > thresh

    alpha = np.zeros((height, width), dtype=np.uint8)
    if np.any(mask):
        vals = combined[mask] - thresh
        vmax = float(np.quantile(vals, 0.994)) + 1e-6
        normed = np.clip(vals / vmax, 0.0, 1.0)
        scaled = 35.0 + 150.0 * (normed ** 0.82)
        alpha[mask] = np.clip(np.round(scaled), 35, 185).astype(np.uint8)

    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[..., 0] = 20   # #14
    rgba[..., 1] = 26   # #1A
    rgba[..., 2] = 24   # #18
    rgba[..., 3] = alpha

    img = Image.fromarray(rgba)
    img.save(out_png, format="PNG", optimize=True)
    pct = 100.0 * np.mean(alpha > 0)
    print(f"Wrote {out_png} ({out_png.stat().st_size / 1024:.1f} KB, coverage={pct:.1f}%)")


if __name__ == "__main__":
    generate_background()
    generate_chalk_grain()

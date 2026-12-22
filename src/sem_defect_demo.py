"""SEM defect detection demo with scikit-image.

No real micrograph handy? This script first synthesizes an SEM-like
image (grains + dark pores/cracks + noise), then runs a classical
pipeline: Gaussian denoise -> Otsu threshold -> morphology cleanup
-> connected components -> defect size statistics.

Swap `make_synthetic_sem()` for `skimage.io.imread("your_sem.tif")`
to run it on a real micrograph.

Run:  python src/sem_defect_demo.py
Output: assets/sem_defects.png, assets/sem_defect_stats.csv
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from skimage import color, filters, measure, morphology, util

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
RNG = np.random.default_rng(42)


def make_synthetic_sem(size: int = 512, n_pores: int = 60) -> np.ndarray:
    """Grains (Voronoi-ish blobs) with dark circular pores + noise."""
    img = np.full((size, size), 0.62)
    # grain contrast: random low-frequency patches
    coarse = RNG.random((16, 16))
    from skimage.transform import resize
    img += 0.18 * (resize(coarse, (size, size), order=1) - 0.5)
    yy, xx = np.mgrid[0:size, 0:size]
    for _ in range(n_pores):
        cy, cx = RNG.integers(0, size, 2)
        r = RNG.uniform(3, 16)
        img[(yy - cy) ** 2 + (xx - cx) ** 2 < r ** 2] = RNG.uniform(0.05, 0.2)
    # a crack: dark polyline
    for t in np.linspace(0, 1, 400):
        cy = int(80 + 340 * t + 25 * np.sin(6 * t))
        cx = int(60 + 380 * t)
        img[max(cy-1,0):cy+2, max(cx-1,0):cx+2] = 0.08
    img = util.random_noise(np.clip(img, 0, 1), mode="gaussian", var=0.004)
    return np.clip(img, 0, 1)


def detect(img: np.ndarray):
    smooth = filters.gaussian(img, sigma=1.2)
    thresh = filters.threshold_otsu(smooth)
    mask = smooth < thresh                      # defects are dark
    mask = morphology.remove_small_objects(mask, max_size=11)
    mask = morphology.closing(mask, morphology.disk(2))
    labels = measure.label(mask)
    props = measure.regionprops(labels)
    return mask, labels, props, thresh


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    img = make_synthetic_sem()
    mask, labels, props, thresh = detect(img)

    areas = np.array([p.area for p in props])
    equiv_d = np.array([p.equivalent_diameter_area for p in props])
    porosity = mask.mean() * 100

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    axes[0].imshow(img, cmap="gray"); axes[0].set_title("SEM image (synthetic)")
    axes[1].imshow(mask, cmap="gray")
    axes[1].set_title(f"Defect mask (Otsu={thresh:.2f})")
    overlay = color.label2rgb(labels, image=img, bg_label=0, alpha=0.45)
    axes[2].imshow(overlay)
    axes[2].set_title(f"Labeled defects: n={len(props)}, porosity={porosity:.1f}%")
    for ax in axes:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(ASSETS / "sem_defects.png", dpi=200)

    lines = ["id,area_px,equiv_diameter_px,eccentricity"]
    for i, p in enumerate(props, 1):
        lines.append(f"{i},{p.area},{p.equivalent_diameter_area:.1f},"
                     f"{p.eccentricity:.2f}")
    (ASSETS / "sem_defect_stats.csv").write_text("\n".join(lines) + "\n")
    print(f"defects={len(props)} porosity={porosity:.2f}% "
          f"mean_equiv_d={equiv_d.mean():.1f}px max_area={areas.max()}px")


if __name__ == "__main__":
    main()

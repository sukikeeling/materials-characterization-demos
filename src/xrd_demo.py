"""XRD pattern simulation with pymatgen.

Builds a rocksalt LiCoO2-like layered oxide (LiCoO2, R-3m) and a
simple Si diamond structure, computes powder XRD patterns with
Cu K-alpha radiation, and saves a comparison plot + peak table.

Run:  python src/xrd_demo.py
Output: assets/xrd_pattern.png, assets/xrd_peaks.csv
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pymatgen.core import Lattice, Structure
from pymatgen.analysis.diffraction.xrd import XRDCalculator

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def licoo2() -> Structure:
    """Layered LiCoO2 (hexagonal setting, R-3m), a=2.816, c=14.05 A."""
    lattice = Lattice.hexagonal(2.816, 14.05)
    species = ["Li", "Co", "O", "O"]
    coords = [
        [0.0, 0.0, 0.0],      # Li 3a
        [0.0, 0.0, 0.5],      # Co 3b
        [0.0, 0.0, 0.26],     # O 6c
        [0.0, 0.0, 0.74],     # O 6c'
    ]
    return Structure(lattice, species, coords)


def silicon() -> Structure:
    """Diamond-cubic Si, a=5.431 A."""
    lattice = Lattice.cubic(5.431)
    species = ["Si"] * 8
    coords = [
        [0, 0, 0], [0, 0.5, 0.5], [0.5, 0, 0.5], [0.5, 0.5, 0],
        [0.25, 0.25, 0.25], [0.25, 0.75, 0.75],
        [0.75, 0.25, 0.75], [0.75, 0.75, 0.25],
    ]
    return Structure(lattice, species, coords)


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    calc = XRDCalculator(wavelength="CuKa")  # 1.54184 A

    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    rows = ["material,two_theta_deg,intensity_rel,hkls,d_spacing_A"]
    for ax, (name, struct) in zip(
        axes, [("LiCoO2 (layered cathode)", licoo2()), ("Si (diamond)", silicon())]
    ):
        pattern = calc.get_pattern(struct, two_theta_range=(10, 90))
        ax.stem(pattern.x, pattern.y, markerfmt=" ", basefmt=" ")
        for x, y, hkls in zip(pattern.x, pattern.y, pattern.hkls):
            label = "/".join(
                "(" + "".join(str(v) for v in h["hkl"]) + ")" for h in hkls[:1]
            )
            if y > 15:
                ax.annotate(label, (x, y), fontsize=7,
                            xytext=(2, 3), textcoords="offset points")
            rows.append(f"{name},{x:.2f},{y:.1f},{label},"
                        f"{pattern.d_hkls[list(pattern.x).index(x)]:.3f}")
        ax.set_ylabel("Intensity (a.u.)")
        ax.set_title(f"Simulated powder XRD - {name}, Cu K-alpha")
        ax.grid(alpha=0.3)
    axes[-1].set_xlabel(r"2$\theta$ (degrees)")
    fig.tight_layout()
    fig.savefig(ASSETS / "xrd_pattern.png", dpi=200)
    (ASSETS / "xrd_peaks.csv").write_text("\n".join(rows) + "\n")
    print(f"wrote {ASSETS/'xrd_pattern.png'} and xrd_peaks.csv "
          f"({len(rows)-1} peaks)")


if __name__ == "__main__":
    main()

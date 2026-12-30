"""Generate publication-quality Figures 4 and 5 (editable vector PDF + 300-DPI LZW RGB TIF)."""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-stopjump")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

from . import config as C

TIFF_DPI: int = 300
COLORS: dict[str, tuple[float, float, float]] = {
    "Female": (0.65, 0.00, 0.00),
    "Male":   (0.15, 0.30, 0.65),
}
MARKERS: dict[str, str] = {"Female": "s", "Male": "o"}
X_LABELS: list[str] = ["FF Natural", "FF AKF", "RF Natural", "RF AKF"]
PANEL_SPECS: list[tuple[str, str, str]] = [
    ("FlexExt",   "Flexion-extension",          "Panel A"),
    ("AbdAdd",    "Adduction-abduction",        "Panel B"),
    ("IntExtRot", "Internal-external rotation", "Panel C"),
]


def save_lzw_rgb_tiff(img: Image.Image, out_tif: Path, dpi: int = TIFF_DPI) -> None:
    """Save a PIL Image as journal-compliant 24-bit RGB LZW-compressed TIFF with DPI tags."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        rgb = bg
    else:
        rgb = img.convert("RGB")
    out_tif.parent.mkdir(parents=True, exist_ok=True)
    rgb.save(out_tif, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))


def pdf_to_lzw_tiff(pdf_path: Path, tif_path: Path, dpi: int = TIFF_DPI) -> None:
    """Render a schematic/vector PDF to a 300-DPI 24-bit RGB LZW-compressed TIFF."""
    with tempfile.NamedTemporaryFile(suffix=".tif", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        if shutil.which("gs"):
            subprocess.run(
                [
                    "gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER",
                    "-sDEVICE=tiff24nc", f"-r{dpi}",
                    "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4",
                    f"-sOutputFile={tmp_path}", str(pdf_path),
                ],
                check=True,
            )
        else:
            subprocess.run(
                ["sips", "-s", "format", "tiff", str(pdf_path), "--out", str(tmp_path)],
                check=True, capture_output=True,
            )
        with Image.open(tmp_path) as im:
            save_lzw_rgb_tiff(im, tif_path, dpi=dpi)
    finally:
        tmp_path.unlink(missing_ok=True)


def save_ic_profile_figure(df: pd.DataFrame, domain: str, out_stem: Path) -> None:
    """Plot 3-panel IC interaction profiles (`domain` in {'KneeAngle', 'KneeMoment'})."""
    plt.rcParams.update({
        "font.family": "Times New Roman",
        "font.size": 11,
        "pdf.fonttype": 42,   # TrueType outlines so vector PDF text is editable in Illustrator
        "ps.fonttype": 42,
    })
    y_label = "Knee angle (deg)" if domain == "KneeAngle" else "Knee moment (Nm/kg)"

    fig, axes = plt.subplots(1, 3, figsize=(12.0, 4.2), constrained_layout=True)
    x_pos = [1, 2, 3, 4]

    for ax, (plane, title, panel_tag) in zip(axes, PANEL_SPECS):
        col = f"{domain}_{plane}_IC"
        for sex in ("Female", "Male"):
            sub = df[df["Sex"] == sex].groupby("Condition")[col]
            means = sub.mean().reindex(C.CONDITIONS).to_numpy(dtype=float)
            sds = sub.std(ddof=1).reindex(C.CONDITIONS).to_numpy(dtype=float)
            ax.errorbar(
                x_pos, means, yerr=sds,
                fmt=f"-{MARKERS[sex]}",
                color=COLORS[sex], mfc=COLORS[sex], mec=COLORS[sex],
                lw=1.8, ms=5, capsize=4, label=sex,
            )
        ax.set_title(title, fontweight="bold")
        ax.set_xlabel(panel_tag, fontsize=12, fontweight="bold")
        ax.set_ylabel(y_label)
        ax.set_xticks(x_pos, X_LABELS)
        ax.set_xlim(0.7, 4.3)
        ax.yaxis.grid(True, linestyle="--")
        ax.spines[["top", "right"]].set_visible(False)

    axes[2].legend(loc="upper right", frameon=False)
    out_stem.parent.mkdir(parents=True, exist_ok=True)

    # 1. Editable vector PDF (Type 42 TrueType fonts)
    fig.savefig(out_stem.with_suffix(".pdf"), facecolor="white")

    # 2. Journal-compliant 300-DPI 24-bit RGB LZW-compressed TIFF
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=TIFF_DPI, facecolor="white")
    plt.close(fig)
    buf.seek(0)
    with Image.open(buf) as im:
        save_lzw_rgb_tiff(im, out_stem.with_suffix(".tif"), dpi=TIFF_DPI)

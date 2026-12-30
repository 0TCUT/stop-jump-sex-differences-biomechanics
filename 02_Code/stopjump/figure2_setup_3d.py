"""Compose Figure 2: Single unified 3D biomechanics laboratory & 4-phase stop-jump figure.

Loads the high-resolution Blender 3D isometric base render
(`04_Figures_Source/Figure_2_Experimental_Setup_3D_Base.tif`) and exact 3D-to-2D projected
landmarks (`04_Figures_Source/Figure_2_Landmarks_2D.json`), overlays crisp editable Type-42
vector scientific annotations, leader lines, camera badges (C1-C13), and the bottom-left
force-platform laboratory coordinate system (±X, ±Y, ±Z), and saves paired submission files:
  - `Figure_2_Experimental_Setup.pdf` (editable vector PDF with lossless 300-DPI 3D base)
  - `Figure_2_Experimental_Setup.tif` (300-DPI 24-bit RGB LZW-compressed TIFF, zero alpha)
"""
from __future__ import annotations

import io
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-stopjump")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
from PIL import Image

from .plotting import TIFF_DPI, save_lzw_rgb_tiff

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
SRC_DIR: Path = PROJECT_ROOT / "04_Figures_Source"
BASE_TIF_PATH: Path = SRC_DIR / "Figure_2_Experimental_Setup_3D_Base.tif"
LANDMARKS_PATH: Path = SRC_DIR / "Figure_2_Landmarks_2D.json"


def _rich_card(
    ax,
    renderer,
    xy_target: tuple[float, float] | None,
    xy_anchor: tuple[float, float],
    title: str,
    lines: list[str],
    accent: str = "#1E3A5F",
    bg: str = "#F8FAFC",
    border: str = "#94A3B8",
    align_x: str = "left",
    arrow_side: str = "right",
    rad: float = 0.0,
    title_fs: float = 8.6,
    body_fs: float = 7.55,
) -> None:
    """Draw an auto-sized publication vector callout card with bold title, accent bar & leader arrow."""
    pad_x = 0.0072
    pad_y = 0.0078
    stripe_w = 0.0033
    gap_title_body = 0.0042

    t_title = ax.text(
        0.5, 0.5, title,
        fontsize=title_fs, fontweight="bold", fontfamily="Arial",
        color=accent, ha="left", va="top", zorder=12,
    )
    t_body = None
    if lines:
        t_body = ax.text(
            0.5, 0.5, "\n".join(lines),
            fontsize=body_fs, fontfamily="Arial",
            color="#1E293B", ha="left", va="top", linespacing=1.28, zorder=12,
        )

    inv = ax.transData.inverted()
    bb_t = inv.transform_bbox(t_title.get_window_extent(renderer=renderer))
    tw, th = float(bb_t.width), float(bb_t.height)
    if t_body is not None:
        bb_b = inv.transform_bbox(t_body.get_window_extent(renderer=renderer))
        bw, bh = float(bb_b.width), float(bb_b.height)
    else:
        bw, bh = 0.0, 0.0

    content_w = max(tw, bw)
    content_h = th + (gap_title_body + bh if t_body is not None else 0.0)
    box_w = stripe_w + pad_x * 2.0 + content_w + 0.0025
    box_h = pad_y * 2.0 + content_h

    if align_x == "left":
        x0 = xy_anchor[0]
    elif align_x == "right":
        x0 = xy_anchor[0] - box_w
    else:
        x0 = xy_anchor[0] - 0.5 * box_w

    y_mid = xy_anchor[1]
    y_top = y_mid + 0.5 * box_h
    y_bot = y_mid - 0.5 * box_h

    tx = x0 + stripe_w + pad_x
    t_title.set_position((tx, y_top - pad_y))
    if t_body is not None:
        t_body.set_position((tx, y_top - pad_y - th - gap_title_body))

    box = FancyBboxPatch(
        (x0, y_bot), box_w, box_h,
        boxstyle="round,pad=0.0,rounding_size=0.0055",
        facecolor=bg, edgecolor=border, lw=0.95, alpha=0.97, zorder=10,
    )
    ax.add_patch(box)

    stripe = FancyBboxPatch(
        (x0, y_bot), stripe_w, box_h,
        boxstyle="round,pad=0.0,rounding_size=0.002",
        facecolor=accent, edgecolor="none", alpha=0.97, zorder=11,
    )
    ax.add_patch(stripe)

    if xy_target is not None:
        if arrow_side == "right":
            p_start = (x0 + box_w, y_mid)
        elif arrow_side == "left":
            p_start = (x0, y_mid)
        elif arrow_side == "top":
            p_start = (x0 + 0.5 * box_w, y_top)
        elif arrow_side == "bottom":
            p_start = (x0 + 0.5 * box_w, y_bot)
        else:
            p_start = (x0 + 0.5 * box_w, y_mid)

        arr = FancyArrowPatch(
            p_start, xy_target,
            arrowstyle="-|>",
            mutation_scale=9.5,
            color=accent,
            lw=1.1,
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=0,
            shrinkB=2.5,
            zorder=8,
        )
        ax.add_patch(arr)
        ax.scatter(
            [xy_target[0]], [xy_target[1]],
            s=18, facecolor="#FFFFFF", edgecolor=accent, linewidths=1.2, zorder=9,
        )


def generate_figure_2_setup(out_stem: Path) -> None:
    """Compose the single annotated 3D experimental setup figure into `.pdf` and 300-DPI `.tif`."""
    plt.rcParams.update({
        "font.family": "Arial",
        "pdf.fonttype": 42,   # Editable TrueType vector outlines in PDF
        "ps.fonttype": 42,
    })

    meta = json.loads(LANDMARKS_PATH.read_text())
    raw_lm: dict[str, list[float]] = meta["landmarks_2d"]

    with Image.open(BASE_TIF_PATH) as im:
        rgb_arr = np.asarray(im.convert("RGB"))
    save_lzw_rgb_tiff(Image.fromarray(rgb_arr), BASE_TIF_PATH, dpi=TIFF_DPI)

    # Wide journal canvas (13.2 x 8.0 in @ 300 DPI = 3960 x 2400 px) with dedicated side margins
    # while keeping exact 1:1 undistorted aspect ratio on the 3450 x 2400 3D render!
    fig_w, fig_h = 13.2, 8.0
    img_aspect = 3450.0 / 2400.0  # 1.4375
    # Height span in normalized [0, 1] y-units = 0.88 -> physical height = 0.88 * 8.0 = 7.04 in
    # Physical width for 1:1 undistorted 3D aspect = 7.04 * 1.4375 = 10.12 in -> x_span = 10.12 / 13.2 = 0.76667
    y0_img, y_span = 0.065, 0.880
    x_span = (y_span * fig_h * img_aspect) / fig_w
    x0_img = 0.102  # Slightly left-of-center to balance wide right technical callout column
    x1_img = x0_img + x_span
    y1_img = y0_img + y_span

    lm: dict[str, tuple[float, float]] = {
        k: (x0_img + x_span * v[0], y0_img + y_span * v[1])
        for k, v in raw_lm.items()
    }

    fig = plt.figure(figsize=(fig_w, fig_h), dpi=TIFF_DPI, facecolor="white")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.imshow(
        rgb_arr,
        extent=(x0_img, x1_img, y0_img, y1_img),
        origin="upper",
        aspect="auto",
        interpolation="lanczos",
        zorder=1,
    )
    ax.axis("off")
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()

    # ------------------------------------------------------------------
    # 1. Optical Sightline Rays & Camera ID Badges (C1 - C13)
    # ------------------------------------------------------------------
    capture_focus = lm["node3_landing"]
    for c_idx in (1, 3, 6, 9, 12):
        cx, cy = lm[f"cam_{c_idx:02d}"]
        end_x = cx + 0.56 * (capture_focus[0] - cx)
        end_y = cy + 0.56 * (capture_focus[1] - cy)
        ax.plot([cx, end_x], [cy, end_y], color="#0284C7", lw=0.65, ls=(0, (4, 4)), alpha=0.26, zorder=3)

    cam_offsets: dict[int, tuple[float, float]] = {
        1:  (-0.015, -0.018),
        2:  ( 0.000, -0.024),
        3:  (-0.020, -0.004),
        4:  ( 0.003, -0.024),
        5:  ( 0.017, -0.010),
        6:  ( 0.018, -0.005),
        7:  ( 0.018,  0.002),
        8:  ( 0.017,  0.016),
        9:  ( 0.015,  0.019),
        10: ( 0.015,  0.019),
        11: ( 0.016,  0.015),
        12: (-0.018,  0.008),
        13: (-0.018,  0.004),
    }
    for idx in range(1, 14):
        cx, cy = lm[f"cam_{idx:02d}"]
        dx, dy = cam_offsets[idx]
        ax.text(
            cx + dx, cy + dy, f"C{idx}",
            fontsize=7.3, fontweight="bold", color="#FFFFFF",
            ha="center", va="center",
            bbox=dict(
                boxstyle="round,pad=0.17,rounding_size=0.14",
                facecolor="#1E3A5F", edgecolor="#0284C7", lw=0.65, alpha=0.95,
            ),
            zorder=11,
        )

    # ------------------------------------------------------------------
    # 2. Top-Left Hardware Card & Top-Right Study Design / Signal Card
    # ------------------------------------------------------------------
    _rich_card(
        ax, renderer,
        xy_target=lm["cam_11"],
        xy_anchor=(0.010, 0.905),
        title="13 Ceiling-Mounted IR Cameras (C1–C13)",
        lines=[
            "• NOKOV Mars 4H (4.1 MP, 240 Hz)",
            "• Hardware-synchronized with force platform",
            "• Overhead double-rail metal truss & 4 corner",
            "  columns (mounting height: 2.34–2.98 m)",
        ],
        accent="#1E3A5F", bg="#F8FAFC", border="#94A3B8",
        align_x="left", arrow_side="right", rad=-0.06,
        title_fs=8.6, body_fs=7.45,
    )

    _rich_card(
        ax, renderer,
        xy_target=None,
        xy_anchor=(0.990, 0.900),
        title="Experimental Design & Processing Summary",
        lines=[
            "• Cohort: N = 44 athletes (23F, 21M; right-leg dominant)",
            "• 2 × 2 × 2 Design: Sex × Footstrike (FF, RF) × Strategy (Nat, AKF)",
            "• 4 Conditions (3 trials each): FF-Nat, FF-AKF, RF-Nat, RF-AKF",
            "• Filtering: 4th-order zero-phase Butterworth low-pass (6 Hz)",
            "• 7-Segment Visual3D: XYZ Cardan knee angles & moments (Nm/kg)",
        ],
        accent="#0F172A", bg="#F8FAFC", border="#94A3B8",
        align_x="right", arrow_side="left",
        title_fs=8.5, body_fs=7.35,
    )

    # ------------------------------------------------------------------
    # 3. Left-Column Callouts (Phase 1, Trajectories, Start Line & Approach Distance)
    # ------------------------------------------------------------------
    _rich_card(
        ax, renderer,
        xy_target=lm["phase1_head"],
        xy_anchor=(0.010, 0.720),
        title="1. Start (Readiness Posture)",
        lines=[
            "Upright standing posture behind marked",
            "start line prior to approach run",
        ],
        accent="#334155", bg="#F8FAFC", border="#94A3B8",
        align_x="left", arrow_side="right", rad=0.05,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["traj_pelvis_mid"],
        xy_anchor=(0.010, 0.580),
        title="Pelvis (Mid-PSIS) 3D Trajectory",
        lines=[
            "Continuous 3D path of bilateral PSIS",
            "midpoint from approach to jump apex",
        ],
        accent="#D97706", bg="#FFFBEB", border="#F59E0B",
        align_x="left", arrow_side="right", rad=0.04,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["traj_foot_mid"],
        xy_anchor=(0.010, 0.445),
        title="Right-Foot 3D Trajectory",
        lines=[
            "Approach swing → force-platform strike",
            "→ upward takeoff into flight phase",
        ],
        accent="#0284C7", bg="#F0F9FF", border="#7DD3FC",
        align_x="left", arrow_side="right", rad=0.03,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["start_line_near"],
        xy_anchor=(0.010, 0.310),
        title="Marked Start Line",
        lines=[
            "Standardized runway starting mark",
            "prior to forward approach run",
        ],
        accent="#1D4ED8", bg="#F8FAFC", border="#93C5FD",
        align_x="left", arrow_side="right", rad=0.02,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["approach_bar_mid"],
        xy_anchor=(0.010, 0.180),
        title="Approach Distance",
        lines=[
            "Forward approach span along +X from",
            "start line to force-platform near edge",
        ],
        accent="#334155", bg="#F8FAFC", border="#94A3B8",
        align_x="left", arrow_side="right", rad=-0.03,
    )

    # ------------------------------------------------------------------
    # 4. Clean Interior Badge for Phase 2 (Open Space Below C3)
    # ------------------------------------------------------------------
    p2x, p2y = lm["phase2_head"]
    ax.annotate(
        "2. Approach Run\n(Acceleration along +X)",
        xy=(p2x, p2y + 0.004), xytext=(p2x + 0.035, p2y + 0.030),
        fontsize=8.0, fontweight="bold", color="#1E293B", ha="center", va="bottom",
        arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.0, mutation_scale=8.5),
        bbox=dict(
            boxstyle="round,pad=0.24,rounding_size=0.17",
            facecolor="#F8FAFC", edgecolor="#94A3B8", lw=0.88, alpha=0.95,
        ),
        zorder=11,
    )

    # ------------------------------------------------------------------
    # 5. Right-Column Callouts (Strictly Monotonic Top -> Bottom, Zero Truss Overlap!)
    # ------------------------------------------------------------------
    _rich_card(
        ax, renderer,
        xy_target=lm["phase4_head"],
        xy_anchor=(0.990, 0.725),
        title="4. Maximal Vertical Jump Apex",
        lines=[
            "Upward takeoff slightly forward (+X) of landing;",
            "directive: shortest stance time & maximal height",
        ],
        accent="#1E3A5F", bg="#F8FAFC", border="#94A3B8",
        align_x="right", arrow_side="left", rad=0.04,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["phase3_head"],
        xy_anchor=(0.990, 0.595),
        title="3. Two-Foot Stop Landing (Stance: IC → TO)",
        lines=[
            "Initial contact (IC) to toe-off (TO) at Fz > 10 N;",
            "stance phase time-normalized to 101 pts (0–100%)",
        ],
        accent="#0F172A", bg="#F8FAFC", border="#64748B",
        align_x="right", arrow_side="left", rad=0.04,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["jump_bar_mid"],
        xy_anchor=(0.990, 0.465),
        title="Jump Height (ΔZ of Mid-PSIS)",
        lines=[
            "Vertical displacement of bilateral PSIS midpoint",
            "between 3-s static standing trial and peak jump",
        ],
        accent="#0369A1", bg="#F0F9FF", border="#7DD3FC",
        align_x="right", arrow_side="left", rad=0.03,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["Phase3_Landing_LThigh_Shell"],
        xy_anchor=(0.990, 0.320),
        title="40 Retroreflective Markers & Rigid Clusters",
        lines=[
            "• Bilateral anatomical: AC, ASIS, PSIS, GT, femoral",
            "  epicondyles, malleoli, 1st/5th MTP, 1st toe & heel",
            "• 4-marker thin curved rigid thigh & shank clusters",
            "• 6 medial static-only markers (removed post-static)",
        ],
        accent="#B45309", bg="#FFFBEB", border="#F59E0B",
        align_x="right", arrow_side="left", rad=0.02,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["Phase3_Landing_LShoe_Outsole"],
        xy_anchor=(0.990, 0.175),
        title="Left Foot (Adjacent Runway Floor, +Y)",
        lines=[
            "Simultaneous left-foot contact on adjacent",
            "uninstrumented floor outside force platform",
        ],
        accent="#475569", bg="#F8FAFC", border="#94A3B8",
        align_x="right", arrow_side="left", rad=-0.03,
    )

    _rich_card(
        ax, renderer,
        xy_target=lm["Phase3_Landing_RShoe_Outsole"],
        xy_anchor=(0.990, 0.055),
        title="Flush Force Platform & Right-Foot Forefoot Strike",
        lines=[
            "• Kistler 9287CA (900 × 600 mm, 1,200 Hz) flush with runway",
            "• Dominant right foot in central target zone (forefoot strike shown)",
        ],
        accent="#1D4ED8", bg="#EFF6FF", border="#60A5FA",
        align_x="right", arrow_side="left", rad=-0.08,
    )

    # ------------------------------------------------------------------
    # 6. Global Laboratory Coordinate System at Force-Plate Bottom-Left Corner O(0,0,0)
    # ------------------------------------------------------------------
    ox, oy = lm["origin_O"]
    mzx, mzy = lm["axis_minus_z_tip"]

    arr_mz = FancyArrowPatch(
        (ox, oy - 0.003), (mzx, mzy),
        arrowstyle="-|>", mutation_scale=8.5,
        color="#1D4ED8", lw=1.15, linestyle=(0, (3, 2.2)),
        shrinkA=0, shrinkB=0, zorder=9,
    )
    ax.add_patch(arr_mz)

    axis_pills = [
        (ox - 0.004, oy - 0.002, "O (0,0,0)",                      "#0F172A", "right",  "top"),
        (lm["axis_plus_x"][0] + 0.003,  lm["axis_plus_x"][1] - 0.006,  "+X (Forward, +Fx)",   "#B91C1C", "left",   "top"),
        (lm["axis_minus_x"][0] - 0.004, lm["axis_minus_x"][1] + 0.004, "−X (Posterior, −Fx)", "#B91C1C", "right",  "bottom"),
        (lm["axis_plus_y"][0] - 0.002,  lm["axis_plus_y"][1] + 0.005,  "+Y (Left, +Fy)",      "#15803D", "right",  "bottom"),
        (lm["axis_minus_y"][0] - 0.004, lm["axis_minus_y"][1] - 0.003, "−Y (Right, −Fy)",     "#15803D", "right",  "top"),
        (lm["axis_plus_z"][0],          lm["axis_plus_z"][1] + 0.005,  "+Z (Upward, +Fz)",    "#1D4ED8", "center", "bottom"),
        (mzx,                           mzy - 0.004,                   "−Z (Downward, −Fz)",  "#1D4ED8", "center", "top"),
    ]
    for px, py, txt, col, ha, va in axis_pills:
        ax.text(
            px, py, txt,
            fontsize=6.6, fontweight="bold", fontfamily="Arial", color=col,
            ha=ha, va=va,
            bbox=dict(
                boxstyle="round,pad=0.11,rounding_size=0.10",
                facecolor="#FFFFFF", edgecolor="none", alpha=0.86,
            ),
            zorder=11,
        )

    _rich_card(
        ax, renderer,
        xy_target=(ox, oy),
        xy_anchor=(0.010, 0.055),
        title="Laboratory Coordinate System — Origin O (0, 0, 0) at Force-Plate Bottom-Left Corner",
        lines=[
            "• Positive (solid): +X Forward (+Fx), +Y Left (+Fy), +Z Upward (+Fz)",
            "• Negative (dashed): −X Posterior (−Fx), −Y Right (−Fy), −Z Downward (−Fz)",
        ],
        accent="#1E3A5F", bg="#F8FAFC", border="#94A3B8",
        align_x="left", arrow_side="right", rad=-0.08,
    )

    out_stem.parent.mkdir(parents=True, exist_ok=True)
    # 1. Editable vector PDF (Type-42 TrueType text + 300-DPI 3D base)
    fig.savefig(out_stem.with_suffix(".pdf"), dpi=TIFF_DPI, facecolor="white")

    # 2. Journal-compliant 300-DPI 24-bit RGB LZW-compressed TIFF (zero alpha)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=TIFF_DPI, facecolor="white")
    plt.close(fig)
    buf.seek(0)
    with Image.open(buf) as im:
        save_lzw_rgb_tiff(im, out_stem.with_suffix(".tif"), dpi=TIFF_DPI)

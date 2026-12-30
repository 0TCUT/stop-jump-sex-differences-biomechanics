"""Reproducible Blender 4.x scene render & 3D-to-2D landmark exporter for Figure 2.

Usage (requires Blender 4.x):
    /Applications/Blender.app/Contents/MacOS/Blender -b \
        ../04_Figures_Source/Figure_2_Experimental_Setup_3D.blend \
        -P stopjump/blender_figure2_scene.py

This script configures the unified isometric orthographic camera, renders the clean
high-resolution (3450 x 2400 px) 3D base scene (`Figure_2_Experimental_Setup_3D_Base.tif`)
with Freestyle technical outlines and shadow-free studio lighting, and exports exact
normalized 2D camera-space coordinates (`Figure_2_Landmarks_2D.json`) consumed by
`stopjump/figure2_setup_3d.py` to overlay editable Type-42 vector annotations.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
import mathutils
from bpy_extras.object_utils import world_to_camera_view


ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "04_Figures_Source"
BASE_TIF = SRC_DIR / "Figure_2_Experimental_Setup_3D_Base.tif"
LANDMARKS_JSON = SRC_DIR / "Figure_2_Landmarks_2D.json"


def _bbox_world(obj: bpy.types.Object) -> list[mathutils.Vector]:
    return [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]


def _obj_center(name: str) -> tuple[float, float, float]:
    pts = _bbox_world(bpy.data.objects[name])
    c = sum(pts, mathutils.Vector((0.0, 0.0, 0.0))) / len(pts)
    return (float(c.x), float(c.y), float(c.z))


def _obj_top(name: str) -> tuple[float, float, float]:
    pts = _bbox_world(bpy.data.objects[name])
    top_pt = max(pts, key=lambda p: p.z)
    c = sum(pts, mathutils.Vector((0.0, 0.0, 0.0))) / len(pts)
    return (float(c.x), float(c.y), float(top_pt.z))


def render_base_and_export_landmarks() -> None:
    scene = bpy.context.scene
    cam = bpy.data.objects["Isometric_PeerJ_Camera"]
    scene.camera = cam

    # Unified single-frame isometric orthographic framing (realistic 3.06 m lab ceiling truss)
    az = math.radians(-64.0)
    el = math.radians(16.5)
    target = mathutils.Vector((-0.36, 0.05, 1.44))
    dist = 18.0
    eye_offset = dist * mathutils.Vector((
        math.cos(el) * math.cos(az),
        math.cos(el) * math.sin(az),
        math.sin(el),
    ))
    cam.location = target + eye_offset
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (target - cam.location).to_track_quat("-Z", "Y")
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 9.25

    # Disable cast shadows on all lights for crisp scientific illustration
    for obj in bpy.data.objects:
        if obj.type == "LIGHT" and hasattr(obj.data, "use_shadow"):
            obj.data.use_shadow = False

    col_lbl = bpy.data.collections.get("06_3D_Viewport_Annotations")
    if col_lbl is not None:
        col_lbl.hide_render = True

    SRC_DIR.mkdir(parents=True, exist_ok=True)
    scene.render.resolution_x = 3450
    scene.render.resolution_y = 2400
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "TIFF"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.tiff_codec = "LZW"
    scene.render.filepath = str(BASE_TIF)

    bpy.ops.render.render(write_still=True)
    bpy.context.view_layer.update()

    def proj(pt: tuple[float, float, float]) -> list[float]:
        co = world_to_camera_view(scene, cam, mathutils.Vector(pt))
        return [round(float(co.x), 5), round(float(co.y), 5)]

    landmarks_3d: dict[str, tuple[float, float, float]] = {
        "origin_O": (0.0, -0.30, 0.015),
        "axis_plus_x": _obj_center("CoordAxis_PlusX_Head"),
        "axis_minus_x": _obj_center("CoordAxis_MinusX_NegHead"),
        "axis_plus_y": _obj_center("CoordAxis_PlusY_Head"),
        "axis_minus_y": _obj_center("CoordAxis_MinusY_NegHead"),
        "axis_plus_z": _obj_center("CoordAxis_PlusZ_Head"),
        "axis_minus_z_tip": (0.0, -0.30, -0.26),
        "start_line_near": (-1.742, -0.45, 0.004),
        "start_line_far": (-1.742, 0.88, 0.004),
        "approach_bar_mid": (-0.871, -0.76, 0.003),
        "approach_arrow_mid": _obj_center("Approach_Direction_Shaft"),
        "force_plate_center": (0.45, 0.0, 0.005),
        "force_plate_front_edge": (0.62, -0.30, 0.005),
        "phase1_head": _obj_top("Phase1_Start_Head"),
        "phase2_head": _obj_top("Phase2_Approach_Head"),
        "phase3_head": _obj_top("Phase3_Landing_Head"),
        "phase4_head": _obj_top("Phase4_JumpApex_Head"),
        "phase4_top_hand": (-0.05, 0.05, 3.685),
        "node1_start": _obj_center("Node1_Start"),
        "node2_approach": _obj_center("Node2_Approach"),
        "node3_landing": _obj_center("Node3_Landing"),
        "node4_apex": _obj_center("Node4_JumpApex"),
        "traj_pelvis_mid": (-1.35, 0.05, 0.93),
        "traj_foot_mid": (-1.28, -0.08, 0.23),
        "jump_bar_mid": (0.90, 0.05, 1.765),
        "jump_bar_top": (0.90, 0.05, 2.53),
        "jump_bar_bot": (0.90, 0.05, 1.00),
        "truss_top_mid": (-0.50, 1.62, 5.02),
        "truss_front_post": (2.05, -1.52, 2.50),
    }
    for idx in range(1, 14):
        landmarks_3d[f"cam_{idx:02d}"] = tuple(
            float(v) for v in bpy.data.objects[f"NOKOV_Mars4H_{idx:02d}_Pivot"].location
        )

    for obj in bpy.data.collections["04_StopJump_4Phase_Sequence"].objects:
        if obj.name.startswith("Phase3_") and any(
            t in obj.name.lower() for t in ("shell", "shoe", "foot", "toe", "kne", "ank", "thigh", "shank")
        ):
            landmarks_3d[obj.name] = _obj_center(obj.name)
    for obj in bpy.data.collections["04b_StaticOnly_6MedialMarkers"].objects:
        landmarks_3d[obj.name] = _obj_center(obj.name)

    meta = {
        "resolution": [3450, 2400],
        "camera": {
            "azimuth_deg": -64.0,
            "elevation_deg": 20.5,
            "target": [-0.48, 0.05, 2.34],
            "ortho_scale": 10.65,
        },
        "landmarks_2d": {k: proj(v) for k, v in landmarks_3d.items()},
    }
    LANDMARKS_JSON.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Rendered {BASE_TIF} and exported {LANDMARKS_JSON}")


if __name__ == "__main__":
    render_base_and_export_landmarks()

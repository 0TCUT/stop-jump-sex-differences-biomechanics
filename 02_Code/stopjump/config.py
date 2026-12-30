"""Project configuration: paths, included participants, conditions, and variable metadata."""
from __future__ import annotations

from pathlib import Path

ROOT: Path = Path(__file__).resolve().parents[1]          # 02_Code/
PROJECT_DIR: Path = ROOT.parent                           # Female_Male/
DATA_DIR: Path = PROJECT_DIR / "01_Data"
RESULTS_DIR: Path = ROOT / "outputs"
MANUSCRIPT_DIR: Path = PROJECT_DIR / "03_Manuscript"
GENERATED_TEX_DIR: Path = MANUSCRIPT_DIR / "generated"
FIGURES_DIR: Path = MANUSCRIPT_DIR / "figures"
SUPPLEMENT_DIR: Path = PROJECT_DIR / "05_Output" / "Supplementary_Data"
ARCHIVE_LEGACY_DIR: Path = PROJECT_DIR / "99_Archive" / "01_legacy_matlab_spss"

GROUPS: dict[str, tuple[str, Path, Path]] = {
    "female": ("Female", DATA_DIR / "visual3d_female", DATA_DIR / "static_pelvis_height_female.xlsx"),
    "male":   ("Male",   DATA_DIR / "visual3d_male",   DATA_DIR / "static_pelvis_height_male.xlsx"),
}

# Analysed participants (23 females, 21 males; N = 44)
SUBJECTS: dict[str, list[int]] = {
    "female": [2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25],
    "male":   [1, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 17, 20, 21, 22, 23, 25, 26, 27, 28],
}
EXCLUDED_NOTE: str = "female S1, S6; male S2, S7, S15, S16, S18, S19, S24"

CONDITIONS: list[str] = ["Forefoot_N", "Forefoot_AKF", "Rearfoot_N", "Rearfoot_AKF"]
FOOTSTRIKE_MAP: dict[str, str] = {
    "Forefoot_N": "Forefoot",
    "Forefoot_AKF": "Forefoot",
    "Rearfoot_N": "Rearfoot",
    "Rearfoot_AKF": "Rearfoot",
}
STRATEGY_MAP: dict[str, str] = {
    "Forefoot_N": "Natural",
    "Forefoot_AKF": "AKF",
    "Rearfoot_N": "Natural",
    "Rearfoot_AKF": "AKF",
}

N_TRIALS: int = 3
AXES: tuple[str, str, str] = ("X", "Y", "Z")
AXIS_PLANE: dict[str, str] = {"X": "FlexExt", "Y": "AbdAdd", "Z": "IntExtRot"}
GRAVITY: float = 9.81

SERIES_EXPORTS: dict[str, dict[str, str]] = {
    "knee_angle":  {ax: f"knee_angle_{ax.lower()}.csv" for ax in AXES},
    "knee_moment": {ax: f"knee_moment_{ax.lower()}.csv" for ax in AXES},
    "grf":         {ax: f"grf_{ax.lower()}.csv" for ax in AXES},
}
SCALAR_EXPORTS: dict[str, str] = {
    "stance_time": "stance_time.csv",
    "max_height":  "pelvis_max_height_z.csv",
}

PRIMARY_OUTCOMES: dict[str, str] = {
    "KneeAngle_FlexExt_IC":    "Flexion-extension angle (deg)",
    "KneeAngle_AbdAdd_IC":     "Abduction-adduction angle (deg)",
    "KneeAngle_IntExtRot_IC":  "Internal-external rotation angle (deg)",
    "KneeMoment_FlexExt_IC":   "Flexion-extension moment (Nm/kg)",
    "KneeMoment_AbdAdd_IC":    "Abduction-adduction moment (Nm/kg)",
    "KneeMoment_IntExtRot_IC": "Internal-external rotation moment (Nm/kg)",
    "StanceTime":              "Stance time (s)",
    "JumpHeight":              "Jump height (m)",
}

WIDE_TABLE_FILENAMES: dict[str, str] = {
    "KneeAngle_FlexExt_IC":       "knee_angle_flex_ext_ic.csv",
    "KneeAngle_AbdAdd_IC":        "knee_angle_abd_add_ic.csv",
    "KneeAngle_IntExtRot_IC":     "knee_angle_int_ext_rot_ic.csv",
    "KneeMoment_FlexExt_IC":      "knee_moment_flex_ext_ic.csv",
    "KneeMoment_AbdAdd_IC":       "knee_moment_abd_add_ic.csv",
    "KneeMoment_IntExtRot_IC":    "knee_moment_int_ext_rot_ic.csv",
    "KneeAngle_FlexExt_ppGRF":    "knee_angle_flex_ext_ppgrf.csv",
    "KneeAngle_AbdAdd_ppGRF":     "knee_angle_abd_add_ppgrf.csv",
    "KneeAngle_IntExtRot_ppGRF":  "knee_angle_int_ext_rot_ppgrf.csv",
    "KneeMoment_FlexExt_ppGRF":   "knee_moment_flex_ext_ppgrf.csv",
    "KneeMoment_AbdAdd_ppGRF":    "knee_moment_abd_add_ppgrf.csv",
    "KneeMoment_IntExtRot_ppGRF": "knee_moment_int_ext_rot_ppgrf.csv",
    "PeakBrakingGRF_X_BW":        "peak_braking_grf_x_bw.csv",
    "StanceTime":                 "stance_time.csv",
    "JumpHeight":                 "jump_height.csv",
}

"""Build the journal-neutral de-identified supplementary data package."""
from __future__ import annotations

import zipfile
import pandas as pd

from . import config as C
from .outcomes import summarize_descriptives

PUBLISHED_COLUMNS: dict[str, str] = {
    "KneeAngle_FlexExt_IC":    "KneeAngle_FlexExt_deg",
    "KneeAngle_AbdAdd_IC":     "KneeAngle_AbdAdd_deg",
    "KneeAngle_IntExtRot_IC":  "KneeAngle_IntExtRot_deg",
    "KneeMoment_FlexExt_IC":   "KneeMoment_FlexExt_Nm_per_kg",
    "KneeMoment_AbdAdd_IC":    "KneeMoment_AbdAdd_Nm_per_kg",
    "KneeMoment_IntExtRot_IC": "KneeMoment_IntExtRot_Nm_per_kg",
    "StanceTime":              "StanceTime_s",
    "JumpHeight":              "JumpHeight_m",
}

DATA_DICTIONARY: list[tuple[str, str]] = [
    ("Participant", "Anonymised participant code (F = female, M = male; number = original subject ID S##)."),
    ("Sex", "Female or Male."),
    ("Footstrike", "Instructed footstrike pattern: Forefoot or Rearfoot."),
    ("Strategy", "Landing strategy: Natural (self-selected) or AKF (active knee flexion)."),
    ("KneeAngle_FlexExt_deg", "Right knee flexion(-)/extension(+) angle at initial contact (IC), deg; XYZ Cardan sequence (Visual3D)."),
    ("KneeAngle_AbdAdd_deg", "Right knee abduction(-)/adduction(+) angle at IC, deg."),
    ("KneeAngle_IntExtRot_deg", "Right knee external(-)/internal(+) rotation angle at IC, deg."),
    ("KneeMoment_FlexExt_Nm_per_kg", "Right knee flexion-extension moment at IC (inverse dynamics), normalised to body mass, Nm/kg."),
    ("KneeMoment_AbdAdd_Nm_per_kg", "Right knee abduction-adduction moment at IC, Nm/kg."),
    ("KneeMoment_IntExtRot_Nm_per_kg", "Right knee internal-external rotation moment at IC, Nm/kg."),
    ("StanceTime_s", "Right-foot contact time on the force plate (10 N vertical GRF threshold), s."),
    ("JumpHeight_m", "Peak height of the mid-PSIS point during the subsequent jump minus its static standing height, m."),
    ("StaticPelvisHeight_m", "Mid-PSIS height in the static standing trial, m."),
    ("Processing", "Each value is the ensemble mean of the first three valid trials per participant and condition."),
    ("Sample", f"23 females and 21 males analysed; excluded recordings ({C.EXCLUDED_NOTE}) appear only in the trial-level exports."),
    ("Statistics", "Three-way mixed-design ANOVA in Python (SciPy): Sex (between) x Footstrike (within) x Strategy (within)."),
]

TRIAL_EXPORT_FILES: list[str] = [
    "knee_angle_x.csv", "knee_angle_y.csv", "knee_angle_z.csv",
    "knee_moment_x.csv", "knee_moment_y.csv", "knee_moment_z.csv",
    "stance_time.csv", "pelvis_max_height_z.csv",
]

README_TEXT: str = f"""Supplementary Data — Sex Differences in Knee Biomechanics and Performance across Footstrike
Patterns and Landing Strategies during Stop-Jump Tasks

1. Subject_Level_Data.xlsx (also provided as Subject_Level_Data.csv)
   Sheets: README / Demographics / Subject_Level_Data / Descriptive_Summary / Demographic_Summary.
   Subject_Level_Data contains one row per participant x condition (44 x 4 = 176 rows); these are
   the exact subject-level values analysed with the three-way mixed-design ANOVA in Python (SciPy).

2. Trial_Level_Visual3D_Exports.zip
   Visual3D exports of every recorded trial (one column per trial, named
   C3D_FILES_Trimmed_S##_<Footstrike>_<Strategy>_<trial>; 101 rows = 0-100% of stance):
   knee_angle_x/y/z.csv (deg), knee_moment_x/y/z.csv (Nm/kg), stance_time.csv (s),
   pelvis_max_height_z.csv (mid-PSIS height, m), and static_pelvis_height_female.xlsx / static_pelvis_height_male.xlsx (m).
   visual3d_female = female, visual3d_male = male; ActiveKnee = AKF, N = natural.
   The first three valid trials per condition were averaged. Excluded recordings
   ({C.EXCLUDED_NOTE}) are present in the exports for transparency but were not analysed.

Participant codes F## / M## correspond to S## in the trial-level file names.
No personally identifying information is included.
"""


def build_supplementary_package(df: pd.DataFrame, demo: pd.DataFrame) -> pd.DataFrame:
    """Write Subject_Level_Data.xlsx/.csv, Trial_Level_Visual3D_Exports.zip, and README.txt."""
    out = C.SUPPLEMENT_DIR
    out.mkdir(parents=True, exist_ok=True)

    demo_out = demo[["Participant", "Sex", "Age_yr", "Height_m", "BodyMass_kg", "StaticPelvisHeight_m"]].copy()
    demo_summary = (
        demo_out.groupby("Sex", sort=True)
        .agg(
            N=("Age_yr", "size"),
            Age_yr=("Age_yr", lambda x: f"{x.mean():.2f} ± {x.std(ddof=1):.2f}"),
            Height_m=("Height_m", lambda x: f"{x.mean():.2f} ± {x.std(ddof=1):.2f}"),
            BodyMass_kg=("BodyMass_kg", lambda x: f"{x.mean():.2f} ± {x.std(ddof=1):.2f}"),
        )
        .reset_index()
    )

    sub = df.copy()
    sub.insert(0, "Participant", [f"{sex[0]}{num:02d}" for sex, num in zip(sub["Sex"], sub["Subject"])])
    keep_cols = ["Participant", "Sex", "Footstrike", "Strategy", *PUBLISHED_COLUMNS.keys()]
    sub = sub[keep_cols].rename(columns=PUBLISHED_COLUMNS)
    num_cols = list(PUBLISHED_COLUMNS.values())
    sub[num_cols] = sub[num_cols].round(4)

    with pd.ExcelWriter(out / "Subject_Level_Data.xlsx") as xw:
        pd.DataFrame(DATA_DICTIONARY, columns=["Field", "Description"]).to_excel(xw, sheet_name="README", index=False)
        demo_out.to_excel(xw, sheet_name="Demographics", index=False)
        sub.to_excel(xw, sheet_name="Subject_Level_Data", index=False)
        summarize_descriptives(df).to_excel(xw, sheet_name="Descriptive_Summary", index=False)
        demo_summary.to_excel(xw, sheet_name="Demographic_Summary", index=False)
    sub.to_csv(out / "Subject_Level_Data.csv", index=False)

    with zipfile.ZipFile(out / "Trial_Level_Visual3D_Exports.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        for group_dir in ("visual3d_female", "visual3d_male"):
            for fname in TRIAL_EXPORT_FILES:
                zf.write(C.DATA_DIR / group_dir / fname, f"{group_dir}/{fname}")
        for fname in ("static_pelvis_height_female.xlsx", "static_pelvis_height_male.xlsx"):
            zf.write(C.DATA_DIR / fname, fname)

    (out / "README.txt").write_text(README_TEXT)
    return demo_summary

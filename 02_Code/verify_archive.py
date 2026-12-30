"""Audit script: verify the pure-Python subject-level outcomes against the archived
historical outputs in 99_Archive/01_legacy_matlab_spss/.

Usage:
    cd 02_Code
    .venv/bin/python verify_archive.py
"""
from __future__ import annotations

import sys
import numpy as np
import pandas as pd

from stopjump import config as C

LEGACY_CSVS: dict[str, str] = {
    "KneeAngle_FlexExt_IC":       "Knee_Angle/KneeAngle_X_IC_all_groups_wide.csv",
    "KneeAngle_AbdAdd_IC":        "Knee_Angle/KneeAngle_Y_IC_all_groups_wide.csv",
    "KneeAngle_IntExtRot_IC":     "Knee_Angle/KneeAngle_Z_IC_all_groups_wide.csv",
    "KneeMoment_FlexExt_IC":      "Knee_Moment/KneeMoment_X_IC_all_groups_wide.csv",
    "KneeMoment_AbdAdd_IC":       "Knee_Moment/KneeMoment_Y_IC_all_groups_wide.csv",
    "KneeMoment_IntExtRot_IC":    "Knee_Moment/KneeMoment_Z_IC_all_groups_wide.csv",
    "KneeAngle_FlexExt_ppGRF":    "Knee_Angle/KneeAngle_X_ppGRF_all_groups_wide.csv",
    "KneeAngle_AbdAdd_ppGRF":     "Knee_Angle/KneeAngle_Y_ppGRF_all_groups_wide.csv",
    "KneeAngle_IntExtRot_ppGRF":  "Knee_Angle/KneeAngle_Z_ppGRF_all_groups_wide.csv",
    "KneeMoment_FlexExt_ppGRF":   "Knee_Moment/KneeMoment_X_ppGRF_all_groups_wide.csv",
    "KneeMoment_AbdAdd_ppGRF":    "Knee_Moment/KneeMoment_Y_ppGRF_all_groups_wide.csv",
    "KneeMoment_IntExtRot_ppGRF": "Knee_Moment/KneeMoment_Z_ppGRF_all_groups_wide.csv",
    "PeakBrakingGRF_X_BW":        "GRF/GRF_X_MinBrakingForce_all_groups_wide.csv",
    "StanceTime":                 "StanceTime/StanceTime_all_groups_wide.csv",
    "JumpHeight":                 "JumpHeight/Netjumpheight_all_groups_wide.csv",
}


def main() -> None:
    df = pd.read_csv(C.RESULTS_DIR / "subject_level_outcomes.csv")
    all_ok = True
    print(f"Checking 15 outcomes x 176 cells against archived CSVs in {C.ARCHIVE_LEGACY_DIR.name}:")
    for var, rel_csv in LEGACY_CSVS.items():
        old = pd.read_csv(C.ARCHIVE_LEGACY_DIR / rel_csv)
        old["Sex"] = np.where(old["Group"] == 1, "Male", "Female")
        old["Subject"] = old["Subject"].astype(str).str.extract(r"(\d+)")[0].astype(int)
        old_long = old.melt(id_vars=["Sex", "Subject"], value_vars=C.CONDITIONS, var_name="Condition", value_name="archived")
        merged = old_long.merge(df[["Sex", "Subject", "Condition", var]], on=["Sex", "Subject", "Condition"], how="outer")
        tol = 0.0051 if var.startswith("PeakBraking") else 0.00051
        max_diff = float((merged["archived"] - merged[var]).abs().max())
        passed = bool((max_diff <= tol) and not merged["archived"].isna().any() and not merged[var].isna().any())
        all_ok &= passed
        print(f"  {var:28s} n={len(merged):3d}  max|diff|={max_diff:.5f}  {'OK' if passed else 'FAIL'}")

    if not all_ok:
        sys.exit("Verification failed!")
    print("ALL 15 OUTCOMES VERIFIED!")


if __name__ == "__main__":
    main()

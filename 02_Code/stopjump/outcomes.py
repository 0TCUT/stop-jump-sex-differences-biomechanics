"""Extract subject-level biomechanical and sport performance outcomes at full precision."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C
from .data_loader import load_body_mass, load_static_pelvis_height


def extract_subject_outcomes(averages: dict[str, dict[int, dict]]) -> pd.DataFrame:
    """Build one row per participant x condition (44 x 4 = 176 rows) at full precision."""
    rows: list[dict[str, object]] = []
    for g_key, subj_map in averages.items():
        sex_label, folder, static_xlsx = C.GROUPS[g_key]
        static_h = load_static_pelvis_height(static_xlsx)
        body_mass = load_body_mass(folder)

        for s, rec in subj_map.items():
            for cond in C.CONDITIONS:
                grf_x = np.asarray(rec[("grf", "X", cond)], dtype=float)
                pp_idx = int(np.nanargmin(grf_x))  # peak posterior braking GRF index (0..100)

                row: dict[str, object] = {
                    "Sex": sex_label,
                    "Subject": s,
                    "Condition": cond,
                    "Footstrike": C.FOOTSTRIKE_MAP[cond],
                    "Strategy": C.STRATEGY_MAP[cond],
                    "ppGRF_Sample": pp_idx + 1,
                    "PeakBrakingGRF_X_BW": float(grf_x[pp_idx] / (body_mass[s] * C.GRAVITY)),
                }
                for ax in C.AXES:
                    plane = C.AXIS_PLANE[ax]
                    ang = np.asarray(rec[("knee_angle", ax, cond)], dtype=float)
                    mom = np.asarray(rec[("knee_moment", ax, cond)], dtype=float)
                    row[f"KneeAngle_{plane}_IC"] = float(ang[0])
                    row[f"KneeMoment_{plane}_IC"] = float(mom[0])
                    row[f"KneeAngle_{plane}_ppGRF"] = float(ang[pp_idx])
                    row[f"KneeMoment_{plane}_ppGRF"] = float(mom[pp_idx])

                row["StanceTime"] = float(rec[("stance_time", cond)])
                row["JumpHeight"] = float(rec[("max_height", cond)] - static_h[s])
                rows.append(row)

    return pd.DataFrame(rows)


def to_wide_table(df: pd.DataFrame, outcome_col: str) -> pd.DataFrame:
    """Pivot a single outcome to participant x condition wide table."""
    w = df.pivot_table(index=["Sex", "Subject"], columns="Condition", values=outcome_col, sort=False)
    w = w[C.CONDITIONS].reset_index()
    w.insert(0, "Group", (w["Sex"] == "Male").astype(int))
    return w


def summarize_descriptives(
    df: pd.DataFrame,
    variables: dict[str, str] | None = None,
    decimals: int = 2,
) -> pd.DataFrame:
    """Compute Mean ± SD per Sex x Condition, rounding once from full double precision."""
    target_vars = C.PRIMARY_OUTCOMES if variables is None else variables
    rows: list[dict[str, str]] = []
    for col, label in target_vars.items():
        r: dict[str, str] = {"Variable": label}
        for sex in ("Female", "Male"):
            for cond in C.CONDITIONS:
                vals = df.loc[(df["Sex"] == sex) & (df["Condition"] == cond), col].to_numpy(dtype=float)
                r[f"{sex}_{cond}"] = f"{vals.mean():.{decimals}f} ± {vals.std(ddof=1):.{decimals}f}"
        rows.append(r)
    return pd.DataFrame(rows)

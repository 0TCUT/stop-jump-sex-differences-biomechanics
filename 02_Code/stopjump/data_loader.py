"""Load raw Visual3D CSV exports, demographics, and compute 3-trial ensemble averages."""
from __future__ import annotations

import re
from pathlib import Path
import numpy as np
import pandas as pd

from . import config as C

_SUBJ_RE = re.compile(r"_S(\d+)_")


def parse_trial_column(col_name: str) -> tuple[int | None, str | None]:
    """Parse (subject_number, condition_key) from a Visual3D trial column header."""
    m = _SUBJ_RE.search(col_name)
    if not m:
        return None, None
    subj = int(m.group(1))
    low = col_name.lower()
    if "forefoot" in low:
        foot = "Forefoot"
    elif "rearfoot" in low:
        foot = "Rearfoot"
    else:
        return subj, None

    if "activehip" in low:
        strat = "AHF"
    elif "activeknee" in low:
        strat = "AKF"
    else:
        strat = "N"
    return subj, f"{foot}_{strat}"


def index_trial_columns(df: pd.DataFrame) -> dict[tuple[int, str], list[str]]:
    """Map (subject_number, condition_key) -> ordered list of matching trial column names."""
    mapping: dict[tuple[int, str], list[str]] = {}
    for col in df.columns:
        subj, cond = parse_trial_column(col)
        if subj is not None and cond is not None:
            mapping.setdefault((subj, cond), []).append(col)
    return mapping


def load_static_pelvis_height(xlsx_path: Path) -> dict[int, float]:
    """Load static standing mid-PSIS vertical position (m) keyed by subject number."""
    df = pd.read_excel(xlsx_path)
    subj_nums = df["Subject"].astype(str).str.extract(r"(\d+)")[0].astype(int)
    return dict(zip(subj_nums, df["height"].astype(float)))


def load_body_mass(group_folder: Path) -> dict[int, float]:
    """Load participant body mass (kg) from body_mass_height.xlsx keyed by subject number."""
    df = pd.read_excel(group_folder / "body_mass_height.xlsx", header=None).dropna(how="all")
    subj_nums = df.iloc[:, 0].astype(str).str.extract(r"(\d+)")[0].astype(int)
    return dict(zip(subj_nums, df.iloc[:, 2].astype(float)))


def load_demographics() -> pd.DataFrame:
    """Return de-identified participant characteristics for the 44 analysed athletes."""
    src = pd.read_csv(C.DATA_DIR / "demographics.csv")
    src["Subject"] = src["Subject"].astype(str).str.extract(r"(\d+)")[0].astype(int)
    rows: list[dict[str, object]] = []
    for g_key, (sex_label, _, static_xlsx) in C.GROUPS.items():
        static_h = load_static_pelvis_height(static_xlsx)
        for s in C.SUBJECTS[g_key]:
            rec = src[(src["Sex"] == sex_label) & (src["Subject"] == s)].iloc[0]
            rows.append({
                "Participant": f"{sex_label[0]}{s:02d}",
                "Sex": sex_label,
                "Subject": s,
                "Age_yr": float(rec["Age_yr"]),
                "Height_m": float(rec["Height_m"]),
                "BodyMass_kg": float(rec["BodyMass_kg"]),
                "StaticPelvisHeight_m": float(static_h[s]),
            })
    return pd.DataFrame(rows)


def compute_ensemble_averages(n_trials: int = C.N_TRIALS) -> tuple[dict[str, dict[int, dict]], pd.DataFrame]:
    """Average the first `n_trials` valid trials per participant and condition at full precision."""
    averages: dict[str, dict[int, dict]] = {}
    trial_records: list[dict[str, object]] = []

    for g_key, (sex_label, folder, _) in C.GROUPS.items():
        series_dfs = {
            (var, ax): pd.read_csv(folder / fname)
            for var, ax_map in C.SERIES_EXPORTS.items()
            for ax, fname in ax_map.items()
        }
        scalar_dfs = {var: pd.read_csv(folder / fname) for var, fname in C.SCALAR_EXPORTS.items()}
        series_cols = {k: index_trial_columns(df) for k, df in series_dfs.items()}
        scalar_cols = {k: index_trial_columns(df) for k, df in scalar_dfs.items()}

        averages[g_key] = {}
        for s in C.SUBJECTS[g_key]:
            subj_rec: dict[tuple, float | np.ndarray] = {}
            for cond in C.CONDITIONS:
                for var, df in scalar_dfs.items():
                    cols = scalar_cols[var].get((s, cond), [])
                    if len(cols) < n_trials:
                        raise ValueError(f"{sex_label} S{s:02d} {cond} ({var}): found {len(cols)} < {n_trials} trials")
                    chosen = cols[:n_trials]
                    subj_rec[(var, cond)] = float(df.loc[0, chosen].astype(float).mean(skipna=False))
                    if var == "stance_time":
                        for idx, t_name in enumerate(chosen, 1):
                            trial_records.append({
                                "Sex": sex_label,
                                "Subject": s,
                                "Condition": cond,
                                "Trial_Order": idx,
                                "Trial_Column": t_name,
                            })
                for (var, ax), df in series_dfs.items():
                    cols = series_cols[(var, ax)].get((s, cond), [])
                    if len(cols) < n_trials:
                        raise ValueError(f"{sex_label} S{s:02d} {cond} ({var}_{ax}): found {len(cols)} < {n_trials} trials")
                    subj_rec[(var, ax, cond)] = (
                        df[cols[:n_trials]].astype(float).mean(axis=1, skipna=False).to_numpy(dtype=float)
                    )
            averages[g_key][s] = subj_rec

    return averages, pd.DataFrame(trial_records)


def export_long_curves(averages: dict[str, dict[int, dict]]) -> pd.DataFrame:
    """Flatten all 101-point ensemble-averaged stance waveforms into a tidy DataFrame."""
    rows: list[tuple[str, int, str, str, int, float]] = []
    for g_key, subj_map in averages.items():
        sex_label = C.GROUPS[g_key][0]
        for s, rec in subj_map.items():
            for key, arr in rec.items():
                if len(key) == 3 and isinstance(arr, np.ndarray):
                    var, ax, cond = key
                    for pct, val in enumerate(arr):
                        rows.append((sex_label, s, cond, f"{var}_{ax}", pct, float(val)))
    return pd.DataFrame(rows, columns=["Sex", "Subject", "Condition", "Variable", "Percent_Stance", "Value"])

"""Pure-Python inferential statistics: demographics comparison, Shapiro-Wilk,
Type III 2x2x2 mixed-design ANOVA, and pooled-error simple main effects.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from . import config as C


def _condition_matrix(df: pd.DataFrame, var: str) -> pd.DataFrame:
    w = df.pivot_table(index=["Sex", "Subject"], columns="Condition", values=var, sort=False)
    return w[C.CONDITIONS]


def _oneway_between(y: np.ndarray, sex: np.ndarray) -> tuple[float, float, float, int, float]:
    """Two-group between-subjects Type III ANOVA on vector `y`."""
    g_f, g_m = y[sex == "Female"], y[sex == "Male"]
    n_f, n_m = len(g_f), len(g_m)
    m_f, m_m = float(g_f.mean()), float(g_m.mean())
    sse = float(((g_f - m_f) ** 2).sum() + ((g_m - m_m) ** 2).sum())
    dfe = n_f + n_m - 2
    mse = sse / dfe
    ss_eff = (m_f - m_m) ** 2 / (1.0 / n_f + 1.0 / n_m)
    f_val = ss_eff / mse
    p_val = float(stats.f.sf(f_val, 1, dfe))
    eta_p2 = ss_eff / (ss_eff + sse)
    return f_val, p_val, eta_p2, dfe, mse


def _within_intercept(
    contrast: np.ndarray,
    sex: np.ndarray,
) -> tuple[float, float, float, int, float, np.ndarray, np.ndarray]:
    """Type III unweighted-means intercept test on a 1-df within-subject contrast vector."""
    groups = [contrast[sex == s] for s in ("Female", "Male")]
    n = np.array([len(g) for g in groups], dtype=float)
    means = np.array([float(g.mean()) for g in groups], dtype=float)
    sse = float(sum(((g - g.mean()) ** 2).sum() for g in groups))
    dfe = int(n.sum() - 2)
    mse = sse / dfe
    grand_est = float(means.mean())
    ss_eff = grand_est ** 2 / (0.25 * (1.0 / n[0] + 1.0 / n[1]))
    f_val = ss_eff / mse
    p_val = float(stats.f.sf(f_val, 1, dfe))
    eta_p2 = ss_eff / (ss_eff + sse)
    return f_val, p_val, eta_p2, dfe, mse, means, n


def mixed_anova(df: pd.DataFrame, var: str) -> pd.DataFrame:
    """Three-way Type III mixed ANOVA: Sex (between) x Footstrike (within) x Strategy (within)."""
    mat = _condition_matrix(df, var)
    sex = mat.index.get_level_values("Sex").to_numpy()
    ffn, ffa, rfn, rfa = (mat[c].to_numpy(dtype=float) for c in C.CONDITIONS)

    contrasts = {
        "Footstrike":            0.5 * (ffn + ffa) - 0.5 * (rfn + rfa),
        "Strategy":              0.5 * (ffn + rfn) - 0.5 * (ffa + rfa),
        "Footstrike x Strategy": (ffn - ffa) - (rfn - rfa),
    }

    records: list[tuple[str, int, int, float, float, float]] = []
    f_sex, p_sex, eta_sex, dfe, _ = _oneway_between(0.25 * (ffn + ffa + rfn + rfa), sex)
    records.append(("Sex", 1, dfe, f_sex, p_sex, eta_sex))

    for name, c_vec in contrasts.items():
        f_w, p_w, eta_w, dfe_w, *_ = _within_intercept(c_vec, sex)
        records.append((name, 1, dfe_w, f_w, p_w, eta_w))
        f_int, p_int, eta_int, dfe_int, _ = _oneway_between(c_vec, sex)
        records.append((f"Sex x {name}", 1, dfe_int, f_int, p_int, eta_int))

    order = [
        "Sex x Footstrike x Strategy",
        "Sex x Footstrike",
        "Sex x Strategy",
        "Footstrike x Strategy",
        "Sex",
        "Footstrike",
        "Strategy",
    ]
    out = pd.DataFrame(records, columns=["Effect", "df1", "df2", "F", "p", "partial_eta2"])
    out = out.set_index("Effect").loc[order].reset_index()
    out.insert(0, "Variable", var)
    return out


def simple_effects(df: pd.DataFrame, var: str) -> pd.DataFrame:
    """Pooled-error simple main effects across all two-way interactions."""
    mat = _condition_matrix(df, var)
    sex = mat.index.get_level_values("Sex").to_numpy()
    ffn, ffa, rfn, rfa = (mat[c].to_numpy(dtype=float) for c in C.CONDITIONS)
    rows: list[tuple[str, str, float | None, int, int, float, float]] = []

    within_contrasts = {
        "Footstrike (FF - RF)": 0.5 * (ffn + ffa) - 0.5 * (rfn + rfa),
        "Strategy (Natural - AKF)": 0.5 * (ffn + rfn) - 0.5 * (ffa + rfa),
    }
    for name, c_vec in within_contrasts.items():
        _, _, _, dfe, mse, means, n = _within_intercept(c_vec, sex)
        for idx, s_label in enumerate(("Female", "Male")):
            f_val = float((means[idx] ** 2) * n[idx] / mse)
            rows.append((var, f"{name} within {s_label}", float(means[idx]), 1, dfe, f_val, float(stats.f.sf(f_val, 1, dfe))))

    marginal_levels = {
        "Forefoot": 0.5 * (ffn + ffa),
        "Rearfoot": 0.5 * (rfn + rfa),
        "Natural":  0.5 * (ffn + rfn),
        "AKF":      0.5 * (ffa + rfa),
    }
    for lev, y in marginal_levels.items():
        f_val, p_val, _, dfe, _ = _oneway_between(y, sex)
        diff = float(y[sex == "Female"].mean() - y[sex == "Male"].mean())
        rows.append((var, f"Sex (F - M) at {lev}", diff, 1, dfe, f_val, p_val))

    for lev, c_vec in {"Natural": ffn - rfn, "AKF": ffa - rfa}.items():
        f_val, p_val, _, dfe, _, means, _ = _within_intercept(c_vec, sex)
        rows.append((var, f"Footstrike (FF - RF) at {lev}", float(means.mean()), 1, dfe, f_val, p_val))

    for lev, c_vec in {"Forefoot": ffn - ffa, "Rearfoot": rfn - rfa}.items():
        f_val, p_val, _, dfe, _, means, _ = _within_intercept(c_vec, sex)
        rows.append((var, f"Strategy (Natural - AKF) at {lev}", float(means.mean()), 1, dfe, f_val, p_val))

    return pd.DataFrame(rows, columns=["Variable", "Comparison", "Mean_difference", "df1", "df2", "F", "p"])


def normality(df: pd.DataFrame, var: str) -> pd.DataFrame:
    """Shapiro-Wilk normality assessment per Sex x Condition cell."""
    rows: list[tuple[str, str, str, int, float, float]] = []
    for sex in ("Female", "Male"):
        for cond in C.CONDITIONS:
            vals = df.loc[(df["Sex"] == sex) & (df["Condition"] == cond), var].to_numpy(dtype=float)
            w_stat, p_val = stats.shapiro(vals)
            rows.append((var, sex, cond, len(vals), float(w_stat), float(p_val)))
    return pd.DataFrame(rows, columns=["Variable", "Sex", "Condition", "n", "W", "p"])


def demographic_comparison(demo: pd.DataFrame) -> pd.DataFrame:
    """Compare baseline participant characteristics between Female and Male groups."""
    rows: list[dict[str, object]] = []
    for col in ("Age_yr", "Height_m", "BodyMass_kg"):
        f_vals = demo.loc[demo["Sex"] == "Female", col].to_numpy(dtype=float)
        m_vals = demo.loc[demo["Sex"] == "Male", col].to_numpy(dtype=float)
        t_stud = stats.ttest_ind(f_vals, m_vals, equal_var=True)
        t_welch = stats.ttest_ind(f_vals, m_vals, equal_var=False)
        pooled_sd = np.sqrt(
            ((len(f_vals) - 1) * f_vals.var(ddof=1) + (len(m_vals) - 1) * m_vals.var(ddof=1))
            / (len(f_vals) + len(m_vals) - 2)
        )
        rows.append({
            "Characteristic": col,
            "Female_Mean_SD": f"{f_vals.mean():.2f} ± {f_vals.std(ddof=1):.2f}",
            "Male_Mean_SD": f"{m_vals.mean():.2f} ± {m_vals.std(ddof=1):.2f}",
            "t_student": float(t_stud.statistic),
            "df": len(f_vals) + len(m_vals) - 2,
            "p_student": float(t_stud.pvalue),
            "p_welch": float(t_welch.pvalue),
            "cohens_d": float((f_vals.mean() - m_vals.mean()) / pooled_sd),
        })
    return pd.DataFrame(rows)

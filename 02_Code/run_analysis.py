"""Pure-Python analysis pipeline entrypoint.

Usage:
    cd 02_Code
    .venv/bin/python run_analysis.py
"""
from __future__ import annotations

import shutil
import pandas as pd

from stopjump import config as C
from stopjump.data_loader import compute_ensemble_averages, export_long_curves, load_demographics
from stopjump.figure2_setup_3d import generate_figure_2_setup
from stopjump.latex_macros import format_latex_rows, write_all_latex
from stopjump.outcomes import extract_subject_outcomes, summarize_descriptives, to_wide_table
from stopjump.plotting import pdf_to_lzw_tiff, save_ic_profile_figure
from stopjump.statistics import demographic_comparison, mixed_anova, normality, simple_effects
from stopjump.supplementary import build_supplementary_package


def main() -> None:
    res_dir = C.RESULTS_DIR
    (res_dir / "wide_tables").mkdir(parents=True, exist_ok=True)
    C.FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load raw Visual3D exports -> 3-trial ensemble averages & participant demographics
    averages, trial_log = compute_ensemble_averages()
    demo = load_demographics()
    trial_log.to_csv(res_dir / "trials_included.csv", index=False)
    export_long_curves(averages).to_csv(res_dir / "stance_waveforms_101pt.csv.gz", index=False)

    # 2. Extract full-precision subject-level outcomes (44 participants x 4 conditions = 176 rows)
    df = extract_subject_outcomes(averages)
    df.to_csv(res_dir / "subject_level_outcomes.csv", index=False)
    outcome_cols = [c for c in df.columns if c not in ("Sex", "Subject", "Condition", "Footstrike", "Strategy", "ppGRF_Sample")]
    for col in outcome_cols:
        to_wide_table(df, col).to_csv(res_dir / "wide_tables" / C.WIDE_TABLE_FILENAMES[col], index=False)

    # 3. Single-rounding descriptive tables
    desc_primary = summarize_descriptives(df)
    desc_primary.to_csv(res_dir / "descriptives_primary_ic.csv", index=False)
    (res_dir / "descriptives_primary_ic_latex.txt").write_text(format_latex_rows(desc_primary) + "\n")

    secondary_vars = {c: c for c in outcome_cols if c.endswith("ppGRF") or c.startswith("PeakBraking")}
    summarize_descriptives(df, secondary_vars).to_csv(res_dir / "descriptives_secondary_ppgrf.csv", index=False)

    # 4. Full-precision inferential statistics (demographics, normality, 2x2x2 mixed ANOVA, simple effects)
    demo_stats = demographic_comparison(demo)
    anova_df = pd.concat([mixed_anova(df, v) for v in C.PRIMARY_OUTCOMES], ignore_index=True)
    simple_df = pd.concat([simple_effects(df, v) for v in C.PRIMARY_OUTCOMES], ignore_index=True)
    norm_df = pd.concat([normality(df, v) for v in C.PRIMARY_OUTCOMES], ignore_index=True)

    demo_stats.to_csv(res_dir / "demographics_comparison.csv", index=False)
    anova_df.to_csv(res_dir / "anova_mixed_2x2x2.csv", index=False)
    simple_df.to_csv(res_dir / "anova_simple_effects.csv", index=False)
    norm_df.to_csv(res_dir / "normality_shapiro_wilk.csv", index=False)

    # 5. Publication figures: unify all 5 figures to editable vector .pdf + 300-DPI LZW RGB .tif
    fig2_stem = res_dir / "Figure_2_Experimental_Setup"
    generate_figure_2_setup(fig2_stem)
    for ext in (".pdf", ".tif"):
        shutil.copy2(fig2_stem.with_suffix(ext), C.FIGURES_DIR / f"Figure_2_Experimental_Setup{ext}")

    for domain, fig_name in [
        ("KneeAngle", "Figure_4_Knee_Angles_IC"),
        ("KneeMoment", "Figure_5_Knee_Moments_IC"),
    ]:
        stem = res_dir / fig_name
        save_ic_profile_figure(df, domain, stem)
        for ext in (".pdf", ".tif"):
            shutil.copy2(stem.with_suffix(ext), C.FIGURES_DIR / f"{fig_name}{ext}")

    for pdf_fig in sorted(C.FIGURES_DIR.glob("Figure_*.pdf")):
        tif_fig = pdf_fig.with_suffix(".tif")
        if not tif_fig.exists() or tif_fig.stat().st_mtime < pdf_fig.stat().st_mtime:
            pdf_to_lzw_tiff(pdf_fig, tif_fig)

    # 6. Journal-neutral de-identified supplementary data package
    demo_summary = build_supplementary_package(df, demo)

    # 7. Auto-generated LaTeX macros & table rows for the manuscript
    write_all_latex(df, demo, anova_df, simple_df)

    print(desc_primary.to_string(index=False))
    print(demo_summary.to_string(index=False))
    print(f"All Python outputs written to {res_dir}")


if __name__ == "__main__":
    main()

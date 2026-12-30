# Open Data, Analysis Code & 3D Scene Project: Sex Differences in Knee Biomechanics and Performance across Footstrike Patterns and Landing Strategies during Stop-Jump Tasks

Public open-science repository providing the **de-identified experimental dataset**, **100% pure-Python statistical & figure pipeline**, and **Blender 4.5 3D biomechanics laboratory project files** accompanying:

> **Sex Differences in Knee Biomechanics and Performance across Footstrike Patterns and Landing Strategies during Stop-Jump Tasks**  
> Tianchen Huang, Lizhi Mao, Rongmei Wu, Mianfang Ruan, and Daisuke Takeshita

---

## Repository Contents

```text
├── 01_Data/                                        # De-identified raw experimental inputs
│   ├── demographics.csv                            #   Participant characteristics (N = 44: 23F, 21M)
│   ├── static_pelvis_height_{female,male}.xlsx     #   3-s static standing bilateral mid-PSIS heights (m)
│   └── visual3d_{female,male}/                     #   Trial-level Visual3D stance exports (0–100%, 101 pts)
│       ├── body_mass_height.xlsx
│       ├── grf_{x,y,z}.csv
│       ├── knee_angle_{x,y,z}.csv
│       ├── knee_moment_{x,y,z}.csv
│       ├── stance_time.csv
│       └── pelvis_max_height_z.csv
├── 02_Code/                                        # Reproducible 100% pure-Python analysis & plotting pipeline
│   ├── requirements.txt                            #   Python dependencies (NumPy, pandas, SciPy, Matplotlib, Pillow)
│   ├── run_analysis.py                             #   Main pipeline entrypoint (full floating-point precision)
│   └── stopjump/
│       ├── config.py                               #   Paths, factor definitions & variable metadata
│       ├── data_loader.py                          #   Visual3D CSV parser & 3-trial ensemble averaging
│       ├── outcomes.py                             #   Initial-contact (IC) outcomes, stance time & jump height
│       ├── statistics.py                           #   2 × 2 × 2 Type III mixed-design ANOVA, simple effects & Shapiro–Wilk
│       ├── plotting.py                             #   Figures 4–5 vector PDF + 300-DPI LZW RGB TIFF generator
│       ├── figure2_setup_3d.py                     #   Figure 2 vector scientific callout compositor over 3D render
│       ├── blender_figure2_scene.py                #   Standalone Blender 4.x 3D scene renderer & landmark exporter
│       ├── latex_macros.py                         #   Single-rounding LaTeX table & statistical macro generator
│       └── supplementary.py                        #   De-identified supplementary data packager
├── 04_Figures_Source/                              # Editable 3D Blender engineering files for Figure 2
│   ├── Figure_2_Experimental_Setup_3D.blend        #   Blender 4.5 3D motion capture arena & 4-phase stop-jump scene
│   ├── Figure_2_Experimental_Setup_3D_Base.tif     #   3450 × 2400 px (300 DPI) LZW RGB shadow-free 3D render
│   └── Figure_2_Landmarks_2D.json                  #   Exact 3D-to-2D camera-projected coordinates for vector callouts
└── 05_Output/
    ├── Figures/
    │   ├── PDF/Figure_1..5_*.pdf                   #   Editable vector publication figures (Type 42 TrueType fonts)
    │   └── TIF/Figure_1..5_*.tif                   #   300-DPI 24-bit RGB LZW-compressed publication TIFFs
    └── Supplementary_Data/                         #   Ready-to-use de-identified datasets
        ├── README.txt                              #   Variable dictionary & trial naming convention
        ├── Subject_Level_Data.xlsx                 #   Multi-sheet workbook (176 participant × condition rows)
        ├── Subject_Level_Data.csv                  #   Flat CSV of analysed subject-level outcomes
        └── Trial_Level_Visual3D_Exports.zip        #   Complete trial-level Visual3D time-series exports
```

---

## Quick Reproduction

### 1. Run Statistical Analysis, Figures & Supplementary Data Package (Python)

```bash
cd 02_Code
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python run_analysis.py
```

All statistical tables (`anova_mixed_2x2x2.csv`, `anova_simple_effects.csv`, `normality_shapiro_wilk.csv`, `descriptives_primary_ic.csv`), publication figures (`Figure_2..5`), and supplementary workbooks are deterministically regenerated at full floating-point precision with single-step rounding at final reporting.

### 2. Optional: Re-render the 3D Biomechanics Laboratory Scene from Blender 4.5

`Figure_2_Experimental_Setup_3D.blend` models the 13 ceiling-mounted NOKOV Mars 4H infrared cameras (`C1–C13`, 240 Hz), overhead double-rail metal truss with four corner columns, flush-embedded Kistler 9287CA force platform (`900 × 600 mm`, 1,200 Hz), bottom-left force-platform global coordinate system (`O(0,0,0)`, `±X/±Y/±Z`), 40 retroreflective markers with thin curved 4-marker rigid thigh/shank clusters, and the 4-phase stop-jump trajectory (`Start → Approach Run → Two-Foot Stop Landing → Maximal Vertical Jump Apex`).

To re-render `Figure_2_Experimental_Setup_3D_Base.tif` and `Figure_2_Landmarks_2D.json` directly from Blender 4.x:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b \
    04_Figures_Source/Figure_2_Experimental_Setup_3D.blend \
    -P 02_Code/stopjump/blender_figure2_scene.py
```

---

## Ethics & De-Identification

All experimental procedures conformed to the Declaration of Helsinki and were approved by the Ethics Committee of the University of Tokyo (Approval No. 981-3). All datasets in this repository have been strictly de-identified (coded `F01..F25` / `M01..M25` and `S01..S25` with zero personally identifying information).

## License

- **Source Code (`02_Code/`)**: MIT License (see `LICENSE`).
- **De-identified Dataset & 3D Scene Assets (`01_Data/`, `04_Figures_Source/`, `05_Output/`)**: Creative Commons Attribution 4.0 International (CC BY 4.0).

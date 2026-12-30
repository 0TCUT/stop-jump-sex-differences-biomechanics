# Female_Male

**Sex Differences in Knee Biomechanics and Performance across Footstrike Patterns and Landing Strategies during Stop-Jump Tasks**

## 一键构建全流程

```sh
cd Female_Male
02_Code/.venv/bin/python build.py                 # 数据分析 → 动态统计宏 → 英文投稿包 + Review 中英对照稿
02_Code/.venv/bin/python build.py --no-analysis   # 仅改了文字时快速编译全部 PDF/Word/Overleaf 包
02_Code/.venv/bin/python build.py --bilingual     # 仅快速刷新 05_Output/Review/Manuscript_EN-ZH.{pdf,docx}
```

全部产出集中于 `05_Output/`（编译中间缓存统一隐藏在 `.build/`，保持源码目录洁净）：
- **英文通用主稿与投稿包**（自动断言校验**零中文字符残留**）：
  - `05_Output/PDF/Manuscript.pdf`
  - `05_Output/Word/Manuscript.docx`（`Times New Roman`、标准学术三线表、连续行号）
  - `05_Output/Figures/PDF/Figure_1..5_*.pdf` 与 `05_Output/Figures/TIF/Figure_1..5_*.tif`（全部插图统一提供可编辑矢量 PDF 与 300 DPI LZW 无损压缩 RGB TIFF 两种投稿格式）
  - `05_Output/LaTeX_Source/Overleaf_Source.zip`（剥离全部中文的纯英文独立可编译源码包）
  - `05_Output/Supplementary_Data/`（严格去标识化的受试者级与试次级补充数据包）
- **双语审阅包**（仅供作者检查，不随稿提交）：
  - `05_Output/Review/Manuscript_EN-ZH.pdf`
  - `05_Output/Review/Manuscript_EN-ZH.docx`
  - 正文每一段英文下方均在 `03_Manuscript/content/*.tex` 中以 `\cn{...}` / `\cncap{...}` 保存同步中文译文（深青蓝 `#28546A` + 宋体 `Songti SC`），且中英文**共用同一套动态统计宏**（`03_Manuscript/generated/macros_*.tex`）。

## 目录与文件命名规范

- **`01_Data/` & `02_Code/`**：所有数据文件、Python 模块与统计汇总表统一采用全小写语义化 `snake_case`。
- **`03_Manuscript/content/` & `generated/`**：正文按阅读顺序唯一编号 `01`–`10`；生成文件明确区分 `macros_*.tex` 与 `table_1..3_*.tex`。
- **`figures/` & `05_Output/`**：图表与交付物统一采用 `Title_Case_With_Underscores` 并附带语义名称（如 `Figure_4_Knee_Angles_IC.pdf`）。

```text
Female_Male/
├── 00_README.md                                    # 项目总览与构建说明
├── build.py                                        # 一键总控构建与零中文/禁手抄数字审计脚本
├── 01_Data/                                        # 只读去标识化原始输入数据（统一 snake_case）
│   ├── demographics.csv
│   ├── static_pelvis_height_female.xlsx / static_pelvis_height_male.xlsx
│   └── visual3d_female/ & visual3d_male/
│       ├── body_mass_height.xlsx
│       ├── grf_{x,y,z}.csv
│       ├── knee_angle_{x,y,z}.csv
│       ├── knee_moment_{x,y,z}.csv
│       ├── stance_time.csv
│       └── pelvis_max_height_z.csv
├── 02_Code/                                        # 100% 纯 Python 数据分析与统计作图管线
│   ├── 00_README.md  requirements.txt  .venv/
│   ├── run_analysis.py                             #   分析主入口（全精度计算 → 单次舍入输出）
│   ├── verify_archive.py                           #   与 99_Archive 历史结果逐项一致性校验脚本
│   ├── outputs/                                    #   统一 snake_case 的统计表 + Figure_2,4,5
│   └── stopjump/                                   #   config / data_loader / outcomes / statistics / plotting / figure2_setup_3d / blender_figure2_scene / latex_macros / supplementary
├── 03_Manuscript/                                  # 单一事实源 LaTeX 稿件（模板解耦）
│   ├── content/                                    #   ★ 按阅读顺序唯一编号 01–10（含同步 \cn{} 译文）
│   │   ├── 01_preamble.tex                         #     公共宏包与动态结果宏加载
│   │   ├── 02_metadata.tex                         #     中英文标题定义
│   │   ├── 03_authors.tex                          #     作者、单位与通讯作者
│   │   ├── 04_abstract.tex                         #     摘要
│   │   ├── 05_introduction.tex                     #     引言
│   │   ├── 06_methods.tex                          #     方法（引用 Figure 1–3）
│   │   ├── 07_results.tex                          #     结果（引用 Table 1–3 与 Figure 4–5）
│   │   ├── 08_discussion.tex                       #     讨论
│   │   ├── 09_conclusions.tex                      #     结论
│   │   └── 10_declarations.tex                     #     伦理声明、利益冲突、数据可用性与致谢
│   ├── generated/                                  #   Python 自动生成的宏与表格数据行（严禁手改）
│   │   ├── macros_demographics.tex
│   │   ├── macros_statistics.tex
│   │   ├── table_1_knee_angles.tex
│   │   ├── table_2_knee_moments.tex
│   │   └── table_3_performance.tex
│   ├── figures/                                    #   统一提供 .pdf（矢量）与 .tif（300 DPI LZW RGB）两种格式
│   │   ├── Figure_1_Marker_Placement.{pdf,tif}
│   │   ├── Figure_2_Experimental_Setup.{pdf,tif}
│   │   ├── Figure_3_Landing_Conditions.{pdf,tif}
│   │   ├── Figure_4_Knee_Angles_IC.{pdf,tif}
│   │   └── Figure_5_Knee_Moments_IC.{pdf,tif}
│   ├── manuscript_en.tex                           #   通用英文主外壳（-> 05_Output/PDF/Manuscript.pdf）
│   ├── manuscript_review_en_zh.tex                 #   中英双语审阅外壳（-> 05_Output/Review/Manuscript_EN-ZH.pdf）
│   ├── templates/peerj/                            #   备选目标期刊模板外壳存档（manuscript_peerj.tex, wlpeerj.cls）
│   ├── tools/                                      #   纯 Python Word 导出工具（export_docx.py, manuscript_docx.tex）
│   └── references.bib  .latexmkrc
├── 04_Figures_Source/                              # 示意图与 Blender 三维实验室工程源文件
│   ├── Figure_2_Experimental_Setup_3D.blend        #   Blender 4.5 运动生物力学实验室三维工程文件
│   ├── Figure_2_Experimental_Setup_3D_Base.tif     #   Blender 300 DPI LZW RGB 无阴影三维底图
│   ├── Figure_2_Landmarks_2D.json                  #   三维场景关键标志点精确二维相机投影坐标
│   └── Figure_1_to_3_Schematics.pptx
├── 05_Output/                                      # 全部最终交付物
│   ├── PDF/Manuscript.pdf
│   ├── Word/Manuscript.docx
│   ├── Figures/{PDF/*.pdf, TIF/*.tif}
│   ├── Review/Manuscript_EN-ZH.{pdf,docx}
│   ├── LaTeX_Source/Overleaf_Source.zip
│   └── Supplementary_Data/{README.txt, Subject_Level_Data.xlsx, Subject_Level_Data.csv, Trial_Level_Visual3D_Exports.zip}
├── 06_References/                                  # 前序研究参考稿（prior_male_stopjump_study.tex）
└── 99_Archive/                                     # 只读历史归档（含原始导出文件名备份、旧代码与旧稿）
```

## 在正文中引用统计结果（中英文共享动态宏）

严禁在英文或 `\cn{}` 中文译文中手抄数字，直接调用 `03_Manuscript/generated/macros_statistics.tex` 中的宏（**变量代码 + 效应代码**）：

| 变量代码 | 含义 | | 效应代码 | 含义 |
|---|---|---|---|---|
| `KAFlex` `KAAbd` `KARot` | 膝角：屈伸 / 内收外展 / 内外旋 | | `SexFootStrat` | 三因素交互 |
| `KMFlex` `KMAbd` `KMRot` | 膝力矩：屈伸 / 内收外展 / 内外旋 | | `SexFoot` `SexStrat` `FootStrat` | 二因素交互 |
| `ST` | 支撑时间 | | `Sex` `Foot` `Strat` | 主效应 |
| `JH` | 跳跃高度 | | `FootInF` `FootInM` `StratInF` `StratInM` | 性别内简单主效应 |
| | | | `SexAtFF` `SexAtRF` `SexAtNat` `SexAtAKF` | 条件内的性别简单主效应 |

- `\KAFlexSexFoot{}` → `$F(1, 42) = 10.262$, $p = 0.003$, $\eta_p^2 = 0.196$`
- 在宏名后加 `P` 仅输出 $p$ 值：`\KAFlexSexFootP{}` → `$p = 0.003$`

## 选定目标期刊后如何切换版式

1. 复制 `03_Manuscript/manuscript_en.tex` 为 `03_Manuscript/manuscript_<journal>.tex`（若投 PeerJ，可将 `03_Manuscript/templates/peerj/` 下的文件复制到 `03_Manuscript/`）。
2. 仅调整薄外壳中的 `\documentclass`、标题作者块和参考文献样式。
3. 在 `build.py` 的 `EN_WRAPPERS` 字典中登记 `"manuscript_<journal>": "Manuscript_<journal>.pdf"` 并运行 `02_Code/.venv/bin/python build.py --no-analysis` 即可。

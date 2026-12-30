# 02_Code — 全 Python 数据分析与统计作图管线

本目录为 100% 纯 Python 实现的数据读取、全精度统计检验、科研作图、补充数据打包与 LaTeX 动态结果宏生成流程（历史 MATLAB/SPSS 代码与原始 Visual3D 导出文件名备份已只读归档至 `../99_Archive/01_legacy_matlab_spss/`）。

## 运行方式

```sh
cd 02_Code
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # 首次初始化虚拟环境
.venv/bin/python run_analysis.py                                     # 运行完整分析流程
.venv/bin/python verify_archive.py                                   # 与归档历史输出进行数值一致性校验
```

## 目录与模块结构（统一规范 `snake_case`）

```text
02_Code/
├── 00_README.md                # 本说明文件
├── run_analysis.py             # 主入口：读取 01_Data -> 统计/作图 -> 补充包 -> LaTeX 宏
├── verify_archive.py           # 审计脚本：与 99_Archive/01_legacy_matlab_spss 历史结果逐项核对
├── requirements.txt            # 纯 Python 依赖（numpy, pandas, scipy, matplotlib, openpyxl, python-docx, pypdf）
├── outputs/                    # 自动生成的统计汇总表与图像（全部统一 snake_case + 标准图名）
│   ├── trials_included.csv
│   ├── stance_waveforms_101pt.csv.gz
│   ├── subject_level_outcomes.csv
│   ├── demographics_comparison.csv
│   ├── normality_shapiro_wilk.csv
│   ├── anova_mixed_2x2x2.csv
│   ├── anova_simple_effects.csv
│   ├── descriptives_primary_ic.csv / descriptives_primary_ic_latex.txt
│   ├── descriptives_secondary_ppgrf.csv
│   ├── Figure_2_Experimental_Setup.{pdf,tif} / Figure_4_Knee_Angles_IC.{pdf,tif} / Figure_5_Knee_Moments_IC.{pdf,tif}
│   └── wide_tables/*.csv       #   15 项结局宽表（如 knee_angle_flex_ext_ic.csv、jump_height.csv）
└── stopjump/                   # 核心 Python 分析包
    ├── config.py               # 路径、受试者名单（女 23 / 男 21）、条件与文件映射
    ├── data_loader.py          # 解析 01_Data/visual3d_* 导出列、筛选前 3 次有效试次并计算全精度集合均值
    ├── outcomes.py             # 提取 IC 时刻角度/力矩、ppGRF 时刻指标、支撑时间与净跳跃高度，单次舍入描述统计
    ├── statistics.py           # 人口学组间比较、Shapiro–Wilk 正态性检验、Type III 2x2x2 混合方差分析与简单主效应
    ├── figure2_setup_3d.py     # 纯 Python 三维透视投影绘制 Figure_2_Experimental_Setup 3D 线框图
    ├── plotting.py             # 绘制并导出 Figure_4_Knee_Angles_IC / Figure_5_Knee_Moments_IC
    ├── latex_macros.py         # 自动生成 03_Manuscript/generated/{macros_*.tex, table_1..3_*.tex}
    └── supplementary.py        # 生成期刊中立的 05_Output/Supplementary_Data/ 去标识化补充数据包
```

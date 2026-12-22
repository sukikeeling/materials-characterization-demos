# Materials Characterization Demos: XRD Simulation + SEM Defect Detection

材料表征小工具：pymatgen 模拟 XRD 图谱 + scikit-image SEM 缺陷检测。
By a 2027 materials-engineering undergraduate (metallic materials),
built for failure-analysis / R&D-quality workflows.

![XRD](assets/xrd_pattern.png)
![SEM defects](assets/sem_defects.png)

## What it does / 做什么

1. **XRD simulation (`src/xrd_demo.py`)** — builds LiCoO2 (layered
   cathode, R-3m) and diamond Si structures with pymatgen, computes
   powder XRD patterns (Cu K-alpha) with `XRDCalculator`, annotates
   (hkl) peaks, exports a peak table (`assets/xrd_peaks.csv`:
   2-theta, relative intensity, hkl, d-spacing).
   用 pymatgen 建 LiCoO2 与 Si 结构，模拟粉末 XRD 并标注晶面指数，
   导出峰表，可与实测图谱对照标定物相。
2. **SEM defect detection (`src/sem_defect_demo.py`)** — classical
   pipeline on an SEM-like image: Gaussian denoise, Otsu threshold,
   morphology cleanup, connected-component labeling, per-defect
   statistics (area, equivalent diameter, eccentricity) and overall
   porosity. Replace the synthetic image with a real micrograph to
   quantify pores/cracks.
   对 SEM 图像做去噪、Otsu 分割、连通域标注，统计孔洞/裂纹数量、
   等效直径与孔隙率，可换真实显微照片直接跑。

## Quick start / 快速开始

```bash
pip install -r requirements.txt
python src/xrd_demo.py          # -> assets/xrd_pattern.png, xrd_peaks.csv
python src/sem_defect_demo.py   # -> assets/sem_defects.png, sem_defect_stats.csv
```

## Why / 背景

Coursework in materials characterization (92.5), nondestructive
testing (90.4) and computational materials science (95.2) turned
into runnable code: phase ID from simulated XRD, and quantitative
defect statistics instead of eyeballing micrographs — the two
recurring tasks in battery failure analysis and incoming-quality
inspection.
把材料表征、无损检测、计算材料学课程变成可运行代码：模拟 XRD
标定物相，定量统计 SEM 缺陷，对应电芯失效分析与来料质检场景。

## License

MIT

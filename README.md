# 💉 Auto-Injector Activation Force — Test Method Validation (TMV) & Gage R&R

End-to-end **Measurement System Analysis (MSA)** and **Test Method Validation (TMV)** study for auto-injector activation force testing (`15.0–25.0 N`), implementing a balanced **10 Parts × 3 Operators × 3 Trials** Crossed ANOVA Gage R&R in both **Python** and **Minitab** per FDA 21 CFR 820.72, ISO 13485 §7.6, and AIAG MSA 4th Edition.

## Key Differentiators

| Feature | Basic Gage R&R Examples | This Project |
| :--- | :--- | :--- |
| **Statistical Engine** | Range/Xbar-R shortcut or opaque GUI only | Exact Two-Way Crossed ANOVA (6σ StudyVar) matching Minitab variance components |
| **Experimental Design** | Sequential unrandomized data | Blind randomized 90-run execution order (`Run_Order` 1–90) |
| **Visual Diagnostics** | Single summary table | Publication-grade 6-panel Gage R&R dashboard + Process Capability ($C_p/C_{pk}$) & Q-Q plot |
| **QMS Documentation** | Code only | Includes reusable 1-page TMV Report Template + completed DV-ready validation report |
| **Reproducibility** | Manual spreadsheet steps | One-command Python pipeline (`run_tmv_gage_rr.py`) + exact Minitab menu workflow |

## Results

### Crossed ANOVA Gage R&R Summary (`n = 90` runs, Spec `15.0–25.0 N`, Tolerance `10.0 N`)

| Source of Variation | VarComp | `%Contribution` | StdDev (`SD`) | StudyVar (`6×SD`) | `%StudyVar` | `%Tolerance` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Total Gage R&R** | `0.00692` | `0.63%` | `0.0832` | `0.4991` | **`7.93%`** | **`4.99%`** |
| Repeatability (Equipment) | `0.00537` | `0.49%` | `0.0733` | `0.4397` | `6.99%` | `4.40%` |
| Reproducibility (Op + Op×Part) | `0.00155` | `0.14%` | `0.0394` | `0.2361` | `3.75%` | `2.36%` |
| &nbsp;&nbsp;Operator | `0.00135` | `0.12%` | `0.0367` | `0.2201` | `3.50%` | `2.20%` |
| &nbsp;&nbsp;Operator × Part | `0.00020` | `0.02%` | `0.0142` | `0.0853` | `1.36%` | `0.85%` |
| **Part-to-Part** | `1.09280` | `99.37%` | `1.0454` | `6.2722` | `99.68%` | `62.72%` |
| **Total Variation** | `1.09972` | `100.00%` | `1.0487` | `6.2921` | `100.00%` | `62.92%` |

**MSA Disposition: PASS (`< 10%` StudyVar and `%Tolerance`)** — `ndc = 17` (target `≥ 5`), Operator × Part interaction $p = 0.363$ (non-significant), overall mean `20.170 N`, `Cp = 1.67`, `Cpk = 1.61`.

### 6-Panel Crossed ANOVA Gage R&R Diagnostic Dashboard

![Auto-Injector Crossed ANOVA Gage R&R 6-Panel Dashboard](results/01_gage_rr_six_panel.png)

### Process Capability (`Cp` / `Cpk`) & Normality Diagnostic

![Auto-Injector Process Capability and Normality Plot](results/02_process_capability_cpk.png)

## Regulatory & Standards Mapping

| Standard / Guidance | Clause / Section | How Applied in This Study |
| :--- | :--- | :--- |
| **FDA 21 CFR 820.72** | Inspection, Measuring & Test Equipment | Confirms measurement system suitability before Design Verification (DV) |
| **ISO 13485:2016** | §7.6 Control of Monitoring & Measuring Equipment | Documents test method repeatability, reproducibility, and approval disposition |
| **AIAG MSA 4th Ed.** | Crossed ANOVA Gage R&R | Enforces `< 10%` Pass / `10–30%` Marginal / `> 30%` Fail thresholds and `ndc ≥ 5` |
| **ISO 11608-1** | Needle-Based Injection Systems | Defines realistic activation force specification window (`15.0–25.0 N`) |

## Project Structure

```text
medtech-tmv-gage-rr/
├── .gitignore                        # Python, IDE, and Minitab scratch exclusions
├── README.md                         # Project overview, ANOVA results, and embedded plots
├── requirements.txt                  # Python dependencies (numpy, pandas, scipy, matplotlib)
├── auto_injector_tmv_gage_rr.csv     # Simulated 10x3x3 randomized dataset (90 runs)
├── run_tmv_gage_rr.py                # Crossed ANOVA Gage R&R, Cp/Cpk, and plot generator
├── tmv_gage_rr_report_template.md    # Reusable 1-page fillable TMV report template
├── tmv_gage_rr_report_completed.md   # Completed TMV report populated with verified outputs
└── results/
    ├── 01_gage_rr_six_panel.png      # Minitab-style 6-panel Gage R&R diagnostic chart
    └── 02_process_capability_cpk.png # Distribution vs. LSL/USL and Normal Q-Q plot
```

## Quick Start

### Run in Python
```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run Crossed ANOVA Gage R&R + regenerate plots in results/ (~2 seconds)
python3 run_tmv_gage_rr.py
```

### Reproduce in Minitab
1. Open `auto_injector_tmv_gage_rr.csv` in Minitab.
2. Navigate to **Stat → Quality Tools → Gage Study → Gage R&R Study (Crossed)**.
3. Set **Part numbers** = `Part_ID`, **Operators** = `Operator`, **Measurement data** = `Activation_Force_N`, Method = **ANOVA**.
4. Under **Options**, enter **Process tolerance** = `10` (with Study Variation = `6`).

## Validation Protocol
- **Sample Design:** 10 parts (`AI-01` to `AI-10`) spanning natural process spread, measured by 3 operators (`Op_A`, `Op_B`, `Op_C`) across 3 blind randomized trials each (`90` total runs).
- **Control Limits:** Subgroup size $r = 3$ uses AIAG constants $D_4 = 2.574$ (`R-chart`) and $A_2 = 1.023$ (`Xbar-chart`).
- **Variance Clamping:** Negative ANOVA variance component estimates are clamped to `0.0` per standard Minitab/AIAG practice.

## Limitations & Known Issues
- **Simulated Data:** Measurements are synthetically generated (`seed = 2027`) to mirror realistic auto-injector bench testing rather than live production lots.
- **Pooled Normality Check:** Running Shapiro-Wilk across all `90` repeated measurements (`p = 0.029`) reflects slight clustering around the 10 discrete part means; formal production capability ($C_{pk}$) should be assessed on independent lot samples (`n ≥ 30–59` per 95/95 reliability).
- **Non-Destructive Assumption:** Crossed Gage R&R assumes each auto-injector unit can be reset/re-tested across 9 trials; destructive activation tests require a **Nested Gage R&R** or surrogate fixture design.

## Future Improvements
- [ ] Add a **Nested Gage R&R** module for destructive medical device testing (e.g., seal peel strength, needle pull force).
- [ ] Add a $2^3$ **Design of Experiments (DoE)** fixture sensitivity analysis script.
- [ ] Export a 1-page PDF validation report automatically alongside the PNG charts.

## Tech Stack
Python · NumPy · Pandas · SciPy · Matplotlib · Minitab (Crossed ANOVA MSA)

## References
1. FDA 21 CFR Part 820 — Quality System Regulation (§820.72 Inspection, Measuring, and Test Equipment).
2. ISO 13485:2016 — Medical Devices: Quality Management Systems (§7.6).
3. AIAG — *Measurement Systems Analysis (MSA) Reference Manual*, 4th Edition.
4. ISO 11608-1 — Needle-Based Injection Systems for Medical Use: Requirements and Test Methods.

## ⚠ Disclaimer
This repository uses simulated bench-test data for educational, portfolio, and methodology demonstration purposes only. It does not represent validated clinical, regulatory, or commercial medical device data.

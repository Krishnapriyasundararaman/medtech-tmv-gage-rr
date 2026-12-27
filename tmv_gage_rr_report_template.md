# Test Method Validation (TMV) — Gage R&R Summary Report Template

**Document ID:** `[TMV-RPT-001]` | **Date:** `[YYYY-MM-DD]` | **Author:** `[Your Name]`  
**Device / Test Method:** Auto-Injector Activation Force (`Activation_Force_N`) | **Fixture / Gage ID:** `[Instron / Force Gage ID]`  
**Specification:** `15.0 – 25.0 N` (Tolerance = `10.0 N`) | **Study Design:** Crossed ANOVA (`10 Parts × 3 Operators × 3 Trials = 90 Runs`, randomized blind order)

## 1. Purpose & Execution Instructions
Evaluate measurement system repeatability, reproducibility, and discrimination before Design Verification (DV) testing per FDA 21 CFR 820.72 / ISO 13485 §7.6 and AIAG MSA 4th Ed.

- **Run in Minitab:** Open `auto_injector_tmv_gage_rr.csv` → **Stat → Quality Tools → Gage Study → Gage R&R Study (Crossed)**. Set **Part numbers** = `Part_ID`, **Operators** = `Operator`, **Measurement data** = `Activation_Force_N`, Method = **ANOVA**, and under **Gage Info / Options** enter **Process tolerance** = `10` (Study variation = `6`).
- **Run in Python:** Execute `python3 run_tmv_gage_rr.py` in the same folder as `auto_injector_tmv_gage_rr.csv` to reproduce the exact ANOVA variance components, `%StudyVar`, `%Tolerance`, `ndc`, and $C_p/C_{pk}$.

## 2. Acceptance Criteria & Results Summary

| Metric | Target Acceptance Criteria | Observed Result | Pass / Marginal / Fail |
| :--- | :--- | :---: | :---: |
| **Total Gage R&R (`%StudyVar`)** | `< 10%` Pass; `10%–30%` Marginal; `> 30%` Fail | `[ __.__% ]` | `[ ]` |
| **Total Gage R&R (`%Tolerance`)** | `< 10%` Pass; `10%–30%` Marginal; `> 30%` Fail | `[ __.__% ]` | `[ ]` |
| **Repeatability (`%StudyVar`)** | Equipment variation (`EV`) minimized; R-chart in control | `[ __.__% ]` | `[ ]` |
| **Reproducibility (`%StudyVar`)** | Appraiser variation (`AV` + `Op×Part`) minimized | `[ __.__% ]` | `[ ]` |
| **Number of Distinct Categories (`ndc`)** | `≥ 5` required for adequate measurement resolution | `[ __ ]` | `[ ]` |
| **Process Capability (`Cp` / `Cpk`)** | Informational check (`≥ 1.33` typical DV benchmark) | `[ __.__ / __.__ ]` | `[ ]` |

## 3. Variance Components Breakdown (ANOVA Table)

| Source of Variation | VarComp | `%Contribution` | StdDev (`SD`) | StudyVar (`6×SD`) | `%StudyVar` | `%Tolerance` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Total Gage R&R** | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Repeatability (Equipment) | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Reproducibility (Op + Op×Part) | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **Part-to-Part** | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **Total Variation** | `[ ]` | `100.0%` | `[ ]` | `[ ]` | `100.0%` | `[ ]` |

## 4. Diagnostic Checklist & Disposition
- [ ] **R-Chart by Operator:** All subgroup ranges fall below the Upper Control Limit (`UCL`), confirming consistent operator repeatability.
- [ ] **Xbar-Chart by Operator:** Majority of part averages fall outside control limits, confirming the gage detects true part-to-part variation.
- [ ] **Operator × Part Interaction Plot:** Lines are roughly parallel (interaction $p$-value `> 0.05` or negligible variance component).
- **Disposition:** `[ ] Approved for DV Testing` | `[ ] Conditionally Approved (see rationale)` | `[ ] Rejected — Fixture / SOP Remediation Required`
- **Root Cause / Engineering Notes:** `[Summarize dominant error source (Repeatability vs. Reproducibility) and any fixture alignment, calibration, or SOP updates.]`

**Prepared By (Test Engineer):** _______________________ &nbsp;&nbsp; **Approved By (Quality Engineering):** _______________________

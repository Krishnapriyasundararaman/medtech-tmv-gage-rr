# Test Method Validation (TMV) — Completed Gage R&R Summary Report

**Document ID:** `TMV-RPT-001` | **Date:** `2026-12-27` | **Author:** Krishnapriya Sundararaman  
**Device / Test Method:** Auto-Injector Activation Force (`Activation_Force_N`) | **Study Design:** Crossed ANOVA (`10 Parts × 3 Operators × 3 Trials = 90 Runs`, randomized blind order)  
**Specification:** `15.0 – 25.0 N` (Nominal = `20.0 N`, Tolerance = `10.0 N`)

## 1. Purpose
Validate measurement system repeatability, reproducibility, and discrimination for auto-injector activation force testing prior to Design Verification (DV) per FDA 21 CFR 820.72, ISO 13485 §7.6, ISO 11608-1, and AIAG MSA 4th Ed.

## 2. Acceptance Criteria & Observed Results

| Metric | Target Acceptance Criteria | Observed Result | Disposition |
| :--- | :--- | :---: | :---: |
| **Total Gage R&R (`%StudyVar`)** | `< 10%` Pass; `10%–30%` Marginal; `> 30%` Fail | `7.93%` | **PASS** |
| **Total Gage R&R (`%Tolerance`)** | `< 10%` Pass; `10%–30%` Marginal; `> 30%` Fail | `4.99%` | **PASS** |
| **Repeatability (`%StudyVar`)** | Equipment variation (`EV`) minimized; R-chart in control | `6.99%` | **PASS** |
| **Reproducibility (`%StudyVar`)** | Appraiser variation (`AV` + `Op×Part`) minimized | `3.75%` | **PASS** |
| **Number of Distinct Categories (`ndc`)** | `≥ 5` required for adequate measurement resolution | `17` | **PASS** |
| **Process Capability (`Cp` / `Cpk`)** | Informational check (`≥ 1.33` typical DV benchmark) | `1.67 / 1.61` | **PASS** |

## 3. Variance Components Breakdown (Crossed ANOVA, 6σ StudyVar)

| Source of Variation | VarComp | `%Contribution` | StdDev (`SD`) | StudyVar (`6×SD`) | `%StudyVar` | `%Tolerance` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Total Gage R&R** | `0.00692` | `0.63%` | `0.0832` | `0.4991` | `7.93%` | `4.99%` |
| Repeatability (Equipment) | `0.00537` | `0.49%` | `0.0733` | `0.4397` | `6.99%` | `4.40%` |
| Reproducibility (Op + Op×Part) | `0.00155` | `0.14%` | `0.0394` | `0.2361` | `3.75%` | `2.36%` |
| **Part-to-Part** | `1.09280` | `99.37%` | `1.0454` | `6.2722` | `99.68%` | `62.72%` |
| **Total Variation** | `1.09972` | `100.00%` | `1.0487` | `6.2921` | `100.00%` | `62.92%` |

## 4. Diagnostic Findings & Final Disposition
- [x] **R-Chart by Operator:** All 30 subgroup ranges fall below `UCL`, confirming stable operator repeatability (`EV = 6.99% StudyVar`).
- [x] **Xbar-Chart by Operator:** Majority of part subgroup means fall outside control limits, confirming the force gage cleanly resolves true part-to-part variation (`99.37%` of total variance).
- [x] **Operator × Part Interaction:** Parallel profiles across all 3 operators confirm negligible interaction variance (`0.02%` contribution).
- **Final Disposition:** **Approved for DV Testing** — Measurement system meets `< 10%` `%StudyVar` and `%Tolerance` thresholds with `ndc = 17`.

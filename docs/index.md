# Prodromal-to-PD Risk Explorer
### A physician-led demonstration of scalable analytics and healthcare technology

**Live tool:** https://pd-risk-explorer.streamlit.app
**Source code:** https://github.com/DrP-Analytics-Lab/parkinsons-risk-explorer

---

## What you'll find here

A working web application — built end-to-end by a clinician — that
predicts personalized risk of conversion from prodromal to clinical
Parkinson's disease, using a Cox proportional-hazards model trained
on the Parkinson's Progression Markers Initiative (PPMI) prodromal
cohort. Open the link above to try the calculator yourself.

This page describes what the tool is, what it shows, how it was built,
and — equally important — what it deliberately is *not*.

---

## Why this project exists

Most prodromal-PD research lives inside statistical notebooks. The
people who could most benefit from the intuition behind these models
— clinicians outside academic movement-disorders centers, patients,
patient advocates, and trainees — rarely interact with the model
itself.

This project closes that gap with a small, principled piece of
healthcare technology:

1. **A real, clinically grounded analytic question** — chosen and
   scoped by a clinician.
2. **A rigorous survival-analysis pipeline** — single-author,
   reproducible, with honest validation.
3. **A deployed public artifact** — a browser-based calculator anyone
   can use to build intuition about risk drivers in the prodromal
   phase of PD.

It is a deliberately small example of what *physician-led development
of scalable analytics and healthcare technology tools* looks like in
practice: clinician owns the question, owns the data decisions, owns
the model, and ships a working artifact.

---

## What the tool does

The app has four tabs:

### 1. Risk Calculator
Five sliders — age, biological sex, baseline MDS-UPDRS Part III motor
score, RBDSQ (REM-sleep behavior screen), and SCOPA-AUT (autonomic
symptoms) — drive a personalized cumulative-risk curve over a 12-year
horizon, with a cohort-median reference curve for context.

### 2. Findings
Headline cohort numbers (388 prodromal subjects, 36 conversion events,
8.2-year median follow-up, C-index 0.69 OOB bootstrap), a hazard-ratio
forest plot, plain-English interpretation of what the model learned,
and a Table-1 baseline comparison against PPMI healthy controls.

### 3. Methods
Cohort definition, outcome operationalization (first dopaminergic
therapy initiation), derived-feature scoring rules (RBDSQ Stiasny-Kolster,
SCOPA-AUT code-9 recoding), the fitted Cox model, validation
(Schoenfeld + bootstrap C-index), and a three-way sensitivity analysis
across outcome definitions.

### 4. About & Acknowledgments
PPMI acknowledgment per the data-use requirements, explicit limitations,
and the data-governance architecture of the public app (no
participant-level data shipped or accessed; only derived summary
statistics).

---

## Headline results

- **Baseline MDS-UPDRS Part III motor score is the dominant predictor.**
  Every +1 point at baseline raises conversion hazard by ~15%
  (HR=1.15, p<0.001). A subject scoring 10 points higher than another
  has roughly **4× the conversion rate**.
- **Autonomic dysfunction (SCOPA-AUT)** adds independent borderline-
  significant signal (HR=1.06 per point, p≈0.05).
- **Age, sex, and RBDSQ** are not independently significant in the
  primary multivariable model — their effects overlap with UPDRS-III
  and SCOPA-AUT. *(Under a sustained-PRIMDIAG outcome, RBDSQ does
  become significant — captured in sensitivity analysis.)*
- **Discrimination:** apparent C-index 0.732; honest out-of-bag
  bootstrap C-index 0.691 (95% CI 0.50–0.85, 200 iterations).
- **Proportional-hazards assumption:** all five covariates satisfied
  (Schoenfeld residual test, all p>0.20).
- **Robust to outcome choice** across three pre-specified definitions.

---

## How it was built

| Step                              | Tooling                                            |
|-----------------------------------|----------------------------------------------------|
| Cohort + outcome construction     | Python, pandas (local, DUA-protected)              |
| Derived-feature engineering       | RBDSQ Stiasny-Kolster; SCOPA-AUT items 1–25        |
| Survival modeling                 | `lifelines` Cox PH, Breslow estimator              |
| Validation                        | OOB bootstrap C-index, Schoenfeld residuals        |
| Sensitivity analysis              | 3 outcome definitions (DOPTHERST, PRIMDIAG, DXLVL) |
| Deployment                        | Streamlit, Plotly, GitHub, Streamlit Cloud         |
| Data governance                   | DUA-respecting two-repo architecture (see below)   |

### Data-governance architecture

The local research repository contains the full pipeline and the
DUA-protected PPMI data. It produces a single derived artifact — a
JSON file of five fitted Cox coefficients, a 121-point sampled
baseline cumulative hazard, and aggregated cohort summary statistics.
**This is the only thing that crosses into the public repo.** The
public Streamlit app reads that JSON. No raw participant data is in,
or ever accessed by, the public application.

This split is what makes the project pattern actually scalable: future
PPMI pulls (or analogous DUA datasets in other diseases) can refit
locally and re-emit the JSON; the public app picks up the new model
without touching protected data.

---

## What this tool is *not*

- **Not a diagnostic instrument.** It does not diagnose Parkinson's
  disease.
- **Not a screening tool.** It is not intended for population-level
  triage.
- **Not a clinical decision-making device.** It must not be used to
  guide individual patient management outside research settings.
- **Not generalizable to the general adult population.** PPMI's
  prodromal arm is research-enriched for RBD, hyposmia, and genetic
  risk.
- **Not extrapolation-safe beyond ~12 years.** The fitted baseline
  hazard ends there; predictions beyond that horizon are not
  supported.

---

## Honest limitations

- **Modest event count (n=36)** drives wide bootstrap CIs.
- **UPSIT (olfaction) not included** — the PPMI pull's UPSIT data
  covers the remote-screening pool with only n≈11 overlap with the
  enrolled prodromal cohort. Adding it would have been
  methodologically dishonest in this pull and is on the v2 roadmap.
- **CSF α-synuclein SAA (NSD+/NSD−) biological staging not yet
  included** — v2 candidate.
- **Single dataset (PPMI).** External validation in an independent
  cohort would meaningfully strengthen the model's claim to
  generalizability.

---

## Roadmap (v2)

- **Add biological staging:** CSF α-synuclein SAA result and DAT-scan
  binding ratios as covariates.
- **Olfaction:** revisit if/when a PPMI pull provides UPSIT for the
  full enrolled prodromal cohort.
- **External validation:** seek a second prodromal cohort for honest
  generalization assessment.
- **Generalize the scaffold:** the same cohort → derived-features →
  survival-model → hosted-calculator pattern is directly portable to
  other progressive conditions where prodromal stratification is
  clinically actionable.

---

## PPMI acknowledgment

Data used in the preparation of this work were obtained on May 15,
2026 from the Parkinson's Progression Markers Initiative (PPMI)
database (https://www.ppmi-info.org/access-data-specimens/download-data),
RRID:SCR_006431. PPMI — a public-private partnership — is funded by
The Michael J. Fox Foundation for Parkinson's Research and funding
partners listed at https://www.ppmi-info.org/about-ppmi/who-we-are/study-sponsors.

## License

- **Code:** MIT.
- **Methodology and underlying PPMI data:** governed by the PPMI Data
  Use Agreement.

---

**Author:** Dr.P (DrP-Analytics-Lab)
**Contact:** via the GitHub organization page above.

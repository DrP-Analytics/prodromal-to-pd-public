# 🧠 Prodromal-to-PD Risk Explorer

A public demonstration of a Cox proportional-hazards survival model for
prodromal-to-Parkinson's-disease conversion, fit on the PPMI cohort.

**🌐 Live demo:** (deploy URL goes here after Streamlit Cloud setup)

## What this is

An interactive risk calculator and findings dashboard built on a survival
analysis of 387 PPMI-enrolled prodromal participants with 36 conversion
events over a median 8-year follow-up.

The app provides:

- 🧮 **Risk Calculator** — adjust baseline clinical features and see personalized
  5- and 10-year predicted conversion risk
- 📊 **Findings** — hazard-ratio forest plot, plain-English interpretation,
  cohort baseline characteristics (Table 1)
- 🔬 **Methods** — cohort definition, outcome specification, model fitting,
  validation, and honest limitations
- ℹ️ **About & Acknowledgments** — PPMI acknowledgment and disclaimers

## What this is NOT

- **Not a clinical decision-making tool.** Research and educational use only.
- **Not a diagnostic instrument.**
- **Not a redistribution of PPMI data.** No participant-level data is contained
  in or accessed by this app.

## Headline finding

Baseline **MDS-UPDRS Part III (motor exam) score** is the dominant predictor
of prodromal-to-PD conversion (HR ≈ 1.15 per point, p<0.001). Autonomic
dysfunction (SCOPA-AUT) adds borderline-significant independent signal
(HR ≈ 1.06 per point, p ≈ 0.05). Apparent C-index ≈ 0.73; out-of-bag bootstrap
C-index ≈ 0.69 (wide 95% CI reflecting the modest event count).

## Architecture

This is a fully **standalone** Streamlit app. It contains:

- `app.py` — the Streamlit application (~350 lines)
- `model_constants.json` — fitted Cox coefficients, sampled baseline hazard,
  and aggregated cohort summary statistics. **No participant-level data.**
- `requirements.txt` — Python dependencies

The complete local analysis pipeline (data loading, derived feature
construction, survival modeling, bootstrap validation) lives in a separate
private repository and operates on PPMI data under the PPMI Data Use Agreement.
This repository contains only the deployable predictor.

## Running locally

```bash
git clone https://github.com/<your-user>/prodromal-to-pd-public.git
cd prodromal-to-pd-public
pip install -r requirements.txt
streamlit run app.py
```

## PPMI acknowledgment

Data used in the preparation of this work were obtained on May 15, 2026 from
the Parkinson's Progression Markers Initiative (PPMI) database
(<https://www.ppmi-info.org/access-data-specimens/download-data>),
RRID:SCR_006431. For up-to-date information on the study, visit
[www.ppmi-info.org](https://www.ppmi-info.org).

PPMI — a public-private partnership — is funded by The Michael J. Fox
Foundation for Parkinson's Research and funding partners listed at
[www.ppmi-info.org/about-ppmi/who-we-are/study-sponsors](https://www.ppmi-info.org/about-ppmi/who-we-are/study-sponsors).

## License

Code: MIT. Methodology and data: governed by the PPMI Data Use Agreement.

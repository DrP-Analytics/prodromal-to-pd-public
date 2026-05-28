"""Prodromal-to-PD Risk Explorer — Public demo.

A standalone Streamlit app demonstrating findings from a Cox survival analysis
on the PPMI Prodromal cohort. Contains only:
  - Fitted Cox model coefficients (5 numbers)
  - Baseline hazard function (sampled at 121 time points)
  - Aggregated cohort summary statistics
NO participant-level data is included or accessed by this app.

Methods, model fitting, and validation were performed locally on PPMI data
under the Data Use Agreement. This public version reproduces predictions
from the fitted coefficients only.

Author: Dr.P (2026)
License: MIT (code) — PPMI DUA governs methodology provenance.
"""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from pathlib import Path


# ---------- load fitted-model constants ----------
@st.cache_resource
def load_constants():
    path = Path(__file__).parent / "model_constants.json"
    with open(path) as f:
        return json.load(f)

K = load_constants()

PREDICTORS = K["model"]["predictors"]
COEFS = K["model"]["coefficients"]
MEANS = K["model"]["predictor_means_prodromal"]
HAZ_TIMES = np.array(K["model"]["baseline_hazard_times"])
HAZ_VALS = np.array(K["model"]["baseline_hazard_values"])
HRS = K["hazard_ratios"]
PERF = K["performance"]
META = K["metadata"]


# ---------- Cox risk computation ----------
def survival_curve(profile: dict) -> tuple[np.ndarray, np.ndarray]:
    """Compute personalized survival curve S(t|x) = exp(-H0(t) * exp(beta'(x - x_bar)))."""
    # Use centered covariates so the baseline hazard maps to a meaningful reference
    linpred = 0.0
    for p in PREDICTORS:
        linpred += COEFS[p] * (profile[p] - MEANS[p])
    hr_total = np.exp(linpred)
    surv = np.exp(-HAZ_VALS * hr_total)
    return HAZ_TIMES, surv


def risk_at(t: float, surv_t: np.ndarray, times: np.ndarray) -> float:
    """Interpolate cumulative risk (1 - S) at time t years."""
    s = np.interp(t, times, surv_t)
    return 1.0 - float(s)


# ---------- page setup ----------
st.set_page_config(
    page_title="Prodromal-to-PD Risk Explorer",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 Prodromal-to-PD Risk Explorer")
st.caption(
    "Personalized conversion-risk model from a Cox survival analysis of the "
    "PPMI prodromal cohort. **Research & educational use only — not a clinical "
    "decision-making tool.**"
)

# Headline banner
st.warning(
    "⚠️ **Important.** This tool is built from a fitted prognostic model trained on "
    "a research cohort (n=387, 36 conversion events). It is intended to illustrate "
    "the relative weight of baseline clinical features for prodromal-to-PD conversion. "
    "It is **not** a diagnostic, screening, or clinical decision-making instrument. "
    "Do not use it to make individual medical decisions. Consult a movement-disorders "
    "specialist for clinical assessment."
)


# ---------- tabs ----------
tab_calc, tab_findings, tab_methods, tab_about = st.tabs([
    "🧮 Risk Calculator",
    "📊 Findings",
    "🔬 Methods",
    "ℹ️ About & Acknowledgments",
])


# ============== CALCULATOR ==============
with tab_calc:
    st.subheader("Personalized 5- and 10-Year Conversion Risk")
    st.caption(
        "Adjust the sliders to represent a hypothetical prodromal participant. "
        "The model predicts their personalized cumulative risk of conversion to "
        "Parkinson's disease, defined as the first prescription of dopaminergic therapy."
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        age = st.slider("Age at baseline (years)", 40, 85, 65, 1)
        sex = st.radio("Biological sex", ["Female", "Male"], horizontal=True)
        sex_code = 0 if sex == "Female" else 1
    with c2:
        updrs = st.slider("MDS-UPDRS Part III (motor exam, 0–132)", 0, 30, 4, 1,
                          help="Higher = more motor signs. Healthy controls ≈ 1; "
                               "prodromal median ≈ 2; established PD baseline ≈ 20.")
        rbdsq = st.slider("RBDSQ (REM-sleep behavior screen, 0–13)", 0, 13, 4, 1,
                          help="Cutoff ≥5 = positive screen for REM sleep behavior disorder.")
    with c3:
        scopa = st.slider("SCOPA-AUT (autonomic symptoms, 0–69)", 0, 60, 10, 1,
                          help="Higher = more autonomic dysfunction.")

    profile = {
        "AGE_BASELINE": float(age),
        "SEX": float(sex_code),
        "UPDRS3_BASELINE": float(updrs),
        "RBDSQ_TOTAL": float(rbdsq),
        "SCOPA_AUT_TOTAL": float(scopa),
    }

    times, surv = survival_curve(profile)
    risk_5 = risk_at(5.0, surv, times)
    risk_10 = risk_at(10.0, surv, times)

    # cohort-median profile for comparison
    med_profile = {p: MEANS[p] for p in PREDICTORS}
    _, surv_med = survival_curve(med_profile)
    risk_10_median = risk_at(10.0, surv_med, times)

    c1, c2, c3 = st.columns(3)
    c1.metric("5-year conversion risk", f"{risk_5*100:.1f}%")
    c2.metric("10-year conversion risk", f"{risk_10*100:.1f}%")
    c3.metric("Cohort-median 10-yr risk", f"{risk_10_median*100:.1f}%",
              help="Risk for a participant with cohort-median baseline values, "
                   "for context.")

    # plot
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=times, y=1 - surv, mode="lines",
                             name="Your profile",
                             line=dict(color="#d62728", width=3),
                             hovertemplate="t=%{x:.1f}y<br>risk=%{y:.1%}<extra></extra>"))
    fig.add_trace(go.Scatter(x=times, y=1 - surv_med, mode="lines",
                             name="Cohort-median profile",
                             line=dict(color="#888", width=2, dash="dash"),
                             hovertemplate="t=%{x:.1f}y<br>risk=%{y:.1%}<extra></extra>"))
    fig.update_layout(
        xaxis_title="Years from baseline",
        yaxis_title="Cumulative risk of conversion to PD",
        yaxis_tickformat=".0%",
        height=440, template="plotly_white", hovermode="x unified",
        legend=dict(orientation="h", y=-0.18),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "**How to read this.** The red curve is the predicted cumulative risk of "
        "Parkinson's-disease conversion over time for the profile defined by your "
        "slider settings. The dashed gray curve shows the prodromal cohort median for "
        "comparison. The model accounts for age, sex, baseline motor score, REM-sleep "
        "behavior screen, and autonomic-symptom score."
    )


# ============== FINDINGS ==============
with tab_findings:
    st.subheader("Headline findings")
    st.markdown(f"""
- **{PERF['n_subjects']} prodromal subjects** analyzed
- **{PERF['n_events']} conversion events** observed
- **{PERF['median_followup_years']:.1f}-year** median follow-up
- **C-index = {PERF['c_index_apparent']:.3f}** apparent
  / **{PERF['c_index_oob_mean']:.3f}** out-of-bag bootstrap (95% CI {PERF['c_index_oob_ci_lo']:.3f}–{PERF['c_index_oob_ci_hi']:.3f})
""")

    st.subheader("Hazard ratios (forest plot)")
    st.caption("HR > 1 means the predictor *increases* conversion hazard; HR = 1 means no effect. "
               "Significant predictors shown in red.")

    pretty = {
        "AGE_BASELINE":    "Age (per year)",
        "SEX":             "Male (vs female)",
        "UPDRS3_BASELINE": "UPDRS-III (per point)",
        "RBDSQ_TOTAL":     "RBDSQ (per point)",
        "SCOPA_AUT_TOTAL": "SCOPA-AUT (per point)",
    }
    rows = []
    for var, h in HRS.items():
        rows.append({
            "Predictor": pretty.get(var, var),
            "HR": h["HR"], "CI_lo": h["CI_lo"], "CI_hi": h["CI_hi"], "p": h["p"],
        })
    forest = pd.DataFrame(rows)

    fig = go.Figure()
    ys = list(range(len(forest)))[::-1]
    for y, (_, row) in zip(ys, forest.iterrows()):
        color = "#d62728" if row["p"] < 0.05 else "#7f7f7f"
        star = " ★" if row["p"] < 0.05 else ""
        fig.add_trace(go.Scatter(x=[row["CI_lo"], row["CI_hi"]], y=[y, y],
                                 mode="lines", line=dict(color=color, width=3),
                                 showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=[row["HR"]], y=[y], mode="markers+text",
            marker=dict(color=color, size=14, symbol="diamond"),
            text=[f"  HR={row['HR']:.2f}  (p={row['p']:.3f}){star}"],
            textposition="middle right", showlegend=False,
            hovertemplate=f"{row['Predictor']}<br>HR={row['HR']:.2f} ({row['CI_lo']:.2f}-{row['CI_hi']:.2f})<br>p={row['p']:.3f}<extra></extra>"))
    fig.add_vline(x=1.0, line_dash="dash", line_color="black", opacity=0.4)
    fig.update_layout(
        xaxis_title="Hazard Ratio (log scale)", xaxis_type="log",
        yaxis=dict(tickmode="array", tickvals=ys,
                   ticktext=list(forest["Predictor"])),
        height=80 + 60 * len(forest), template="plotly_white",
        margin=dict(l=180, r=240),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### What the model learned (plain English)")
    st.markdown("""
- **Baseline MDS-UPDRS Part III (motor score) is the dominant predictor.**
  Every additional point at baseline raises the conversion hazard by about
  **15%** (HR=1.15, p<0.001). A prodromal subject scoring 10 points higher
  than another has roughly **4×** the conversion rate.
- **Autonomic dysfunction (SCOPA-AUT) adds borderline-significant independent
  signal** (HR=1.06 per point, p≈0.05).
- **Age, sex, and RBD screen are not independently significant** in this model
  — their effects are largely captured by, or overlap with, UPDRS-III and SCOPA-AUT.
""")

    st.subheader("Cohort baseline characteristics (Table 1)")
    st.caption("Mean ± SD unless otherwise noted. Computed at baseline visit per subject.")
    t1_df = pd.DataFrame(K["table_one"])
    st.dataframe(t1_df, hide_index=True, use_container_width=True)


# ============== METHODS ==============
with tab_methods:
    st.subheader("Methodology")
    st.markdown("""
### Cohort
- **Source dataset:** Parkinson's Progression Markers Initiative (PPMI), 15-May-2026 pull
- **Cohort:** PPMI-enrolled Prodromal arm (`COHORT = 4`)
- **Negative-control arm (for context only):** Healthy Controls (`COHORT = 2`)

### Outcome
- **Primary:** First visit with `DOPTHERST = 1` (clinician initiation of dopaminergic therapy)
- This is operationally the cleanest "clinical onset of PD" signal in PPMI, less noisy than
  the multi-valued `PRIMDIAG` field which oscillates among synucleinopathy categories.

### Predictors (Cox proportional hazards)
- **Age at baseline** (continuous, years)
- **Biological sex** (0 = Female, 1 = Male)
- **MDS-UPDRS Part III** (NP3TOT) — baseline visit, OFF medication where applicable
- **RBDSQ total** (derived from 13-item Stiasny-Kolster questionnaire; positive ≥5)
- **SCOPA-AUT total** (derived from items 1–25; code 9 recoded to 3 per scoring manual)

### Model
- Cox proportional hazards (lifelines, Breslow estimator)
- Proportional-hazards assumption tested via Schoenfeld residuals — all five
  covariates satisfied (all p > 0.2)

### Validation
- **Apparent C-index:** {ci_apparent:.3f}
- **Out-of-bag bootstrap C-index:** {ci_oob:.3f} (95% CI {ci_lo:.3f}–{ci_hi:.3f}, {nboot} iterations)
- Sensitivity-tested across three outcome definitions: primary (DOPTHERST), secondary
  (sustained PRIMDIAG=1), and tight (PRIMDIAG=1 with DXLVL=1). UPDRS-III remained the
  dominant predictor across all three (p<0.001 in all).

### Honest limitations
- Modest event count (n=36) yields wide bootstrap CIs on the C-index.
- UPSIT (olfaction) was not included — the PPMI pull's UPSIT data covers the
  remote-screening pool, with minimal overlap with the enrolled prodromal cohort.
- α-synuclein SAA (NSD+/NSD−) biological staging was not included — v2 candidate.
- Cohort is research-enriched (RBD/hyposmia/genetic prodromal subjects) and is
  *not* representative of the general adult population.
""".format(
        ci_apparent=PERF["c_index_apparent"],
        ci_oob=PERF["c_index_oob_mean"],
        ci_lo=PERF["c_index_oob_ci_lo"],
        ci_hi=PERF["c_index_oob_ci_hi"],
        nboot=PERF["n_boot"],
    ))


# ============== ABOUT ==============
with tab_about:
    st.markdown("""
### About this tool
The Prodromal-to-PD Risk Explorer is a **research demonstration** of a Cox
survival model fitted to the PPMI prodromal cohort. It serves three audiences:

- **Clinicians and movement-disorders researchers**, to explore which baseline
  features drive prodromal-to-PD conversion in PPMI.
- **Statisticians and data scientists**, to inspect a transparent end-to-end
  survival-analysis pipeline.
- **The general public and patient advocates**, to gain intuition for what
  current research understands about who is at higher risk.

### Data used in fitting the model
Model fitting was performed **locally** on PPMI data under the PPMI Data Use
Agreement. **No participant-level data is contained in or accessed by this
public app.** This app contains only:
- Five fitted Cox coefficients
- A sampled baseline cumulative hazard function (121 time points)
- Aggregated cohort summary statistics
- The methodology described in the Methods tab

### PPMI acknowledgment
> Data used in the preparation of this work were obtained on May 15, 2026 from
> the Parkinson's Progression Markers Initiative (PPMI) database
> (https://www.ppmi-info.org/access-data-specimens/download-data),
> RRID:SCR_006431. For up-to-date information on the study, visit
> www.ppmi-info.org.
>
> PPMI — a public-private partnership — is funded by The Michael J. Fox
> Foundation for Parkinson's Research and funding partners listed at
> www.ppmi-info.org/about-ppmi/who-we-are/study-sponsors.

### Limitations and disclaimers
- **Not a clinical decision-making tool.** This is a research illustration only.
  Do not use this tool to make individual medical decisions or to communicate
  individualized risk to patients outside of a research setting.
- **Modest sample size.** The fitted model is based on 387 subjects with 36
  conversion events. The C-index has a wide bootstrap confidence interval.
- **Research-enriched cohort.** PPMI's prodromal arm enrolls people enriched for
  REM sleep behavior disorder, hyposmia, and genetic risk. Predictions do not
  generalize to the general adult population.
- **Time horizon.** The fitted baseline hazard covers up to ~12 years of
  follow-up; extrapolation beyond is not supported.

### Source code
The full local analysis pipeline (data loading, derived features, survival
analysis, validation) is available on request. This public app contains only
the deployable predictor and aggregated findings.

### License
Code: MIT. Methodology and data: governed by PPMI DUA.
""")

import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="RideShare Airport Trip Economics", layout="wide")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


@st.cache_data
def load_data():
    ttests = pd.read_csv(os.path.join(DATA_DIR, "ttest_summary.csv"))
    cancels = pd.read_csv(os.path.join(DATA_DIR, "cancellation_summary.csv"))
    coefs = pd.read_csv(os.path.join(DATA_DIR, "regression_coefficients.csv"))
    reg_metrics = pd.read_csv(os.path.join(DATA_DIR, "regression_metrics.csv"))
    return ttests, cancels, coefs, reg_metrics


ttests, cancels, coefs, reg_metrics = load_data()
coef_map = dict(zip(coefs["term"], coefs["coef"]))

# Extract key baseline values
fare_row = ttests[ttests["metric_col"] == "total_fare"].iloc[0]
dist_row = ttests[ttests["metric_col"] == "distance_km"].iloc[0]
dur_row = ttests[ttests["metric_col"] == "duration_mins"].iloc[0]
km_row = ttests[ttests["metric_col"] == "rev_per_km"].iloc[0]
min_row = ttests[ttests["metric_col"] == "rev_per_min"].iloc[0]

# ==========================================
# SIDEBAR: GLOBAL POLICY & STATS CONTROLS
# ==========================================
st.sidebar.title("Control Panel")

st.sidebar.subheader("1. Airport Surcharge Policy")
surcharge = st.sidebar.slider("Flat Airport Surcharge ($)", 0.0, 15.0, 6.5, 0.5, format="$%.2f")
pass_through = st.sidebar.slider("Driver Pass-Through Share (%)", 50, 100, 100, 5, format="%d%%")

st.sidebar.subheader("2. Unmeasured Effort (Blind Spot)")
wait_mins = st.sidebar.slider("Unpaid Staging / Queue Wait (mins)", 0, 30, 0, 1)
deadhead_km = st.sidebar.slider("Unpaid Deadhead Return (km)", 0.0, 20.0, 0.0, 1.0)

st.sidebar.subheader("3. Statistical Threshold")
alpha = st.sidebar.select_slider(
    "Significance Level (alpha)",
    options=[0.01, 0.05, 0.10],
    value=0.05,
    help="Controls the Type I error threshold (p < alpha) across hypothesis tests and regression.",
)

# Compute live adjusted driver unit economics
driver_bonus = surcharge * (pass_through / 100.0)
platform_cut = surcharge - driver_bonus

sim_km = (km_row["airport_mean"] * dist_row["airport_mean"] + driver_bonus) / (dist_row["airport_mean"] + deadhead_km)
sim_min = (min_row["airport_mean"] * dur_row["airport_mean"] + driver_bonus) / (dur_row["airport_mean"] + wait_mins)

# ==========================================
# HEADER & TOP KPI STRIP
# ==========================================
st.title("RideShare Airport Trip Economics")
st.caption("BUS 310 Final Project | Tanner Herrell & TJ | N = 20,000 Ride Requests (16,359 Completed & Paid)")

st.info(
    f"**Live Policy Readout:** A **${surcharge:.2f}** airport surcharge (**{pass_through}%** to driver = **+${driver_bonus:.2f}/trip**, "
    f"**+${platform_cut:.2f}** to platform) with **{wait_mins} min** unpaid staging wait and **{deadhead_km:.0f} km** deadhead "
    f"yields **${sim_km:.2f}/km** (vs. ${km_row['non_airport_mean']:.2f} city baseline) and "
    f"**${sim_min:.2f}/min** (vs. ${min_row['non_airport_mean']:.2f} city baseline)."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Gross Fare Premium", "+$23.12", "$51.02 vs. $27.90 (p < 0.0001)")
c2.metric(
    "Simulated Airport Pay / km",
    f"${sim_km:.2f} / km",
    f"{sim_km - km_row['non_airport_mean']:+.2f} vs. City (${km_row['non_airport_mean']:.2f})",
)
c3.metric(
    "Simulated Airport Pay / min",
    f"${sim_min:.2f} / min",
    f"{sim_min - min_row['non_airport_mean']:+.2f} vs. City (${min_row['non_airport_mean']:.2f})",
)
c4.metric("Pre-Trip Model Test R²", f"{reg_metrics['test_r2'].iloc[0]:.4f}", f"MAE: ${reg_metrics['test_mae'].iloc[0]:.2f}")

# ==========================================
# MAIN TABS
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs([
    "Branch 1A & 2: Fare vs. Efficiency",
    "Branch 1B: Live Fare Predictor",
    "Branch 3: Cancellations & Stress Test",
    "Strategy & Worldview",
])

# --- TAB 1: BRANCH 1A & 2 ---
with tab1:
    st.subheader("Gross Fare Illusion vs. Driver Unit Economics")
    st.markdown(
        "Adjust the **left sidebar sliders** to test different airport surcharges, driver pass-through splits, "
        "and unpaid airport staging wait times or deadhead miles."
    )

    sim_df = pd.DataFrame({
        "Scenario": [
            "Airport (Current)",
            f"Airport (Simulated: +${driver_bonus:.2f} to Driver)",
            "Non-Airport (City Baseline)",
        ],
        "Rev per km ($/km)": [km_row["airport_mean"], round(sim_km, 2), km_row["non_airport_mean"]],
        "Rev per min ($/min)": [min_row["airport_mean"], round(sim_min, 2), min_row["non_airport_mean"]],
    })

    col_a, col_b = st.columns(2)
    with col_a:
        fig_km = px.bar(
            sim_df,
            x="Scenario",
            y="Rev per km ($/km)",
            text_auto=".2f",
            title="Effective Driver Revenue per Kilometer ($/km)",
            color="Scenario",
            color_discrete_sequence=["#C0472B", "#1E6F6E", "#173254"],
        )
        fig_km.update_layout(showlegend=False, yaxis_range=[0, max(3.2, sim_km + 0.5)])
        st.plotly_chart(fig_km, use_container_width=True)

    with col_b:
        fig_min = px.bar(
            sim_df,
            x="Scenario",
            y="Rev per min ($/min)",
            text_auto=".2f",
            title="Effective Driver Revenue per Minute ($/min)",
            color="Scenario",
            color_discrete_sequence=["#C0472B", "#1E6F6E", "#173254"],
        )
        fig_min.update_layout(showlegend=False, yaxis_range=[0, max(1.85, sim_min + 0.4)])
        st.plotly_chart(fig_min, use_container_width=True)

    st.markdown(f"#### Welch's Two-Sample t-Test Results (n = 16,359 | alpha = {alpha})")
    tt_display = ttests[["metric", "airport_mean", "non_airport_mean", "diff_air_minus_non", "t_stat", "p_value"]].copy()
    tt_display["Decision"] = tt_display["p_value"].apply(lambda p: f"Reject H0 (p < {alpha})" if p < alpha else "Fail to Reject H0")
    st.dataframe(tt_display, use_container_width=True)

# --- TAB 2: BRANCH 1B LIVE FARE PREDICTOR ---
with tab2:
    st.subheader("Interactive Pre-Trip Fare Estimator (Multiple Linear Regression)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Train R²", f"{reg_metrics['train_r2'].iloc[0]:.4f}")
    m2.metric("Holdout Test R²", f"{reg_metrics['test_r2'].iloc[0]:.4f}")
    m3.metric("Test RMSE", f"${reg_metrics['test_rmse'].iloc[0]:.2f}")
    m4.metric("Test MAE", f"${reg_metrics['test_mae'].iloc[0]:.2f}")

    st.markdown("#### Test a Custom Trip at Booking (Zero Data Leakage Predictors)")
    r1c1, r1c2, r1c3, r1c4 = st.columns(4)
    in_dist = r1c1.slider("Estimated Distance (km)", 1.0, 60.0, 26.5, 0.5)
    in_surge = r1c2.slider("Surge Multiplier", 1.0, 3.0, 1.0, 0.1, format="%.1fx")
    in_zone = r1c3.selectbox("Zone Type", ["Airport", "Non-Airport"])
    in_city = r1c4.selectbox("City", ["Los Angeles", "New York", "Chicago", "Houston"])

    r2c1, r2c2, r2c3, r2c4 = st.columns(4)
    in_pay = r2c1.selectbox("Payment Method", ["card", "cash", "wallet"])
    in_hour = r2c2.slider("Request Hour (0–23)", 0, 23, 17, 1)
    in_weekend = r2c3.checkbox("Weekend Trip?", value=False)
    in_driver_rating = r2c4.slider("Driver Rating", 3.0, 5.0, 4.5, 0.1)

    # Calculate OLS prediction from exact CSV coefficients
    pred_fare = (
        coef_map.get("Intercept", 0.0)
        + coef_map.get("distance_km", 0.0) * in_dist
        + coef_map.get("surge_multiplier", 0.0) * in_surge
        + (coef_map.get("C(is_airport)[T.Non-Airport]", 0.0) if in_zone == "Non-Airport" else 0.0)
        + (coef_map.get(f"C(city)[T.{in_city}]", 0.0) if in_city != "Chicago" else 0.0)
        + (coef_map.get(f"C(payment_method)[T.{in_pay}]", 0.0) if in_pay != "card" else 0.0)
        + coef_map.get("hour", 0.0) * in_hour
        + coef_map.get("is_weekend", 0.0) * (1 if in_weekend else 0)
        + coef_map.get("rider_rating", 0.0) * 4.5
        + coef_map.get("rider_total_trips", 0.0) * 20
        + coef_map.get("driver_rating", 0.0) * in_driver_rating
    )
    pred_fare = max(3.65, pred_fare)
    mae = reg_metrics["test_mae"].iloc[0]
    proposed_fare = pred_fare + (surcharge if in_zone == "Airport" else 0.0)

    p1, p2, p3 = st.columns(3)
    p1.metric("Current Model Predicted Fare", f"${pred_fare:.2f}", f"Typical error band: ±${mae:.2f}")
    p2.metric(
        "Predicted Fare w/ Surcharge Policy",
        f"${proposed_fare:.2f}",
        f"+${surcharge:.2f} Airport Fee" if in_zone == "Airport" else "No Airport Fee (Non-Airport)",
    )
    p3.metric("Predicted Revenue / km", f"${proposed_fare / in_dist:.2f} / km", f"Zone: {in_zone} ({in_city})")

    st.divider()
    plot_coefs = coefs[coefs["term"] != "Intercept"].copy()
    plot_coefs["Status"] = plot_coefs["p_value"].apply(
        lambda p: f"Significant (p < {alpha})" if p < alpha else "Not Significant"
    )
    fig_reg = px.bar(
        plot_coefs.sort_values("coef"),
        x="coef",
        y="term",
        orientation="h",
        color="Status",
        text_auto=".2f",
        title=f"OLS Regression Coefficients (alpha = {alpha})",
        color_discrete_map={f"Significant (p < {alpha})": "#173254", "Not Significant": "#8C98A9"},
    )
    st.plotly_chart(fig_reg, use_container_width=True)
    st.dataframe(coefs, use_container_width=True)

# --- TAB 3: BRANCH 3 CANCELLATIONS & STRESS TEST ---
with tab3:
    st.subheader("Operational Reliability & Surcharge Cancellation Stress Test (N = 20,000)")
    chi2_p = cancels["chi2_p_value"].iloc[0]
    chi_decision = f"Reject H0 (p = {chi2_p:.4f} < {alpha})" if chi2_p < alpha else f"Fail to Reject H0 (p = {chi2_p:.4f} >= {alpha})"
    st.caption(f"Chi-Square Test of Independence: χ² = {cancels['chi2_stat'].iloc[0]:.2f}, df = {cancels['chi2_dof'].iloc[0]}, **{chi_decision}**")

    col_c1, col_c2 = st.columns(2)
    with col_c1:
        fig_can = px.bar(
            cancels,
            x="is_airport",
            y="cancel_rate_pct",
            text_auto=".2f",
            title="Baseline Cancellation Rate (%) by Zone Type",
            color="is_airport",
            color_discrete_sequence=["#1E6F6E", "#64748B"],
        )
        fig_can.update_layout(showlegend=False, yaxis_title="Cancellation Rate (%)")
        st.plotly_chart(fig_can, use_container_width=True)

    with col_c2:
        resp_melt = cancels.melt(
            id_vars="is_airport",
            value_vars=["rider_cancel_pct", "driver_cancel_pct"],
            var_name="Party",
            value_name="Share (%)",
        )
        fig_resp = px.bar(
            resp_melt,
            x="is_airport",
            y="Share (%)",
            color="Party",
            text_auto=".1f",
            title="Cancellation Responsibility Split",
            color_discrete_sequence=["#173254", "#D97706"],
        )
        st.plotly_chart(fig_resp, use_container_width=True)

    st.divider()
    st.markdown("#### What-If Stress Test: What If the Airport Surcharge Raises Cancellations?")
    sc1, sc2 = st.columns(2)
    cancel_bump = sc1.slider("Projected Airport Cancellation Increase (+ percentage points)", 0.0, 5.0, 0.5, 0.25, format="+%.2f%%")
    guardrail = sc2.slider("Pilot Cancellation Guardrail (%)", 14.0, 20.0, 15.0, 0.5, format="%.1f%%")

    air_c = cancels[cancels["is_airport"] == "Airport"].iloc[0]
    air_req = int(air_c["total_requests"])
    base_comp = int(air_c["completed"])
    base_cancel_pct = float(air_c["cancel_rate_pct"])
    in_prog_pct = float(air_c["in_progress"]) / air_req * 100.0

    new_cancel_pct = base_cancel_pct + cancel_bump
    new_comp = int(round(air_req * max(0.0, (100.0 - new_cancel_pct - in_prog_pct)) / 100.0))
    base_rev = base_comp * fare_row["airport_mean"]
    new_rev = new_comp * (fare_row["airport_mean"] + surcharge)
    rev_delta = new_rev - base_rev

    st1, st2, st3 = st.columns(3)
    st1.metric("Projected Airport Cancel Rate", f"{new_cancel_pct:.2f}%", f"{new_cancel_pct - guardrail:+.2f}% vs. Guardrail")
    st2.metric("Projected Completed Airport Rides", f"{new_comp:,}", f"{new_comp - base_comp:+,} rides")
    st3.metric("Projected Gross Airport Revenue", f"${new_rev:,.0f}", f"${rev_delta:+,.0f} vs. Baseline")

    if new_cancel_pct <= guardrail:
        st.success(f"PASS: Projected cancellation rate ({new_cancel_pct:.2f}%) stays within the {guardrail:.1f}% pilot guardrail.")
    else:
        st.error(f"ALERT: Projected cancellation rate ({new_cancel_pct:.2f}%) exceeds the {guardrail:.1f}% guardrail — lower the surcharge or pause pilot.")

    st.dataframe(cancels, use_container_width=True)

# --- TAB 4: STRATEGY & WORLDVIEW ---
with tab4:
    st.subheader("Phased Action Plan & Biblical Worldview Synthesis")
    st.markdown(
        f"""
        1. **Implement a ${surcharge:.2f} Flat Airport Surcharge ({pass_through}% Driver Pass-Through):**
           * Sends **+${driver_bonus:.2f}/trip** directly to drivers, shifting effective airport pay to **${sim_km:.2f}/km** and **${sim_min:.2f}/min** (factoring in **{wait_mins} min** staging wait and **{deadhead_km:.0f} km** deadhead).
        2. **30-Day Controlled Pilot in Los Angeles:**
           * LA already sustains a statistically significant **+$1.21** market premium (p < 0.0001).
           * Track weekly KPIs: driver airport acceptance rate, staging wait times, and keep rider cancellations below the **{guardrail:.1f}%** guardrail.
        3. **Biblical Worldview:**
           * *Fair Wages (1 Timothy 5:18; Luke 10:7):* Aligning pay with actual driver effort honors our workforce rather than exploiting them for top-line gross fares.
           * *Honest Scales (Proverbs 11:1):* Itemizing a transparent upfront airport fee beats hiding charges in opaque surge spikes.
        """
    )

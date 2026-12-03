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

st.title("RideShare Airport Trip Economics")
st.caption("BUS 310 Final Project | Tanner Herrell & TJ | N = 20,000 Ride Requests (16,359 Completed & Paid)")

st.info(
    "**Strategic Verdict:** Introduce a transparent **$6.50 flat airport surcharge** passed 100% to drivers "
    "(piloted in Los Angeles). Airport trips pay **+$23.12 more gross**, but dilute driver pay by **-$0.46/km** "
    "and **-$0.17/min** due to longer routes. Lower airport cancellations (**13.98% vs. 15.27%**) confirm sticky demand."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Gross Fare Premium", "+$23.12", "$51.02 vs. $27.90 (p < 0.0001)")
c2.metric("Driver Pay / km Gap", "-$0.46 / km", "-18.9% (t = -24.57)")
c3.metric("Pre-Trip Model Test R²", f"{reg_metrics['test_r2'].iloc[0]:.4f}", f"MAE: ${reg_metrics['test_mae'].iloc[0]:.2f}")
c4.metric("Airport Cancellation Rate", "13.98%", "-1.29 pts vs. Non-Airport")

st.sidebar.header("Airport Surcharge Simulator")
surcharge = st.sidebar.slider("Flat Airport Surcharge ($ passed 100% to driver)", 0.0, 12.0, 6.5, 0.5)

tab1, tab2, tab3, tab4 = st.tabs([
    "Branch 1A & 2: Fare vs. Efficiency",
    "Branch 1B: Fare Prediction",
    "Branch 3: Cancellations",
    "Strategy & Worldview",
])

with tab1:
    st.subheader("Gross Fare Illusion vs. Driver Unit Economics")
    fare_row = ttests[ttests["metric_col"] == "total_fare"].iloc[0]
    dist_row = ttests[ttests["metric_col"] == "distance_km"].iloc[0]
    dur_row = ttests[ttests["metric_col"] == "duration_mins"].iloc[0]
    km_row = ttests[ttests["metric_col"] == "rev_per_km"].iloc[0]
    min_row = ttests[ttests["metric_col"] == "rev_per_min"].iloc[0]

    sim_km = (fare_row["airport_mean"] + surcharge) / dist_row["airport_mean"]
    sim_min = (fare_row["airport_mean"] + surcharge) / dur_row["airport_mean"]

    sim_df = pd.DataFrame({
        "Scenario": ["Airport (Current)", f"Airport (+${surcharge:.2f} Fee)", "Non-Airport (Baseline)"],
        "Rev per km ($/km)": [km_row["airport_mean"], sim_km, km_row["non_airport_mean"]],
        "Rev per min ($/min)": [min_row["airport_mean"], sim_min, min_row["non_airport_mean"]],
    })

    col_a, col_b = st.columns(2)
    with col_a:
        fig_km = px.bar(
            sim_df, x="Scenario", y="Rev per km ($/km)", text_auto=".2f",
            title="Revenue per Kilometer ($/km)", color="Scenario",
            color_discrete_sequence=["#C0472B", "#1E6F6E", "#173254"],
        )
        fig_km.update_layout(showlegend=False)
        st.plotly_chart(fig_km, use_container_width=True)

    with col_b:
        fig_min = px.bar(
            sim_df, x="Scenario", y="Rev per min ($/min)", text_auto=".2f",
            title="Revenue per Minute ($/min)", color="Scenario",
            color_discrete_sequence=["#C0472B", "#1E6F6E", "#173254"],
        )
        fig_min.update_layout(showlegend=False)
        st.plotly_chart(fig_min, use_container_width=True)

    st.markdown("#### Welch's Two-Sample t-Test Results (n = 16,359 Completed & Paid Trips)")
    st.dataframe(ttests[["metric", "airport_mean", "non_airport_mean", "diff_air_minus_non", "t_stat", "p_value"]], use_container_width=True)

with tab2:
    st.subheader("Multiple Linear Regression (Pre-Trip Predictors Only)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Train R²", f"{reg_metrics['train_r2'].iloc[0]:.4f}")
    m2.metric("Holdout Test R²", f"{reg_metrics['test_r2'].iloc[0]:.4f}")
    m3.metric("Test RMSE", f"${reg_metrics['test_rmse'].iloc[0]:.2f}")
    m4.metric("Test MAE", f"${reg_metrics['test_mae'].iloc[0]:.2f}")

    plot_coefs = coefs[coefs["term"] != "Intercept"].copy()
    plot_coefs["Significant"] = plot_coefs["p_value"].apply(lambda p: "p < 0.05" if p < 0.05 else "Not Significant")
    fig_reg = px.bar(
        plot_coefs.sort_values("coef"), x="coef", y="term", orientation="h",
        color="Significant", text_auto=".2f",
        title="OLS Regression Coefficients (Impact on Total Fare in $)",
        color_discrete_map={"p < 0.05": "#173254", "Not Significant": "#8C98A9"},
    )
    st.plotly_chart(fig_reg, use_container_width=True)
    st.dataframe(coefs, use_container_width=True)

with tab3:
    st.subheader("Operational Reliability & Cancellation Risk (N = 20,000)")
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        fig_can = px.bar(
            cancels, x="is_airport", y="cancel_rate_pct", text_auto=".2f",
            title="Cancellation Rate (%) by Zone Type (χ² = 6.50, p = 0.0388)",
            color="is_airport", color_discrete_sequence=["#1E6F6E", "#64748B"],
        )
        fig_can.update_layout(showlegend=False, yaxis_title="Cancellation Rate (%)")
        st.plotly_chart(fig_can, use_container_width=True)
    with col_c2:
        resp_melt = cancels.melt(
            id_vars="is_airport",
            value_vars=["rider_cancel_pct", "driver_cancel_pct"],
            var_name="Party", value_name="Share (%)",
        )
        fig_resp = px.bar(
            resp_melt, x="is_airport", y="Share (%)", color="Party", text_auto=".1f",
            title="Cancellation Responsibility Split",
            color_discrete_sequence=["#173254", "#D97706"],
        )
        st.plotly_chart(fig_resp, use_container_width=True)
    st.dataframe(cancels, use_container_width=True)

with tab4:
    st.subheader("Phased Action Plan & Biblical Worldview Synthesis")
    st.markdown(
        """
        1. **Implement a $6.50 Flat Airport Surcharge (100% Driver Pass-Through):** Lifts airport driver pay from $1.97 to $2.22/km and $1.20 to $1.34/min.
        2. **30-Day Controlled Pilot in Los Angeles:** LA already sustains a +$1.21 market premium. Guardrail: keep rider cancellations below 15.0%.
        3. **Biblical Worldview:**
           * *Fair Wages (1 Timothy 5:18; Luke 10:7):* Aligning pay with actual driver effort honors our workforce rather than exploiting them for top-line gross fares.
           * *Honest Scales (Proverbs 11:1):* Itemizing a transparent upfront airport fee beats hiding charges in opaque surge spikes.
        """
    )

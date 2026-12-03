import os
import sqlite3
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.formula.api as smf
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "rideshare.db")
QUERIES_DIR = os.path.join(BASE_DIR, "queries")
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)


def run_query(conn, filename):
    with open(os.path.join(QUERIES_DIR, filename), "r", encoding="utf-8") as f:
        return pd.read_sql_query(f.read(), conn)


def main():
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    baseline = run_query(conn, "01_baseline_check.sql")
    stream_a = run_query(conn, "02_all_requests.sql")
    stream_b = run_query(conn, "03_completed_paid_trips.sql")
    conn.close()

    print(f"Class Baseline -> Completed Trips: {baseline['completed_trips'].iloc[0]}, Mean Fare: ${baseline['mean_fare'].iloc[0]:.2f}")
    print(f"Stream A (All Requests): n = {len(stream_a)} (0 rows dropped)")
    print(f"Stream B (Completed & Paid): n = {len(stream_b)} ({len(stream_a) - len(stream_b)} rows dropped)")

    stream_b["requested_at"] = pd.to_datetime(stream_b["requested_at"])
    stream_b["hour"] = stream_b["requested_at"].dt.hour
    stream_b["is_weekend"] = stream_b["requested_at"].dt.dayofweek.isin([5, 6]).astype(int)

    # 1. Welch's Two-Sample t-Tests (Branches 1A & 2)
    ttest_rows = []
    for col, label in [
        ("total_fare", "Total Fare ($)"),
        ("distance_km", "Distance (km)"),
        ("duration_mins", "Duration (mins)"),
        ("rev_per_km", "Revenue / km ($/km)"),
        ("rev_per_min", "Revenue / min ($/min)"),
    ]:
        air = stream_b.loc[stream_b["is_airport"] == "Airport", col].dropna()
        non_air = stream_b.loc[stream_b["is_airport"] == "Non-Airport", col].dropna()
        t_stat, p_val = stats.ttest_ind(air, non_air, equal_var=False)
        ttest_rows.append({
            "metric_col": col,
            "metric": label,
            "airport_n": len(air),
            "airport_mean": round(air.mean(), 4),
            "airport_sd": round(air.std(), 4),
            "airport_median": round(air.median(), 4),
            "non_airport_n": len(non_air),
            "non_airport_mean": round(non_air.mean(), 4),
            "non_airport_sd": round(non_air.std(), 4),
            "non_airport_median": round(non_air.median(), 4),
            "diff_air_minus_non": round(air.mean() - non_air.mean(), 4),
            "t_stat": round(t_stat, 4),
            "p_value": p_val,
        })
    pd.DataFrame(ttest_rows).to_csv(os.path.join(DATA_DIR, "ttest_summary.csv"), index=False)

    # 2. Chi-Square Test on Cancellations (Branch 3)
    ct = pd.crosstab(stream_a["is_airport"], stream_a["status"])
    chi2, p_chi, dof, _ = stats.chi2_contingency(ct, correction=False)
    cancel_df = ct.reset_index()
    cancel_df["total_requests"] = cancel_df[["cancelled", "completed", "in_progress"]].sum(axis=1)
    cancel_df["cancel_rate_pct"] = (cancel_df["cancelled"] / cancel_df["total_requests"] * 100).round(2)

    resp = pd.crosstab(
        stream_a.loc[stream_a["status"] == "cancelled", "is_airport"],
        stream_a.loc[stream_a["status"] == "cancelled", "cancelled_by"],
        normalize="index",
    ).reset_index()
    resp["driver_cancel_pct"] = (resp["driver"] * 100).round(2)
    resp["rider_cancel_pct"] = (resp["rider"] * 100).round(2)
    cancel_df = cancel_df.merge(resp[["is_airport", "driver_cancel_pct", "rider_cancel_pct"]], on="is_airport")
    cancel_df["chi2_stat"] = round(chi2, 4)
    cancel_df["chi2_dof"] = dof
    cancel_df["chi2_p_value"] = round(p_chi, 6)
    cancel_df.to_csv(os.path.join(DATA_DIR, "cancellation_summary.csv"), index=False)

    # 3. Multiple Linear Regression (Branch 1B, 80/20 split, no leakage)
    train = stream_b.sample(frac=0.8, random_state=42)
    test = stream_b.drop(train.index)
    formula = (
        "total_fare ~ C(is_airport) + distance_km + surge_multiplier + "
        "C(city) + C(payment_method) + hour + is_weekend + "
        "rider_rating + rider_total_trips + driver_rating"
    )
    model = smf.ols(formula=formula, data=train).fit()
    preds = model.predict(test)

    pd.DataFrame({
        "term": model.params.index,
        "coef": model.params.values.round(4),
        "std_err": model.bse.values.round(4),
        "t_stat": model.tvalues.values.round(4),
        "p_value": model.pvalues.values,
    }).to_csv(os.path.join(DATA_DIR, "regression_coefficients.csv"), index=False)

    pd.DataFrame([{
        "train_n": len(train),
        "test_n": len(test),
        "train_r2": round(model.rsquared, 4),
        "test_r2": round(r2_score(test["total_fare"], preds), 4),
        "test_rmse": round(np.sqrt(mean_squared_error(test["total_fare"], preds)), 2),
        "test_mae": round(mean_absolute_error(test["total_fare"], preds), 2),
        "f_stat": round(model.fvalue, 2),
    }]).to_csv(os.path.join(DATA_DIR, "regression_metrics.csv"), index=False)
    print("Analysis complete. Outputs saved to data/.")


if __name__ == "__main__":
    main()

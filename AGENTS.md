# Project
BUS 310 RideShare analysis (Tanner Herrell & TJ).
Question: Do trips involving airport pickup or drop-off zones generate higher fares per kilometer and per minute driven compared to non-airport trips, and should RideShare prioritize airport zones through driver supply incentives or introduce an airport trip upcharge?
Segment: Trips where either pickup_location_id or dropoff_location_id has zone_type = 'airport' across all four cities (New York, Chicago, Los Angeles, Houston).

# Rules
- The database is read-only. Never try to change it.
- Save every SQL query I rely on as a .sql file in queries/.
- Run t-tests, chi-squared, and regression in Python (analysis/), not in SQL.
- After every filter or join, report n and how many rows were dropped.
- Before new work, reproduce the class baseline: 16,827 completed trips, mean fare $35.93, SD $26.44 (and our Stream B paid-trips baseline: n = 16,359, Airport n = 5,637).
- Exclude post-trip variables (base_fare, started_at, completed_at, duration_mins, payments.amount, reviews.rating) from predictive models to avoid data leakage.
- Never write passwords, tokens, or API keys into files.
- Keep requirements.txt and README.md up to date.

# Commands
- Install: pip install -r requirements.txt
- Run analysis: python analysis/01_run_analysis.py
- Dashboard: streamlit run app.py

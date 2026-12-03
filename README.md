# BUS 310 RideShare Final Project — Airport Trip Economics

**Authors:** Tanner Herrell & TJ  
**Business question:** Do trips involving airport pickup or drop-off zones generate higher fares per kilometer and per minute driven compared to non-airport trips, and should RideShare prioritize airport zones through driver supply incentives or introduce an airport trip upcharge?  
**Segment:** Trips where either `pickup_location_id` or `dropoff_location_id` has `zone_type = 'airport'` across all four cities (New York, Chicago, Los Angeles, Houston).  
**Live dashboard:** [Add your streamlit.app link here after deploying]

## Key Findings & Strategic Verdict
* **Gross Fare Illusion (Branch 1A):** Airport trips average **$51.02** vs. **$27.90** for non-airport trips (+$23.12, t = 57.25, p < 0.0001), but require nearly double the distance (**26.49 km** vs. **13.52 km**) and duration (**45.13 min** vs. **24.07 min**).
* **Driver Unit Economics Penalty (Branch 2):** Airport trips pay **$0.46 less per kilometer** ($1.97 vs. $2.43, t = -24.57, p < 0.0001) and **$0.17 less per minute** ($1.20 vs. $1.37, t = -14.85, p < 0.0001).
* **Pre-Trip Fare Prediction (Branch 1B):** Multiple Linear Regression achieves **Test R² = 0.8805** (MAE = $5.71, RMSE = $8.91) with zero data leakage, showing airport zones carry only a **+$1.07** intrinsic premium once distance and surge are controlled for.
* **Operational Reliability (Branch 3):** Airport trips cancel *less* often (**13.98%** vs. **15.27%**, χ² = 6.50, df = 2, p = 0.0388), confirming sticky rider demand.
* **Recommendation:** Introduce a transparent **$6.50 flat airport surcharge** passed 100% to drivers—piloted first in Los Angeles—to restore per-minute ($1.34/min) and per-kilometer ($2.22/km) parity.

## How to re-run this project
1. Create and activate a Python 3.12 virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # Mac / Linux:        source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Place the course `rideshare.db` file in the project root (it is gitignored so it is never pushed to GitHub).
4. Run the analysis script (reads `rideshare.db` read-only using the SQL in `queries/` and writes summary tables to `data/`):
   ```bash
   python analysis/01_run_analysis.py
   ```
5. Launch the dashboard:
   ```bash
   streamlit run app.py
   ```

## Project layout
* `queries/` — SQL queries (`01_baseline_check.sql`, `02_all_requests.sql`, `03_completed_paid_trips.sql`)
* `analysis/` — Python script for statistical tests and OLS regression (`01_run_analysis.py`)
* `data/` — small CSV result files read by the dashboard
* `app.py` — Streamlit dashboard
* `AGENTS.md` — standing instructions for AI coding tools
* `AI_DISCLOSURE.md` — AI tool used, prompt summary, and AI-built parts

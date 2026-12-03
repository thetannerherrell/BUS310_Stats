# AI Use Disclosure

* **AI Tool Used:** Google Gemini
* **Summary of Prompts Provided:**
  * Selected the Airport Trip Economics track and structured the central business question (metric, comparison, decision) and three branching hypotheses.
  * Wrote SQL queries (`queries/`) and Python statistical scripts (`analysis/01_run_analysis.py`) to run Welch's two-sample t-tests, Chi-Square test of independence, and pre-trip Multiple Linear Regression on `rideshare.db`.
  * Built the interactive Streamlit dashboard (`app.py`), `AGENTS.md`, `README.md`, and final report/presentation assets.
* **Parts Built by AI & Human Verification:**
  * Code in `queries/`, `analysis/01_run_analysis.py`, and `app.py` was drafted with Gemini.
  * All statistical tests were executed directly against the course `rideshare.db` SQLite database, cross-checked against Checkpoint 2 KNIME outputs (n = 16,359 completed & paid trips; Airport n = 5,637), and reviewed by Tanner Herrell and TJ.

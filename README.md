# Nesavu Handlooms – Data Science Assessment (JRBA Section 2)

Analysis of 2025 online orders, checkout A/B experiment, weekly order forecasting, and statistics helper testing for Nesavu Handlooms.

## How to Run

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # Mac/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Run each task from the repository root:

| Command | Purpose |
| :--- | :--- |
| `python analysis.py` | Clean order data, compute KPIs, run 4 SQL queries, save charts to `out/` |
| `python abtest.py` | Run A/B test checks (SRM, z-test, Welch t-test, Bonferroni segments) |
| `python forecast.py` | Fit weekly order OLS model, compare to baseline, forecast Pongal 2026 |
| `python -m pytest -v` | Run automated test suite across all 4 modules |

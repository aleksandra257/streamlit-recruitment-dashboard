# Recruitment KPI Dashboard (Streamlit)

An interactive recruitment analytics dashboard — the same kind of KPI
story as a Power BI report (hiring funnel, source effectiveness,
recruiter performance, budget) built on an open-source stack that
anyone can open in a browser without a Power BI license.

## Features

- **Live filters** — department, candidate source, applied-date range
  (sidebar), everything downstream recalculates instantly
- **KPI row** — applications, hires, hire rate, average days-to-hire,
  total hiring cost
- **Hiring funnel** — Applied → Screening → Interview → Offer → Hired
- **Applications & hires over time** — monthly trend line
- **Source effectiveness** — hire rate by candidate source
- **Hires by department** — bar chart
- **Recruiter leaderboard** — applications, hires, hire rate, average
  time-to-hire per recruiter
- **Raw data explorer** — filtered rows in a sortable table

## Project structure

```
streamlit-recruitment-dashboard/
├── app.py                  # the Streamlit app
├── data/
│   └── generate_data.py    # synthetic, analytics-ready recruitment dataset
├── .streamlit/
│   └── config.toml         # theme
└── requirements.txt
```

## Requirements

- Python 3.10+
- `streamlit`, `pandas`, `plotly`

## How to run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python3 data/generate_data.py   # generates data/recruitment_data.csv
streamlit run app.py
```

Then open the URL Streamlit prints (defaults to
[http://localhost:8501](http://localhost:8501)).

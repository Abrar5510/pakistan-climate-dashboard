# Pakistan Climate Dashboard

A Streamlit dashboard for comparing heatwaves across Pakistani cities: peak temperature, duration, deaths,
heatstroke cases, crop loss and water shortage, filtered by city and year, with CSV export.

Live: https://pakistan-heatwave-dashboard.streamlit.app

**Data:** `pakistan_heatwave_data.csv` (64 rows) is bundled with the repo. The app credits the Pakistan
Meteorological Department and Health Ministry, but the repo does not record the source documents, so check the
figures independently before citing them.

## Run locally

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## Files

- `dashboard.py`: the app
- `pakistan_heatwave_data.csv`: the data
- `.devcontainer/`: GitHub Codespaces setup

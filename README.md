# Pakistan Climate Dashboard

![Peak temperature and heatwave length for 16 cities, 2022 to 2025](docs/site.jpg)

A Streamlit dashboard for comparing heatwaves across Pakistani cities: peak temperature, duration, deaths,
heatstroke cases, crop loss and water shortage, filtered by city and year, with CSV export.

Live: https://pakistan-heatwave-dashboard.streamlit.app

**Data:** `pakistan_heatwave_data.csv` (64 rows) is bundled with the repo. The
repo does not record the source documents, so check the figures against the Pakistan Meteorological Department and
Health Ministry before citing them.

## Run locally

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

Test with `pip install pytest && pytest`.

## Files

- `dashboard.py`: the app
- `pakistan_heatwave_data.csv`: the data
- `.streamlit/config.toml`: light and dark theme
- `test_dashboard.py`: checks the totals, the filters and the empty states
- `.devcontainer/`: GitHub Codespaces setup

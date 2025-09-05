NYC RealCost — Household-Specific Cost of Living Index (NYC)

Overview

NYC RealCost builds a household-specific cost-of-living index for NYC, combining official CPI category series with local housing/utilities data and household budget shares. It ships with a reproducible pipeline and a Streamlit dashboard.

Quickstart

1) Requirements

- Python 3.10+
- macOS/Linux recommended

2) Setup

```bash
make venv
make install
```

3) Environment (optional but recommended)

- Obtain a free BLS API key and set it as an environment variable:

```bash
export BLS_API_KEY="YOUR_KEY_HERE"
```

4) Run the app

```bash
make app
```

5) Fetch sample data (WIP)

```bash
make data-bls START=2018 END=2025 SERIES="CUURS12ASA0,CUURS12ASAH1,CUURS12ASAF11"
make data-acs YEAR=2022
```

Project Structure

- src/nyc_coli/ — Python package (data ingest, index construction, utilities)
- app/ — Streamlit application
- data/raw, data/processed — Local data cache (gitignored)
- tests/ — Pytest-based tests
- notebooks/ — Exploration and EDA (optional)

Key Ideas

- Household archetypes by borough and income to tailor baskets
- Laspeyres-style index with category contribution decomposition
- Nowcast-ready structure (plug high-frequency series later)

Make Targets

- make venv — Create virtual environment
- make install — Install dependencies
- make app — Launch Streamlit app
- make data-bls — Download BLS CPI series (NYC area) to data/raw
- make data-acs — Download ACS PUMS household sample for NY (state 36)

Notes

- Large data files are not committed. See data/ folder. Configure API keys via environment variables.



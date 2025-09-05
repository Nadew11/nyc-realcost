PY ?= python3
PIP ?= $(PY) -m pip
VENV ?= .venv

.PHONY: venv install app test data-bls data-acs

venv:
	$(PY) -m venv $(VENV)
	. $(VENV)/bin/activate; $(PIP) install --upgrade pip

install:
	. $(VENV)/bin/activate; $(PIP) install -r requirements.txt
	. $(VENV)/bin/activate; $(PIP) install -e .

app:
	. $(VENV)/bin/activate; streamlit run app/app.py

test:
	. $(VENV)/bin/activate; pytest -q

# Example: make data-bls START=2018 END=2025 SERIES="CUURS12ASA0,CUURS12ASAH1"
data-bls:
	. $(VENV)/bin/activate; $(PY) -c "from src.nyc_coli.data_ingest.bls import fetch_bls_series_to_csv; fetch_bls_series_to_csv(series_ids='$(SERIES)'.split(','), start_year=int('$(START)'), end_year=int('$(END)'))"

# Example: make data-acs YEAR=2022
data-acs:
	. $(VENV)/bin/activate; $(PY) -c "from src.nyc_coli.data_ingest.acs import fetch_acs_pums_households_to_csv; fetch_acs_pums_households_to_csv(year=int('$(YEAR)'))"



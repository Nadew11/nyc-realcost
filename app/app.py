import os
import sys
from pathlib import Path
from typing import Dict, List

_repo_root = Path(__file__).resolve().parent.parent
_src = _repo_root / "src"
if _src.is_dir():
    _src_str = str(_src)
    if _src_str not in sys.path:
        sys.path.insert(0, _src_str)

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

from nyc_coli.data_ingest.bls import fetch_bls_series, NYC_CPI_SERIES_EXAMPLES
from nyc_coli.index.coli import compute_laspeyres_index, contribution_to_change

st.set_page_config(page_title="NYC RealCost", layout="wide")

st.title("NYC RealCost — Household Cost of Living")

st.markdown(
    "Pick a household type, income, and borough. We'll estimate a tailored cost-of-living index and show category contributions."
)


with st.sidebar:
    st.subheader("Setup")
    household = st.selectbox(
        "Household type",
        ["Single adult", "Couple no kids", "Family with kids", "Senior"],
        index=0,
        key="household_type",
    )
    income = st.number_input(
        "Household annual income ($)",
        min_value=10000,
        max_value=500000,
        value=80000,
        step=5000,
        key="household_income",
    )
    borough = st.selectbox(
        "Borough",
        ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"],
        index=1,
        key="borough",
    )

    st.divider()
    st.subheader("Data (BLS CPI)")
    api_key_default = os.environ.get("BLS_API_KEY", "")
    bls_api_key = st.text_input("BLS API Key (optional)", value=api_key_default, type="password", key="bls_api_key")
    if bls_api_key:
        os.environ["BLS_API_KEY"] = bls_api_key

    # Select CPI component series (exclude all-items for computation by default)
    selectable = {
        "Shelter": NYC_CPI_SERIES_EXAMPLES["shelter"],
        "Rent of primary residence": NYC_CPI_SERIES_EXAMPLES["rent_primary"],
        "Food at home": NYC_CPI_SERIES_EXAMPLES["food_home"],
        "Electricity": NYC_CPI_SERIES_EXAMPLES["electricity"],
    }
    default_selection = ["Rent of primary residence", "Food at home"]
    selected_labels = st.multiselect(
        "CPI components",
        list(selectable.keys()),
        default=default_selection,
        key="cpi_components",
    )
    selected_series_ids = [selectable[label] for label in selected_labels]

    start_year, end_year = st.select_slider(
        "Year range",
        options=list(range(2010, 2026)),
        value=(2018, 2024),
        key="year_range",
    )

    st.caption("Weights do not need to sum to 1; they will be normalized.")
    weight_inputs: Dict[str, float] = {}
    label_to_category = {
        "Shelter": "shelter",
        "Rent of primary residence": "rent",
        "Food at home": "food_home",
        "Electricity": "electricity",
    }
    for label in selected_labels:
        default_w = 0.20 if label != "Rent of primary residence" else 0.35
        cat = label_to_category[label]
        weight_inputs[cat] = st.number_input(
            f"Weight for {label}",
            min_value=0.0,
            max_value=1.0,
            value=float(default_w),
            step=0.01,
            key=f"weight_{cat}",
        )

    st.divider()
    run_fetch = st.button("Fetch CPI & Compute Index", type="primary", key="run_fetch_bls")
    run_synth = st.button("Run Synthetic Demo", key="run_synth_demo")

st.info("Select CPI components and click 'Fetch CPI & Compute Index' to build a tailored index. Or try the synthetic demo.")

def normalize_weights(raw: Dict[str, float]) -> Dict[str, float]:
    total = sum(v for v in raw.values() if v is not None)
    if total <= 0:
        return raw
    return {k: (v / total) for k, v in raw.items()}


def compute_from_bls(series_ids: List[str], start: int, end: int, weights_by_category: Dict[str, float]) -> Dict[str, pd.DataFrame]:
    sid_to_category = {
        NYC_CPI_SERIES_EXAMPLES["rent_primary"]: "rent",
        NYC_CPI_SERIES_EXAMPLES["food_home"]: "food_home",
        NYC_CPI_SERIES_EXAMPLES["electricity"]: "electricity",
        NYC_CPI_SERIES_EXAMPLES["shelter"]: "shelter",
    }
    df = fetch_bls_series(series_ids=series_ids, start_year=start, end_year=end)
    if df.empty:
        raise RuntimeError("No CPI data returned. Check API limits or selection.")
    tmp = df[df["series_id"].isin(sid_to_category.keys())].copy()
    tmp["category"] = tmp["series_id"].map(sid_to_category)
    price_df = tmp.rename(columns={"value": "index_value"})[["date", "category", "index_value"]]
    weights_norm = normalize_weights(weights_by_category)
    coli_df = compute_laspeyres_index(price_df, weights_norm)
    contrib_df = contribution_to_change(price_df, weights_norm)
    return {"price_df": price_df, "coli_df": coli_df, "contrib_df": contrib_df}


def compute_synthetic_demo() -> Dict[str, pd.DataFrame]:
    rng = pd.date_range("2022-01-01", periods=36, freq="MS")
    rent_idx = 100 * (1 + 0.004) ** np.arange(len(rng))
    food_idx = 100 * (1 + 0.002) ** np.arange(len(rng))
    electricity_idx = 100 * (1 + 0.006) ** np.arange(len(rng))
    rows = []
    for date, r, f, e in zip(rng, rent_idx, food_idx, electricity_idx):
        rows.append({"date": date, "category": "rent", "index_value": r})
        rows.append({"date": date, "category": "food_home", "index_value": f})
        rows.append({"date": date, "category": "electricity", "index_value": e})
    price_df = pd.DataFrame(rows)
    weights = {"rent": 0.35, "food_home": 0.10, "electricity": 0.05}
    coli_df = compute_laspeyres_index(price_df, weights)
    contrib_df = contribution_to_change(price_df, weights)
    return {"price_df": price_df, "coli_df": coli_df, "contrib_df": contrib_df}


if run_fetch:
    if not selected_series_ids:
        st.warning("Select at least one CPI component, then fetch again.")
    else:
        try:
            results = compute_from_bls(selected_series_ids, start_year, end_year, weight_inputs)
            st.session_state["price_df"] = results["price_df"]
            st.session_state["coli_df"] = results["coli_df"]
            st.session_state["contrib_df"] = results["contrib_df"]
            st.success("CPI fetched and index computed.")
        except Exception as e:
            st.error(f"Failed to fetch/compute: {e}")

if run_synth:
    results = compute_synthetic_demo()
    st.session_state["price_df"] = results["price_df"]
    st.session_state["coli_df"] = results["coli_df"]
    st.session_state["contrib_df"] = results["contrib_df"]
    st.info("Synthetic demo computed.")


coli_df = st.session_state.get("coli_df")
contrib_df = st.session_state.get("contrib_df")

col1, col2 = st.columns(2)
with col1:
    st.subheader("Tailored Cost of Living Index")
    if coli_df is not None and not coli_df.empty:
        fig = px.line(coli_df, x="date", y="coli", title="COLI (Base=100 at first date)")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(coli_df.tail(), use_container_width=True)
    else:
        st.caption("No index yet. Run a computation from the sidebar.")

with col2:
    st.subheader("Category Contributions to Monthly Change")
    if contrib_df is not None and not contrib_df.empty:
        # Keep last 12 months for readability
        recent_dates = sorted(contrib_df["date"].unique())[-12:]
        contrib_recent = contrib_df[contrib_df["date"].isin(recent_dates)]
        figc = px.bar(contrib_recent, x="date", y="contribution", color="category", title="Contributions (log-change shares)", barmode="stack")
        st.plotly_chart(figc, use_container_width=True)
        st.dataframe(contrib_recent.tail(), use_container_width=True)
    else:
        st.caption("No contributions yet. Run a computation from the sidebar.")



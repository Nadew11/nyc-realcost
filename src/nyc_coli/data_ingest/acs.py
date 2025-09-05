import os
from typing import Dict
import pandas as pd
import requests


def fetch_acs_pums_households(year: int, state_fips: str = "36") -> pd.DataFrame:
    """Fetch a minimal ACS PUMS 1-year household sample for a state (default NY=36).

    Returns a DataFrame with: SERIALNO, WGTP, HINCP, TEN, RNTP, PUMA, ADJINC.
    """
    base = f"https://api.census.gov/data/{year}/acs/acs1/pums"
    variables = ["SERIALNO", "WGTP", "HINCP", "TEN", "RNTP", "PUMA", "ADJINC"]
    params: Dict[str, str] = {
        "get": ",".join(variables),
        "for": f"state:{state_fips}",
    }
    resp = requests.get(base, params=params, timeout=60)
    resp.raise_for_status()
    rows = resp.json()
    cols = rows[0]
    df = pd.DataFrame(rows[1:], columns=cols)
    # Cast numeric columns
    for col in ["WGTP", "HINCP", "RNTP", "ADJINC", "PUMA"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def fetch_acs_pums_households_to_csv(year: int, out_dir: str = "data/raw") -> str:
    os.makedirs(out_dir, exist_ok=True)
    df = fetch_acs_pums_households(year=year)
    out_path = os.path.join(out_dir, f"acs_pums_households_ny_{year}.csv")
    df.to_csv(out_path, index=False)
    return out_path



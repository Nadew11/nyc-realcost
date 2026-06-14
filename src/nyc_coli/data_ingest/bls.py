import os
from typing import List, Dict, Any
import requests
import pandas as pd


NYC_CPI_SERIES_EXAMPLES = {
    # All items, NYC area (unadjusted)
    "all_items": "CUURS12ASA0",
    # Shelter, Rent of primary residence, Food at home
    "shelter": "CUURS12ASA0L2",
    "rent_primary": "CUURS12ASAH1",
    "food_home": "CUURS12ASAF11",
    "electricity": "CUURS12ASAE1E",
}


def fetch_bls_series(series_ids: List[str], start_year: int, end_year: int) -> pd.DataFrame:
    """Fetch BLS CPI series for given series IDs and year range.

    Requires optional env var BLS_API_KEY. Without it, BLS allows limited unauthenticated usage.
    Returns a tidy DataFrame with columns: series_id, date, value.
    """
    api_key = os.environ.get("BLS_API_KEY")
    url = "https://api.bls.gov/publicAPI/v2/timeseries/data/"
    payload: Dict[str, Any] = {
        "seriesid": series_ids,
        "startyear": str(start_year),
        "endyear": str(end_year),
    }
    if api_key:
        payload["registrationkey"] = api_key

    response = requests.post(url, json=payload, timeout=60)
    response.raise_for_status()
    data = response.json()
    status = data.get("status")
    if status != "REQUEST_SUCCEEDED":
        messages = data.get("message") or []
        if isinstance(messages, list):
            detail = " ".join(str(m) for m in messages)
        else:
            detail = str(messages)
        raise RuntimeError(f"BLS API returned {status!r}: {detail}".strip())

    series_list = data.get("Results", {}).get("series", [])
    records: List[Dict[str, Any]] = []
    for series in series_list:
        sid = series["seriesID"]
        for item in series["data"]:
            year = int(item["year"])
            period = item["period"]  # e.g., M01..M12
            if not period.startswith("M"):
                continue
            month = int(period[1:])
            value = float(item["value"]) if item["value"] != "" else None
            records.append({
                "series_id": sid,
                "date": pd.Timestamp(year=year, month=month, day=1),
                "value": value,
            })
    df = pd.DataFrame.from_records(records).sort_values(["series_id", "date"]).reset_index(drop=True)
    return df


def fetch_bls_series_to_csv(series_ids: List[str], start_year: int, end_year: int, out_dir: str = "data/raw") -> str:
    """Fetch series and write a CSV file per call. Returns the output path."""
    os.makedirs(out_dir, exist_ok=True)
    df = fetch_bls_series(series_ids=series_ids, start_year=start_year, end_year=end_year)
    out_path = os.path.join(out_dir, f"bls_cpi_{start_year}_{end_year}.csv")
    df.to_csv(out_path, index=False)
    return out_path



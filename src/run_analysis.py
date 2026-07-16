"""County Durham EPC retrofit-priority pipeline.

This module does not estimate observed postcode fuel poverty. It creates a
relative EPC retrofit-priority screen from domestic Energy Performance
Certificate records and reports local-authority fuel-poverty, consumption and
IMD statistics separately as context.
"""
from __future__ import annotations

import argparse
import base64
import io
import os
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import requests
from dotenv import load_dotenv

LA_CODE = "E06000047"
EPC_URL = "https://epc.opendatacommunities.org/api/v1/domestic/search"


def _normalise_postcode(series: pd.Series) -> pd.Series:
    return series.astype("string").str.upper().str.strip().str.replace(r"\s+", " ", regex=True)


def fetch_epc_records(local_authority: str = LA_CODE, page_size: int = 5000) -> pd.DataFrame:
    """Fetch domestic EPC certificate records using user-supplied credentials."""
    load_dotenv()
    email = os.getenv("EPC_EMAIL")
    api_key = os.getenv("EPC_API_KEY")
    if not email or not api_key:
        raise RuntimeError("Set EPC_EMAIL and EPC_API_KEY in a local .env file.")
    if not 1 <= page_size <= 5000:
        raise ValueError("page_size must be between 1 and 5000")

    token = base64.b64encode(f"{email}:{api_key}".encode()).decode()
    headers = {"Accept": "text/csv", "Authorization": f"Basic {token}"}
    frames: list[pd.DataFrame] = []
    search_after: str | None = None

    while True:
        params = {"local-authority": local_authority, "size": page_size}
        if search_after:
            params["search-after"] = search_after
        response = requests.get(EPC_URL, headers=headers, params=params, timeout=120)
        response.raise_for_status()
        page = pd.read_csv(io.StringIO(response.text), low_memory=False)
        if not page.empty:
            frames.append(page)
        search_after = response.headers.get("X-Next-Search-After")
        if not search_after:
            break

    if not frames:
        raise RuntimeError("The EPC API returned no records.")
    records = pd.concat(frames, ignore_index=True)
    if "lmk-key" in records.columns:
        records = records.drop_duplicates("lmk-key")
    return records


def prepare_latest_properties(records: pd.DataFrame) -> pd.DataFrame:
    """Retain the latest certificate for each property identifier and engineer QA fields."""
    required = {
        "lmk-key", "building-reference-number", "postcode", "inspection-date",
        "current-energy-rating", "current-energy-efficiency", "potential-energy-efficiency"
    }
    missing = required.difference(records.columns)
    if missing:
        raise ValueError(f"Missing EPC columns: {sorted(missing)}")

    df = records.copy()
    df["inspection-date"] = pd.to_datetime(df["inspection-date"], errors="coerce")
    df["current-energy-efficiency"] = pd.to_numeric(df["current-energy-efficiency"], errors="coerce")
    df["potential-energy-efficiency"] = pd.to_numeric(df["potential-energy-efficiency"], errors="coerce")
    df["postcode"] = _normalise_postcode(df["postcode"])
    brn = df["building-reference-number"].astype("string").str.strip()
    df["property_id"] = brn.where(brn.notna() & brn.ne(""), df["lmk-key"].astype("string"))
    df = df.dropna(subset=["postcode", "property_id", "inspection-date"])
    df = df.sort_values(["property_id", "inspection-date", "lmk-key"]).drop_duplicates("property_id", keep="last")

    rating = df["current-energy-rating"].astype("string").str.upper().str.strip()
    df["is_epc_efg"] = rating.isin(["E", "F", "G"]).astype(int)
    raw_gap = df["potential-energy-efficiency"] - df["current-energy-efficiency"]
    df["improvement_gap"] = raw_gap.where(raw_gap.between(0, 100))
    df["qa_gap_outlier"] = (~raw_gap.between(0, 100)) & raw_gap.notna()
    return df


def build_postcode_screen(latest: pd.DataFrame, min_properties: int = 20) -> pd.DataFrame:
    """Build the relative postcode-level EPC retrofit-priority screen."""
    grouped = (
        latest.groupby("postcode", as_index=False)
        .agg(
            properties=("property_id", "count"),
            share_epc_efg=("is_epc_efg", "mean"),
            mean_current_efficiency=("current-energy-efficiency", "mean"),
            mean_potential_efficiency=("potential-energy-efficiency", "mean"),
            mean_valid_improvement_gap=("improvement_gap", "mean"),
            flagged_gap_records=("qa_gap_outlier", "sum"),
        )
    )
    grouped = grouped[grouped["properties"] >= min_properties].copy()
    gap_max = grouped["mean_valid_improvement_gap"].max()
    gap_component = grouped["mean_valid_improvement_gap"].div(gap_max if gap_max > 0 else 1).fillna(0)

    # The archived workflow used two 0.40 terms that were identical in this
    # dataset: EPC bands E-G correspond to efficiency scores below 55.
    # The same published ranking is expressed transparently as a two-component index.
    grouped["priority_score"] = 0.80 * grouped["share_epc_efg"] + 0.20 * gap_component
    grouped["priority_band"] = pd.qcut(
        grouped["priority_score"], 5,
        labels=["Very Low", "Low", "Medium", "High", "Very High"],
        duplicates="drop",
    )
    return grouped.sort_values("priority_score", ascending=False).reset_index(drop=True)


def validate_output(df: pd.DataFrame) -> None:
    if df.empty:
        raise ValueError("No postcode groups passed the minimum-property threshold.")
    if not df["priority_score"].between(0, 1).all():
        raise ValueError("Priority scores must lie between 0 and 1.")
    if df["postcode"].duplicated().any():
        raise ValueError("Duplicate postcodes found in final output.")
    if (df["properties"] < 20).any():
        raise ValueError("A postcode below the 20-property threshold entered the output.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-csv", type=Path, help="Existing EPC CSV; omit to use the live API")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/live"))
    parser.add_argument("--min-properties", type=int, default=20)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    records = pd.read_csv(args.input_csv, low_memory=False) if args.input_csv else fetch_epc_records()
    latest = prepare_latest_properties(records)
    result = build_postcode_screen(latest, min_properties=args.min_properties)
    validate_output(result)

    latest.to_csv(args.output_dir / "latest_property_records.csv", index=False)
    result.to_csv(args.output_dir / "postcode_priority_screen.csv", index=False)
    print(f"Latest property records: {len(latest):,}")
    print(f"Ranked postcode groups: {len(result):,}")
    print(result.head(10)[["postcode", "properties", "priority_score"]].to_string(index=False))


if __name__ == "__main__":
    main()

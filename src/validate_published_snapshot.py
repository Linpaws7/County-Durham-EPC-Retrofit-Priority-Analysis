from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
summary = pd.read_csv(ROOT / "outputs/tables/published_summary.csv")
top = pd.read_csv(ROOT / "outputs/tables/published_top20_postcodes.csv")
bands = pd.read_csv(ROOT / "outputs/tables/published_priority_band_counts.csv")

assert int(summary.loc[0, "postcode_groups_min_20_properties"]) == 4429
assert int(bands["postcode_count"].sum()) == 4429
assert top["rank"].tolist() == list(range(1, 21))
assert top["priority_score"].is_monotonic_decreasing
assert top.iloc[0]["postcode"] == "DH1 5HG"
assert top["priority_score"].between(0, 1).all()
print("Published snapshot validation passed.")

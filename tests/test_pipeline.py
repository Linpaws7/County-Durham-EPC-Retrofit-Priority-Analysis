import pandas as pd
from src.run_analysis import prepare_latest_properties, build_postcode_screen, validate_output


def sample_records():
    rows=[]
    for pcode, n, rating, current, potential in [
        ("DH1 1AA",20,"E",50,75),
        ("DH1 1AB",20,"C",70,80),
    ]:
        for i in range(n):
            rows.append({
                "lmk-key": f"{pcode}-{i}",
                "building-reference-number": f"{pcode}-{i}",
                "postcode": pcode,
                "inspection-date": "2026-01-01",
                "current-energy-rating": rating,
                "current-energy-efficiency": current,
                "potential-energy-efficiency": potential,
            })
    return pd.DataFrame(rows)


def test_build_screen():
    latest=prepare_latest_properties(sample_records())
    out=build_postcode_screen(latest)
    validate_output(out)
    assert len(out)==2
    assert out.iloc[0]["postcode"]=="DH1 1AA"
    assert out["priority_score"].between(0,1).all()


def test_latest_certificate_selected():
    df=sample_records()
    old=df.iloc[[0]].copy()
    old["lmk-key"]="old"
    old["inspection-date"]="2020-01-01"
    old["current-energy-rating"]="G"
    out=prepare_latest_properties(pd.concat([df,old],ignore_index=True))
    assert len(out)==40


def test_outlier_gap_flagged():
    df=sample_records().iloc[[0]].copy()
    df["potential-energy-efficiency"]=500
    out=prepare_latest_properties(df)
    assert bool(out.iloc[0]["qa_gap_outlier"])
    assert pd.isna(out.iloc[0]["improvement_gap"])

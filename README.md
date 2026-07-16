# County Durham EPC Retrofit Priority Screening

A postcode-level analytical screen of domestic Energy Performance Certificate (EPC) records in County Durham.

> **Scope:** This project identifies concentrations of inefficient EPC-rated housing stock and modelled retrofit headroom. It does **not** estimate observed postcode fuel poverty and should not be used to determine household eligibility or funding decisions.

## Headline published snapshot

The archived June 2026 run reported:

- **299,445** domestic EPC certificate rows retrieved
- **233,972** latest property records retained
- **4,429** postcode groups ranked after requiring at least 20 properties
- **28,921** retained properties in EPC bands E, F or G
- Highest relative-priority postcode group: **DH1 5HG**

The first five postcode groups in the published ranking were **DH1 5HG, DL13 5AA, DL15 8AT, DL15 8AS and TS27 4SL**.

## What the score measures

The postcode score combines:

1. **80% - share of properties in EPC bands E, F or G**
2. **20% - normalised mean valid improvement gap** between potential and current EPC efficiency

Priority bands are County Durham quintiles. They are relative labels, not national or clinical-style thresholds.

## Why the project was relabelled

The fuel-poverty, gas, electricity and deprivation values in the original workflow were local-authority-level context and were identical for every County Durham postcode. They could not distinguish postcode groups. The public version therefore uses the accurate label **EPC retrofit priority screening** and keeps fuel poverty as contextual evidence rather than as a postcode model input.

## Repository structure

```text
.
├── data/
│   ├── published/       # June 2026 result snapshot
│   └── raw/             # instructions only; credentials/raw files are not committed
├── docs/                # methodology, limitations, sources and data dictionary
├── notebooks/           # executed published-results notebook
├── outputs/
│   ├── figures/         # publication-ready figures
│   └── tables/          # published result tables
├── reports/             # technical report in DOCX and PDF
├── src/                 # corrected reusable EPC pipeline and validation
├── tests/               # automated unit tests
└── .github/workflows/   # Python CI
```

## Explore the published results

```bash
pip install -r requirements.txt
jupyter notebook notebooks/01_published_results.ipynb
```

## Run the EPC pipeline

Register for EPC open-data access, copy `.env.example` to `.env`, and add your credentials:

```bash
python src/run_analysis.py
```

Or use a previously downloaded domestic EPC CSV:

```bash
python src/run_analysis.py --input-csv path/to/domestic_epc.csv
```

Live outputs are written separately and are ignored by Git so they cannot overwrite the June 2026 published snapshot.

## Verified official context

The accompanying context table records County Durham's 2023 DESNZ fuel-poverty estimate, 2024 domestic electricity and gas statistics, and 2025 IMD summary indicators. These figures are **not used in the postcode score**.

## Limitations

EPCs are administrative certificates, not a complete current census of occupied homes. They use standard occupancy assumptions and do not observe income, bills, tenure or household vulnerability. See [`docs/limitations.md`](docs/limitations.md).

## Author

**Swapnil Bhagat**  
MSc Data Science  
GitHub: [Linpaws7](https://github.com/Linpaws7)

## Licence

Code is released under the MIT Licence. Source data remain subject to the licences and terms of the original public-data providers.

# Raw data

Raw EPC certificate records are not redistributed in this repository. The EPC open-data service requires user registration and credentials.

Use either:

```bash
python src/run_analysis.py
```

with `EPC_EMAIL` and `EPC_API_KEY` in a local `.env`, or:

```bash
python src/run_analysis.py --input-csv path/to/domestic_epc.csv
```

The official local-authority context workbooks are linked in `docs/data_sources.md`; they are not required to calculate the postcode priority score.

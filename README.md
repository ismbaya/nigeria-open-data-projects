# Nigeria open-data projects

Three end-to-end analyses by **Simon Mbaya James** (Data Analyst | MEAL Specialist) using public data from the
[Humanitarian Data Exchange](https://data.humdata.org). Each one goes from raw download to cleaned data,
SQL and/or Python analysis, charts and a written finding.

| # | Project | Skills | Data |
|---|---------|--------|------|
| 1 | [Where the aid goes: need vs funding in North-East Nigeria](01-aid-funding/) | SQL (CTEs, joins, window functions), SQLite, Power BI data model + DAX | OCHA FTS, Humanitarian Needs Overview 2024-2025 |
| 2 | [A decade of displacement (2014 to 2026)](02-displacement/) | Python, pandas, data cleaning, time series, matplotlib | IOM Displacement Tracking Matrix |
| 3 | [Child health gaps by state](03-child-health/) | SQL, Python, composite index, correlation | Nigeria DHS 2013, 2018, 2024 |

## Run it

```bash
pip install pandas matplotlib
python get_data.py                      # downloads 7 public CSVs into data/raw (about 6 MB)
python 01-aid-funding/build_db.py && python 01-aid-funding/run_analysis.py && python 01-aid-funding/export_powerbi.py
python 02-displacement/analysis.py
python 03-child-health/build_db.py && python 03-child-health/analysis.py
```

Outputs (CSV tables and PNG charts) are written to each project's `outputs/` folder.

## Data notes
All data is public and aggregated (no personal data). Figures are as published by OCHA, IOM and the DHS Program
on HDX at the time of download (December 2026); later updates may change them slightly.

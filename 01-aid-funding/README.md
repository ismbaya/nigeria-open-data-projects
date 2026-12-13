# Where the aid goes: humanitarian need vs funding in North-East Nigeria

**Question.** Nigeria's humanitarian plan asked for US$910 million in 2025. Which sectors and which LGAs were left furthest behind when the money did not come?

**Data.** OCHA Humanitarian Needs Overview (people in need by LGA and sector, 2024 and 2025, 65 LGAs in Borno, Adamawa and Yobe) and OCHA Financial Tracking Service (requirements and funding by year and cluster, plus 2026 funding flows), via HDX.

**Method.**
1. `build_db.py` cleans the CSVs (drops HXL tag rows, keeps LGA totals, maps needs sector codes to FTS cluster names) and loads five tables into SQLite (`aid.db`).
2. `analysis.sql` holds six named queries: funding gap by year, US$ per person in need by sector (CTE + join + `RANK()`), state change 2024 to 2025 (conditional aggregation), LGA hotspots (share of state with `SUM() OVER (PARTITION BY)`), biggest LGA changes (self-join), donor concentration (running share with `SUM() OVER (ORDER BY)`).
3. `run_analysis.py` runs every query, saves results to `outputs/` and draws the charts.
4. `export_powerbi.py` writes a star schema (`powerbi/dim_*.csv`, `fact_*.csv`) and `powerbi/measures.dax` for the Power BI report.

**Findings.**
- 2025 was the worst-funded year in a decade: 31.6% funded, a US$623 million gap (2021: 71%).
- Money per person in need varied 120-fold by sector: Camp Coordination US$0.14, Shelter US$2.28, WASH US$2.58, against Nutrition US$17.31 and Food Security US$15.05.
- Maiduguri (450,000) and Jere (425,000) hold 23% of Borno's people in need. Yobe was the only state where need rose between plans (+8.5%), led by Fune and Potiskum.
- One donor provided 64% of 2026 funding recorded so far, and the top three 80%: a concentration risk for the response.

**Limits.** Sector people-in-need figures overlap (one person can need several sectors), so they are not added together. 2026 funding is part-year.

![Funding gap](outputs/chart1_funding_gap.png)
![US$ per person in need](outputs/chart2_usd_per_person.png)
![LGA hotspots](outputs/chart3_lga_hotspots.png)

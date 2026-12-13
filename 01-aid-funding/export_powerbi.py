"""Export a small star schema from aid.db for the Power BI dashboard (powerbi/*.csv)."""
import sqlite3
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "powerbi"; OUT.mkdir(exist_ok=True)
con = sqlite3.connect(HERE / "aid.db")
q = {
    "dim_lga": "SELECT DISTINCT lga_pcode, lga, state FROM hno_lga",
    "dim_cluster": "SELECT cluster_code, cluster FROM cluster_map UNION ALL SELECT 'ALL', 'All sectors (inter-sector)'",
    "fact_need": "SELECT year, lga_pcode, cluster_code, people_in_need, people_targeted FROM hno_lga",
    "fact_cluster_funding": """SELECT f.year, m.cluster_code, f.cluster, f.requirements, f.funding
                               FROM fts_cluster f LEFT JOIN cluster_map m ON m.cluster = f.cluster""",
    "fact_plan": "SELECT year, code, name, requirements, funding FROM fts_plan",
    "fact_flows_2026": "SELECT date, donor, recipient, cluster, amount_usd, status FROM fts_flows WHERE destPlanCode='HNGA26'",
}
for name, sql in q.items():
    df = pd.read_sql_query(sql, con); df.to_csv(OUT / f"{name}.csv", index=False)
    print(name, len(df))

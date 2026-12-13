"""Load OCHA needs (HNO) and FTS funding CSVs into a SQLite database: aid.db."""
import sqlite3
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
DB = Path(__file__).with_name("aid.db")
STATES = {"NG002": "Adamawa", "NG008": "Borno", "NG036": "Yobe"}
# HNO cluster codes -> FTS cluster names, so need and money can be joined
CLUSTERS = {"FSC": "Food Security", "HEA": "Health", "NUT": "Nutrition",
            "WSH": "Water and Sanitation", "SHL": "Emergency Shelter and NFI",
            "PRO": "Protection", "EDU": "Education",
            "CCM": "Camp Coordination and Camp Management",
            "ERY": "Early Recovery and Livelihoods"}

def hno(year: int) -> pd.DataFrame:
    d = pd.read_csv(RAW / f"nga_hpc_needs_{year}.csv", skiprows=[1])  # row 2 = HXL tags
    d = d[(d["Category"] == "total") & d["Admin 2 PCode"].notna()]
    d = d[d["Cluster"].isin(["ALL", *CLUSTERS])]
    out = pd.DataFrame({
        "year": year,
        "state": d["Admin 2 PCode"].str[:5].map(STATES),
        "lga_pcode": d["Admin 2 PCode"], "lga": d["Admin 2 Name"],
        "cluster_code": d["Cluster"],
        "people_in_need": pd.to_numeric(d["In Need"], errors="coerce"),
        "people_targeted": pd.to_numeric(d["Targeted"], errors="coerce"),
    })
    return out.dropna(subset=["people_in_need"])

def main():
    con = sqlite3.connect(DB)
    pd.concat([hno(2024), hno(2025)]).to_sql("hno_lga", con, if_exists="replace", index=False)
    pd.DataFrame(CLUSTERS.items(), columns=["cluster_code", "cluster"]).to_sql(
        "cluster_map", con, if_exists="replace", index=False)
    plan = pd.read_csv(RAW / "fts_requirements_funding_nga.csv")
    plan = plan[plan["requirements"].notna() & (plan["year"] >= 2016)]
    plan[["year", "code", "name", "requirements", "funding"]].to_sql(
        "fts_plan", con, if_exists="replace", index=False)
    cl = pd.read_csv(RAW / "fts_requirements_funding_cluster_nga.csv")
    cl = cl[cl["requirements"].notna()]
    cl[["year", "cluster", "requirements", "funding"]].to_sql(
        "fts_cluster", con, if_exists="replace", index=False)
    fl = pd.read_csv(RAW / "fts_incoming_funding_nga.csv")
    fl = fl.rename(columns={"srcOrganization": "donor", "destGlobalClusters": "cluster",
                            "amountUSD": "amount_usd", "destOrganization": "recipient"})
    fl[["date", "budgetYear", "donor", "recipient", "cluster", "amount_usd", "status",
        "destPlanCode"]].to_sql("fts_flows", con, if_exists="replace", index=False)
    for t in ["hno_lga", "fts_plan", "fts_cluster", "fts_flows"]:
        print(t, con.execute(f"select count(*) from {t}").fetchone()[0], "rows")
    con.close()

if __name__ == "__main__":
    main()

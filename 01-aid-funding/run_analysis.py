"""Run every query in analysis.sql, save results as CSV (Power BI-ready) and draw the charts."""
import re, sqlite3, sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "common"))
from style import setup, source, NAVY, TEAL, BRASS, SLATE, LIGHT
import matplotlib.pyplot as plt

OUT = HERE / "outputs"; OUT.mkdir(exist_ok=True)
SRC = "Source: OCHA Financial Tracking Service and Humanitarian Needs Overview, via HDX. Analysis: Simon Mbaya James"

def run_queries():
    con = sqlite3.connect(HERE / "aid.db")
    sql = (HERE / "analysis.sql").read_text()
    res = {}
    for name, body in re.findall(r"-- name: (\w+)\n(.*?)(?=\n-- name:|\Z)", sql, re.S):
        df = pd.read_sql_query(body, con)
        df.to_csv(OUT / f"{name}.csv", index=False)
        res[name] = df
        print(f"\n== {name}\n{df.to_string(index=False)}")
    return res

def charts(r):
    setup()
    # 1. Funding gap over time
    d = r["q1_funding_gap_by_year"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(d.year, d.required_usd_m, color=LIGHT, label="Required")
    ax.bar(d.year, d.funded_usd_m, color=TEAL, label="Funded")
    for x, f, p in zip(d.year, d.funded_usd_m, d.pct_funded):
        ax.text(x, f + 15, f"{p:.0f}%", ha="center", fontsize=8, color=NAVY)
    ax.set_title("Nigeria humanitarian plan: required vs funded (US$ millions)")
    ax.set_xticks(d.year); ax.legend(frameon=False, loc="upper left")
    source(fig, SRC); fig.savefig(OUT / "chart1_funding_gap.png"); plt.close(fig)
    # 2. Dollars per person in need by sector, 2025
    d = r["q2_cluster_need_vs_money_2025"].sort_values("usd_received_per_person_in_need")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    cols = [BRASS if i < 3 else NAVY for i in range(len(d))]
    ax.barh(d.cluster, d.usd_received_per_person_in_need, color=cols)
    for y, v in enumerate(d.usd_received_per_person_in_need):
        ax.text(v + 0.3, y, f"${v:.2f}", va="center", fontsize=8)
    ax.set_title("2025: US$ received per person in need, by sector")
    ax.grid(axis="y", visible=False)
    source(fig, SRC); fig.savefig(OUT / "chart2_usd_per_person.png"); plt.close(fig)
    # 3. LGA hotspots
    d = r["q4_lga_hotspots_2025"].iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(d.lga + " (" + d.state + ")", d.people_in_need / 1e3, color=NAVY)
    ax.set_title("2025: the 10 LGAs with the most people in need (thousands)")
    ax.grid(axis="y", visible=False)
    source(fig, SRC); fig.savefig(OUT / "chart3_lga_hotspots.png"); plt.close(fig)

if __name__ == "__main__":
    charts(run_queries())

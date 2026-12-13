"""Run the SQL, then build a child-health gap index and test what goes with it (Python)."""
import re, sqlite3, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "common"))
from style import setup, source, NAVY, TEAL, BRASS, SLATE, LIGHT
import matplotlib.pyplot as plt

OUT = HERE / "outputs"; OUT.mkdir(exist_ok=True)
SRC = "Source: Nigeria Demographic and Health Surveys (DHS Program), via HDX. Analysis: Simon Mbaya James"

con = sqlite3.connect(HERE / "health.db")
res = {}
for name, body in re.findall(r"-- name: (\w+)\n(.*?)(?=\n-- name:|\Z)", (HERE / "analysis.sql").read_text(), re.S):
    res[name] = pd.read_sql_query(body, con)
    res[name].to_csv(OUT / f"{name}.csv", index=False)
    if name != "q5_state_wide_2024":
        print(f"\n== {name}\n{res[name].to_string(index=False)}")

# Child-health gap index: average z-score of four "bad" outcomes (higher = worse).
w = res["q5_state_wide_2024"].copy()
parts = {"u5mr": 1, "stunted": 1, "fully_vaccinated": -1, "facility_delivery": -1}
z = pd.DataFrame({k: s * (w[k] - w[k].mean()) / w[k].std() for k, s in parts.items()})
w["gap_index"] = z.mean(axis=1).round(2)
w = w.sort_values("gap_index", ascending=False)
w["rank_worst"] = range(1, len(w) + 1)
w.to_csv(OUT / "gap_index_2024.csv", index=False)
print("\n== gap index (top 10 worst, bottom 5)\n",
      w[["rank_worst", "state", "zone", "gap_index", "u5mr", "stunted", "fully_vaccinated", "facility_delivery"]]
      .iloc[np.r_[0:10, -5:0]].to_string(index=False))

# What goes with the gap? Correlations across the 37 states.
corr = w[["gap_index", "women_secondary_edu", "electricity", "slept_under_itn"]].corr()["gap_index"].drop("gap_index").round(2)
print("\n== correlation with gap index\n", corr.to_string())
corr.to_csv(OUT / "correlations.csv")
slope, intercept = np.polyfit(w.women_secondary_edu, w.u5mr, 1)
r = np.corrcoef(w.women_secondary_edu, w.u5mr)[0, 1]
print(f"\nU5MR vs women's secondary education: r = {r:.2f}; each +10 pts of education ~ {abs(10*slope):.1f} fewer deaths per 1,000")

# Charts
setup()
north = w.zone.str.startswith("North")
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.scatter(w.women_secondary_edu, w.u5mr, s=36, c=np.where(north, NAVY, TEAL), alpha=.9)
xs = np.linspace(w.women_secondary_edu.min(), w.women_secondary_edu.max(), 50)
ax.plot(xs, intercept + slope * xs, color=BRASS, lw=1.6)
for _, row in w[w.rank_worst.le(4) | w.rank_worst.ge(len(w) - 1)].iterrows():
    ax.annotate(row.state, (row.women_secondary_edu, row.u5mr), xytext=(4, 3), textcoords="offset points", fontsize=8)
ax.set_xlabel("Women with secondary or higher education (%)"); ax.set_ylabel("Under-5 deaths per 1,000 births")
ax.set_title(f"Where more women are educated, fewer children die (r = {r:.2f})")
source(fig, SRC + "   Navy = northern states, teal = southern states")
fig.savefig(OUT / "chart1_education_vs_u5mr.png"); plt.close(fig)

d = res["q3_vaccination_change_2013_2024"].sort_values("change_pts")
fig, ax = plt.subplots(figsize=(8, 6.8))
ax.hlines(d.state, d.pct_2013, d.pct_2024, color=LIGHT, lw=2)
ax.scatter(d.pct_2013, d.state, color=SLATE, s=22, label="2013", zorder=3)
ax.scatter(d.pct_2024, d.state, color=np.where(d.change_pts >= 0, TEAL, BRASS), s=30, label="2024", zorder=3)
ax.set_title("Children fully vaccinated (%), 2013 to 2024, by state")
ax.legend(frameon=False, loc="lower right"); ax.tick_params(axis="y", labelsize=7.5); ax.grid(axis="y", visible=False)
source(fig, SRC + "   Brass = coverage fell")
fig.savefig(OUT / "chart2_vaccination_change.png"); plt.close(fig)

t = w.head(12).iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.barh(t.state, t.gap_index, color=NAVY)
ax.set_title("Child-health gap index, 2024: the 12 states furthest behind")
ax.set_xlabel("Average z-score (under-5 deaths, stunting, no full vaccination, home births)")
ax.grid(axis="y", visible=False)
source(fig, SRC); fig.savefig(OUT / "chart3_gap_index.png"); plt.close(fig)

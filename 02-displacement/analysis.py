# %% [markdown]
# # A decade of displacement in Nigeria (IOM DTM, 2014 to 2026)
# Python (pandas + matplotlib) analysis of IOM Displacement Tracking Matrix data from HDX.
# Questions:
# 1. How has the number of internally displaced people (IDPs) changed since 2014?
# 2. Is the crisis still concentrated in the North-East, or spreading?
# 3. Which states and LGAs hold most IDPs now, and where is displacement growing fastest?
# 4. What data-quality issues must be handled before reporting?

# %%
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent if "__file__" in globals() else Path.cwd()
sys.path.insert(0, str(HERE.parent / "common"))
from style import setup, source, NAVY, TEAL, BRASS, SLATE, LIGHT
import matplotlib.pyplot as plt

RAW = HERE.parent / "data" / "raw" / "nga-iom-dtm-admin0-2.csv"
OUT = HERE / "outputs"; OUT.mkdir(exist_ok=True)
SRC = "Source: IOM Displacement Tracking Matrix (DTM) Nigeria, via HDX. Analysis: Simon Mbaya James"
REGION = {"Lake Chad Basin Crisis": "North-East", "North Central and North West": "North-Central & North-West"}

# %% Load and clean
df = pd.read_csv(RAW, parse_dates=["reportingDate"])
df["region"] = df["operation"].map(REGION)
df["idps"] = pd.to_numeric(df["numPresentIdpInd"], errors="coerce")
# Data-quality fix 1: some rounds report 0 females/males when sex data was not collected.
for c in ["numberMales", "numberFemales"]:
    df[c] = pd.to_numeric(df[c], errors="coerce").replace(0, np.nan)
# Data-quality fix 2: displacement reasons are split across rows; totals must be summed per round.
print("rows:", len(df), "| rounds per region:", df.groupby("region").roundNumber.nunique().to_dict())

# %% 1. One national series per region
# Baseline Assessments (BA) ran until 2021; after that the site/mobility assessment (SA) rows
# carry the full count. Where both exist for a round they agree, so prefer BA, else SA.
# Early SA rounds (2015 to mid-2016) covered camps only, so they are used only when no BA exists.
nat = (df[df.adminLevel == 0]
       .groupby(["region", "roundNumber", "assessmentType"])
       .agg(date=("reportingDate", "max"), idps=("idps", "sum"),
            females=("numberFemales", "sum"), males=("numberMales", "sum"))
       .reset_index())
nat["pref"] = nat.assessmentType.map({"BA": 0, "SA": 1})
series = (nat.sort_values("pref").groupby(["region", "roundNumber"]).first()
          .reset_index().sort_values("date"))
series = series[~((series.region == "North-East") & (series.assessmentType == "SA") & (series.date < "2016-11-01"))]
series[["region", "roundNumber", "date", "idps"]].to_csv(OUT / "idps_by_round.csv", index=False)

latest = series.groupby("region").last()
# Common baseline: Aug 2019, the first round in which both regions were tracked
# (Round 1 in 2014 did not yet cover Borno, so it would overstate growth).
first = series[series.date >= "2019-08-01"].groupby("region").first()
peak = series.loc[series.groupby("region").idps.idxmax()].set_index("region")
summary = pd.DataFrame({
    "baseline_date": first.date.dt.date, "baseline_idps": first.idps,
    "peak_date": peak.date.dt.date, "peak_idps": peak.idps,
    "latest_date": latest.date.dt.date, "latest_idps": latest.idps,
})
summary["change_since_2019_pct"] = (100 * (summary.latest_idps / summary.baseline_idps - 1)).round(1)
years = (latest.date - first.date).dt.days / 365.25
summary["cagr_pct"] = (100 * ((latest.idps / first.idps) ** (1 / years) - 1)).round(1)
summary.to_csv(OUT / "summary_by_region.csv")
print(summary.to_string())
print("Total IDPs at latest round:", int(latest.idps.sum()))

# %% 2. Share of national displacement outside the North-East over time
wide = (series.assign(year=series.date.dt.year)
        .groupby(["year", "region"]).idps.last().unstack())
share = (100 * wide["North-Central & North-West"] / wide.sum(axis=1)).dropna().round(1)
share.rename("pct_outside_north_east").to_csv(OUT / "share_outside_ne.csv")
print(share.to_string())

# %% 3. States: latest count and growth since 2022 (SA rows, comparable method)
st = (df[(df.adminLevel == 1) & (df.assessmentType == "SA")]
      .groupby(["admin1Name", "region", "reportingDate"]).idps.sum().reset_index())
def at(group, when):
    g = group[group.reportingDate <= when]
    return g.idps.iloc[-1] if len(g) else np.nan
rows = []
for (state, region), g in st.sort_values("reportingDate").groupby(["admin1Name", "region"]):
    rows.append({"state": state, "region": region, "latest_date": g.reportingDate.iloc[-1].date(),
                 "latest_idps": g.idps.iloc[-1], "idps_end_2022": at(g, "2022-12-31")})
states = pd.DataFrame(rows)
states["change_since_2022_pct"] = (100 * (states.latest_idps / states.idps_end_2022 - 1)).round(1)
states = states.sort_values("latest_idps", ascending=False)
states.to_csv(OUT / "states_latest.csv", index=False)
print(states.head(15).to_string(index=False))

# %% 4. LGAs: where are IDPs concentrated now?
l2 = df[(df.adminLevel == 2) & (df.assessmentType == "SA")]
last_round = l2.groupby("region").reportingDate.transform("max")
lga = (l2[l2.reportingDate == last_round]
       .groupby(["region", "admin1Name", "admin2Name"]).idps.sum().reset_index()
       .sort_values("idps", ascending=False))
lga["cum_share_pct"] = (100 * lga.idps.cumsum() / lga.idps.sum()).round(1)
lga.to_csv(OUT / "lgas_latest.csv", index=False)
n_half = int((lga.cum_share_pct < 50).sum()) + 1
print(f"{len(lga)} LGAs host IDPs; {n_half} of them hold half of all IDPs.")
print(lga.head(10).to_string(index=False))

# %% 5. Sex profile (rounds with sex data only)
sx = series.dropna(subset=["females"]).copy()
sx = sx[sx.females > 0]
sx["pct_female"] = (100 * sx.females / sx.idps).round(1)
print(sx.groupby("region").pct_female.describe()[["mean", "min", "max"]])

# %% Charts
setup()
fig, ax = plt.subplots(figsize=(8.5, 4))
for region, colour in [("North-East", NAVY), ("North-Central & North-West", BRASS)]:
    s = series[series.region == region]
    ax.plot(s.date, s.idps / 1e6, color=colour, lw=2.2, label=region)
    ax.annotate(f"{s.idps.iloc[-1]/1e6:.2f}M", (s.date.iloc[-1], s.idps.iloc[-1] / 1e6),
                xytext=(5, 0), textcoords="offset points", va="center", fontsize=8, color=colour)
ax.set_title("Internally displaced people in Nigeria, by region (millions)")
ax.legend(frameon=False, loc="lower right"); ax.set_ylim(0)
source(fig, SRC); fig.savefig(OUT / "chart1_idps_trend.png"); plt.close(fig)

top = states.head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.barh(top.state, top.latest_idps / 1e3, color=[NAVY if r == "North-East" else BRASS for r in top.region])
for y, (v, c) in enumerate(zip(top.latest_idps / 1e3, top.change_since_2022_pct)):
    ax.text(v + 15, y, f"{v:,.0f}k  ({c:+.0f}% since 2022)", va="center", fontsize=8)
ax.set_title("IDPs by state, latest round (thousands)"); ax.grid(axis="y", visible=False)
ax.set_xlim(0, top.latest_idps.max() / 1e3 * 1.35)
source(fig, SRC + "   Navy = North-East, brass = North-Central & North-West")
fig.savefig(OUT / "chart2_states.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(range(1, len(lga) + 1), lga.cum_share_pct, color=TEAL, lw=2.2)
ax.axhline(50, color=LIGHT, lw=1); ax.axvline(n_half, color=LIGHT, lw=1)
ax.annotate(f"{n_half} of {len(lga)} LGAs hold half of all IDPs", (n_half, 50),
            xytext=(12, -22), textcoords="offset points", fontsize=9, color=NAVY)
ax.set_title("How concentrated is displacement? Cumulative share of IDPs by LGA")
ax.set_xlabel("LGAs ranked by number of IDPs"); ax.set_ylabel("% of all IDPs"); ax.set_ylim(0, 101)
source(fig, SRC); fig.savefig(OUT / "chart3_concentration.png"); plt.close(fig)

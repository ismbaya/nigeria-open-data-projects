"""Load DHS state-level indicators (NDHS 2013, 2018, 2024) into SQLite: health.db."""
import sqlite3
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "dhs-quickstats_subnational_nga.csv"
DB = Path(__file__).with_name("health.db")
KEEP = {
    "Under-five mortality rate": "u5mr",
    "Infant mortality rate": "imr",
    "Fully vaccinated (8 basic antigens)": "fully_vaccinated",
    "Children stunted": "stunted",
    "Children wasted": "wasted",
    "Place of delivery: Health facility": "facility_delivery",
    "Children under 5 who slept under an insecticide-treated net (ITN)": "slept_under_itn",
    "Women with secondary or higher education": "women_secondary_edu",
    "Households with electricity": "electricity",
}

d = pd.read_csv(RAW)
d = d[d.SurveyYear.isin([2013, 2018, 2024]) & d.Indicator.isin(KEEP)].copy()
# Zone rows (LevelRank 1) come just before their states in the file: carry the zone down.
d["zone"] = d.Location.where(d.LevelRank == 1).ffill()
# Some indicators have several reference periods; keep the one DHS marks as preferred.
d = d[d.IsPreferred == 1].drop_duplicates(["SurveyYear", "Indicator", "Location"])
out = pd.DataFrame({
    "survey_year": d.SurveyYear, "zone": d.zone,
    "state": d.Location.str.replace("FCT Abuja", "FCT", regex=False),
    "level": d.LevelRank.map({1: "zone", 2: "state"}),
    "indicator": d.Indicator.map(KEEP), "value": d.Value,
    "ci_low": d.CILow, "ci_high": d.CIHigh,
})
con = sqlite3.connect(DB)
out.to_sql("dhs", con, if_exists="replace", index=False)
print(out.groupby(["survey_year", "level"]).size())
con.close()

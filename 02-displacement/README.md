# A decade of displacement in Nigeria (IOM DTM, 2014 to 2026)

**Question.** How has internal displacement changed since 2014, and is it still a North-East story?

**Data.** IOM Displacement Tracking Matrix, Nigeria, admin levels 0 to 2 (20,260 rows, 52 North-East rounds and 19 North-Central/North-West rounds), via HDX.

**Cleaning decisions (the hard part).**
- Two assessment methods: Baseline Assessments ran to 2021, then site/mobility assessments carry the full count. Where both exist for a round they agree, so the series prefers BA and falls back to SA. Early SA rounds (2015 to mid-2016) counted camps only and are excluded.
- Displacement causes (conflict, insecurity, natural disaster) are separate rows, so totals are summed per round.
- Some rounds record sex as 0 when it was not collected; those zeros are set to missing.
- Round 1 (2014) did not cover Borno, so growth is measured from a common August 2019 baseline instead.

**Findings.**
- 3.68 million people were internally displaced in early 2026 (North-East 2.37M, North-Central and North-West 1.31M).
- Since August 2019 the North-East grew 17%, while the North-Central and North-West grew 323% (about 25% a year). Their share of all IDPs rose from 21% (2019) to 37% (2025).
- Borno still hosts 1.72 million IDPs, but among states with over 100,000 IDPs, Sokoto (+169%), Bauchi (+111%) and Zamfara (+68%) grew fastest since end-2022.
- Displacement is concentrated: 16 of 303 LGAs hold half of all IDPs, led by Jere, Maiduguri, Gwoza, Bama and Monguno.
- About 55% of IDPs are female in both regions.

**Limits.** North-Central/North-West coverage expanded over time (more states and LGAs were added), so part of that growth reflects wider tracking, not only new displacement.

Run: `python analysis.py` (cells are marked with `# %%`, so it also opens as a notebook in VS Code or Jupyter).

![IDP trend](outputs/chart1_idps_trend.png)
![States](outputs/chart2_states.png)
![Concentration](outputs/chart3_concentration.png)

# Nigeria's child health gaps by state (DHS 2013, 2018, 2024)

**Question.** Which states are furthest behind on child survival, and what goes with being behind?

**Data.** Nigeria Demographic and Health Surveys 2013, 2018 and 2024, state and zone estimates (DHS Program Quickstats via HDX).

**Method.**
1. `build_db.py` keeps nine indicators, the DHS-preferred reference period for each, and adds each state's zone; loads `health.db`.
2. `analysis.sql`: zone snapshot (pivot with conditional aggregation), state ranking with `RANK()` and `NTILE(4)` plus confidence intervals, vaccination change 2013 to 2024 (three-way self-join), North-South gap by survey.
3. `analysis.py` builds a **child-health gap index** (mean z-score of under-5 mortality, stunting, children not fully vaccinated and births outside a facility) and tests correlations with women's education, household electricity and bed-net use.

**Findings.**
- Under-5 mortality ranges from 161 per 1,000 births in Jigawa to 14 in Kwara (2024). The North West averages 140, the South West 42.
- Kebbi, Zamfara and Sokoto top the gap index: under 10% of children fully vaccinated and under 16% of births in a health facility.
- Jigawa raised full vaccination from 4% (2013) to 57% (2024) and Bauchi from 6% to 51%; Kogi, FCT and Kwara went backwards.
- The North-South gap in stunting widened from 23 to 26 points; the facility-delivery gap is 39 points.
- Women's secondary education correlates strongly with the gap index (r = -0.92). For under-5 mortality alone, r = -0.70: each extra 10 points of education goes with about 12 fewer deaths per 1,000. Correlation, not proof of cause.

**Limits.** State estimates have wide confidence intervals (for example Kebbi 109 to 208), so close ranks should not be over-read. North/South averages are simple averages of states.

![Education vs under-5 mortality](outputs/chart1_education_vs_u5mr.png)
![Vaccination change](outputs/chart2_vaccination_change.png)
![Gap index](outputs/chart3_gap_index.png)

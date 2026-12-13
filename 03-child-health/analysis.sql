-- Nigeria's child health gaps by state (DHS 2013, 2018, 2024)
-- Database: health.db (built by build_db.py). Each query starts with "-- name: <id>".

-- name: q1_zone_snapshot_2024
-- Six geopolitical zones side by side on the core child-health indicators.
SELECT zone,
       MAX(CASE WHEN indicator = 'u5mr'              THEN value END) AS u5mr_per_1000,
       MAX(CASE WHEN indicator = 'fully_vaccinated'  THEN value END) AS pct_fully_vaccinated,
       MAX(CASE WHEN indicator = 'stunted'           THEN value END) AS pct_stunted,
       MAX(CASE WHEN indicator = 'facility_delivery' THEN value END) AS pct_facility_delivery
FROM dhs
WHERE survey_year = 2024 AND level = 'zone'
GROUP BY zone
ORDER BY u5mr_per_1000 DESC;

-- name: q2_state_u5mr_rank_2024
-- Under-five mortality by state, ranked, with the 95% confidence interval and quartile.
SELECT state, zone, value AS u5mr_per_1000, ci_low, ci_high,
       RANK()  OVER (ORDER BY value DESC) AS rank_worst,
       NTILE(4) OVER (ORDER BY value DESC) AS quartile
FROM dhs
WHERE survey_year = 2024 AND level = 'state' AND indicator = 'u5mr'
ORDER BY value DESC;

-- name: q3_vaccination_change_2013_2024
-- Which states improved full vaccination coverage most, and which went backwards?
SELECT a.state, a.zone,
       a.value AS pct_2013, b.value AS pct_2018, c.value AS pct_2024,
       ROUND(c.value - a.value, 1) AS change_pts
FROM dhs a
JOIN dhs b ON b.state = a.state AND b.indicator = a.indicator AND b.survey_year = 2018
JOIN dhs c ON c.state = a.state AND c.indicator = a.indicator AND c.survey_year = 2024
WHERE a.survey_year = 2013 AND a.level = 'state' AND a.indicator = 'fully_vaccinated'
ORDER BY change_pts DESC;

-- name: q4_north_south_gap
-- The gap between the three northern and three southern zones, by survey.
SELECT survey_year, indicator,
       ROUND(AVG(CASE WHEN zone LIKE 'North%' THEN value END), 1) AS north_avg,
       ROUND(AVG(CASE WHEN zone LIKE 'South%' THEN value END), 1) AS south_avg,
       ROUND(AVG(CASE WHEN zone LIKE 'North%' THEN value END)
           - AVG(CASE WHEN zone LIKE 'South%' THEN value END), 1)   AS gap
FROM dhs
WHERE level = 'state' AND indicator IN ('u5mr', 'fully_vaccinated', 'stunted', 'facility_delivery')
GROUP BY survey_year, indicator
ORDER BY indicator, survey_year;

-- name: q5_state_wide_2024
-- One row per state with every indicator, for the Python analysis and dashboards.
SELECT state, zone,
       MAX(CASE WHEN indicator = 'u5mr'                THEN value END) AS u5mr,
       MAX(CASE WHEN indicator = 'imr'                 THEN value END) AS imr,
       MAX(CASE WHEN indicator = 'fully_vaccinated'    THEN value END) AS fully_vaccinated,
       MAX(CASE WHEN indicator = 'stunted'             THEN value END) AS stunted,
       MAX(CASE WHEN indicator = 'wasted'              THEN value END) AS wasted,
       MAX(CASE WHEN indicator = 'facility_delivery'   THEN value END) AS facility_delivery,
       MAX(CASE WHEN indicator = 'slept_under_itn'     THEN value END) AS slept_under_itn,
       MAX(CASE WHEN indicator = 'women_secondary_edu' THEN value END) AS women_secondary_edu,
       MAX(CASE WHEN indicator = 'electricity'         THEN value END) AS electricity
FROM dhs
WHERE survey_year = 2024 AND level = 'state'
GROUP BY state, zone;

-- Where the aid goes: humanitarian need vs funding in North-East Nigeria
-- Database: aid.db (built by build_db.py). Each query starts with "-- name: <id>".

-- name: q1_funding_gap_by_year
-- How much of each year's response plan was funded, and how big was the gap?
SELECT year,
       ROUND(requirements / 1e6, 1)                  AS required_usd_m,
       ROUND(funding / 1e6, 1)                       AS funded_usd_m,
       ROUND((requirements - funding) / 1e6, 1)      AS gap_usd_m,
       ROUND(100.0 * funding / requirements, 1)      AS pct_funded
FROM fts_plan
ORDER BY year;

-- name: q2_cluster_need_vs_money_2025
-- 2025: people in need per sector against the money that sector received.
WITH need AS (
    SELECT cluster_code, SUM(people_in_need) AS pin
    FROM hno_lga
    WHERE year = 2025 AND cluster_code <> 'ALL'
    GROUP BY cluster_code
)
SELECT m.cluster,
       n.pin                                              AS people_in_need,
       ROUND(c.requirements / 1e6, 1)                     AS required_usd_m,
       ROUND(c.funding / 1e6, 1)                          AS funded_usd_m,
       ROUND(100.0 * c.funding / c.requirements, 1)       AS pct_funded,
       ROUND(c.funding / n.pin, 2)                        AS usd_received_per_person_in_need,
       RANK() OVER (ORDER BY c.funding / n.pin)           AS rank_least_funded
FROM need n
JOIN cluster_map m  ON m.cluster_code = n.cluster_code
JOIN fts_cluster c  ON c.cluster = m.cluster AND c.year = 2025
ORDER BY usd_received_per_person_in_need;

-- name: q3_state_need_2024_vs_2025
-- People in need by state, and how the caseload changed between plans.
SELECT state,
       SUM(CASE WHEN year = 2024 THEN people_in_need END) AS pin_2024,
       SUM(CASE WHEN year = 2025 THEN people_in_need END) AS pin_2025,
       ROUND(100.0 * (SUM(CASE WHEN year = 2025 THEN people_in_need END)
                    - SUM(CASE WHEN year = 2024 THEN people_in_need END))
             / SUM(CASE WHEN year = 2024 THEN people_in_need END), 1) AS pct_change
FROM hno_lga
WHERE cluster_code = 'ALL'
GROUP BY state
ORDER BY pin_2025 DESC;

-- name: q4_lga_hotspots_2025
-- The 10 LGAs with the most people in need in 2025, their share of the state total,
-- and how much of that need the plan aimed to reach.
WITH lga AS (
    SELECT state, lga, people_in_need AS pin, people_targeted AS targeted
    FROM hno_lga
    WHERE year = 2025 AND cluster_code = 'ALL'
)
SELECT state, lga, pin AS people_in_need,
       ROUND(100.0 * pin / SUM(pin) OVER (PARTITION BY state), 1) AS pct_of_state_need,
       ROUND(100.0 * targeted / pin, 1)                           AS pct_targeted
FROM lga
ORDER BY pin DESC
LIMIT 10;

-- name: q5_lga_biggest_changes
-- LGAs whose need changed most between the 2024 and 2025 plans.
SELECT a.state, a.lga,
       a.people_in_need AS pin_2024, b.people_in_need AS pin_2025,
       b.people_in_need - a.people_in_need AS change
FROM hno_lga a
JOIN hno_lga b ON b.lga_pcode = a.lga_pcode AND b.cluster_code = 'ALL' AND b.year = 2025
WHERE a.cluster_code = 'ALL' AND a.year = 2024
ORDER BY ABS(b.people_in_need - a.people_in_need) DESC
LIMIT 10;

-- name: q6_donor_concentration_2026
-- 2026 plan: how concentrated is funding? Top donors with running share.
WITH d AS (
    SELECT donor, SUM(amount_usd) AS usd
    FROM fts_flows
    WHERE destPlanCode = 'HNGA26'
    GROUP BY donor
)
SELECT donor,
       ROUND(usd / 1e6, 2)                                                AS usd_m,
       ROUND(100.0 * usd / SUM(usd) OVER (), 1)                           AS pct_share,
       ROUND(100.0 * SUM(usd) OVER (ORDER BY usd DESC) / SUM(usd) OVER (), 1) AS cumulative_pct
FROM d
ORDER BY usd DESC
LIMIT 10;

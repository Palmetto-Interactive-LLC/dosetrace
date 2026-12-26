-- duckdb work/a.db < checks/payments.sql
SELECT count(*),count(DISTINCT state),count(DISTINCT scd),countif(plan_double),
 countif(direct_double) FROM sustained;
SELECT * FROM sustained ORDER BY min_ratio DESC LIMIT 3;
SELECT * FROM massachusetts ORDER BY ndc,quarter;
SELECT ndc, min(plan_medicaid*direct_units/(plan_units*direct_medicaid)) AS minimum_medicaid_only_ratio,
 max(greatest(direct_units/direct_rx,plan_units/plan_rx)/least(direct_units/direct_rx,plan_units/plan_rx)) AS maximum_fill_ratio
FROM massachusetts GROUP BY ndc;
SELECT * FROM benchmark WHERE scd='476556';
-- Re-run rankings with relaxed thresholds. Compare with the main 10% rule.
WITH audit AS (
 SELECT state,ndc,min(plan_rate/direct_rate) AS floor_ratio,
 max(greatest(direct_units/direct_rx,plan_units/plan_rx)/least(direct_units/direct_rx,plan_units/plan_rx)) AS largest
 FROM payments WHERE least(plan_rx,direct_rx)>=100 AND least(plan_rate,direct_rate)>0
 GROUP BY state,ndc HAVING count(DISTINCT quarter)=4
)
SELECT state,ndc,floor_ratio,rank() OVER(ORDER BY floor_ratio DESC) AS unrestricted,
 CASE WHEN largest<=1.2 THEN rank() OVER(PARTITION BY largest<=1.2 ORDER BY floor_ratio DESC) END AS within_twenty_percent
FROM audit QUALIFY ndc IN ('00093770456','42385095330') AND state='MA';
SELECT quarter,direct_units/direct_rx AS direct_size,plan_units/plan_rx AS plan_size,
 round(direct_total/direct_rx,2) AS direct_per_rx,round(plan_total/plan_rx,2) AS plan_per_rx,
 round(plan_rate/direct_rate,2) AS ratio FROM massachusetts WHERE ndc='00093770456' ORDER BY quarter;

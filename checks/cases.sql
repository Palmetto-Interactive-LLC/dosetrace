-- Run with duckdb work/a.db < checks/cases.sql
SELECT clinical,quantity,base,dispensing,shipping,delivered,packages,
       floor_rate,ceiling_rate,round(quantity*floor_rate,2) AS benchmark_usd
FROM benchmark WHERE medication_name='Imatinib';

SELECT * FROM 'results/quantities.csv'
WHERE clinical='amlodipine 10 MG / atorvastatin 10 MG Oral Tablet';

SELECT clinical,ndc,code,quantity,base,delivered,nadac,medicaid
FROM prices WHERE ingredient_names='sucralfate' AND medicaid IS NOT NULL AND class='G'
QUALIFY row_number() OVER(PARTITION BY scd ORDER BY units DESC,ndc,sku)=1;

SELECT * FROM 'results/national.csv' WHERE ndc='59651024130' ORDER BY quarter,program;
SELECT higher,count(*) FROM 'results/state_pairs.csv' WHERE state<>'GA' GROUP BY higher;
SELECT scd,ndc,units,amount,amount/units FROM prices
WHERE scd='403879' AND class='G' AND medicaid IS NOT NULL ORDER BY units DESC;

-- The article compares each 30-count offer once, using its lowest eligible generic rate.
-- Round dollars for display only. Compare the original values throughout.
SELECT clinical,base,dispensing,base+dispensing AS filled,shipping,delivered,
       packages,round(quantity*floor_rate,2) AS survey_usd
FROM benchmark WHERE quantity=30 AND scd IN ('403879','197361','476556')
ORDER BY clinical;

WITH fees AS (
  SELECT below_before,base+dispensing<floor_rate*quantity AS below_filled,below_after
  FROM benchmark WHERE quantity=30
)
SELECT count(*) AS offers,countif(below_before) AS medicine_only,
       countif(below_filled) AS after_filling,countif(below_after) AS delivered,
       countif(below_before AND NOT below_filled) AS crossed_at_filling,
       countif(below_filled AND NOT below_after) AS crossed_at_shipping
FROM fees;

-- Two separate offers for one prescription each, shipped alone at standard rates.
SELECT clinical,base30,base90,dispensing,shipping,delivered30,delivered90,
       delivered90-delivered30 AS difference
FROM read_csv('results/quantities.csv',decimal_separator='.',types={
    'delivered30':'DECIMAL(12,2)','delivered90':'DECIMAL(12,2)'})
WHERE clinical='amlodipine 5 MG Oral Tablet';

-- Same Teva package and calendar quarter for the survey and both payment methods.
SELECT ndc,quarter,direct_rx,plan_rx,direct_units,plan_units,direct_total,plan_total,
       round(direct_units/direct_rx,2) AS tablets_direct,
       round(plan_units/plan_rx,2) AS tablets_plan,
       round(direct_total/direct_rx,2) AS per_fill_direct,
       round(plan_total/plan_rx,2) AS per_fill_plan,
       round(direct_rate,2) AS per_tablet_direct,round(plan_rate,2) AS per_tablet_plan,
       round(low,2) AS survey_low,round(high,2) AS survey_high
FROM massachusetts WHERE ndc='00093770456' AND quarter=2;

-- Medicaid share only, before rebates. Exclude other payers from the annual figure.
SELECT ndc,sum(direct_rx+plan_rx) AS prescriptions,
       sum(direct_medicaid+plan_medicaid) AS medicaid_before_rebates
FROM massachusetts WHERE ndc IN ('00093770456','42385095330')
GROUP BY GROUPING SETS ((ndc),()) ORDER BY ndc;

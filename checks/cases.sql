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

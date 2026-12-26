-- Compare only visible observations for the same state, quarter and package.
CREATE OR REPLACE TABLE payments AS
WITH catalog AS (
 SELECT DISTINCT ndc,scd,clinical FROM prices WHERE class='G'
 AND ((med_unit='TAB' AND ends_with(form,'Oral Tablet'))
 OR (med_unit='CAP' AND ends_with(form,'Oral Capsule')))
), bounds AS (
 SELECT DISTINCT ndc,quarter,low,high FROM read_csv('work/aligned.csv',types={'ndc':'VARCHAR','low':'decimal(16,5)','high':'decimal(16,5)'})
), states AS (
 SELECT State, Quarter::int AS quarter, NDC, "Utilization Type" AS program,
 "Total Amount Reimbursed"::decimal(18,2) AS dollars,
 "Units Reimbursed"::decimal(18,3) AS units,
 "Number of Prescriptions"::bigint AS fills,
 "Medicaid Amount Reimbursed"::decimal(18,2) AS payer
 FROM read_csv('data/raw/0/sdud2025_updated11242026.csv',all_varchar=true,quote='"',escape='"')
 WHERE Year='2025' AND State<>'XX' AND "Suppression Used"='false'
)
SELECT state,quarter,ndc,scd,clinical,low,high,
 f.fills AS direct_rx,m.fills AS plan_rx,f.units AS direct_units,m.units AS plan_units,
 f.dollars AS direct_total,m.dollars AS plan_total,f.payer AS direct_medicaid,m.payer AS plan_medicaid,
 f.dollars/f.units AS direct_rate,m.dollars/m.units AS plan_rate
FROM states f JOIN states m USING (state,quarter,ndc)
JOIN catalog USING(ndc) JOIN bounds USING(ndc,quarter)
WHERE f.program='FFSU' AND m.program='MCOU' AND least(f.units,m.units,f.fills,m.fills)>0;

-- Same package, four comparisons. The larger average fill may exceed the smaller by at most 10%.
CREATE OR REPLACE TABLE sustained AS
SELECT state,ndc,scd,clinical,sum(direct_rx) direct_rx,sum(plan_rx) plan_rx,
 sum(direct_units) direct_units,sum(plan_units) plan_units,
 sum(direct_total) direct_total,sum(plan_total) plan_total,
 sum(direct_total)/sum(direct_units) direct_rate,sum(plan_total)/sum(plan_units) plan_rate,
 min(plan_rate/direct_rate) min_ratio,max(plan_rate/direct_rate) max_ratio,
 bool_and(plan_total*direct_units>=2*direct_total*plan_units) plan_double,
 bool_and(direct_total*plan_units>=2*plan_total*direct_units) direct_double
FROM payments
WHERE least(direct_rx,plan_rx)>=100 AND least(direct_total,plan_total)>0
 AND 10*greatest(direct_units*plan_rx,plan_units*direct_rx)
 <=11*least(direct_units*plan_rx,plan_units*direct_rx)
GROUP BY state,ndc,scd,clinical HAVING count(DISTINCT quarter)=4;

CREATE OR REPLACE VIEW massachusetts AS
SELECT p.* FROM payments p JOIN sustained s USING(state,ndc,scd)
WHERE p.state='MA' AND p.scd='476556';

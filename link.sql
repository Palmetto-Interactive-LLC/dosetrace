CREATE OR REPLACE TABLE rx AS FROM read_csv('work/rx.csv',all_varchar=true);
CREATE OR REPLACE TABLE med AS FROM read_csv('work/med.csv',types={'ndc':'VARCHAR','amount':'DECIMAL(20,2)','units':'DECIMAL(20,3)'});
CREATE OR REPLACE TABLE nad AS
SELECT NDC AS ndc, "Pricing Unit" AS unit, "NADAC Per Unit"::decimal(16,6) AS nadac,
"Classification for Rate Setting" AS class, "NDC Description" AS description
FROM read_csv('data/raw/1/nadac-national-average-drug-acquisition-cost-12-23-2026.csv',all_varchar=true) WHERE "As of Date"='12/23/2026';
CREATE OR REPLACE TABLE offers AS SELECT *,
 CASE WHEN lower(unit) IN ('ea','tablets','capsules') AND
 regexp_matches(label_form,'(?i)tablet|capsule') AND NOT contains(label_form,'&') THEN 'EA'
 WHEN lower(unit) IN ('ml','milliliters') THEN 'ML'
 WHEN lower(unit) IN ('g','grams','gm') THEN 'GM' END AS code
 FROM read_csv('work/offers.csv',types={'provided':'VARCHAR','expected':'VARCHAR','base':'decimal(14,2)','quantity':'decimal(14,4)','dispensing':'decimal(14,2)','shipping':'decimal(14,2)','delivered':'decimal(14,2)'});
CREATE OR REPLACE TABLE edges AS FROM read_csv('work/edges.csv',all_varchar=true);
CREATE OR REPLACE TABLE mapping AS
WITH ids AS (SELECT DISTINCT 'Cost Plus' AS src,ndc FROM edges UNION ALL SELECT 'NADAC',ndc FROM nad UNION ALL SELECT 'SDUD',ndc FROM med)
SELECT ids.*,concepts,scd,clinical,ingredients,ingredient_names,strength,form,coalesce(resolution,'no_active_ndc') AS status
FROM ids LEFT JOIN rx USING(ndc);
CREATE OR REPLACE TABLE audit AS
SELECT e.*,case when r.ndc is null then 'no_active_ndc' when resolution!='complete' then resolution
when provided is null then 'no_vendor_id' when expected is null then 'no_vendor_scd'
when expected!=scd then 'conflict' else 'confirmed' end as status
FROM edges e JOIN offers USING(sku) LEFT JOIN rx r USING(ndc);
CREATE OR REPLACE TABLE verified AS
SELECT distinct o.*,scd,clinical,ingredients,ingredient_names,strength,form
FROM offers o JOIN audit USING(sku) JOIN rx USING(ndc)
WHERE status='confirmed' AND category='Generic';
CREATE OR REPLACE TABLE prices AS
SELECT v.*,a.ndc,n.nadac,n.class,n.description,m.unit AS med_unit,m.amount,m.units,m.quarters,m.amount/m.units AS medicaid,
 base/quantity AS sample_unit,delivered/quantity AS delivered_unit
FROM verified v JOIN audit a USING(sku)
LEFT JOIN nad n ON n.ndc=a.ndc AND n.unit=v.code
LEFT JOIN med m ON m.ndc=a.ndc AND (m.unit=v.code OR (v.code='EA' AND ((m.unit='TAB' AND ends_with(v.form,'Tablet')) OR (m.unit='CAP' AND ends_with(v.form,'Capsule')))))
WHERE status='confirmed' AND available AND code IS NOT NULL
 AND (code!='EA' OR regexp_matches(form,'Tablet$|Capsule$'))
 AND (n.nadac IS NOT NULL OR m.amount IS NOT NULL)
 AND base+dispensing+shipping=delivered AND quantity>0;
CREATE OR REPLACE TABLE part AS FROM read_csv('work/part.csv',all_varchar=true);
CREATE OR REPLACE TABLE base AS FROM read_csv('work/base.csv',all_varchar=true);
CREATE OR REPLACE TABLE identities AS
SELECT DISTINCT medication_name,ingredients,ingredient_names FROM verified;
CREATE OR REPLACE TABLE matched AS
SELECT medication_name,brand,name,ingredients,ingredient_names FROM identities JOIN part USING(ingredients);
CREATE OR REPLACE TABLE coverage AS
WITH b AS (SELECT medication_name,bool_or(name IS NOT NULL) AS baseline FROM base GROUP BY 1),
o AS (SELECT distinct medication_name FROM matched)
SELECT b.*,o.medication_name IS NOT NULL AS ontology FROM b LEFT JOIN o USING(medication_name);
CREATE OR REPLACE TABLE spending AS
SELECT p.*,b.brand IS NOT NULL AS baseline,o.brand IS NOT NULL AS ontology
FROM part p LEFT JOIN (SELECT DISTINCT brand,name FROM base) b USING(brand,name)
LEFT JOIN (SELECT DISTINCT brand,name FROM matched) o USING(brand,name);
CREATE OR REPLACE TABLE benchmark AS
SELECT sku,medication_name,scd,clinical,quantity,base,dispensing,shipping,delivered,
 count(*) AS packages,min(nadac) AS floor_rate,max(nadac) AS ceiling_rate,
 base<min(nadac)*quantity AS below_before,delivered<min(nadac)*quantity AS below_after
FROM prices WHERE code='EA' AND class='G' AND nadac>0 AND quantity=trunc(quantity)
 AND regexp_matches(form,'Oral (Tablet|Capsule)$') AND (splittable OR quantity%pack=0)
GROUP BY 1,2,3,4,5,6,7,8,9;

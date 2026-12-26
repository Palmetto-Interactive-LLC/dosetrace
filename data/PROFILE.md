# DoseTrace | Source profile

Retrieved December 25, 2026 Eastern. [Official sources](SOURCES.md) · [Snapshot hashes](SHA256SUMS). This is an input audit. No cross-source matches or savings estimates have been calculated.

| Source | Period | What a row can establish |
|---|---|---|
| Cost Plus | Dec 25, 2026 retrieval | Offer and sample price, with candidate equivalents |
| Part D | 2024 | Gross national spending on a named drug, forms pooled |
| NADAC | Dec 23, 2026 | Pharmacy acquisition benchmark per NDC and unit |
| Medicaid SDUD | 2025 | Gross reimbursement by NDC, quarter, geography and program |
| RxNorm | Dec 7, 2026 | Drug identity and relationships at this release |

**Three different price years.** Keep nominal dollars and dates visible together. These snapshots cannot establish what a past order would have cost. A matching name or ingredient cannot establish an interchangeable quantity. Part D does not support assigning a pooled price or spending total to individual clinical drugs. SDUD requires external confirmation of the reporting unit even when an NDC matches.

## Cost Plus direct-to-consumer API

The JSON array contains 2,394 unique offers by external SKU, including 2,310 generic and 84 branded. There are 850 distinct literal generic-offer medication names. Stock is true for 2,297 offers across both categories. These are different denominators.

**Grain differs from a stocked NDC price file.** Each offer lists NDCs eligible for equivalent fulfillment. All have at least one. Across 57,198 entries there are 56,923 distinct 5-4-2 codes. The generic subset has 56,643 distinct codes. A price belongs to the SKU. Expanding its list does not create new prices or prove the package delivered. The supplied RxNorm ID is absent on 17 offers including 14 generic offers. Keep it separate for validation.

Cash retail USD, with no payer rebate field or net spending measure. Use published sample totals because displayed unit prices are rounded. For a single sample fill shipped alone, show the base sample price, the total with dispensing, then the total including standard shipping. Cash dispensing is $5 or $15 and standard shipping is $5.25 or $55 depending on the offer. No universal fee. Check pack restrictions and literal units such as ea, mL, grams, kits and boxes before comparing. Do not assume one shipment per historical claim.

### Observed fields

- Offer — external_sku, medication_name, brand_generic, brand_name, strength, form, treatment_categories, pack_size, quantity, splittable, unit, equivalent_ndcs, rxnorm_id, special_handling, sample_pack_size, sample_volume, url, cpd_channel.
- cpd_channel — cash_dispensing_fee, cash_shipping_cost, cash_expedited_shipping_cost, insurance_dispensing_fee, insurance_shipping_cost, insurance_expedited_shipping_cost, insurance_eligible, currency, in_stock, price_per_unit, sample_pricing, sample_pack_price, sample_pack_price_total_to_patient_without_shipping, sample_pack_price_w_shipping_dispensing.
- sample_pricing entries — sample_pack_size, sample_pack_price, sample_pack_price_total_to_patient_without_shipping.

### Reproduce from repository root

```sh
python3 - <<'PY'
import json,collections,re
a=json.load(open('data/raw/costplus/cpd.json'))
print(len(a),len({r['external_sku'] for r in a}))
for rows in (a,[r['cpd_channel'] for r in a],[s for r in a for s in r['cpd_channel']['sample_pricing'] or []]):
 print(sorted(set().union(*(r.keys() for r in rows))))
for k in ('brand_generic','unit','cash_dispensing_fee','cash_shipping_cost','currency','in_stock'):
 print(k,collections.Counter(r.get(k,r['cpd_channel'].get(k)) for r in a))
for b in (a,[r for r in a if r['brand_generic']=='Generic']):
 n=[v for r in b for v in r['equivalent_ndcs'] or []]
 print(len(b),len({r['medication_name'] for r in b}),sum(not r.get('rxnorm_id') for r in b),sum(not r['equivalent_ndcs'] for r in b),len(n),len(set(n)),sum(not re.fullmatch(r'\d{5}-\d{4}-\d{2}',v) for v in n))
PY
```

## Historical study

Lalani, Kesselheim and Rome examined a February 8, 2022 catalog. Contemporary reporting describes 109 generics, 89 compared using 2020 Medicare data and 20 excluded because costs across forms were incomparable. A cream and an ointment can share the same ingredient and still have different prices. This does not establish 20 failed name matches. [Evidence and correction](SOURCES.md#study-evidence) are incomplete for the corrected text. Treat the counts as historical reporting pending verification, never as this project's baseline.

# Annual Medicare Part D spending by drug

[CMS sources and retrieval](SOURCES.md) · `data/raw/2/partd.csv` · 2020–2024 calendar years in one wide file. Latest year 2024 predates current prices.

**Form-level comparison is unavailable.** CMS pools strengths, dosage forms and routes. No NDC, form, route, strength or unit type column survives. RxNorm cannot restore the split. An asterisk in the brand field flags multiple routes. Its absence does not establish a single form.

All 14,536 records match the API count and have 46 fields. Brand × generic × manufacturer uniquely identifies rows nationally. Use only `Mftr_Name = 'Overall'` for totals. These 3,625 brand/generic pairs contain 1,982 distinct literal generic names. The other 10,911 manufacturer rows overlap those totals.

**Gross USD** includes ingredient cost, dispensing, sales tax and applicable vaccine administration fees across Medicare, plan and beneficiary payments, before rebates and other concessions. Dosage units can be tablets, grams, mL or other units. CMS weights subgroup spending per unit by claim share. Dividing total spending by total units need not reproduce that metric.

CMS excludes OTC drugs and drugs with fewer than 11 latest-year claims and redacts low-count prior years. This 2020 column therefore represents a later cohort. Among Overall rows, 2024 spending, dosage units and weighted averages are complete. 395 outlier flags are set, 18 are blank and 199 beneficiary counts are blank. Keep blanks missing.

## Exact CSV header

```text
Brnd_Name,Gnrc_Name,Tot_Mftr,Mftr_Name,Tot_Spndng_2020,Tot_Dsg_Unts_2020,Tot_Clms_2020,Tot_Benes_2020,Avg_Spnd_Per_Dsg_Unt_Wghtd_2020,Avg_Spnd_Per_Clm_2020,Avg_Spnd_Per_Bene_2020,Outlier_Flag_2020,Tot_Spndng_2021,Tot_Dsg_Unts_2021,Tot_Clms_2021,Tot_Benes_2021,Avg_Spnd_Per_Dsg_Unt_Wghtd_2021,Avg_Spnd_Per_Clm_2021,Avg_Spnd_Per_Bene_2021,Outlier_Flag_2021,Tot_Spndng_2022,Tot_Dsg_Unts_2022,Tot_Clms_2022,Tot_Benes_2022,Avg_Spnd_Per_Dsg_Unt_Wghtd_2022,Avg_Spnd_Per_Clm_2022,Avg_Spnd_Per_Bene_2022,Outlier_Flag_2022,Tot_Spndng_2023,Tot_Dsg_Unts_2023,Tot_Clms_2023,Tot_Benes_2023,Avg_Spnd_Per_Dsg_Unt_Wghtd_2023,Avg_Spnd_Per_Clm_2023,Avg_Spnd_Per_Bene_2023,Outlier_Flag_2023,Tot_Spndng_2024,Tot_Dsg_Unts_2024,Tot_Clms_2024,Tot_Benes_2024,Avg_Spnd_Per_Dsg_Unt_Wghtd_2024,Avg_Spnd_Per_Clm_2024,Avg_Spnd_Per_Bene_2024,Outlier_Flag_2024,Chg_Avg_Spnd_Per_Dsg_Unt_23_24,CAGR_Avg_Spnd_Per_Dsg_Unt_20_24
```

The first four fields identify brand, generic, manufacturer count and manufacturer label. Each annual block gives gross dollars, dosage units, fills including refills, beneficiaries, weighted dollars per dosage unit, dollars per fill, dollars per beneficiary and an outlier indicator. The last two fields are fractional change and compound annual growth in weighted spending per unit.

## Reproduce from the workspace root

```sh
cd data/raw/2
python3 - <<'PY'
import csv,json,collections
with open('partd.csv',encoding='utf-8') as f:
    header,*rows=csv.reader(f)
assert len(rows)==json.load(open('stats.json'))['total_rows']
assert all(len(r)==len(header) for r in rows)
overall=[r for r in rows if r[3]=='Overall']
print(len(header),len(rows),len(overall),len(rows)-len(overall))
for group in (rows,overall):
    print(len({(r[0],r[1],r[3]) for r in group}),len({tuple(r[:2]) for r in group}),len({r[1] for r in group}))
    print(collections.Counter(r[43] for r in group),sum('*' in r[0] for r in group))
    print([sum(not r[i] for r in group) for i in range(36,44)])
PY
```

# NADAC weekly reference prices

[CMS source and retrieval record](SOURCES.md) · Retrieved 2026-12-25 Eastern.

**2026-12-23 has 30,245 distinct NDCs in 30,245 rows**, matching the filtered CMS API count and the release date in the metadata URL. All have 11 digits and positive rates. Keep NDC as text to preserve leading zeros.

CMS packages 51 weekly snapshots (2026-01-07 through 2026-12-23) together. All 1,539,703 rows match the annual API count and are unique by NDC and As of Date. Select the latest **As of Date**. Effective Date marks the rate start and ranges from 2026-01-01 to 2026-12-23 in that snapshot.

NADAC Per Unit is a national pharmacy acquisition benchmark in USD per each (EA, 24,723 rows), milliliter (ML, 3,861) or gram (GM, 1,661). Invoice prices exclude off-invoice rebates and concessions, so amounts are gross of those adjustments. No dispensing fee, patient price, utilization or net payer spending is reported. The corresponding generic rate is a separate benchmark. Check unit compatibility and flag comparisons to other years.

## Exact CSV header

```csv
NDC Description,NDC,NADAC Per Unit,Effective Date,Pricing Unit,Pharmacy Type Indicator,OTC,Explanation Code,Classification for Rate Setting,Corresponding Generic Drug NADAC Per Unit,Corresponding Generic Drug Effective Date,As of Date
```

## Reproduce from repository root

```sh
cd data/raw/1
duckdb -csv <<'SQL'
CREATE TEMP TABLE r AS SELECT *, strptime("As of Date",'%m/%d/%Y')::DATE d,
  strptime("Effective Date",'%m/%d/%Y')::DATE e
FROM read_csv('nadac-national-average-drug-acquisition-cost-12-23-2026.csv', all_varchar=true);
SELECT count(*), count(DISTINCT d), min(d), max(d), count(DISTINCT (d,NDC)) FROM r;
SELECT "Pricing Unit", count(*), count(DISTINCT NDC), min(e), max(e),
 count(*) FILTER (WHERE NDC IS NULL OR NOT regexp_full_match(NDC,'[0-9]{11}')
 OR coalesce("NADAC Per Unit"::DECIMAL(18,5),0)<=0) AS invalid
FROM r WHERE d=(SELECT max(d) FROM r) GROUP BY ROLLUP("Pricing Unit");
SQL
```

# SDUD | Calendar 2025

[CMS sources and checksums](SOURCES.md) · Retrieved 2026-12-25 Eastern · `data/raw/0/sdud2025_updated11242026.csv`

5,322,430 unique **year × quarter × geography × utilization type × NDC** records, 51,024 distinct NDCs. All quarters include 50 states, DC, Puerto Rico and national totals (XX). Q1 through Q4 have 1,334,081 / 1,328,237 / 1,330,017 / 1,330,095 rows. Coverage confirms the published file, not completeness of underlying claims.

| Geography | Visible | Suppressed |
|---|---:|---:|
| States, DC, PR | 2,404,355 | 2,596,914 |
| XX national | 238,958 | 82,203 |

Use one geography level to avoid double counting. All five measures are blank on suppressed rows. Never treat them as zero. Visible units are positive.

## Exact header and units

```csv
Utilization Type,State,NDC,Labeler Code,Product Code,Package Size,Year,Quarter,Suppression Used,Product Name,Units Reimbursed,Number of Prescriptions,Total Amount Reimbursed,Medicaid Amount Reimbursed,Non Medicaid Amount Reimbursed
```

- FFSU means fee for service and MCOU means managed care. Preserve NDC as 11-digit text (5/4/2). Package Size is the package code. Product Name is limited to ten characters.
- Units Reimbursed uses the drug's reporting unit with three decimals. **Unit type is absent.** Verify it independently before comparing to tablets, mL or other quantities. Number of Prescriptions counts Medicaid prescriptions.
- Amounts are USD to cents, gross of Medicaid rebates. Total includes dispensing fees and both payer components. Use Medicaid Amount Reimbursed for Medicaid alone. These payments cannot isolate acquisition cost.

## Reproduce from repo root

Force CSV quoting for commas inside names and retain leading zeros.

```sh
cd data/raw/0
duckdb -csv <<'SQL'
CREATE TEMP TABLE d AS FROM read_csv('sdud2025_updated11242026.csv',quote='"', header=true, all_varchar=true);
SELECT Year, Quarter,count(*),count(distinct State),string_agg(distinct State,',' order by State),countif("Suppression Used"='true') FROM d GROUP BY ALL ORDER BY 2;
SELECT count(*),count(distinct NDC),count(distinct (Year,Quarter,State,NDC,"Utilization Type")),countif(not regexp_full_match(NDC,'[0-9]{11}')),string_agg(distinct "Utilization Type",',') FROM d;
SELECT State='XX' as is_xx,"Suppression Used",count(*),count("Units Reimbursed"),count("Number of Prescriptions"),count("Total Amount Reimbursed"),count("Medicaid Amount Reimbursed"),count("Non Medicaid Amount Reimbursed"),countif("Units Reimbursed"::decimal(18,3)<=0) FROM d GROUP BY ALL;
SQL
```

# RxNorm REST profile · December 2026

[Source log and retrieval commands](SOURCES.md). Three complete, unpaginated JSON objects under `data/raw/3/`. All returned HTTP 200 with the same ETag. The [version endpoint](https://rxnav.nlm.nih.gov/REST/version.json) reported 07-Dec-2026 and API 3.1.359. The current NDC interval ends in that release month (202612) and the concept reports Active and isCurrent YES. No spending year, prices or rebates. Gross/net is inapplicable.

**Example.** Exact package NDC `00185441605` maps to clinical drug `860975` (SCD). Base ingredient metformin `6809` differs from the basis of strength, metformin hydrochloride `235743`. Strength is 500 MG per 1 EACH, form Extended Release Oral Tablet `316945`, quantity factor 24 HR. Preserve that duration separately. EACH means one tablet here. Package count is unavailable.

**Observed JSON keys and grain** (numeric values and identifiers are strings)

- `version.json` — one release object with `version, apiVersion`.
- `ndc.json → ndcStatus` — one package with `ndc11, status, active, rxnormNdc, rxcui, conceptName, conceptStatus, sourceList.sourceName[]` (7 sources), `altNdc, comment, ndcHistory[]`. Each of 2 history intervals has `activeRxcui, originalRxcui, startDate, endDate` (YYYYMM). Original 311571 spans 200706–200908 and 860975 spans 200910–202612. Both point to active 860975. No alternate package was substituted.
- `concept.json → rxcuiStatusHistory` — one concept with `metaData` (`status, source, releaseStartDate, releaseEndDate, isCurrent, activeStartDate, activeEndDate, remappedDate`, populated dates MMYYYY), `attributes` (`rxcui, name, tty, isMultipleIngredient, isBranded`), `pack` (empty), `derivedConcepts.ingredientConcept[]` (1 record with `ingredientRxcui, ingredientName`) and `definitionalFeatures` below.
  - `ingredientAndStrength[]` (1) — `baseRxcui, baseName, bossRxcui, bossName, activeIngredientRxcui, activeIngredientName, moietyRxcui, moietyName, numeratorValue, numeratorUnit, denominatorValue, denominatorUnit`.
  - `quantityFactor` (1) — `quantityFactorValue, quantityFactorUnit`.
  - `doseFormConcept[]` (1) — `doseFormRxcui, doseFormName`.
  - `doseFormGroupConcept[]` (2) — `doseFormGroupRxcui, doseFormGroupName`.

One illustrative lookup establishes neither population coverage nor historical equivalence. Fields can be absent and ingredient arrays can repeat. Source vocabularies and historical intervals are not additional products.

Reproduce from the repository root.

```sh
cd data/raw/3
grep -Ei '^(HTTP|date:|etag:)' *.headers
jq . version.json ndc.json concept.json
jq '.ndcStatus | [.sourceList.sourceName, .ndcHistory] | map(length)' ndc.json
jq '.rxcuiStatusHistory | [.derivedConcepts.ingredientConcept, (.definitionalFeatures | .ingredientAndStrength, .doseFormConcept, .doseFormGroupConcept)] | map(length)' concept.json
```

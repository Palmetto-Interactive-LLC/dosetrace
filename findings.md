# DoseTrace | What a drug name leaves out

[Run these queries](README.md#reproduce) in DuckDB from the project root after the build. All dollar amounts are nominal USD. [Source register](data/SOURCES.md) · [Limitations](LIMITATIONS.md)

**1. Ingredient matching rose from 67.2% to 89.9%.** Of 850 generic Cost Plus catalog names, 571 matched Medicare by normalized name and 764 by RxNorm plus dictionary rules. We [recovered 203](results/recovered.csv) and lost 10. No reference set establishes higher statistical precision.

```sql
SELECT count(*), countif(baseline), countif(ontology),
 round(100*avg(baseline::int),1),round(100*avg(ontology::int),1),
 countif(ontology AND NOT baseline),countif(baseline AND NOT ontology) FROM coverage;
```

**2. Medicare gross spending linked to those names rose from $56.41 billion to $79.65 billion.** This includes brands. Medicare pools forms and strengths, so neither total represents comparable orders. Among unit-checked NDCs also linked to NADAC and Cost Plus, the corresponding visible 2025 Medicaid shares were $7.27 billion and $10.72 billion. Both Medicaid subsets already require clinical resolution. This second comparison shows what a Medicare name filter would discard.

```sql
SELECT sum(amount::decimal(20,2)) FILTER(baseline),sum(amount::decimal(20,2)) FILTER(ontology) FROM spending;
SELECT sum(medicaid_2025_visible) FILTER(baseline),sum(medicaid_2025_visible) FILTER(ontology)
FROM read_csv('results/sdud_coverage.csv',types={'medicaid_2025_visible':'DECIMAL(20,2)'});
```

**3. The NDC sources supported comparisons for 1,785 clinical drugs**, including 172 ingredient sets with multiple forms. See [per-offer package observations](results/prices.csv). Sucralfate has both tablets and a liquid measured in mL. Medicare cannot recover that split.

```sql
SELECT count(DISTINCT scd) FROM prices WHERE nadac IS NOT NULL AND medicaid IS NOT NULL;
SELECT count(*) FROM 'results/multiform.csv';
```

**4. For 328 of 1,423 eligible 30-count oral solid offers, the entire delivered order came in below the pharmacy benchmark.** Compare the SKU's sample price plus its actual dispensing fee and standard shipping, shipped alone, against 30 times the lowest linked generic NADAC on December 23, 2026. Among 1,390 paired offers, 289 crossed below only at 90 units. NADAC measures acquisition, not retail.

```sql
SELECT count(*),countif(below_before),countif(base+dispensing<floor_rate*quantity),
 countif(below_after) FROM benchmark WHERE quantity=30;
SELECT count(*),countif(below30),countif(below90),countif(below90 AND NOT below30) FROM 'results/quantities.csv';
```

**5. Georgia reported $81.28 versus $3.04 per imatinib tablet** for managed care and fee-for-service in Q2 2025, across 13 and 17 prescriptions. Only eight [state-quarter pairs](checks/paired.md) were visible for that package. Five went in this direction. Gross total reimbursement includes other payers and dispensing, before rebates. The cause is unknown.

```sql
SELECT state,quarter,round(mcou_total_usd/mcou_units,2),round(ffsu_total_usd/ffsu_units,2),
 mcou_prescriptions,ffsu_prescriptions,count(*) OVER(),countif(higher='MCOU') OVER()
FROM 'results/state_pairs.csv' WHERE ndc='59651024130' ORDER BY 1,2;
```

[Case-study calculations](checks/cases.sql) reproduce the article examples. [Mapping coverage](results/levels.csv) and [unresolved records](results/attrition.csv) show where identifiers failed.

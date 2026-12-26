# Medicaid units and national reimbursement, 2025

Retrieved December 25, 2026. CMS [Drug Products in the Medicaid Drug Rebate Program](https://data.medicaid.gov/dataset/0ad65fe5-3ad3-5d79-a3f9-7893ded7963a) publishes a multi-year file. The [2026 Q3 release](https://download.medicaid.gov/data/drugproducts-q3-2026.csv) contains all four 2025 quarters. Only 2025 rows supply unit codes. The utilization input is [CMS 2025 State Drug Utilization Data](https://data.medicaid.gov/dataset/158a1baa-5506-400a-8ec3-97756f0b0536), documented in [SOURCES.md](SOURCES.md).

Run from the repository root with Python and DuckDB (tested with 2.0.1).

```sh
mkdir -p data/raw/units data/raw/0
curl -fLsS https://download.medicaid.gov/data/drugproducts-q3-2026.csv -o data/raw/units/drugproducts-q3-2026.csv
curl -fLsS https://data.medicaid.gov/api/1/metastore/schemas/data-dictionary/items/8b3e3880-fd1b-487c-9817-9aa93009f2aa -o data/raw/units/dictionary.json
curl -fLsS https://download.medicaid.gov/data/sdud2025_updated11242026.csv -o data/raw/0/sdud2025_updated11242026.csv
work/.venv/bin/python medicaid.py
shasum -a 256 data/raw/units/* work/med.csv
```

| File | SHA-256 |
|---|---|
| dictionary.json | `2c1a46f02e9980f2a23ed970c3be3ec6c23a0c0eff6294db3a8ae9aab0637e54` |
| drugproducts-q3-2026.csv | `9e91d82332202789c2c1d7a281ca47991f5c35dc63f0866fbe755b26264867b5` |
| med.csv | `c5839c7cfbc81b0987d82483b6a90244e05603ccc479e5eaf66f5af48f197343` |

## Reading work/med.csv

- **ndc** preserves all 51,024 distinct 11-digit SDUD identifiers. Import as text to retain leading zeros.
- **unit** carries the exact MDRP Unit Type when the NDC has one distinct nonblank code during 2025. Of 43,806 typed NDCs, 35,320 have visible national utilization. The remaining 7,218 untyped NDCs include 7,180 absent from 2025 products and 38 with conflicting codes. Both cases export blanks. A single annual code does not prove coverage in every quarter. The CMS dictionary omits some observed codes, including EA and MCI. No package conversion or dose equivalence is inferred.
- **amount** sums Medicaid Amount Reimbursed in USD before rebates, including applicable dispensing fees. **units** sums Units Reimbursed. Both use only unsuppressed national XX rows across FFSU and MCOU. State rows never contribute to totals. A blank unit makes a per-unit comparison unsafe even when numeric totals exist.
- **quarters** counts distinct quarters with visible national rows. Of 51,024 NDCs, 37,071 have at least one such quarter. Others retain blank amount and units with zero quarters. Four visible quarters can still include incomplete coverage when one utilization type is suppressed. Reported zero amounts remain zero.

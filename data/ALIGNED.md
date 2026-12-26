# 2025 national Medicaid reimbursement and weekly NADAC

Run `work/.venv/bin/python aligned.py` from the repository root with DuckDB, curl, the [2025 SDUD CSV](https://download.medicaid.gov/data/sdud2025_updated11242026.csv) in `data/raw/0/` and the outputs of `medicaid.py` and `rx.py` in `work/`. The script downloads missing NADAC data and checks both annual CSVs against pinned SHA-256 digests.

[CMS 2025 NADAC](https://data.medicaid.gov/dataset/f38d0706-1239-442c-a3cc-40ef1b686ac0) · [annual CSV](https://download.medicaid.gov/data/nadac-national-average-drug-acquisition-cost-12-31-2025.csv) · [CMS catalog](https://data.medicaid.gov/data.json). Retrieved December 25, 2026 Eastern (December 26 UTC). The local file `data/raw/aligned/nadac.csv` matches the HTTP length of 139,475,442 bytes. SHA-256 values below are local reproducibility checks.

| File | SHA-256 |
|---|---|
| nadac.csv | 317c0387d2005b18ade760029bf61b3ff5a3aab74ef96e322d319432c410ed80 |
| sdud2025_updated11242026.csv | 967c142333655e00d53b061ca8728bddc0155305aeb10cc1077fe8e2fce6a88a |
| med.csv | c5839c7cfbc81b0987d82483b6a90244e05603ccc479e5eaf66f5af48f197343 |
| rx.csv | 8139cd3d2b943a078c87dfc112e16e4ae0e5171632b209d099e0521c4f85d6b6 |
| aligned.csv | fb5e27891c6e0f9d2cab2b408612bc2b74b4db1b385ee5a6bfa551a229148a2c |

## Inclusion and interpretation

- All 1,608,416 NADAC rows are unique by 11-digit NDC and As of Date. The 53 Wednesdays span January 1 through December 31. Use the publication quarter even if the effective date is earlier. Require every date in that quarter (13, 13, 13, 14), positive NADAC Per Unit, EA and rate classification G throughout. Take the minimum and maximum published USD per each. No filling gaps.
- Match the exact NDC to the 2025 MDRP unit from med.csv. Accept EA directly. Accept TAB only when the same NDC's RxNorm form ends in Tablet and CAP only when it ends in Capsule. The 2026 RxNorm snapshot supplies form evidence for 2025 records. Historical products missing from that snapshot may be excluded. No equivalent NDC substitution.
- Keep unsuppressed 2025 XX national rows separately for FFSU (fee for service) and MCOU (managed care), with positive units, known amount and prescription count. Use SDUD Total Amount Reimbursed including non-Medicaid payments, divided by reported units. Ignore med.csv monetary fields. Preserve fractional units. Claims means Number of Prescriptions.
- Reimbursement is gross before rebates and includes dispensing fees. NADAC is an invoice acquisition benchmark excluding off-invoice concessions. The difference cannot establish PBM profit, actual acquisition cost or savings. The comparison is between a quarterly average and weekly benchmarks, without individual fill dates.

## Reproduction checks

The script prints the following counts using exact decimal `amount > high * units` to avoid rounding the exported rate. Rows are NDC × quarter × program observations.

| MDRP unit | Rows | NDCs | Above quarterly maximum |
|---|---:|---:|---:|
| EA | 3,574 | 597 | 2,703 |
| TAB | 96,489 | 14,135 | 92,142 |
| CAP | 23,825 | 3,513 | 21,305 |
| All | 123,888 | 18,245 | 116,150 |
| Imatinib subset, clinical ILIKE 'imatinib %' | 100 | 17 | 86 |

Independent raw CSV check for imatinib 400 mg oral tablet, NDC 59651024130, Q4 MCOU confirmed 929 prescriptions, $524,487.00 divided by 27,476.5 reported units versus a maximum of $3.09320 across 14 weekly observations. Two consecutive builds produced identical CSV bytes.

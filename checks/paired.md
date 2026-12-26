# Imatinib 400 mg oral tablets in 2025 Medicaid data

Run `work/.venv/bin/python paired.py` after closing the writer to `work/a.db`.
[Pair ledger](../results/state_pairs.csv) · [Source records](../data/SOURCES.md) · [Unit checks](../data/UNITS.md)

Select distinct NDCs from `prices` with `scd='403879' AND class='G'`.
The December 2026 NADAC generic designation defines this retrospective cohort.
It does not establish 2025 acquisition cost or generic status at dispensing.

Within each state, quarter and exact package NDC, compare fee-for-service (FFSU)
with managed care (MCOU). Exclude national XX rows. Require two unsuppressed
records, positive units and a confirmed TAB unit. Divide each program's
**Total Amount Reimbursed** by its own **Units Reimbursed**. Compare by exact
cross multiplication before rounding. Each matched cell gets one vote.

## Coverage and direction

Observed counts unique state-quarter-NDC keys with either program present,
including suppressed records. State counts are distinct within each row.

| Cohort | Observed | Both visible | States | MCOU higher | FFSU higher | Equal |
|---|---:|---:|---:|---:|---:|---:|
| All | 758 | 8 | 4 | 5 | 3 | 0 |
| Except focal | 564 | 0 | 0 | 0 | 0 | 0 |
| 00093763056 | 166 | 0 | 0 | 0 | 0 | 0 |
| 00378224693 | 131 | 0 | 0 | 0 | 0 | 0 |
| 00904662104 | 0 | 0 | 0 | 0 | 0 | 0 |
| 31722029730 | 11 | 0 | 0 | 0 | 0 | 0 |
| 42292004401 | 0 | 0 | 0 | 0 | 0 | 0 |
| 42292004403 | 10 | 0 | 0 | 0 | 0 | 0 |
| 43598034531 | 0 | 0 | 0 | 0 | 0 | 0 |
| 43598034579 | 0 | 0 | 0 | 0 | 0 | 0 |
| 59651024130 (focal) | 194 | 8 | 4 | 5 | 3 | 0 |
| 60505290103 | 162 | 0 | 0 | 0 | 0 | 0 |
| 62135065930 | 0 | 0 | 0 | 0 | 0 | 0 |
| 68001062304 | 17 | 0 | 0 | 0 | 0 | 0 |
| 82009008730 | 67 | 0 | 0 | 0 | 0 | 0 |
| 82249002130 | 0 | 0 | 0 | 0 | 0 | 0 |

## Dollars per tablet in matched cells

Each pooled rate divides summed dollars by summed units within that program.
Different volumes give the two programs different weights. The last column
takes the median of within-pair differences, giving each pair equal weight.

| Cohort | Pooled FFSU | Pooled MCOU | Median MCOU minus FFSU |
|---|---:|---:|---:|
| All | 3.0402 | 12.1733 | +0.1261 |
| 59651024130 (focal) | 3.0402 | 12.1733 | +0.1261 |

## State sensitivity

| State | Pairs | MCOU higher | FFSU higher | Equal | Median difference ($) |
|---|---:|---:|---:|---:|---:|
| GA | 2 | 2 | 0 | 0 | +53.6737 |
| MA | 3 | 1 | 2 | 0 | -0.6548 |
| MS | 1 | 1 | 0 | 0 | +0.2044 |
| OH | 2 | 1 | 1 | 0 | -0.1401 |

### Leave one state out

Recompute pooled rates after dropping each state's pairs in turn to check
whether one state drives the apparent difference.

| Omitted | Pairs left | MCOU higher | Pooled FFSU | Pooled MCOU |
|---|---:|---:|---:|---:|
| GA | 6 | 3 | 3.0793 | 3.8599 |
| MA | 5 | 4 | 3.0442 | 14.3060 |
| MS | 7 | 4 | 3.0157 | 13.3310 |
| OH | 6 | 4 | 3.0289 | 20.6792 |

### Largest absolute gap

GA Q2 2025, NDC `59651024130`. FFSU reported $1,552.58 across 510.000
tablets (17 prescriptions), or $3.0443 per tablet. MCOU reported
$38,526.19 across 474.000 tablets (13 prescriptions), or $81.2789
per tablet. This example was selected for its extreme gap.

## Interpretation

Missing and suppressed records are unknown. Repeated quarters in one state
are correlated. These selected pairs cannot establish a national pattern.
Gross reimbursement includes dispensing fees and non-Medicaid payments,
before rebates. Prescription sizes, pharmacy mix and contracts can differ.
The data cannot identify PBM spread, profit, causal overpayment or savings.

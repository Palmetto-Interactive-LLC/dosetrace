# How we checked the Massachusetts payments

[Eight side-by-side comparisons](../results/massachusetts.csv) · [All qualifying packages](../results/sustained.csv) · [SQL](../payments.sql) · [Reproduction queries](payments.sql)

Run `make all`, then `duckdb work/a.db < checks/payments.sql` with the DuckDB CLI. The two new tests in [test_evidence.py](../test_evidence.py) read the 16 original Massachusetts rows independently of the SQL.

## Which records qualify?

Each comparison holds state, year, quarter and 11-digit package code constant. We use 2025 visible [Medicaid](../data/UNITS.md) fee-for-service and managed care records, excluding national totals. The oral tablet or capsule must have a matching reporting unit and an RxNorm clinical drug that agrees with a Cost Plus generic offer. Both identifiers and the catalog reflect December 2026. We also require a generic NADAC rate in December 2026 and every published week of the 2025 quarter. [Acquisition benchmarks](../data/ALIGNED.md) do not identify actual purchase prices.

For each payment method we divide Total Amount Reimbursed by Units Reimbursed. This includes dispensing fees and other payers before rebates. It differs from the Medicaid-only field shown in the national search results. The annual averages divide summed dollars by summed units. Fills count prescriptions including refills. Averages do not describe individual prescriptions.

We selected state and package combinations with four qualifying quarters. Each quarter required positive amounts and at least 100 prescriptions on each side. The larger average number of units per prescription could be at most 110% of the smaller. These exploratory choices reduce the influence of small groups and differences in prescription size. They leave out most records. We did not match patients, pharmacies, plans or contract terms.

## Why these two packages?

We divided the health plan rate by the direct rate in each quarter and ranked each state and package by its **smallest** quarterly ratio. This favors differences that persist all year. Massachusetts occupied the first two places out of 2,152 qualifying state and package pairs, spanning 317 clinical drugs in 32 states. Each pair counts once regardless of spending. Eight pairs had a plan rate at least twice as high in every quarter. In 734 the direct rate was at least twice as high every quarter.

Both Massachusetts packages map to [RxNorm 476556](https://rxnav.nlm.nih.gov/REST/rxcui/476556/historystatus.json). The [Teva label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e1e4d828-7870-4ea9-a66a-e658487bd859) and [Laurus label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a7ccbbf-da20-4012-9717-31c411efb3fb) document the same strengths and 30 tablets per bottle. One prescription may cover multiple bottles. Preserve the leading zeros when importing the CSV.

The April to June example is the Teva quarter with the closest average fill sizes. Dividing $10,950.64 by 238 and $293,329.71 by 522 gives the published per-prescription amounts. The unit counts are 14,601 and 32,012. [CSV](../results/massachusetts.csv) columns direct and plan refer to FFSU and MCOU.

## Sensitivity and limits

Widening the fill-size limit to 20% moves the two packages to first and third. Removing it puts them at 12th and 46th. For Teva, using only Medicaid's share still gives a ratio above 12 in every quarter. Changing the comparison group changes the ranking. This is an exploratory finding selected after examining the records.

The records do not reveal net spending, the pharmacy's invoice, subsequent adjustments or any intermediary's profit. Reported amounts can reflect different contracts or reporting practices. 2026 cash offers are context only. We never substitute them for a 2025 claim or attribute a savings amount to a state.

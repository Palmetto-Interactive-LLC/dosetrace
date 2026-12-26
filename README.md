# DoseTrace

**What can we learn when a pharmacy publishes both its prices and its product identifiers?**

[Read the article](article.md) · [Five findings and SQL](findings.md) · [Original sources](data/SOURCES.md) · [Download results](results/) · [Six publication figures](figures/)

![Name matching versus RxNorm](figures/coverage.png)

We tested the [Cost Plus Drugs pricing API](https://api-docs.costplusdrugs.com/) against Medicare Part D, Medicaid utilization and pharmacy acquisition benchmarks. RxNorm and explicit dictionary rules recovered 203 names and missed 10 that matched by name alone. Medicare still pools strengths and forms. To check dollars per tablet we followed package codes into Medicaid and NADAC.

[Imatinib investigation](checks/paired.md) · [Fee comparisons](results/benchmark.csv) · [Order sizes](results/quantities.csv) · [Source profiles](data/PROFILE.md) · [Graph schema](ontology.md) · [Limitations](LIMITATIONS.md)

## Reproduce

Run at the repository root with Python 3.13, uv, curl and make. The build downloads pinned public data, verifies SHA-256, generates the GraphML and DuckDB files in work, exports CSVs and runs tests. It uses [a frozen extract of the December 25 Cost Plus fields](data/offers.json.gz) because the API changes. [Restoration and verification](data/RESTORE.md) explains how to check an original API capture. No credentials or cloud runtime required.

```sh
uv venv --python 3.13
uv pip install -r requirements.txt
make all
make check
```

Use the DuckDB CLI with `duckdb work/a.db` to run [the queries](findings.md). The Python package can also run them. The CSVs import directly into DuckDB. Read NDC and concept IDs as text, including leading zeros. Verify outputs with `shasum -a 256 -c checks/outputs.sha256`.

For the static local dashboard run `make serve` and visit [localhost](http://127.0.0.1:18629/). To regenerate the six PNGs and [standalone chart](results/match-rate.svg), install Google Chrome and run `make capture`. Browser rendering varies by platform.

## Read the evidence

| Question | Files |
|---|---|
| What matched or failed? | [Baseline](results/base.csv) · [Unmatched](results/unmatched.csv) · [All names](results/coverage.csv) · [Recovered pairs](results/recovered.csv) · [Ingredient links](results/matched.csv) |
| What happened to each package? | [Lookup levels](results/levels.csv) · [Reasons](results/attrition.csv) · [NDC crosswalk](results/mapping.csv) · [Offer edges](results/audit.csv) · [Offer outcomes](results/offers.csv) |
| Where are product comparisons possible? | [Clinical offers](results/verified.csv) · [Price observations](results/prices.csv) · [Multiple forms](results/multiform.csv) · [Unit verification](data/UNITS.md) |
| What spending is linked? | [Medicare per named drug](results/spending.csv) · [Medicare totals](results/totals.csv) · [Medicaid subsets](results/sdud_coverage.csv) |
| Can I check the case study? | [Medicaid by quarter](results/national.csv) · [2025 weekly methodology](data/ALIGNED.md) · [State comparisons](results/state_pairs.csv) · [Hand-check sample](checks/sample.csv) |

Each spending row is a single CMS Overall brand and generic pair. The weighted column is the 2024 CMS weighted average per dosage unit. Join through ingredient sets for context only. The prices table repeats each SKU across eligible packages. Never sum spend or orders down that table. The 2025 Medicaid amount column is the Medicaid component. National quarterly and state case studies instead use gross total reimbursement including other payers. Missing values stay missing.

An independent research project from [Palmetto Interactive](https://palmettointeractive.com/). No affiliation with or endorsement by Cost Plus Drugs, CMS or NLM is implied.

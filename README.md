# DoseTrace

[Read the article](article.md) · [Six graphics](figures/) · [Findings and SQL](findings.md) · [Source files](data/SOURCES.md) · [Limitations](LIMITATIONS.md)

Cost Plus listed 30 imatinib tablets at **$39.75 delivered**. The U.S. pharmacy cost benchmark for the same strength and quantity was **$85.40**. How do you check that comparison when the same drug goes by different names?

[![Cost Plus and Medicare use different names for the same ingredient](figures/identity.png)](article.md)

## View the figures

After downloading this repo, open a terminal in the project folder. With Python 3 and make installed, run

```sh
make serve
```

Open [DoseTrace on your computer](http://127.0.0.1:18629/). No package install, account or data download is needed for this view. Press Ctrl+C to stop. If the port is busy, use `make serve PORT=8080` and visit [port 8080](http://127.0.0.1:8080/).

## Reproduce

To rebuild the analysis on macOS or Linux, install [uv](https://docs.astral.sh/uv/), make, curl and shasum. Allow several GB of disk space. From the repo root run

```sh
make all
```

This creates a dedicated Python 3.13 environment in `work/.venv`, installs hash-locked packages, verifies six public downloads and checks the [frozen Cost Plus extract](data/offers.json.gz). It rebuilds the database and graph in `work/`, rewrites the analytical outputs and runs tests. [Restoration notes](data/RESTORE.md) explain how to check a retained API response. [Security and verification](SECURITY.md) covers integrity checks and dependency review.

| Task | Command |
|---|---|
| Repeat input checks, tests and output checks offline | `make check` |
| Run [the published queries](findings.md) with the DuckDB CLI | `duckdb work/a.db` |
| Regenerate figures and [SVG](results/match-rate.svg) with uv and installed Chrome | `make capture` |

[How the records connect](ontology.md) · [20 examples](checks/sample.csv) · [Georgia case study](checks/paired.md) · [Data profiles](data/PROFILE.md)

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

# DoseTrace

[Read the article](article.md) · [Six graphics](figures/) · [Findings and SQL](findings.md) · [Source files](data/SOURCES.md) · [Limitations](LIMITATIONS.md)

[**Download Check a med for free**](https://github.com/Palmetto-Interactive-LLC/dosetrace/releases/download/v1.0.0/DoseTrace.html) · [Release and checksums](https://github.com/Palmetto-Interactive-LLC/dosetrace/releases/tag/v1.0.0)

Open the downloaded HTML file in your browser. Search a drug, strength or 11-digit package code. Choose a package and state, then export the comparison as a CSV. No server, account or installation required. Searches stay on your computer. External source links need internet access.

Try **00093770456**. Massachusetts reported $46.01 per prescription directly and $561.93 through health plans in the second quarter of 2025. Both groups averaged about 61 tablets. Switch to **42385095330** for another supplier of the same tablet.

[![Two packages of the same tablet in Massachusetts](figures/identity.png)](article.md)

[Massachusetts records](results/massachusetts.csv) · [All 2,152 comparisons](results/sustained.csv) · [How we selected the records](checks/payments.md)

The search covers available generic offers with at least one unit-checked comparison. State results require comparable prescription sizes and sufficient visible data all year. National figures use Medicaid's share. State comparisons include all payers. Missing results never mean zero. The catalog is a December 2026 snapshot, not a live quote.

## Run from the repository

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

This creates a dedicated Python 3.13 environment in `work/.venv`, installs hash-locked packages, verifies six public downloads and checks the [frozen Cost Plus extract](data/offers.json.gz). It rebuilds the database and graph in `work/`, rewrites the analytical outputs, generates DoseTrace.html and runs tests. [Restoration notes](data/RESTORE.md) explain how to check a retained API response. [Security and verification](SECURITY.md) covers integrity checks and dependency review.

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

## License

The original DoseTrace software is free to use and modify under the [MIT License](LICENSE). The license covers the software. External datasets retain their source terms, and the bundled fonts use the [Open Font License](SECURITY.md#dashboard-assets). The article and publication figures are separate editorial material.

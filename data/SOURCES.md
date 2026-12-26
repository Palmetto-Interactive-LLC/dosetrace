# DoseTrace | Source register

Retrieved 2026-12-25 America/New_York (2026-12-26 UTC). [Profile](PROFILE.md) · [SHA-256 manifest](SHA256SUMS). Verify from the project root with `shasum -a 256 -c data/SHA256SUMS`. Live URLs can change. Preserve cached responses to reproduce the snapshot. The local raw cache is excluded from Git.

## Cost Plus Drugs

[Downloads](https://markcubancostplusdrugcompany.com/downloads) offers Excel by request. Used the [official pricing API](https://api-docs.costplusdrugs.com/index.html) and [complete CPD list](https://api.costplusdrugs.com/pricelist/cpd) instead. No product pages. The API supplies no price effective date. Re-fetch in a fresh directory to avoid overwriting the snapshot.

```sh
curl -fsSL https://markcubancostplusdrugcompany.com/downloads -o downloads.html
curl -fsSL https://api-docs.costplusdrugs.com/index.html -o api.html
curl -fsSL --compressed https://api.costplusdrugs.com/pricelist/cpd -o cpd.json
```

Cached in `data/raw/costplus/`.

## Study evidence

Cached under `data/raw/study/`.

- [PubMed paper](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:35724381&format=json) and [published correction](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:35816714&format=json) indexed together in [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:35724381%20OR%20EXT_ID:35816714&format=json&resultType=core) (citations.json).
- [OpenAlex methods excerpt](https://api.openalex.org/works/https://doi.org/10.7326/m22-0756) (m22-0756.json) confirms 109 drugs and catalog date. [Correction record](https://api.openalex.org/works/https://doi.org/10.7326/l22-0294) (l22-0294.json) lacks the correction text.
- [Medical Economics](https://www.medicaleconomics.com/view/medicare-could-save-billions-buying-generics-through-mark-cuban-prescription-drug-company) (coverage.html) describes the 89/109 comparison, exclusions and 2020 data. The publisher restricted access to the full letter (DOI 10.7326/M22-0756) and correction (DOI 10.7326/L22-0294). The effect of that correction remains unverified.

# CMS Medicare Part D Spending by Drug

Retrieved 2026-12-25 Eastern (2026-12-26 UTC). [Annual dataset](https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug/medicare-part-d-spending-by-drug) · [API metadata](https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug/medicare-part-d-spending-by-drug/api-docs). The [CMS catalog](https://data.cms.gov/data.json) identifies calendar 2024 as the latest annual period, modified 2026-06-25. Newer preliminary quarterly observations belong to a separate series.

Cached under `data/raw/2/`. Reproduce from the workspace root in a fresh directory. The live catalog and API can roll forward. Check the year and hash before reusing.

```sh
mkdir -p data/raw/2
cd data/raw/2
curl -fsSL https://data.cms.gov/data.json | jq '.dataset[]|select(.title|startswith("Medicare Part D Spending by Drug :"))' > catalog.json
jq '.title,.temporal,.modified,.distribution[0].description' catalog.json
curl -fsSL https://data.cms.gov/sites/default/files/2026-06/98218f98-166c-4723-8438-c344a4ef96a6/DSD_PTD_RY26_P04_V10_DY24_BGM.csv -o partd.csv
curl -fsSL https://data.cms.gov/data-api/v1/dataset/7e0b4365-fd63-4a29-8f5e-e0ac9f66a81b/data/stats -o stats.json
curl -fsSL https://data.cms.gov/data-api/v1/dataset-resources/7e0b4365-fd63-4a29-8f5e-e0ac9f66a81b -o resources.json
curl -fsSL https://data.cms.gov/sites/default/files/2026-06/Medicare%20Part%20D%20Spending%20by%20Drug%20Data%20Dictionary%2020260603_508.pdf -o dictionary.pdf
curl -fsSL https://data.cms.gov/sites/default/files/2026-06/d7e0a571-9d08-40ec-8278-1b2300f59424/DSD_PTD_RY26_20260603_Methodology_WDDSE_508.pdf -o methodology.pdf
wc -c partd.csv
shasum -a 256 partd.csv
cat stats.json
```

CSV size 5,326,806 bytes. SHA-256 `5dcc9d7bd7d7f88d9f6b24485c06d961ed6d70f9aa6deffa50dd47a6854c2a55`. Both API row counts equal 14,536. See [profile](PROFILE.md) for the independent CSV check.

# CMS NADAC source

Retrieved 2026-12-25 Eastern (2026-12-26 03:03 UTC). All cached files are in `data/raw/1/`.

- [CMS 2026 weekly reference data and dictionary](https://data.medicaid.gov/dataset/fbb83258-11c7-47f5-8b18-5f8e79f7e704). [Metadata](https://data.medicaid.gov/api/1/metastore/schemas/dataset/items/fbb83258-11c7-47f5-8b18-5f8e79f7e704) in `meta.json`, modified 2026-12-21 18:07 UTC, points to [nadac-national-average-drug-acquisition-cost-12-23-2026.csv](https://download.medicaid.gov/data/nadac-national-average-drug-acquisition-cost-12-23-2026.csv), cached under that filename.
- File matches HTTP Content-Length in `headers.txt` (133,485,403 bytes). SHA-256 `64aeddf6bacf658003a6ee7de71bcc340da07482b6987ed949159070c0b05101`.
- CMS API responses `count.json` and `week.json` verify annual and latest weekly counts in [PROFILE.md](PROFILE.md). [CMS invoice methodology, slide 5](https://www.medicaid.gov/medicaid/prescription-drugs/downloads/retail-price-survey/nadac-overview-operations.pdf#page=5) explains rebate exclusions.

Recheck in a fresh directory. Live metadata and annual count will change with new releases.

```sh
id=fbb83258-11c7-47f5-8b18-5f8e79f7e704
api=https://data.medicaid.gov/api/1
curl -fsSL "$api/metastore/schemas/dataset/items/$id" -o meta.json
jq '.modified,.distribution[0].downloadURL' meta.json
curl -fsSL -D headers.txt -O https://download.medicaid.gov/data/nadac-national-average-drug-acquisition-cost-12-23-2026.csv
curl -fsSL "$api/datastore/query/$id/0?limit=1" -o count.json
curl -fsSL "$api/datastore/query/$id/0?limit=1&conditions%5B0%5D%5Bproperty%5D=as_of_date&conditions%5B0%5D%5Bvalue%5D=2026-12-23&conditions%5B0%5D%5Boperator%5D=%3D" -o week.json
jq .count count.json week.json
wc -c *.csv
shasum -a 256 *.csv
```

# Medicaid State Drug Utilization Data (SDUD)

Retrieved 2026-12-25 America/New_York (2026-12-26 UTC). All cached paths below are relative to `data/raw/0/`.

- [CMS 2025 dataset](https://data.medicaid.gov/dataset/158a1baa-5506-400a-8ec3-97756f0b0536) and [catalog](https://data.medicaid.gov/data.json) (`catalog.json`). Catalog modified time for 2025 was 2026-11-24T16:28:32Z. The [2026 API](https://data.medicaid.gov/api/1/datastore/query/2957a7f9-9a15-453e-9afd-3bbdcbac8fd3/0?limit=1&sort%5B0%5D%5Bproperty%5D=quarter&sort%5B0%5D%5Border%5D=desc) (`latest.json`) returned Q2 first in descending quarter order. 2025 is the latest full calendar year.
- [sdud2025_updated11242026.csv](https://download.medicaid.gov/data/sdud2025_updated11242026.csv) matches HTTP Content-Length of 509,785,751 bytes. HTTP Last-Modified was 2026-12-07 17:11:42 UTC (`headers.txt`). SHA-256 `967c142333655e00d53b061ca8728bddc0155305aeb10cc1077fe8e2fce6a88a`.
- [2025 API](https://data.medicaid.gov/api/1/datastore/query/158a1baa-5506-400a-8ec3-97756f0b0536/0?limit=1) (`count.json`) confirms 5,322,430 records. [CMS field dictionary](https://data.medicaid.gov/api/1/metastore/schemas/data-dictionary/items/6eb01b59-271e-4a58-b9b8-2d17e2cbd34b) (`dictionary.json`) defines reimbursement, units and codes. CMS FAQ 91811 identifies XX as national.

Recheck from repo root. Live metadata may change. Download the pinned CSV in an empty directory with `curl -fLsS -D headers.txt -O https://download.medicaid.gov/data/sdud2025_updated11242026.csv`.

```sh
cd data/raw/0
jq '.dataset[] | select(.title=="State Drug Utilization Data 2025") | .modified,.distribution' catalog.json
jq .count count.json
jq '.results[0].quarter' latest.json
wc -c sdud2025_updated11242026.csv
shasum -a 256 sdud2025_updated11242026.csv
```

# RxNorm via NLM RxNav REST

Retrieved 2026-12-25 America/New_York (2026-12-26 03:03 UTC). Cached under `data/raw/3/` with matching `.headers` files and SHA256SUMS for JSON. Official specifications cover [version](https://lhncbc.nlm.nih.gov/RxNav/APIs/api-RxNorm.getRxNormVersion.html), [NDC status](https://lhncbc.nlm.nih.gov/RxNav/APIs/api-RxNorm.getNDCStatus.html) and [concept history](https://lhncbc.nlm.nih.gov/RxNav/APIs/api-RxNorm.getRxcuiHistoryStatus.html). Example selected from the [NLM NDC list for 860975](https://rxnav.nlm.nih.gov/REST/rxcui/860975/ndcs.json).

Verify the snapshot from the repository root, then repeat the live requests in a temporary directory. Live content can change.

```sh
(cd data/raw/3 && shasum -a 256 -c SHA256SUMS)
cd "$(mktemp -d)" || exit 1
curl -fsSL -D version.headers https://rxnav.nlm.nih.gov/REST/version.json -o version.json
curl -fsSL -D ndc.headers 'https://rxnav.nlm.nih.gov/REST/ndcstatus.json?ndc=00185441605&altpkg=0&history=0' -o ndc.json
curl -fsSL -D concept.headers https://rxnav.nlm.nih.gov/REST/rxcui/860975/historystatus.json -o concept.json
```

## Bulk analysis and supplemental files

All retrieved 2026-12-25 Eastern. [NLM release list](https://www.nlm.nih.gov/research/umls/rxnorm/docs/rxnormfiles.html) · [December 7 current prescribable content](https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_12072026.zip) saved as `data/raw/3/rx.zip`. Bulk resolution avoids tens of thousands of live calls. [Unit codes and retrieval](UNITS.md) from [CMS MDRP](https://download.medicaid.gov/data/drugproducts-q3-2026.csv) and [weekly bounds](ALIGNED.md) from [2025 NADAC](https://download.medicaid.gov/data/nadac-national-average-drug-acquisition-cost-12-31-2025.csv) supplement the initial profile. [Public posts](../social.md) supply editorial context only.

## Massachusetts package verification

Checked December 25, 2026 Eastern. The DailyMed labels for [Teva 0093-7704-56](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e1e4d828-7870-4ea9-a66a-e658487bd859) and [Laurus 42385-953-30](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a7ccbbf-da20-4012-9717-31c411efb3fb) identify 30-tablet bottles of the [same strength](https://rxnav.nlm.nih.gov/REST/rxcui/476556/historystatus.json). Code, dosage and package count are also present in the cached Medicaid product file. The [comparison](../checks/payments.md) uses the same local releases as the main analysis.

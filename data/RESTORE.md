# Replay the analysis inputs

After `make all`, run these checks from the project root. The downloader needs curl and a filesystem supporting hard links. No credentials are needed.

```sh
work/.venv/bin/python data/restore.py --only units sdud nadac nadac2025 partd rxnorm
work/.venv/bin/python data/restore.py --check --only units sdud nadac nadac2025 partd rxnorm
```

The default destination is `data/raw`. Use `--raw-dir` for a separate copy. The first command downloads missing files only. The second verifies offline without writing. Both validate byte counts and SHA-256 against [restore.py](restore.py), including existing files. The script checks temporary files before installing them, never replaces an existing file, and exits nonzero if any selected input fails. Use a fresh directory after a mismatch. A newer download cannot reproduce the original analysis.

| Selection for `--only` | Pinned source | Destination relative to raw directory |
|---|---|---|
| units | [Medicaid reporting units](UNITS.md) | `units/drugproducts-q3-2026.csv` |
| nadac2025 | [Weekly acquisition costs](ALIGNED.md) | `aligned/nadac.csv` |
| sdud | [Medicaid 2025, November 24 update](https://download.medicaid.gov/data/sdud2025_updated11242026.csv) | `0/sdud2025_updated11242026.csv` |
| nadac | [NADAC annual file through December 23, 2026](https://download.medicaid.gov/data/nadac-national-average-drug-acquisition-cost-12-23-2026.csv) | `1/nadac-national-average-drug-acquisition-cost-12-23-2026.csv` |
| partd | [Medicare Part D 2024](https://data.cms.gov/sites/default/files/2026-06/98218f98-166c-4723-8438-c344a4ef96a6/DSD_PTD_RY26_P04_V10_DY24_BGM.csv) | `2/partd.csv` |
| rxnorm | [NLM RxNorm Prescribable Content, December 7, 2026](https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_12072026.zip) | `3/rx.zip` |
| costplus | [CPD mail order API](https://api.costplusdrugs.com/pricelist/cpd), captured December 25, 2026 Eastern | `costplus/cpd.json` |

See [source register](SOURCES.md) for provenance. This command excludes ancillary metadata and RxNav examples.

## Cost Plus replay and redistribution

The [API overview](https://api-docs.costplusdrugs.com/index.html) documents unauthenticated access to current lists. The [CPD reference](https://api-docs.costplusdrugs.com/cpd.html) describes the full list. I found no documented historical selector, immutable public copy or explicit permission to redistribute the full response. The [Wayback lookup](https://archive.org/wayback/available?url=api.costplusdrugs.com/pricelist/cpd&timestamp=20261226) returned no capture. The [general terms page](https://www.costplusdrugs.com/terms/) did not expose readable terms during review. Redistribution rights remain unverified.

The live API matched the original capture during testing. Its contents can change. Preserve the 4,150,819 decoded bytes exactly, including JSON field order and whitespace. SHA-256 is `acae94e25fc5acf8fd9c91477f746ccceb859948b807b4c81643aad9288b5bea`.

To test replay from a retained copy without changing the original cache, run

```sh
replay="$(mktemp -d)"
work/.venv/bin/python data/restore.py --raw-dir "$replay" --only costplus --cpd-snapshot data/raw/costplus/cpd.json
work/.venv/bin/python data/restore.py --raw-dir "$replay" --only costplus --check
```

The build uses [offers.json.gz](offers.json.gz), a dated extract of the factual fields needed for replay. The full API payload stays local. To verify extraction with the original response, run `python data/freeze.py` after restoring the original Cost Plus file. [catalog.py](../catalog.py) verifies the decompressed digest. The units selector installs the [CMS product CSV](UNITS.md) and [aligned.py](../aligned.py) separately retrieves the 2025 NADAC file. The input checks in the build apply to analytic files. The full raw manifest also includes local headers and discovery responses that can change on retrieval.

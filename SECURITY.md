# Security and reproducibility

Use a trusted checkout. No credentials, cloud accounts or patient records are needed. Run as an ordinary user. Keep the dashboard local. `make serve` uses Python's development server on 127.0.0.1 and serves only the web directory. Keep symlinks out of that directory.

## Rebuild and verify

Run `make all` with make, uv, curl and shasum. uv selects Python 3.13 and manages a dedicated environment in `work/.venv`. The optional `make capture` uses a separate environment in `work/.capture` and requires installed Google Chrome. Both environments are synchronized to hash-pinned wheels. Keep personal packages outside these directories.

The downloader uses HTTPS and checks file size and SHA-256 before installing each missing input. It rejects mismatched existing files. The analysis reads the bundled Cost Plus extract and checks its decompressed digest. Run `make check` after building to repeat the six input checks, extract check, tests and [output checks](checks/outputs.sha256) offline. The output manifest covers analytical files. Browser images and the local database are outside its scope.

If verification fails, keep the failed file for diagnosis. Compare the source and digest with the [source register](data/SOURCES.md). Never update a checksum just to pass a build. A matching digest establishes that the bytes match the selected snapshot. It cannot establish that the publisher's data is correct.

## Review dependencies and history

Run these commands from the repository root with pip-audit and Gitleaks installed separately.

```sh
pip-audit --require-hashes -r requirements.lock -r capture.lock
gitleaks git --redact=100 --no-banner .
```

The initial history scan flagged a generic API key in [spending.csv](results/spending.csv) at line 2250. The match spans the public brand and generic name columns. Both names and the two spending fields match the original CMS Part D Overall record. This is a false positive. No scanner exclusion is applied. Review new matches separately.

To refresh locks after reviewing version changes, run the following with Python 3.13 available through uv. Review the diff and repeat the build and audit.

```sh
uv pip compile --python 3.13 --generate-hashes --only-binary :all: -o requirements.lock requirements.txt
printf '%s\n' 'playwright==1.66.1' | uv pip compile --python 3.13 --generate-hashes --only-binary :all: -o capture.lock -
```

## Report a vulnerability

Contact [Palmetto Interactive](https://palmettointeractive.com/) privately with the affected version and a minimal reproduction. Omit secrets and personal data from logs and public issues.

## Dashboard assets

The single-file release embeds the catalog, fonts and scripts, blocks network requests with a content security policy and stores no queries. Opening an external source link navigates away. The development dashboard loads its scripts, styles and fonts locally. The links to source records take you off the local page. [Newsreader](https://github.com/google/fonts/tree/main/ofl/newsreader) and [Public Sans](https://github.com/google/fonts/tree/main/ofl/publicsans) are bundled under their respective [Newsreader](web/fonts/newsreader-OFL.txt) and [Public Sans](web/fonts/publicsans-OFL.txt) Open Font Licenses.

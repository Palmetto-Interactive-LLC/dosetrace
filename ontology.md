# How the records connect

[RxNorm](https://www.nlm.nih.gov/research/umls/rxnorm/docs/prescribe.html) provides the identifiers. [rx.py](rx.py) reads the December 2026 prescribable release, [partd.py](partd.py) resolves names and [link.sql](link.sql) joins the records. No local FalkorDB listener was detected on port 6379. [run.py](run.py) builds a NetworkX directed graph in `work/graph.graphml.gz` from those same joins.

| Node | Key | Properties and relationships |
|---|---|---|
| Ingredient | i + RxCUI | Base ingredient. Some Medicare-only nodes have only their ID. |
| ClinicalDrug | c + SCD RxCUI | Canonical clinical name, strength, dose form. Contains every base ingredient. Identity retains precise ingredient and release details through the SCD. |
| Product | n + 11-digit NDC | Maps to one clinical drug. Multiple packages may map to the same clinical drug. |
| Observation, Cost Plus | External SKU | Generic sample delivered USD and quantity. Offers one clinical drug. Eligible equivalent links to products do not identify stock. |
| Observation, NADAC | NADAC + NDC | Observes a product at December 23, 2026. USD per pricing unit. |
| Observation, SDUD | SDUD + NDC | Observes a product. Visible national Medicaid share in 2025 USD, with reporting unit when known. |
| Observation, Part D | JSON brand and generic pair | Gross 2024 USD. Reports one or more ingredients. No product or clinical-drug edge. |

The graph contains resolved records. CSV ledgers retain unresolved records, units, fees, stock, periods and denominators. Do not sum over graph paths. An offer mapping to several packages still represents one price.

## Identity rules

1. The name baseline applies NFKC, case folding and punctuation and whitespace tokenization. Preserve salt, order, strength and release words. Count each original Cost Plus generic medication name once. A name succeeds if any of its offers succeeds, even if other strengths fail. Both methods include out-of-stock catalog entries for identity.
2. Match normalized eleven-digit package codes to active RXNORM NDC attributes. Follow branded SBD to unique SCD via has_tradename in RXNREL column order. Reject ambiguous or unsupported packs. Read dose form, available strength and every clinical component's base ingredient. Retain the clinical name for component-strength pairing. Require agreement with the offer's own clinical ID or its branded equivalent. Vendor and NLM identifiers can share upstream data.
3. Resolve Part D generic text to active IN terms or PIN terms with one IN parent. Include exact synonyms, substance terms, and the explicit abbreviations and combinations in partd.py. Require equal complete sets of base identifiers. An unresolved component fails the whole name. Results measure the combined effect of vocabulary, rules and identifiers. They cannot isolate the contribution of RxNorm alone.
4. Compare available generic offers only on approved units in link.sql. EA requires a labeled tablet or capsule and compatible clinical form, TAB and CAP require the corresponding ending, ML and GM require the corresponding volume or mass. Never infer package contents from a name. One row per SKU and candidate NDC in [prices](results/prices.csv). Use [spending](results/spending.csv) separately for pooled CMS weighted averages.
5. The [30-unit cohort](results/benchmark.csv) uses the quantity filter in findings. Compare recorded sample totals with the lowest linked generic NADAC times the same count. Require an oral tablet or capsule, whole units, a valid pack multiple when unsplittable and exact fee reconciliation. The [paired quantities](results/quantities.csv) require literal 30 and 90 count offers, use each published sample price, and verify each pre-shipping total. [National quarters](data/ALIGNED.md) and [state pairs](checks/paired.md) use independent denominators.

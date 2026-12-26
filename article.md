# How Mark Cuban’s $39.75 price led us to a question for Georgia

*By Matt Lucas, [Palmetto Interactive](https://palmettointeractive.com/) · December 2026*

Mark Cuban’s pharmacy did something I wish more companies would do. They published enough information for us to check their prices ourselves.

Take a drug called imatinib. On December 25, [Cost Plus Drugs](https://costplusdrugs.com/) listed 30 of the 400 mg tablets for $29.50. Add $5.00 to fill the prescription and $5.25 to ship it. **You’re at $39.75 delivered.**

Two days earlier, the federal government’s [national survey of pharmacy costs](https://data.medicaid.gov/dataset/fbb83258-11c7-47f5-8b18-5f8e79f7e704) put the cost of buying those 30 tablets at **$85.40**.

![Cost Plus listed $39.75 including standard shipping. The national pharmacy cost benchmark was $85.40.](figures/cost.png)

That second number is what caught my attention. It’s a measure of what pharmacies pay to put the medicine on the shelf. A customer could order it from Cost Plus, pay both fees and still come in under half that amount.

The survey leaves out some rebates. We can’t see what Cost Plus paid its supplier or what your insurance would charge you.

When we [checked the two prices](checks/cases.sql), we found something else. Georgia had reported two very different amounts for the same tablet. And the first time we searched for that drug in Medicare, we couldn’t even find it.

## The one word that got in the way

At [Palmetto](https://palmettointeractive.com/work/), we started with a simple question. How many drugs on the Cost Plus price list could we find in Medicare’s prescription spending records?

We took the names from one list and looked for them on the other. We ignored differences in capital letters and punctuation. **We missed imatinib.**

Here’s why.

![Cost Plus lists Imatinib. Medicare lists Imatinib Mesylate. Both point to imatinib as the active ingredient.](figures/identity.png)

[Cost Plus](results/benchmark.csv#L66) calls it imatinib. [Medicare](results/spending.csv#L1488) calls it imatinib mesylate. You can stare at those two names and make a pretty good guess. I wouldn’t want to do that 850 times and publish the results.

Fortunately, the National Library of Medicine maintains a [drug dictionary called RxNorm](https://www.nlm.nih.gov/research/umls/rxnorm/). It tells us that both names point to [the same active ingredient](https://rxnav.nlm.nih.gov/REST/rxcui/282388/properties.json).

Now we can ask a better question. Which records are for the **400 mg tablet**?

This is where Cuban’s team did us a real favor. Their [downloadable price list](https://api.costplusdrugs.com/pricelist/cpd) includes package codes for drugs they can supply an equivalent for. Think of a package code like a barcode on a box. It gives us something specific to look up in another list.

We checked those codes against the [400 mg tablet record](https://rxnav.nlm.nih.gov/REST/rxcui/403879/historystatus.json). We found [14 generic package codes](results/benchmark.csv#L66) with a published pharmacy cost. All 14 gave us the same $85.40 for 30 tablets. We don’t know which package Cost Plus would ship.

Neither list could answer our question on its own. Once we connected the records, we could compare the cost of the same 30 tablets.

That map of how a drug name relates to an ingredient, a strength and a package has a name. It’s called an *ontology*.

## What else did we miss?

Of the 850 distinct names on Cost Plus generic offers, we found 571 by name alone. With the drug dictionary and rules for common abbreviations, we found 764.

![The share of names matched rose from 67.2% to 89.9%.](figures/coverage.png)

We [picked up 203 names](results/recovered.csv), including atorvastatin. The new search missed 10 names the first one found. We’ve published [both sets of results](results/coverage.csv) so you can see where each approach worked.

There’s a limit to what connecting records can do. A [2022 study in Annals of Internal Medicine](https://pubmed.ncbi.nlm.nih.gov/35724381/) got us interested in drugs that come in more than one form. We ran our own comparison.

Consider sucralfate. You can buy a 1,000 mg tablet or a liquid containing 100 mg per milliliter. In the public [Medicare file](https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug/medicare-part-d-spending-by-drug), those forms can get rolled together. How much did Medicare spend on the tablets alone? That file can’t tell us.

[Medicaid publishes package codes](https://data.medicaid.gov/dataset/158a1baa-5506-400a-8ec3-97756f0b0536). Once we [checked the units](data/UNITS.md), we could compare tablets with tablets and liquid with liquid. Across the catalog, we found [172 cases](results/multiform.csv) where we could compare more than one form of the same ingredient or mix of ingredients.

## A question I’d ask in Georgia

Cuban has [asked manufacturers and wholesalers to disclose more of their prices](https://x.com/mcuban/status/2135428356149514694). Here’s a case where I’d love to see the paperwork.

We went back to imatinib. Of the 400 mg packages we matched to the federal survey, we picked the one with the most tablets in the [2025 Medicaid records we could see](results/prices.csv). Its code is **59651024130**.

Medicaid can pay a pharmacy directly. That’s called fee-for-service. A state can also hire a health plan to handle those payments. That’s called managed care.

For this one package, the national records showed a higher amount per tablet under managed care in [every quarter of 2025](results/national.csv#L18-L25).

![National amounts per imatinib tablet under the two Medicaid payment arrangements in 2025.](figures/quarters.png)

Different states pay different amounts. So we looked for places where we could hold the state and the time period constant, too.

Here’s what [Georgia reported from April through June 2025](results/state_pairs.csv). Same package code. Same three months.

| How the prescription was paid | Prescriptions | Tablets | Total reported | Per tablet |
|---|---:|---:|---:|---:|
| Through a health plan | 13 | 474 | $38,526.19 | **$81.28** |
| Directly by the state | 17 | 510 | $1,552.58 | **$3.04** |

If I were reviewing that contract, I’d start with those 13 prescriptions. How much did the pharmacies receive? What did the contract say they should receive? Were there adjustments later?

The [public totals](https://www.medicaid.gov/medicaid/prescription-drugs/downloads/cms-r-144-state-invoice-data-definitions-jul-2021.pdf) include fees to fill prescriptions and money from other payers. They’re recorded before rebates. They can’t tell us what a middleman kept.

And the sample is small. Across four states, we could make just eight comparisons that held the state, quarter and package constant. The health plan figure was higher in five. [Leave Georgia out](checks/paired.md) and the other six split evenly.

Georgia gives us a specific question to ask. We’d need the answer before drawing a conclusion about why those bills differ.

## Mark, here’s one thing I’d love to see at checkout

Cuban has [written about passing lower costs along to customers](https://x.com/mcuban/status/1997732468162449641). The [Cost Plus price list](https://api-docs.costplusdrugs.com/) gives us a way to see how much of that price makes it to the front door.

We checked [1,423 generic offers for 30 tablets or capsules](results/benchmark.csv). When more than one package matched, we used the lowest published generic pharmacy cost.

The medicine alone came in below that mark 1,330 times. Include the fee to fill the prescription and ship it by itself, and **328 still came in below**.

![Of 1,423 offers, 1,330 were below the benchmark before fees, 518 after dispensing and 328 after shipping.](figures/fees.png)

Order size made a difference. Take a tablet containing 10 mg each of amlodipine and atorvastatin. The fee to fill it was $5.00. Shipping was $5.25 either way.

| One order | Medicine | Delivered | Per tablet, delivered |
|---|---:|---:|---:|
| 30 tablets | $22.63 | $32.88 | **$1.10** |
| 90 tablets | $67.90 | $78.15 | **$0.87** |

The pharmacy benchmark was $0.94 per tablet, rounded to the nearest cent. That puts the smaller order above it and the larger one below it.

We found [1,390 offers we could check at both sizes](results/quantities.csv). For **289 of them**, the delivered price per tablet or capsule fell below the benchmark only on the 90-count order.

![At 30 units, 307 offers came in below the benchmark. At 90 units, 596 did.](figures/quantity.png)

I’d put those two delivered prices per tablet right beside the quantities. If my prescription allows either option, I can see what I’d pay today and what each tablet costs. Then I can compare that with my insurance price.

That’s what I like most about what Cost Plus has done here. They gave us enough information to check their price. We ended up with a question for a state buyer and an idea that could help someone filling a prescription.

We’ve put [the data and the work behind it on GitHub](https://github.com/Palmetto-Interactive-LLC/dosetrace). Pick a drug you know and [check the numbers](findings.md).

---

Matt Lucas is with [Palmetto Interactive](https://palmettointeractive.com/). We use the same approach in [Proofline](https://useproofline.app/), where we connect public records and let people trace a finding back to its source. We also build [Membl](https://membl.io/).

Research note. We couldn’t verify what the journal’s [correction](https://pubmed.ncbi.nlm.nih.gov/35816714/) changed, so we left the study’s estimates out.

[Sources](data/SOURCES.md) · [20 examples you can check](checks/sample.csv) · [What the data can’t tell us](LIMITATIONS.md) · [Cuban’s posts](social.md)

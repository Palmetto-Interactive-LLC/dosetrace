# The $39.75 question Mark Cuban gave us the tools to ask

*By [Palmetto Interactive](https://palmettointeractive.com/) · December 2026*

There is a remarkably useful feature tucked inside [Cost Plus Drugs’ public price list](https://api.costplusdrugs.com/pricelist/cpd). Alongside the price, Mark Cuban’s company publishes the identifiers a researcher needs to check its work.

Take imatinib. When we looked on December 25, Cost Plus listed 30 tablets of the 400 mg strength for **$29.50**. Add the $5 dispensing fee and $5.25 standard shipping for that one order. The bill comes to **$39.75**.

Two days earlier, the federal government’s [pharmacy acquisition benchmark](https://data.medicaid.gov/dataset/fbb83258-11c7-47f5-8b18-5f8e79f7e704) was $2.84679 per tablet for each of the [14 linked generic packages](results/benchmark.csv). Multiply by 30 and round to cents. That’s **$85.40** before a pharmacy dispenses or ships anything.

That’s the part worth pausing over. A public cash price, with both fees included, came in below a national benchmark for what pharmacies pay to acquire the drug. We can’t see Cost Plus’s invoice. We can show you [the exact records](results/prices.csv) and [the calculation](findings.md).

![Cost Plus receipt and benchmarks for imatinib](figures/cost.png)

## The search that missed imatinib

Cuban has [written about passing lower costs through to customers](https://x.com/mcuban/status/1997732468162449641). In a [December 22 healthcare proposal](https://x.com/mcuban/status/2135428356149514694), he pushed for disclosure of manufacturer net prices and wholesale prices to pharmacies and hospitals. Both ideas depend on knowing what buyers are actually comparing.

Try looking up “Imatinib” in our [Medicare Part D extract](results/spending.csv) using an exact generic-name match. You’ll miss it. Medicare calls it **Imatinib Mesylate**. And even after you find that row, you still have a problem. Which strength was purchased?

An ontology is a way to record what things are and how they relate. The [National Library of Medicine’s RxNorm](https://www.nlm.nih.gov/research/umls/rxnorm/) distinguishes an ingredient from a specific strength and form. A National Drug Code identifies a particular packaged product. Cost Plus tells us which codes it can supply an equivalent for. We checked those links against RxNorm before comparing any prices.

![How imatinib connects to an eligible package](figures/identity.png)

We put that approach up against straightforward name matching. Of 850 distinct names on generic offers, **571 matched by name and 764 matched through the ingredient graph**. [Imatinib, atorvastatin and the other recoveries](results/recovered.csv) were among 203 names the first pass missed. The graph also lost ten matches. You can inspect [every outcome](results/coverage.csv).

![Match rates for name matching and RxNorm](figures/coverage.png)

A [2022 Annals study](https://pubmed.ncbi.nlm.nih.gov/35724381/) inspired this experiment. Its [published correction](https://pubmed.ncbi.nlm.nih.gov/35816714/) is one reason we kept the historical estimates out of our results. The underlying measurement problem persists. [Medicare](https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug/medicare-part-d-spending-by-drug) still pools dosage forms and strengths.

Consider sucralfate. In [our data](results/multiform.csv), one offer is a 1,000 mg tablet. Another is a suspension containing 100 mg per milliliter. A tablet and a milliliter both count as a unit in their respective records. Giving them the same dollar benchmark would make the comparison meaningless.

The [additional Medicare spending we could identify](findings.md) measures the reach of the search. To compare products, we turned to [Medicaid utilization](https://data.medicaid.gov/dataset/158a1baa-5506-400a-8ec3-97756f0b0536) and checked [how each product is measured](data/UNITS.md).

## A question for Georgia

For imatinib 400 mg, we picked the linked generic package with the most visible national Medicaid units in 2025. Its code is **59651024130**. In each quarter, [national managed-care reimbursement per tablet](results/national.csv) exceeded fee-for-service reimbursement. The chart shows the highest weekly acquisition benchmark for that exact package in each quarter of the same year.

![National gross reimbursement by program and quarter](figures/quarters.png)

Geography could explain some of that gap. So we held the state, quarter and package constant. In Georgia in the second quarter, the [public records](results/state_pairs.csv) show the following.

| Program | Prescriptions | Reported tablets | Gross total reimbursement | Per tablet |
|---|---:|---:|---:|---:|
| Managed care | 13 | 474 | $38,526.19 | $81.28 |
| Fee-for-service | 17 | 510 | $1,552.58 | $3.04 |

**What explains the difference for the same package, in the same state, in the same quarter?** A buyer could ask for the pharmacy payment, applicable contract terms, dispensing charges, other-payer amounts and subsequent adjustments for those claims.

Those are small groups. Only eight state-quarter pairs across four states had visible data for both programs. [Take Georgia out](checks/paired.md) and the remaining six split evenly on which program paid more. The [CMS fields](https://www.medicaid.gov/medicaid/prescription-drugs/downloads/cms-r-144-state-invoice-data-definitions-jul-2021.pdf) include dispensing and other payers, before rebates. They don’t show what a pharmacy benefit manager kept. This is a question a purchaser can put to a contractor, with the relevant product code already in hand.

## An idea for Cost Plus

We ran the same checkout test across [1,423 eligible 30-count generic tablet and capsule offers](results/benchmark.csv). For each offer we used the **lowest** generic acquisition benchmark among its verified equivalent packages. The medication alone came in below that mark 1,330 times. After dispensing and standard shipping on a single order, 328 did.

![How fees change the comparison](figures/fees.png)

What happens when a buyer can spread the fees over more units? The [Cost Plus API](https://api-docs.costplusdrugs.com/) already publishes sample totals at multiple quantities. We found [1,390 offers with consistent 30- and 90-count examples](results/quantities.csv). For **289** of them, the delivered price per unit fell below the same benchmark only at 90 units.

![Same offers at two order sizes](figures/quantity.png)

Take the combination tablet containing 10 mg each of amlodipine and atorvastatin. The published medication amounts were $22.63 for 30 and $67.90 for 90. With $5 dispensing and $5.25 shipping once per order, that’s **$32.88 for 30** or **$78.15 for 90**. The acquisition benchmark was $0.94298 per tablet. The order size changes which side of that line the price falls on.

Cost Plus could put the **delivered price per unit beside each permitted quantity**, with the shipping and dispensing portions visible. Patients and prescribers could compare the options allowed by a prescription without doing the division themselves. An employer could ask its plan for the same breakdown. A pharmacy benchmark alone can't tell someone whether to use insurance or pay cash.

That is the larger value of publishing the identifiers alongside the price. Anyone can ask a sharper question, see where the records stop and bring the right evidence to the person who can answer it.

---

We built [DoseTrace](https://github.com/Palmetto-Interactive-LLC/dosetrace) at [Palmetto Interactive](https://palmettointeractive.com/work/) using the same approach we use in [Proofline](https://useproofline.app/), our public-records investigation workspace. We connect records across sources and preserve a path back to each observation. Our work on [Membl](https://membl.io/) shares that emphasis on verification.

[Reproduce the analysis](README.md) · [Download the results](results/) · [Read the limitations](LIMITATIONS.md) · [Inspect 20 examples](checks/sample.csv) · [See Cuban's posts](social.md) · [Source register](data/SOURCES.md)

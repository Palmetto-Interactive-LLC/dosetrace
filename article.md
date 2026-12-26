# Massachusetts reported $46.01 and $561.93 for nearly identical prescription sizes

*Matt Lucas · [Palmetto Interactive](https://palmettointeractive.com/) · December 2026*

From April through June 2025, Massachusetts Medicaid reported an average of **$46.01 per prescription** when the state paid pharmacies directly. When a health plan handled the payment, the average was **$561.93**.

Both figures are for the same generic HIV medication, labeled by Teva and sold in the same 30-tablet bottle. The average prescription sizes were within three hundredths of a tablet of each other.

| Massachusetts, April through June 2025 | State paid directly | Through a health plan |
|---|---:|---:|
| Prescriptions | 238 | 522 |
| Tablets per prescription | 61.35 | 61.33 |
| Total reported | $10,950.64 | $293,329.71 |
| Average per prescription | **$46.01** | **$561.93** |

The [state’s figures](results/massachusetts.csv) include fees for filling prescriptions and payments from other sources. They’re gross amounts, before rebates. They don’t tell us what patients paid or what Massachusetts ultimately spent.

If I were responsible for that contract, I’d ask the plan to walk me through the $293,329.71. How much went to the pharmacies? Which pricing terms applied? What adjustments came through later?

We found those records while checking prices at Mark Cuban’s Cost Plus Drugs.

## What Cost Plus made possible

A price on a website is useful when you’re filling a prescription. For our work at [Palmetto](https://palmettointeractive.com/work/), one of the most useful things in the [Cost Plus file](https://api-docs.costplusdrugs.com/) is the list of package codes that comes with each price.

Each code identifies a specific product down to the package size. Medicaid uses those codes in its [public payment records](https://data.medicaid.gov/dataset/158a1baa-5506-400a-8ec3-97756f0b0536). The federal government uses them in its [weekly survey of pharmacy costs](https://data.medicaid.gov/dataset/f38d0706-1239-442c-a3cc-40ef1b686ac0).

That let us start with a drug on the Cost Plus list and look up what happened to it across the country. We compared two ways of paying for prescriptions, one package at a time. We kept the state and the quarter the same.

We wanted enough prescriptions on both sides to make the comparison useful. We required at least 100 under each payment method every quarter. We also required the average prescription sizes to be within 10% of each other, all year.

That left [2,152 comparisons across 32 states](results/sustained.csv). In just **eight**, the health plan amount per tablet or capsule was at least twice the direct amount every quarter. The reverse happened **734 times**.

Massachusetts was unusual. For Teva’s product, the amount per tablet through health plans was more than **12 times** the direct amount in all four quarters.

![Quarterly Medicaid amounts for the same Teva tablet in Massachusetts](figures/quarters.png)

## A second supplier gave us another way to check

We ranked the differences by how well they held up all year. Even in the quarter when the two rates came closest, Teva’s package had the largest ratio in our group.

The second largest gap by that measure belonged to another Massachusetts package, this one from Laurus.

The two bottles carry different codes. The [National Library of Medicine’s drug dictionary](https://rxnav.nlm.nih.gov/REST/rxcui/476556/historystatus.json) connects both to the same tablet. Each contains 200 mg of emtricitabine and 300 mg of tenofovir disoproxil fumarate. You can check the labels from [Teva](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e1e4d828-7870-4ea9-a66a-e658487bd859) and [Laurus](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a7ccbbf-da20-4012-9717-31c411efb3fb).

![Full-year Medicaid payments per tablet for both suppliers](figures/identity.png)

For Laurus, the health plan amount was more than five times the direct amount every quarter. A review limited to Teva would have missed that entirely.

We needed to keep the two suppliers separate to compare payments fairly. We also needed to know they sold the same tablet to see the pattern across suppliers. A map of those relationships is called an ontology.

The ranking depends on the rules we chose. When we relaxed the prescription size limit to 20%, the two packages ranked first and third. We’ve published [the rules and the results with that limit removed](checks/payments.md).

Cuban has [called for more disclosure of the prices manufacturers and wholesalers charge](https://x.com/mcuban/status/2135428356149514694). I’d like to see the same level of detail on the payment side. The public records tell us which contracts to ask about. We’d need the underlying statements to explain the difference.

## What a customer can actually buy

On December 25, 2026, [Cost Plus listed the same strength](results/benchmark.csv) at **$8.99 for 30 tablets**. Add $5.00 to fill the prescription and $5.25 for standard shipping. That brings one order to **$19.24**.

That price is from 2026. The Medicaid records cover 2025. It’s for 30 tablets, and Cost Plus can supply an equivalent product. We can’t apply it to the 2025 prescriptions and call the difference savings.

We could make a much closer comparison using prices published two days apart. We checked [1,423 generic offers](results/benchmark.csv) for 30 tablets or capsules against the [December 23 pharmacy cost survey](https://data.medicaid.gov/dataset/fbb83258-11c7-47f5-8b18-5f8e79f7e704). When several generic packages qualified, we used the lowest reported cost.

For **328 offers**, a customer could pay for the medicine, have the prescription filled and get it delivered for less than the national benchmark for buying the medicine alone.

![The number of Cost Plus offers below the pharmacy benchmark after each fee](figures/fees.png)

One example is imatinib. All 14 matching generic packages had the same benchmark for 30 of the 400 mg tablets. Cost Plus listed the order for less than half that amount, including both fees.

![Imatinib cost $39.75 delivered compared with an $85.40 pharmacy acquisition benchmark](figures/cost.png)

The survey excludes some rebates. It won’t tell you what an individual pharmacy paid or whether your insurance offers a better deal.

## A free way to check another drug

We built [DoseTrace](https://github.com/Palmetto-Interactive-LLC/dosetrace) so the Cost Plus team, state buyers and anyone else can run these comparisons for free.

[Download DoseTrace](https://github.com/Palmetto-Interactive-LLC/dosetrace/releases/download/v1.0.0/DoseTrace.html) and open it in a browser. Type **00093770456** into **Check a med** to see the Massachusetts records. Switch between dollars per prescription, dollars per tablet and tablets per prescription. Select **42385095330** to check the second supplier. You can download the numbers for either one. The file works offline, and your searches stay on your computer.

For anyone buying prescription coverage, I’d start with a drug that accounts for a meaningful share of your bill. Pull the package code from the claims file and ask the plan to reconcile its numbers with the pharmacy’s. For the Teva prescriptions, I’d want to see what happened between the pharmacy counter and the $561.93 average.

---

At [Palmetto Interactive](https://palmettointeractive.com/), we use the same approach in [Proofline](https://useproofline.app/), where we connect public records and let people trace a finding back to its source. We also build [Membl](https://membl.io/).

[Source files](data/SOURCES.md) · [Run the calculations](checks/payments.sql) · [Other findings](findings.md) · [Limitations](LIMITATIONS.md)

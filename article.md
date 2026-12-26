# What I found when I matched Mark Cuban’s drug price list with Medicaid records

*Matt Lucas · [Palmetto Interactive](https://palmettointeractive.com/) · December 2026*

It’s Christmas night and the kids are getting settled in. I’m sitting here watching the NFL game and doing a little coding.

I’ve been reading a good bit of what Mark Cuban’s been posting lately about [the cost of prescription drugs](https://x.com/mcuban/status/2135428356149514694) and [pharmacy benefit managers](https://x.com/mcuban/status/2101437645070958903), or PBMs. He’d like drug companies and wholesalers to be more open about what they charge.

Now, I love [Cost Plus Drugs](https://costplusdrugs.com/). My son has a congenital heart condition, and they’ve helped our family quite a bit with the cost of prescriptions.

So I got to thinking about what we pay for a refill. Could I get a prescription filled and shipped to the house for less than the average pharmacy pays just for the pills?

I love working with connected data, so I figured I’d see if I could answer that while the game was on. I used AI to help me match the [Cost Plus price list](https://api-docs.costplusdrugs.com/) with the prices pharmacies report to the federal government.

## What I’d pay and what a pharmacy pays

On December 25, 2026, Cost Plus listed 30 tablets of imatinib, 400 mg each, for $29.50. Add $5.00 to fill the prescription and $5.25 for standard shipping on that order alone. **You’d pay $39.75 delivered.**

The [December 23 federal survey](https://data.medicaid.gov/dataset/fbb83258-11c7-47f5-8b18-5f8e79f7e704) put the national average cost to a pharmacy at **$85.40** for those same 30 tablets. That’s for the medicine alone.

![Cost Plus listed 30 imatinib tablets for $39.75 delivered. The national pharmacy cost for the medicine alone was $85.40.](figures/cost.png)

I checked [1,423 Cost Plus offers](results/benchmark.csv) for 30 generic tablets or capsules. **In 328 cases, you could have the prescription filled and delivered for less than the national average cost of the medicine alone.**

I used the lowest figure when the survey listed several prices for the same drug. For imatinib at this strength, all 14 matching packages had the same rate. The survey leaves out some rebates. An individual pharmacy might pay less, and your insurance might give you a better deal.

![How many Cost Plus orders came in below the national pharmacy cost after adding each fee](figures/fees.png)

## Two ways Massachusetts paid for an HIV medicine

Massachusetts Medicaid can pay a pharmacy directly or cover a prescription through a health plan. For one generic tablet from Teva, direct payments averaged **$46.01 per prescription**. Payments through health plans averaged **$561.93**.

Were people getting more pills when a health plan covered the prescription?

| [Massachusetts Medicaid, April through June 2025](results/massachusetts.csv) | State paid directly | Through a health plan |
|---|---:|---:|
| Prescriptions filled | 238 | 522 |
| Total tablets | 14,601 | 32,012 |
| Average tablets per prescription | **61.35** | **61.33** |
| Total payments reported | $10,950.64 | $293,329.71 |
| Average payment per prescription | **$46.01** | **$561.93** |

Both groups averaged about 61 tablets. The tablets came in the same 30-count Teva bottle. One prescription can cover several bottles.

The amounts include fees to fill prescriptions and money from other payers. They’re reported before rebates.

[Health plans hire PBMs](https://www.gao.gov/products/gao-24-106898) to handle prescription claims and negotiate rebates with drug companies. These records can’t tell us how much a PBM kept, what patients paid or what the state ultimately spent.

If I were buying that coverage, I’d want to see the paperwork for those 522 prescriptions. How much of the $293,329.71 reached the pharmacies? What came back in rebates?

![In every quarter of 2025, Massachusetts reported more than 12 times as much per Teva tablet through a health plan as it did directly.](figures/quarters.png)

## Where AI helped

You can check one of those averages on a calculator. Divide $293,329.71 by 522 prescriptions and you get $561.93. The [2025 Medicaid file](https://data.medicaid.gov/dataset/158a1baa-5506-400a-8ec3-97756f0b0536) has [more than five million rows](data/PROFILE.md).

Cost Plus publishes a code for each package it can use to fill an order. Medicaid uses those same codes. It’s like using the barcode on a box of cereal to compare prices at two grocery stores.

I wanted to know where a gap like the one in Massachusetts lasted all year. AI helped me write [a short program](payments.sql) to check.

In each state, the program paired direct and health plan payments for the same package over the same three months. It divided each total by the number of pills.

After looking at the data, I chose to keep comparisons with at least 100 prescriptions on each side every quarter. The two groups also had to average about the same number of pills per prescription, within 10%.

That left [2,152 comparisons across 32 states](results/sustained.csv). In **eight**, the health plan amount per pill was at least double the direct amount every quarter. The opposite happened **734 times**.

## Two different bottles held the same medicine

For each comparison, I divided the health plan payment per pill by the direct payment per pill. I used the lowest of the four quarterly results to rank each package. That way, one expensive quarter couldn’t put a drug on top. Massachusetts came in first and second.

One was the [Teva bottle](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e1e4d828-7870-4ea9-a66a-e658487bd859). The other came from [Laurus](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a7ccbbf-da20-4012-9717-31c411efb3fb). They have different package codes.

[RxNorm, the National Library of Medicine’s drug dictionary](https://rxnav.nlm.nih.gov/REST/rxcui/476556/historystatus.json), connects both codes to the same tablet. Each contains 200 mg of emtricitabine and 300 mg of tenofovir disoproxil fumarate.

![Massachusetts reported higher payments through health plans for both suppliers of the same tablet.](figures/identity.png)

The package codes let me compare Teva with Teva and Laurus with Laurus. RxNorm showed me that the top two results were for the same medicine. That’s why I love working with **ontologies**, maps that show how things relate to each other.

Every quarter, the health plan amount per tablet was more than **12 times** the direct amount for Teva and more than **five times** for Laurus. When I allowed a 20% difference in prescription size, the two packages [ranked first and third](checks/payments.md).

On Christmas Day, Cost Plus listed [30 of these tablets](results/benchmark.csv) for $8.99. Add $5.00 to fill the prescription and $5.25 to ship it alone. That’s **$19.24 delivered**. The supplier can vary. The Medicaid prescriptions were larger on average and filled the year before, so we can’t use that price to calculate savings.

## Check a medicine yourself

We built [DoseTrace](https://github.com/Palmetto-Interactive-LLC/dosetrace) at [Palmetto Interactive](https://palmettointeractive.com/work/) so anyone can run these comparisons for free, including the Cost Plus team. [Download the file](https://github.com/Palmetto-Interactive-LLC/dosetrace/releases/download/v1.0.0/DoseTrace.html) and open it in your browser. It works offline, and your searches stay on your computer.

Enter a name in **Check a med** or try **00093770456** for Teva and **42385095330** for Laurus. You can compare payments per pill or per prescription and download the numbers.

If you buy prescription coverage for your employees, try a drug you spend a lot on. Ask your plan what the pharmacy received for that package and how much you got back in rebates.

As a dad, I want to know what a refill is going to cost my family before I order it. Mark Cuban and his team made that easy. They also gave the rest of us enough information to check their prices for ourselves.

We need more people like Mark Cuban.

---

At [Palmetto Interactive](https://palmettointeractive.com/), we use the same approach in [Proofline](https://useproofline.app/), where you can trace a finding back to the public records behind it. We also build [Membl](https://membl.io/).

[Source files](data/SOURCES.md) · [Run the calculations](checks/payments.sql) · [Other findings](findings.md) · [Limitations](LIMITATIONS.md)

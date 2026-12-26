# What I found when I matched Mark Cuban’s drug price list with Medicaid records

*Matt Lucas · [Palmetto Interactive](https://palmettointeractive.com/) · December 2026*

It’s Christmas night and the kids are getting settled in. I’m sitting here watching the NFL game and doing a little coding.

I’ve been reading a good bit of what Mark Cuban’s been posting lately about [the cost of prescription drugs](https://x.com/mcuban/status/2135428356149514694) and [pharmacy benefit managers](https://x.com/mcuban/status/2101437645070958903), or PBMs. He’d like drug companies and wholesalers to be more open about what they charge.

Now, I love [Cost Plus Drugs](https://costplusdrugs.com/). My son has a congenital heart condition, and they’ve helped our family quite a bit with the cost of prescriptions.

So I got to thinking about what we pay for a refill. Could I get a prescription filled and shipped to the house for less than the average pharmacy pays just for the pills?

I love working with connected data, so I figured I’d see if I could answer that while the game was on. I used AI to help me match the [Cost Plus price list](https://api-docs.costplusdrugs.com/) with the prices pharmacies report to the federal government.

![The Cost Plus comparison covered 1,423 offers. I compared Medicaid payments in 32 states and checked 850 generic names against Medicare.](figures/overview.png)

## What would it cost to have 30 tablets shipped to the house?

Take imatinib. Cost Plus lists more than one strength, so I picked the 400 mg tablet and priced a single order of 30.

On December 25, 2026, the medicine cost $29.50. The pharmacy charged $5.00 to fill the prescription. That brought it to $34.50. Standard shipping for that order by itself was $5.25.

**I’d pay $39.75 to have it delivered.** I can get that far just looking at the Cost Plus price list.

The part I couldn’t get from Cost Plus was what a drugstore down the road might pay to put those tablets on the shelf.

The federal government [asks pharmacies around the country for copies of their invoices](https://www.medicaid.gov/medicaid/prescription-drugs/retail-price-survey). It uses those invoices to publish an average cost per tablet. I took the figure for that strength of imatinib from the [December 23 price list](https://data.medicaid.gov/dataset/fbb83258-11c7-47f5-8b18-5f8e79f7e704) and multiplied it by 30.

That came to **$85.40**. The pharmacy still has to fill the prescription.

![Thirty imatinib tablets cost $39.75 delivered through Cost Plus. The national average for a pharmacy to buy the tablets was $85.40.](figures/cost.png)

I could have those 30 tablets delivered to my house for less than half the national average cost of buying the medicine alone.

Now, if I’m standing at the pharmacy counter, I still need to ask what I owe. My insurance might cover most of it. And the pharmacy may have paid less than the average or received a discount that didn’t show up on the invoice.

**The number I’d compare with $39.75 is what the pharmacist tells me I have to pay for those same 30 tablets.** The $85.40 tells me how unusual the Cost Plus price is. It can’t tell me how much my family would save.

## How often was the delivered price lower?

I found 1,423 Cost Plus offers where I could check 30 generic tablets or capsules against the federal figures. Different strengths count separately. When I found several matching packages, I used the lowest federal figure. All 14 matches for the 400 mg imatinib tablet came out the same.

I ran through the same 1,423 orders three times. Each time, I left the pharmacy’s cost alone and added another part of the bill on the Cost Plus side.

![Of 1,423 offers, 1,330 were below the pharmacy cost before fees, 518 after filling the prescription and 328 after shipping.](figures/fees.png)

**The medicine alone.** For 1,330 orders, Cost Plus listed the pills for less than the pharmacy’s cost. Take amlodipine, 5 mg. The entire order of 30 tablets was 21 cents. The federal figure for those 30 tablets was 30 cents.

**Add the cost of filling the prescription.** Amlodipine went from 21 cents to $5.21. That put it above 30 cents. In all, 812 orders crossed that line when I added the fee to fill them. That left 518.

**Ship each order by itself.** Another 190 crossed over. One was a generic HIV medicine that combines two drugs in a single tablet. Thirty tablets cost $8.99, or $13.99 with the fee to fill the prescription. The national figure was $14.58. Shipping brought the Cost Plus total to $19.24.

That left **328 orders** where the entire bill, right down to getting it to the house, came in below the pharmacy’s cost for the medicine alone. Imatinib was one of them.

## What I’d check before paying for a refill

Go back to the amlodipine. If all you saw was that it dropped out of the comparison, you’d miss what I’d want to know as a parent.

I pulled two prices from the Cost Plus list. Each price below is for one prescription shipped by itself.

| Amlodipine, 5 mg | 30 tablets | 90 tablets |
|---|---:|---:|
| Medicine | $0.21 | $0.62 |
| Fill the prescription | $5.00 | $5.00 |
| Standard shipping | $5.25 | $5.25 |
| **Delivered** | **$10.46** | **$10.87** |

**The extra 60 tablets added 41 cents to the order.** Either way, I’d pay to fill one prescription and ship one package.

If my prescription allowed for either quantity, I’d ask the pharmacy to price both. I’d do the same with my insurance. I’d also want to know what the whole order costs if I’m filling more than one prescription at a time. I priced each one separately here.

## What happens when taxpayers help pay for the prescription?

I went back to that $19.24 order. The tablet contains 200 mg of emtricitabine and 300 mg of tenofovir disoproxil fumarate. I wanted to see what Medicaid reported paying pharmacies for that same medicine.

Medicaid provides health coverage to people who qualify. [State and federal tax dollars help fund it](https://www.medicaid.gov/medicaid/financial-management). A state can pay the pharmacy directly. It can also [pay a health plan a set amount each month](https://www.medicaid.gov/medicaid/managed-care) to cover a member’s care. The plan then arranges payment for covered prescriptions.

There’s a useful detail in the Cost Plus price list. It includes the codes for the packages a pharmacist could use to fill an order. Think of the barcode on a box of cereal. If you want to compare prices at two stores, the code helps you get the same brand and the same size box.

I found one of those codes in the [public Medicaid records](https://data.medicaid.gov/dataset/158a1baa-5506-400a-8ec3-97756f0b0536). It belongs to a [30-tablet bottle from Teva](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e1e4d828-7870-4ea9-a66a-e658487bd859). Massachusetts reported payments for it both ways.

## Did one group get more pills?

I picked April through June 2025 because the two groups came closest in the number of tablets per prescription. A prescription can cover more than one bottle.

| Massachusetts Medicaid, April through June 2025 | State paid directly | Through a health plan |
|---|---:|---:|
| Prescriptions filled | 238 | 522 |
| Tablets | 14,601 | 32,012 |
| Average tablets per prescription | **61.35** | **61.33** |
| Total payments reported | $10,950.64 | $293,329.71 |
| Average payment per prescription | **$46.01** | **$561.93** |
| Average payment per tablet | **$0.75** | **$9.16** |

Look at the right column. Divide the 32,012 tablets by 522 prescriptions and you get about 61 tablets per prescription. Divide the $293,329.71 by those same 522 prescriptions and you get **$561.93**.

Do that on the left and you still get about 61 tablets. The average payment was **$46.01**. These are averages across two groups. We don’t have anybody’s individual pharmacy bill.

It would be easy to take the $19.24 Cost Plus price and subtract it from $561.93. That would put 30 tablets in December 2026 up against roughly 61 tablets in 2025. Cost Plus could also have filled the order from a different supplier.

We can get a lot closer. I looked up the exact Teva package in the [weekly pharmacy figures from those same three months in 2025](https://data.medicaid.gov/dataset/f38d0706-1239-442c-a3cc-40ef1b686ac0).

The national average cost to buy a tablet ranged from **59 to 61 cents**. Massachusetts reported **75 cents** per tablet when the state paid directly and **$9.16** through health plans. Both payment figures include the work of filling the prescription and any amounts from other payers. The purchase price only covers the tablet.

![Massachusetts reported more than 12 times as much per Teva tablet through health plans as it did directly in every quarter of 2025.](figures/quarters.png)

The next three months looked much the same. So did the last three. In every quarter of 2025, the amount per tablet through health plans was more than 12 times the direct amount.

## How I checked the rest of the country

The math fits on a calculator. The Medicaid file has more than five million rows.

I used AI to help write a program that could repeat the comparison. I wanted it to find two records for the same package in the same state over the same three months. One had to show direct payments and the other payments through health plans. Then it could divide the dollars by the number of pills on each side.

After looking at the records, I chose to keep packages with at least 100 prescriptions each way in every quarter. The two groups also had to average about the same number of pills per prescription, within 10%. That left 2,152 comparisons across 32 states.

In **eight** comparisons, the health plan payment per pill was at least double the direct payment every quarter. In **734**, it went the other way. The state paid at least twice as much per pill directly every quarter. So the Massachusetts example was pretty unusual.

I wanted to find the largest differences that held up all year. I divided the health plan amount per pill by the direct amount each quarter. I ranked each package by its lowest result, so one expensive quarter couldn’t put it at the top.

The first two were both in Massachusetts. Teva came in first. The second was a [bottle from Laurus](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a7ccbbf-da20-4012-9717-31c411efb3fb) with a completely different package code.

## Two suppliers, one medicine

If you put those two bottles on the counter, you could read the ingredients and strengths on each label. You’d see that both contain the same tablet.

For a computer to do that, it needs to know what each code means. The National Library of Medicine publishes [RxNorm](https://www.nlm.nih.gov/research/umls/rxnorm/index.html), a drug dictionary that connects both package codes to the same combination of ingredients and strengths in tablet form.

![Teva and Laurus have different package codes for the same medicine. The 2025 Massachusetts payment gap appears for both suppliers.](figures/identity.png)

That map of relationships is an **ontology**. I could keep the two suppliers separate long enough to compare Teva with Teva and Laurus with Laurus. Then I could see that the two biggest differences involved the same medicine.

For Laurus, the health plan amount per tablet was more than five times the direct amount every quarter. When I allowed a 20% difference in prescription size, the two packages ranked first and third.

I tried this with Medicare’s prescription spending records, too. Searching by name turned up 571 of the 850 generic names on the Cost Plus list. Using RxNorm to match ingredients and account for different names brought that to 764.

Medicare groups different strengths and forms together. I can tell you a drug is in there, but I can’t pull out what Medicare spent on just the 400 mg tablets from a total that includes other strengths. That’s why I used Medicaid for the comparison by bottle.

## What I’d want to know as a taxpayer

For those two package codes, Massachusetts reported **4,457 prescriptions in 2025**. I went back to the column that counts only Medicaid’s share and added up all four quarters. It came to **$1,468,991.37 before rebates**.

That’s how much in reported pharmacy payments I’d want somebody to review. We don’t know how much of it, if any, could have been saved.

[Drug companies pay rebates back to states](https://www.medicaid.gov/medicaid/prescription-drugs/medicaid-drug-rebate-program). That money reduces the public cost. And remember the monthly payment to the health plan. The $561.93 average tells us what Massachusetts reported for prescriptions. It doesn’t mean the state wrote the plan a separate check for $561.93 each time somebody filled one.

[Health plans hire PBMs](https://www.gao.gov/products/gao-24-106898) to handle prescription claims and negotiate rebates. The public file doesn’t show their contracts or what they kept. It also can’t tell us whether the two groups used the same pharmacies or what patients paid.

If I were reviewing this for the state, I’d start with those 522 prescriptions. I’d ask the plans to show how they calculated the payment for that Teva bottle. I’d check the amounts against the pharmacies’ payment records and ask the state what came back in rebates. Then I’d do the same for Laurus.

That would give us a much better shot at explaining why a tablet averaged 75 cents one way and $9.16 the other.

## Try it with a prescription you know

I put my Christmas night exercise on GitHub and called it [DoseTrace](https://github.com/Palmetto-Interactive-LLC/dosetrace#dosetrace). Anyone can use it for free, including the folks at Cost Plus.

Choose **Download Check a med** and open the file in your browser. Search for amlodipine, pick the 5 mg tablet and click **Show 90 instead**. You’ll see the price of the pills change while both fees stay put.

To see the Massachusetts numbers, enter **00093770456** for Teva or **42385095330** for Laurus.

The file stays on your computer. I froze the data on **December 25, 2026** so you can check exactly what I saw. For a refill today, check the current price with the pharmacy.

## Following the money back to the bottle

At [Palmetto Interactive](https://palmettointeractive.com/), we built [Proofline](https://useproofline.app/) to help people follow connections between public records. You can start with a government payment and find the company that received it. If there’s a public record of who owns that company, you can follow that connection, too.

We use [Membl](https://membl.io/) to test the ontology as part of the Proofline build. I wanted anybody reading this to be able to check my work, too. So I included a test that goes back to the original Medicaid records and verifies the payment totals in the table above.

What I like about connected data is that I can come at a question from either end. I can start with a bottle in the medicine cabinet and find the public payments for it. Or I can start with two payments that look odd and work my way back to the labels on those bottles.

When we’re getting a prescription filled for our son, I want to know what it’s going to cost us. At Cost Plus I can look it up. I wish it were that easy everywhere.

I’m grateful for what Mark Cuban and the folks at Cost Plus have done for our family. Making their prices public gave me a way to ask a few questions about what we’re all paying, too.

We need more people like Mark Cuban.

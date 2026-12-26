import csv
import json
import unittest
from decimal import Decimal as D
from pathlib import Path

from catalog import snapshot


def rows(name):
    with open(name) as f:
        return list(csv.DictReader(f))


class EvidenceTests(unittest.TestCase):
    def test_recovery(self):
        cov = rows("results/coverage.csv")
        self.assertEqual(
            len(cov),
            len(
                {
                    a["medication_name"]
                    for a in snapshot()
                    if a["brand_generic"] == "Generic"
                }
            ),
        )
        d = json.loads(Path("web/evidence.json").read_text())
        self.assertEqual(
            d["recovered"],
            sum(c["baseline"] == "false" and c["ontology"] == "true" for c in cov),
        )
        self.assertEqual(len(rows("checks/sample.csv")), 20)
        self.assertTrue(
            any(
                r["medication_name"] == "Imatinib" and r["name"] == "Imatinib Mesylate"
                for r in rows("results/recovered.csv")
            )
        )

    def test_spending(self):
        expected = {
            (r["Brnd_Name"], r["Gnrc_Name"]): D(r["Tot_Spndng_2024"])
            for r in rows("data/raw/2/partd.csv")
            if r["Mftr_Name"] == "Overall"
        }
        out = rows("results/spending.csv")
        self.assertEqual(len(expected), len(out))
        self.assertEqual(
            expected, {(r["brand"], r["name"]): D(r["amount"]) for r in out}
        )

    def test_fees_and_codes(self):
        offers = {r["external_sku"]: r for r in snapshot()}
        prices = rows("results/prices.csv")
        self.assertEqual(len(prices), len({(r["sku"], r["ndc"]) for r in prices}))
        for r in prices:
            a = offers[r["sku"]]
            self.assertEqual(r["scd"], r["expected"])
            self.assertEqual(len(r["ndc"]), 11)
            self.assertEqual(
                D(r["base"]) + D(r["dispensing"]) + D(r["shipping"]),
                D(a["cpd_channel"]["sample_pack_price_w_shipping_dispensing"]),
            )
            if r["med_unit"] == "TAB":
                self.assertTrue(r["form"].endswith("Tablet"))
            if r["med_unit"] == "CAP":
                self.assertTrue(r["form"].endswith("Capsule"))

    def test_pair(self):
        pairs = rows("results/state_pairs.csv")
        self.assertEqual(len(pairs), 8)
        self.assertEqual(sum(r["higher"] == "MCOU" for r in pairs), 5)
        self.assertEqual(len({r["state"] for r in pairs}), 4)
        self.assertEqual({r["ndc"] for r in pairs}, {"59651024130"})

    def test_benchmark(self):
        b = [r for r in rows("results/benchmark.csv") if D(r["quantity"]) == 30]
        self.assertEqual(len(b), len({r["sku"] for r in b}))
        self.assertEqual(
            sum(D(r["delivered"]) < 30 * D(r["floor_rate"]) for r in b), 328
        )
        q = rows("results/quantities.csv")
        self.assertEqual(
            sum(
                D(r["delivered30"]) >= 30 * D(r["floor_rate"])
                and D(r["delivered90"]) < 90 * D(r["floor_rate"])
                for r in q
            ),
            289,
        )


class PaymentTests(unittest.TestCase):
    def test_two_packages(self):
        annual = rows("results/sustained.csv")
        self.assertEqual(len(annual), len({(r["State"], r["NDC"]) for r in annual}))
        self.assertEqual(
            (
                len(annual),
                sum(r["plan_double"] == "true" for r in annual),
                sum(r["direct_double"] == "true" for r in annual),
            ),
            (2152, 8, 734),
        )
        leaders = sorted(annual, key=lambda r: D(r["min_ratio"]), reverse=True)[:2]
        self.assertEqual(
            [(r["State"], r["NDC"], r["scd"]) for r in leaders],
            [("MA", "00093770456", "476556"), ("MA", "42385095330", "476556")],
        )
        self.assertGreater(D(leaders[0]["min_ratio"]), 12)
        self.assertGreater(D(leaders[1]["min_ratio"]), 5)

    def test_original_claim_totals(self):
        data = rows("results/massachusetts.csv")
        self.assertEqual(len(data), 8)
        expected = {}
        for r in data:
            for prefix, program in [("direct", "FFSU"), ("plan", "MCOU")]:
                expected[r["NDC"], r["quarter"], program] = tuple(
                    D(r[prefix + "_" + key])
                    for key in ("rx", "units", "total", "medicaid")
                )
        originals = {}
        with open("data/raw/0/sdud2025_updated11242026.csv") as source:
            for line in source:
                if not line.startswith(
                    (
                        "FFSU,MA,00093770456,",
                        "MCOU,MA,00093770456,",
                        "FFSU,MA,42385095330,",
                        "MCOU,MA,42385095330,",
                    )
                ):
                    continue
                r = next(csv.reader([line]))
                self.assertEqual((r[6], r[8]), ("2025", "false"))
                originals[r[2], r[7], r[0]] = tuple(D(r[i]) for i in (11, 10, 12, 13))
        self.assertEqual(len(originals), 16)
        self.assertEqual(originals, expected)

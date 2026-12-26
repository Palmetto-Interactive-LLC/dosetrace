"""Compare two explicit sample quantities of the same offer against a fixed benchmark."""

import csv
from decimal import Decimal as D

from catalog import snapshot


def compare():
    with open("results/benchmark.csv") as source:
        benchmarks = {
            b["sku"]: b for b in csv.DictReader(source) if D(b["quantity"]) == 30
        }
    with open("results/quantities.csv", "w") as dest:
        w = csv.writer(dest, lineterminator="\n")
        w.writerow(
            [
                "sku",
                "clinical",
                "floor_rate",
                "dispensing",
                "shipping",
                "base30",
                "base90",
                "delivered30",
                "delivered90",
                "below30",
                "below90",
            ]
        )
        for a in sorted(snapshot(), key=lambda x: x["external_sku"]):
            sku = a["external_sku"]
            if sku not in benchmarks:
                continue
            b = benchmarks[sku]
            samples = {
                s["sample_pack_size"]: s for s in a["cpd_channel"]["sample_pricing"]
            }
            if not {"30 count", "90 count"} <= samples.keys():
                continue
            rate, fee, ship = map(D, [b["floor_rate"], b["dispensing"], b["shipping"]])
            costs = []
            for k in ("30 count", "90 count"):
                price = D(samples[k]["sample_pack_price"])
                if price + fee != D(
                    samples[k]["sample_pack_price_total_to_patient_without_shipping"]
                ):
                    print("Excluding fee discrepancy", sku, k)
                    break
                costs.append(price)
            if len(costs) != 2:
                continue
            x, y = [p + fee + ship for p in costs]
            assert x == D(b["delivered"])
            w.writerow(
                [
                    sku,
                    b["clinical"],
                    rate,
                    fee,
                    ship,
                    *costs,
                    x,
                    y,
                    x < 30 * rate,
                    y < 90 * rate,
                ]
            )


if __name__ == "__main__":
    compare()

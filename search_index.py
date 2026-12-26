"""Build a local search index. Keep raw dollars and units as decimal strings."""

import csv
import json
from pathlib import Path


def build(db):
    products = {}
    with open("results/prices.csv") as f:
        for r in csv.DictReader(f):
            product = products.setdefault(
                r["sku"],
                {
                    k: r[k]
                    for k in (
                        "clinical",
                        "medication_name",
                        "scd",
                        "quantity",
                        "volume",
                        "base",
                        "dispensing",
                        "shipping",
                        "delivered",
                        "code",
                    )
                },
            )
            product.setdefault("codes", {})[r["ndc"]] = [
                r[k] for k in ("nadac", "class", "amount", "units", "quarters")
            ]
    # Limit the alternative quantity to two published prices with verified fees.
    with open("results/quantities.csv") as f:
        for r in csv.DictReader(f):
            products[r["sku"]]["ninety"] = {
                "quantity": "90",
                "base": r["base90"],
                "delivered": r["delivered90"],
            }
    records = {}
    for n, state, q, dr, du, dt, pr, pu, pt, lo, hi in db.execute("""
      SELECT ndc,state,quarter,p.direct_rx,p.direct_units,p.direct_total,p.plan_rx,p.plan_units,p.plan_total,low,high
      FROM payments p JOIN sustained USING(ndc,state,scd) ORDER BY ndc,state,quarter
    """).fetchall():
        records.setdefault(n, {}).setdefault(state, []).append(
            [q, dr, du, dt, pr, pu, pt, lo, hi]
        )
    assert len(products) and sum(len(states) for states in records.values()) == 2152
    Path("web/catalog.json").write_text(
        json.dumps(
            {"products": products, "states": records},
            default=str,
            separators=(",", ":"),
        )
        + "\n"
    )


if __name__ == "__main__":
    import duckdb

    with duckdb.connect("work/a.db", read_only=True) as db:
        build(db)

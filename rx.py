"""Index active NLM prescribable records. RRF relationships describe column five from column one."""

import csv
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

from catalog import snapshot


def records(table):
    with open(f"work/rrf/RXN{table}.RRF") as f:
        for line in f:
            yield line.split("|")


def prepare():
    Path("work").mkdir(exist_ok=True)
    with ZipFile("data/raw/3/rx.zip") as z:
        for table in ("CONSO", "SAT", "REL"):
            z.extract("rrf/RXN" + table + ".RRF", "work")
    names = {}
    types = {}
    for r in records("CONSO"):
        if (
            r[11] == "RXNORM"
            and r[12] in ("IN", "SCD", "SBD", "DF", "SCDC", "GPCK", "BPCK")
            and r[16] == "N"
        ):
            names[r[0]] = r[14]
            types[r[0]] = r[12]
    links = defaultdict(lambda: defaultdict(set))
    for r in records("REL"):
        if (
            r[7] in ("constitutes", "ingredient_of", "dose_form_of", "has_tradename")
            and r[10] == "RXNORM"
            and r[14] != "Y"
        ):
            links[r[0]][r[7]].add(r[4])
    ndc = defaultdict(set)
    for r in records("SAT"):
        if r[9] == "RXNORM" and r[11] == "N":
            if r[8] == "NDC":
                ndc[r[10]].add(r[0])
            if r[8] == "RXN_AVAILABLE_STRENGTH":
                links[r[0]]["strength"].add(r[10])

    def single(items):
        return next(iter(items)) if len(items) == 1 else ""

    def scd(i):
        if types.get(i) == "SCD":
            return i
        if types.get(i) == "SBD":
            return single(
                {j for j in links[i]["has_tradename"] if types.get(j) == "SCD"}
            )
        return ""

    with open("work/rx.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "ndc",
                "concepts",
                "scd",
                "clinical",
                "ingredients",
                "ingredient_names",
                "strength",
                "form",
                "resolution",
            ]
        )
        for n, ids in sorted(ndc.items()):
            s = single({scd(i) for i in ids})
            components = links[s]["constitutes"]
            bases = [
                single({i for i in links[c]["ingredient_of"] if types.get(i) == "IN"})
                for c in components
            ]
            ins = sorted(set(bases)) if all(bases) else []
            form = single(links[s]["dose_form_of"])
            strength = " | ".join(sorted(links[s]["strength"]))
            status = (
                "pack_or_ambiguous"
                if not s
                else "ingredient_missing"
                if not ins
                else "strength_or_form_missing"
                if not strength or not form
                else "complete"
            )
            w.writerow(
                [
                    n,
                    "|".join(sorted(ids)),
                    s,
                    names.get(s),
                    "|".join(ins),
                    " | ".join(names[i] for i in ins),
                    strength,
                    names.get(form),
                    status,
                ]
            )
    with open("work/offers.csv", "w") as f, open("work/edges.csv", "w") as e:
        w = csv.writer(f)
        edges = csv.writer(e)
        edges.writerow(["sku", "ndc"])
        keys = [
            "external_sku",
            "medication_name",
            "brand_generic",
            "strength",
            "form",
            "rxnorm_id",
            "sample_pack_size",
            "sample_volume",
            "unit",
            "splittable",
            "pack_size",
        ]
        prices = [
            "price_per_unit",
            "sample_pack_price",
            "cash_dispensing_fee",
            "cash_shipping_cost",
            "sample_pack_price_w_shipping_dispensing",
            "in_stock",
        ]
        w.writerow(
            [
                "sku",
                "medication_name",
                "category",
                "label_strength",
                "label_form",
                "provided",
                "quantity",
                "volume",
                "unit",
                "splittable",
                "pack",
                "price",
                "base",
                "dispensing",
                "shipping",
                "delivered",
                "available",
                "expected",
            ]
        )
        for a in sorted(snapshot(), key=lambda a: a["external_sku"]):
            w.writerow(
                [a[k] for k in keys]
                + [a["cpd_channel"][k] for k in prices]
                + [scd(str(a["rxnorm_id"]))]
            )
            for n in sorted(set(a["equivalent_ndcs"])):
                edges.writerow([a["external_sku"], n.replace("-", "")])


if __name__ == "__main__":
    prepare()

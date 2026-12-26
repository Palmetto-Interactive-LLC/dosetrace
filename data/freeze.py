"""Extract only research fields. Replay these facts when the public live feed changes."""

import gzip
import hashlib
import json
from pathlib import Path

from restore import INPUTS, RAW, verify

raw, _, size, sha = INPUTS["costplus"]
verify(RAW / raw, size, sha)
fields = [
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
    "equivalent_ndcs",
]
cash = [
    "price_per_unit",
    "sample_pack_price",
    "cash_dispensing_fee",
    "cash_shipping_cost",
    "sample_pack_price_w_shipping_dispensing",
    "in_stock",
    "sample_pricing",
]
facts = []
for item in json.loads((RAW / raw).read_bytes()):
    row = {k: item[k] for k in fields}
    row["cpd_channel"] = {k: item["cpd_channel"][k] for k in cash}
    facts.append(row)
blob = json.dumps(facts, sort_keys=True, separators=(",", ":")).encode()
Path("data/offers.json.gz").write_bytes(gzip.compress(blob, mtime=0))
print(hashlib.sha256(blob).hexdigest())

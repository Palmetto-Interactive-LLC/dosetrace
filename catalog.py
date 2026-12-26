"""Validate the research snapshot independently of the upstream live URL."""

import gzip
import hashlib
import json
from pathlib import Path


def snapshot():
    data = gzip.decompress(Path("data/offers.json.gz").read_bytes())
    if (
        hashlib.sha256(data).hexdigest()
        != "e1152117df02fdb760cd35c35a1792b68b22ed816e8bf6604f08436151eb46b2"
    ):
        raise ValueError("Cost Plus snapshot changed")
    return json.loads(data)

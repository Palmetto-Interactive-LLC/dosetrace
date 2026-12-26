"""Run work/.venv/bin/python -B partd.py from the repo root. No network access.

base.csv uses distinct original Generic medication names, ignoring case and
punctuation but preserving token order, salts and modifiers. Each matching
Overall brand/name pair appears once, or one empty pair for a miss.

part.csv preserves CMS 2024 gross dollars and weighted spend per dosage
unit as supplied, including blanks. Never sum the weighted column or count
spending repeatedly across baseline hits. Independent of Cost Plus, resolve
each slash-separated name via active RxNorm IN/PIN terms and their synonyms,
including English MTHSPL substance names on those same RXCUIs.
RXNREL describes column 5 relative to column 1, so form_of points from
the base in column 1 to the precise ingredient in column 5. Require a direct
unique base. Controlled expansions must themselves match the dictionary.
No prefix guessing, salt stripping, or silent omission of unknown components.
Hyphens can be part of an IN, so only explicitly listed combinations split.
Resolved sets are unique lexically sorted IN IDs, never evidence of a
particular form, dose or package. Other statuses have blank ingredients.
"""

import csv
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

from catalog import snapshot

WORK = Path(__file__).resolve().parent / "work"
RAW = WORK.parent / "data/raw"

SUFFIXES = {
    "hcl": "hydrochloride",
    "hbr": "hydrobromide",
    "sod": "sodium",
    "na": "sodium",
    "sulf": "sulfate",
    "phos": "phosphate",
    "fum": "fumarate",
    "succ": "succinate",
    "tart": "tartrate",
    "bes": "besylate",
    "brom": "bromide",
    "br": "bromide",
    "mesyl": "mesylate",
    "acet": "acetate",
    "mal": "maleate",
}
ALIASES = {
    "hctz": "hydrochlorothiazide",
    "hcthiazid": "hydrochlorothiazide",
    "hydrochlorothiazid": "hydrochlorothiazide",
    "potassium clav": "clavulanate potassium",
    "olmesartan med": "olmesartan medoxomil",
    "azilsartan med": "azilsartan medoxomil",
    "alogliptin benz": "alogliptin benzoate",
    "nacl": "sodium chloride",
    "caff": "caffeine",
    "apap": "acetaminophen",
    "butalb": "butalbital",
    "butalbit": "butalbital",
    "acetamin": "acetaminophen",
    "ethin estradiol": "ethinyl estradiol",
    "eth estradiol": "ethinyl estradiol",
    "norethindrone ac": "norethindrone acetate",
    "segesterone ac": "segesterone acetate",
    "lamivudi": "lamivudine",
    "benzoyl perox": "benzoyl peroxide",
}
COMBOS = {
    "desogestrel-ethinyl estradiol": "desogestrel/ethinyl estradiol",
    "norgestimate-ethinyl estradiol": "norgestimate/ethinyl estradiol",
    "norgestrel-ethinyl estradiol": "norgestrel/ethinyl estradiol",
    "norethindrone-ethin. estradiol": "norethindrone/ethinyl estradiol",
    "acetaminophen with codeine": "acetaminophen/codeine",
}


def normalize(name):
    return " ".join(
        re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", name).casefold())
    )


def dictionary(rrf):
    terms = defaultdict(set)
    bases = defaultdict(set)
    pins = set()
    with (rrf / "RXNCONSO.RRF").open(encoding="utf8") as source:
        for line in source:
            f = line.split("|")
            cui, tty = f[0], f[12]
            if f[16] != "N" or f[1] != "ENG":
                continue
            if f[11] == "MTHSPL" and tty == "SU":
                terms[cui].add(normalize(f[14]))
                continue
            if f[11] != "RXNORM":
                continue
            if tty == "IN":
                bases[cui].add(cui)
            elif tty == "PIN":
                pins.add(cui)
            elif tty not in {"SY", "TMSY"}:
                continue
            terms[cui].add(normalize(f[14]))
    ins = set(bases)
    with (rrf / "RXNREL.RRF").open(encoding="utf8") as source:
        for line in source:
            if "|form_of|" not in line:
                continue
            f = line.split("|")
            if (
                f[7] == "form_of"
                and f[10] == "RXNORM"
                and f[14] in {"", "N"}
                and f[0] in ins
                and f[4] in pins
            ):
                bases[f[4]].add(f[0])
    index = defaultdict(set)
    for cui in ins | pins:
        for term in terms[cui]:
            if term:
                index[term].update(bases[cui] or {None})
    return index


def resolve(name, index):
    ids = set()
    name = COMBOS.get(name.strip().casefold(), name)
    for part in re.split(r"[/+]", name):
        key = normalize(part)
        prefix, _, suffix = key.rpartition(" ")
        variants = {key, ALIASES.get(key, key)}
        if prefix and suffix in SUFFIXES:
            variants.add(prefix + " " + SUFFIXES[suffix])
        candidates = set().union(*(index.get(v, ()) for v in variants))
        if not candidates:
            return "", "unmatched"
        if len(candidates) != 1:
            return "", "ambiguous"
        if None in candidates:
            return "", "no_base"
        ids.update(candidates)
    return "|".join(sorted(ids)), "resolved"


def baseline(offers, pairs):
    by_name = defaultdict(set)
    for brand, name in pairs:
        if normalize(name):
            by_name[normalize(name)].add((brand, name))
    for med in sorted(
        {o["medication_name"] for o in offers if o["brand_generic"] == "Generic"}
    ):
        for brand, name in sorted(by_name.get(normalize(med), {("", "")})):
            yield med, brand, name


def main():
    index = dictionary(WORK / "rrf")
    pairs = set()
    with (
        (RAW / "2/partd.csv").open(encoding="utf-8-sig", newline="") as source,
        (WORK / "part.csv").open("w", newline="", encoding="utf8") as dest,
    ):
        writer = csv.writer(dest)
        writer.writerow(
            ["brand", "name", "amount", "weighted", "ingredients", "status"]
        )
        for row in csv.DictReader(source):
            if row["Mftr_Name"] != "Overall":
                continue
            pair = row["Brnd_Name"], row["Gnrc_Name"]
            if pair in pairs:
                raise ValueError(f"Duplicate Overall pair {pair}")
            pairs.add(pair)
            writer.writerow(
                [
                    *pair,
                    row["Tot_Spndng_2024"],
                    row["Avg_Spnd_Per_Dsg_Unt_Wghtd_2024"],
                    *resolve(pair[1], index),
                ]
            )
    offers = snapshot()
    with (WORK / "base.csv").open("w", newline="", encoding="utf8") as dest:
        writer = csv.writer(dest)
        writer.writerow(["medication_name", "brand", "name"])
        writer.writerows(baseline(offers, pairs))


if __name__ == "__main__":
    main()

"""Build the 2025 national quarterly comparison from the repository root."""

import datetime
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

RAW = Path("data/raw/aligned")
URL = "https://download.medicaid.gov/data/nadac-national-average-drug-acquisition-cost-12-31-2025.csv"
SHA = "317c0387d2005b18ade760029bf61b3ff5a3aab74ef96e322d319432c410ed80"


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch for {path}")


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    target = RAW / "nadac.csv"
    if target.exists():
        verify(target, SHA)
        return
    with TemporaryDirectory(dir=RAW) as tmp:
        csv = Path(tmp) / target.name
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", "-o", str(csv), URL], check=True
        )
        verify(csv, SHA)
        csv.replace(target)


def main():
    download()
    verify(
        Path("data/raw/0/sdud2025_updated11242026.csv"),
        "967c142333655e00d53b061ca8728bddc0155305aeb10cc1077fe8e2fce6a88a",
    )
    db = duckdb.connect()
    db.execute("""
        CREATE TABLE weekly AS
        SELECT ndc, strptime("As of Date", '%m/%d/%Y')::DATE AS dt,
               "Pricing Unit" AS code, "Classification for Rate Setting" AS class,
               "NADAC Per Unit"::DECIMAL(16,5) AS price
        FROM read_csv('data/raw/aligned/nadac.csv', all_varchar=true, quote='"', escape='"');
    """)
    stats = db.execute("""
        SELECT count(*), count(DISTINCT (ndc, dt)), count(DISTINCT dt),
               min(dt), max(dt), count(*) FILTER (WHERE isodow(dt) IS DISTINCT FROM 3)
        FROM weekly
    """).fetchone()
    if stats != (
        1608416,
        1608416,
        53,
        datetime.date(2025, 1, 1),
        datetime.date(2025, 12, 31),
        0,
    ):
        raise ValueError(f"Unexpected weekly coverage: {stats}")
    db.execute("""
        CREATE TABLE bounds AS
        WITH calendar AS (
            SELECT quarter(dt) AS q, count(DISTINCT dt) AS expected
            FROM weekly GROUP BY q
        )
        SELECT ndc, q AS quarter, min(price) AS low, max(price) AS high,
               count(DISTINCT dt) AS weeks
        FROM weekly JOIN calendar ON quarter(dt) = q
        GROUP BY ndc, q, expected
        HAVING count(DISTINCT dt) = expected
           AND count(*) FILTER (WHERE code = 'EA' AND class = 'G' AND price > 0) = expected;

        CREATE TABLE eligible AS
        SELECT ndc, unit, clinical
        FROM read_csv('work/med.csv', all_varchar=true, quote='"', escape='"') AS m
        LEFT JOIN read_csv('work/rx.csv', all_varchar=true, quote='"', escape='"') AS r USING (ndc)
        WHERE unit = 'EA' OR (unit = 'TAB' AND ends_with(form, 'Tablet'))
                          OR (unit = 'CAP' AND ends_with(form, 'Capsule'));

        CREATE TABLE national AS
        SELECT ndc, quarter::INTEGER AS quarter, "Utilization Type" AS program,
               "Total Amount Reimbursed"::DECIMAL(20,2) AS amount,
               "Units Reimbursed"::DECIMAL(20,3) AS units,
               "Number of Prescriptions"::BIGINT AS claims
        FROM read_csv('data/raw/0/sdud2025_updated11242026.csv', all_varchar=true, quote='"', escape='"')
        WHERE year = '2025' AND state = 'XX' AND "Suppression Used" = 'false';

        CREATE TABLE aligned AS
        SELECT ndc AS ndc, quarter, program, amount, units, claims, amount / units AS rate,
               low, high, weeks
        FROM national JOIN eligible USING (ndc) JOIN bounds USING (ndc, quarter)
        WHERE units > 0 AND amount IS NOT NULL AND claims IS NOT NULL;
    """)
    valid = db.execute("""
        SELECT count(*) > 0 AND count(*) = count(DISTINCT (ndc, quarter, program))
           AND bool_and(regexp_full_match(ndc, '[0-9]{11}') AND program IN ('FFSU','MCOU')
               AND weeks = IF(quarter=4,14,13) AND low > 0 AND low <= high)
        FROM aligned
    """).fetchone()[0]
    if not valid:
        raise ValueError("Invalid aligned rows or duplicate keys")
    for scope in ("TRUE", "clinical ILIKE 'imatinib %'"):
        print(
            scope,
            db.execute(f"""
            SELECT unit, count(*), count(DISTINCT ndc),
                   count(*) FILTER (WHERE amount > high * units), sum(amount)
            FROM aligned JOIN eligible USING (ndc) WHERE {scope}
            GROUP BY GROUPING SETS ((unit), ()) ORDER BY unit
        """).fetchall(),
        )
    with TemporaryDirectory(dir="work") as tmp:
        output = Path(tmp) / "aligned.csv"
        db.sql("SELECT * FROM aligned ORDER BY ndc, quarter, program").write_csv(
            str(output), header=True
        )
        output.replace("work/aligned.csv")


if __name__ == "__main__":
    main()

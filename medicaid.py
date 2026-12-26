"""Export national 2025 SDUD reimbursement and MDRP unit codes from repo root."""

from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb


def main():
    db = duckdb.connect()
    db.execute("""
        CREATE TABLE sdud AS
        SELECT NDC AS ndc, State AS region, Quarter AS q,
               "Suppression Used" = 'false' AS visible,
               "Medicaid Amount Reimbursed"::DECIMAL(20,2) AS amount,
               "Units Reimbursed"::DECIMAL(20,3) AS units
        FROM read_csv('data/raw/0/sdud2025_updated11242026.csv',
                      all_varchar=true, header=true, quote='"', escape='"')
        WHERE Year = '2025';

        CREATE TABLE products AS
        SELECT NDC AS ndc, Quarter AS q, nullif(trim("Unit Type"), '') AS code
        FROM read_csv('data/raw/units/drugproducts-q3-2026.csv',
                      all_varchar=true, header=true, quote='"', escape='"')
        WHERE Year = '2025';

        CREATE TABLE med AS
        WITH codes AS (
            SELECT ndc, CASE WHEN count(DISTINCT code) = 1 THEN min(code) END AS unit
            FROM products GROUP BY ndc
        ), totals AS (
            SELECT ndc, sum(amount) AS amount, sum(units) AS units,
                   count(DISTINCT q) AS quarters
            FROM sdud WHERE region = 'XX' AND visible GROUP BY ndc
        )
        SELECT ndc, unit, amount, units, coalesce(quarters, 0) AS quarters
        FROM (SELECT DISTINCT ndc FROM sdud)
        LEFT JOIN codes USING (ndc)
        LEFT JOIN totals USING (ndc)
        ORDER BY ndc;
    """)
    checks = {
        "quarter coverage": """
            SELECT count(DISTINCT q) = 4 AND bool_and(q IN ('1','2','3','4'))
            FROM products""",
        "NDC integrity": """
            SELECT count(*) = count(DISTINCT ndc)
               AND count(*) = (SELECT count(DISTINCT ndc) FROM sdud)
               AND bool_and(regexp_full_match(ndc, '[0-9]{11}')) FROM med""",
        "visible totals": """
            SELECT sum(amount) = (SELECT sum(amount) FROM med)
               AND sum(units) = (SELECT sum(units) FROM med)
               AND count(*) = count(amount) AND count(*) = count(units)
            FROM sdud WHERE region = 'XX' AND visible""",
        "product codes": """
            SELECT NOT EXISTS (
                SELECT ndc FROM med WHERE unit IS NOT NULL
                EXCEPT SELECT ndc FROM products GROUP BY ndc
                HAVING count(DISTINCT code) = 1
            ) AND NOT EXISTS (
                SELECT 1 FROM med JOIN products USING (ndc) WHERE unit <> code
            )""",
    }
    for label, query in checks.items():
        if not db.execute(query).fetchall()[0][0]:
            raise ValueError(f"Failed {label}")
    Path("work").mkdir(exist_ok=True)
    with TemporaryDirectory(dir="work") as tmp:
        output = Path(tmp) / "med.csv"
        db.table("med").write_csv(str(output), header=True)
        output.replace("work/med.csv")
    print(
        "NDCs, visible, typed, visible and typed:",
        db.execute("""
        SELECT count(*), count(amount), count(unit),
               count(unit) FILTER (WHERE quarters > 0) FROM med
    """).fetchone(),
    )


if __name__ == "__main__":
    main()

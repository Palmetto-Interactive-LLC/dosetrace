"""Run from repo root after the writer closes work/a.db."""

import csv
from pathlib import Path
from statistics import median

import duckdb

FOCAL = "59651024130"
RAW = "data/raw/0/sdud2025_updated11242026.csv"


def load():
    with duckdb.connect("work/a.db", read_only=True) as db:
        codes = dict(
            db.execute("""
            SELECT DISTINCT ndc, med_unit FROM prices
            WHERE scd='403879' AND class='G' ORDER BY ndc
        """).fetchall()
        )
        rows = db.execute(
            """
            SELECT State, Quarter, NDC, "Utilization Type", "Suppression Used",
                   "Total Amount Reimbursed"::DECIMAL(20,2),
                   "Units Reimbursed"::DECIMAL(20,3), "Number of Prescriptions"::BIGINT
            FROM read_csv(?, header=true, all_varchar=true, quote='"', escape='"')
            WHERE Year='2025' AND State <> 'XX'
              AND "Utilization Type" IN ('FFSU','MCOU')
              AND NDC IN (SELECT ndc FROM prices WHERE scd='403879' AND class='G')
        """,
            [RAW],
        ).fetchall()
    if FOCAL not in codes:
        raise ValueError("Focal NDC missing from the selected cohort")
    cells = {}
    for state, q, ndc, program, suppressed, amount, units, rx in rows:
        cell = cells.setdefault((state, q, ndc), {})
        if program in cell or suppressed not in ("true", "false"):
            raise ValueError((state, q, ndc, program, suppressed))
        if suppressed == "true":
            cell[program] = None
        elif amount is None or units is None or units <= 0 or codes[ndc] != "TAB":
            raise ValueError((state, q, ndc, amount, units, codes[ndc]))
        else:
            cell[program] = (amount, units, rx, amount / units)
    return codes, cells


def pooled_rates(rows):
    return [sum(r[i][0] for r in rows) / sum(r[i][1] for r in rows) for i in (3, 4)]


def main():
    codes, cells = load()
    pairs = []
    for (state, q, ndc), cell in sorted(cells.items()):
        f, m = cell.get("FFSU"), cell.get("MCOU")
        if not f or not m:
            continue
        delta = m[0] * f[1] - f[0] * m[1]
        higher = "MCOU" if delta > 0 else "FFSU" if delta < 0 else "tie"
        pairs.append((state, q, ndc, f, m, higher))

    output = Path("results/state_pairs.csv")
    output.parent.mkdir(exist_ok=True)
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        fields = [
            p + "_" + k
            for p in ("ffsu", "mcou")
            for k in ("total_usd", "units", "prescriptions", "usd_per_unit")
        ]
        writer.writerow(["year", "state", "quarter", "ndc", *fields, "higher"])
        for state, q, ndc, f, m, higher in pairs:
            writer.writerow(
                [
                    2025,
                    state,
                    q,
                    ndc,
                    *f[:3],
                    f"{f[3]:.6f}",
                    *m[:3],
                    f"{m[3]:.6f}",
                    higher,
                ]
            )

    lines = [
        """# Imatinib 400 mg oral tablets in 2025 Medicaid data

Run `work/.venv/bin/python paired.py` after closing the writer to `work/a.db`.
[Pair ledger](../results/state_pairs.csv) · [Source records](../data/SOURCES.md) · [Unit checks](../data/UNITS.md)

Select distinct NDCs from `prices` with `scd='403879' AND class='G'`.
The December 2026 NADAC generic designation defines this retrospective cohort.
It does not establish 2025 acquisition cost or generic status at dispensing.

Within each state, quarter and exact package NDC, compare fee-for-service (FFSU)
with managed care (MCOU). Exclude national XX rows. Require two unsuppressed
records, positive units and a confirmed TAB unit. Divide each program's
**Total Amount Reimbursed** by its own **Units Reimbursed**. Compare by exact
cross multiplication before rounding. Each matched cell gets one vote.

## Coverage and direction

Observed counts unique state-quarter-NDC keys with either program present,
including suppressed records. State counts are distinct within each row.

| Cohort | Observed | Both visible | States | MCOU higher | FFSU higher | Equal |
|---|---:|---:|---:|---:|---:|---:|"""
    ]
    groups = [("All", set(codes)), ("Except focal", set(codes) - {FOCAL})]
    groups.extend((ndc + (" (focal)" if ndc == FOCAL else ""), {ndc}) for ndc in codes)
    rates = []
    for label, selected in groups:
        subset = [r for r in pairs if r[2] in selected]
        observed = sum(k[2] in selected for k in cells)
        states = len({r[0] for r in subset})
        counts = [sum(r[-1] == h for r in subset) for h in ("MCOU", "FFSU", "tie")]
        lines.append(
            f"| {label} | {observed} | {len(subset)} | {states} | "
            f"{counts[0]} | {counts[1]} | {counts[2]} |"
        )
        if subset:
            pooled = pooled_rates(subset)
            gap = median(r[4][3] - r[3][3] for r in subset)
            rates.append(
                f"| {label} | {pooled[0]:.4f} | {pooled[1]:.4f} | {gap:+.4f} |"
            )
    lines.extend(
        [
            """
## Dollars per tablet in matched cells

Each pooled rate divides summed dollars by summed units within that program.
Different volumes give the two programs different weights. The last column
takes the median of within-pair differences, giving each pair equal weight.

| Cohort | Pooled FFSU | Pooled MCOU | Median MCOU minus FFSU |
|---|---:|---:|---:|""",
            *rates,
            """
## State sensitivity

| State | Pairs | MCOU higher | FFSU higher | Equal | Median difference ($) |
|---|---:|---:|---:|---:|---:|""",
        ]
    )
    for state in sorted({r[0] for r in pairs}):
        subset = [r for r in pairs if r[0] == state]
        counts = [sum(r[-1] == h for r in subset) for h in ("MCOU", "FFSU", "tie")]
        gap = median(r[4][3] - r[3][3] for r in subset)
        lines.append(
            f"| {state} | {len(subset)} | {counts[0]} | {counts[1]} | "
            f"{counts[2]} | {gap:+.4f} |"
        )
    lines.append("""
### Leave one state out

Recompute pooled rates after dropping each state's pairs in turn to check
whether one state drives the apparent difference.

| Omitted | Pairs left | MCOU higher | Pooled FFSU | Pooled MCOU |
|---|---:|---:|---:|---:|""")
    for state in sorted({r[0] for r in pairs}):
        subset = [r for r in pairs if r[0] != state]
        if subset:
            ffs, mco = pooled_rates(subset)
            higher = sum(r[-1] == "MCOU" for r in subset)
            lines.append(
                f"| {state} | {len(subset)} | {higher} | {ffs:.4f} | {mco:.4f} |"
            )
    if pairs:
        state, q, ndc, f, m, _ = max(pairs, key=lambda r: abs(r[4][3] - r[3][3]))
        lines.append(f"""
### Largest absolute gap

{state} Q{q} 2025, NDC `{ndc}`. FFSU reported ${f[0]:,.2f} across {f[1]:,f}
tablets ({f[2]} prescriptions), or ${f[3]:.4f} per tablet. MCOU reported
${m[0]:,.2f} across {m[1]:,f} tablets ({m[2]} prescriptions), or ${m[3]:.4f}
per tablet. This example was selected for its extreme gap.""")
    lines.append("""
## Interpretation

Missing and suppressed records are unknown. Repeated quarters in one state
are correlated. These selected pairs cannot establish a national pattern.
Gross reimbursement includes dispensing fees and non-Medicaid payments,
before rebates. Prescription sizes, pharmacy mix and contracts can differ.
The data cannot identify PBM spread, profit, causal overpayment or savings.
""")
    Path("checks").mkdir(exist_ok=True)
    Path("checks/paired.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()

"""Run the pinned local build from repository root."""

import json
import subprocess
import sys
from pathlib import Path

import duckdb
import networkx as nx

import aligned
import medicaid
import partd
import quantities
import rx
import search_index


def save(db, query, path):
    db.execute(
        f"COPY (SELECT * FROM ({query}) ORDER BY ALL) TO '{path}' (HEADER, FORMAT CSV)"
    )


def graph(db):
    g = nx.DiGraph()
    for ndc, scd, clinical, ids, names, strength, form in db.sql(
        """select distinct ndc,scd,clinical,ingredients,ingredient_names,strength,form from mapping where status='complete'"""
    ).fetchall():
        g.add_node("n" + ndc, kind="Product", ndc=ndc)
        g.add_node(
            "c" + scd, kind="ClinicalDrug", name=clinical, strength=strength, form=form
        )
        g.add_edge("n" + ndc, "c" + scd, kind="maps_to")
        for i, name in zip(ids.split("|"), names.split(" | "), strict=True):
            g.add_node("i" + i, kind="Ingredient", name=name)
            g.add_edge("c" + scd, "i" + i, kind="contains")
    for src, sql in [
        ("NADAC", "select ndc,nadac,unit from nad"),
        ("SDUD", "select ndc,amount,unit from med where amount is not null"),
    ]:
        for n, v, u in db.sql(sql).fetchall():
            if "n" + n in g:
                g.add_node(
                    src + n, kind="Observation", source=src, usd=str(v), unit=u or ""
                )
                g.add_edge(src + n, "n" + n, kind="observes")
    for sku, price, qty, s in db.sql(
        "select sku,delivered,quantity,scd from verified"
    ).fetchall():
        g.add_node(
            sku, kind="Observation", source="CPD", usd=str(price), quantity=str(qty)
        )
        g.add_edge(sku, "c" + s, kind="offers")
    for sku, n in db.sql(
        "select sku,ndc from audit where status='confirmed'"
    ).fetchall():
        if sku in g:
            g.add_edge(sku, "n" + n, kind="eligible_equivalent")
    for brand, name, amount, ids in db.sql(
        "select brand,name,amount,ingredients from part where ingredients is not null"
    ).fetchall():
        key = json.dumps([brand, name])
        g.add_node(key, kind="Observation", source="Part D", usd=amount)
        for i in ids.split("|"):
            if "i" + i not in g:
                g.add_node("i" + i, kind="Ingredient")
            g.add_edge(key, "i" + i, kind="reports_ingredient")
    assert all("kind" in attr for _, attr in g.nodes(data=True))
    nx.write_graphml(g, "work/graph.graphml.gz")
    print(len(g), "nodes", g.number_of_edges(), "edges")


def main():
    Path("results").mkdir(exist_ok=True)
    rx.prepare()
    partd.main()
    medicaid.main()
    aligned.main()
    db = duckdb.connect("work/a.db")
    db.execute(Path("link.sql").read_text())
    db.execute(Path("payments.sql").read_text())
    queries = {
        k: "FROM " + k
        for k in (
            "sustained",
            "massachusetts",
            "coverage",
            "mapping",
            "audit",
            "base",
            "matched",
            "spending",
            "verified",
            "prices",
            "benchmark",
        )
    }
    queries.update(
        {
            "unmatched": "FROM coverage WHERE NOT baseline",
            "recovered": "FROM matched JOIN coverage USING(medication_name) WHERE NOT baseline",
            "attrition": """SELECT src,status,count(*) AS n, count(*)/sum(count(*)) OVER (PARTITION BY src) AS share FROM
      (SELECT src,status FROM mapping UNION ALL SELECT 'Part D names',status FROM (SELECT DISTINCT name,status FROM part)
       UNION ALL SELECT 'SKU to NDC',status FROM audit) GROUP BY src,status""",
            "levels": """select src,count(*) AS total,count(concepts) AS has_concept,count(scd) AS has_clinical,
      count(ingredients) AS has_ingredients,count(strength) AS has_strength,count(form) AS has_form,countif(status='complete') AS complete,
      countif(status='complete')/count(*) AS completion_rate from mapping group by src""",
            "offers": """select o.*,v.scd,case when v.scd is not null then 'confirmed' else a.reasons end as outcome
from offers o join (select sku,string_agg(distinct status,'|' order by status) as reasons from audit group by sku) a using(sku)
left join verified v using(sku) where o.category='Generic'""",
            "national": """select a.*,r.clinical from read_csv('work/aligned.csv',types={'ndc':'VARCHAR'}) a join rx r using(ndc)
      where scd='403879' and ndc in (select ndc from prices where class='G')""",
            "multiform": """select ingredients,ingredient_names,count(distinct form) as forms,count(distinct scd) as drugs,
      string_agg(distinct form,' | ' order by form) as dosage_forms from prices where medicaid is not null and nadac is not null group by 1,2 having count(distinct form)>1""",
            "totals": """select baseline,ontology,count(*) as cms_rows,sum(amount::decimal(20,2)) as part_d_2024_gross from spending group by all""",
            "sdud_coverage": """select baseline,ontology,count(*) as packages,sum(amount) as medicaid_2025_visible
      from (select ndc,amount,bool_or(baseline) as baseline,bool_or(ontology) as ontology from prices join coverage using(medication_name)
      where medicaid is not null and nadac is not null group by ndc,amount) group by all""",
        }
    )
    for k, q in queries.items():
        save(db, q, "results/" + k + ".csv")
    save(
        db,
        """SELECT * FROM (select p.medication_name,p.sku,p.ndc,p.scd,p.clinical,p.ingredients,p.ingredient_names,
       m.name AS cms_generic,m.brand,c.baseline,p.quantity,p.base,p.delivered,p.nadac,p.amount,p.units
       from prices p join coverage c using(medication_name) join matched m using(medication_name,ingredients,ingredient_names)
       where p.medicaid is not null and p.class='G' and p.code='EA'
       qualify row_number() over(partition by p.medication_name order by p.units desc,p.sku,p.ndc,m.name,m.brand)=1)
       qualify row_number() over(partition by baseline order by (medication_name='Imatinib') desc,medication_name)<=10""",
        "checks/sample.csv",
    )
    cursor = db.execute(
        """select count(*) as total,countif(baseline) as baseline,countif(ontology) as ontology,countif(ontology and not baseline) as recovered from coverage"""
    )
    evidence = dict(zip([c[0] for c in cursor.description], cursor.fetchall()[0]))
    cursor = db.execute(
        """select clinical as drug,ingredient_names as ingredient,ndc,scd as rx,quantity::int as quantity,'tablets' as unit,base,dispensing,shipping,nadac,medicaid,'2025' as year from prices where scd='403879' and class='G' and medicaid is not null order by units desc,ndc,sku limit 1"""
    )
    evidence.update(dict(zip([c[0] for c in cursor.description], cursor.fetchall()[0])))
    packages = db.execute("""
        SELECT ndc, direct_rate, plan_rate, direct_rx, plan_rx FROM sustained
        WHERE state='MA' AND scd='476556' ORDER BY ndc
    """).fetchall()
    evidence["statePairs"], evidence["stateCount"] = db.execute(
        "SELECT count(*),count(DISTINCT state) FROM sustained"
    ).fetchone()
    evidence["packages"] = packages
    evidence["quarters"] = db.execute(
        """select quarter,direct_rate,plan_rate,high from massachusetts where ndc=? order by quarter""",
        [packages[0][0]],
    ).fetchall()
    evidence["fees"] = db.execute(
        """select count(*),countif(below_before),countif(base+dispensing<floor_rate*quantity),countif(below_after) from benchmark where quantity=30"""
    ).fetchall()[0]
    quantities.compare()
    evidence["sizes"] = db.execute(
        """select count(*),countif(below30),countif(below90),countif(below90 and not below30) from read_csv('results/quantities.csv')"""
    ).fetchall()[0]
    Path("web/evidence.json").write_text(
        json.dumps(evidence, default=float, indent=2) + "\n"
    )
    search_index.build(db)
    graph(db)
    db.close()
    subprocess.run([sys.executable, "paired.py"], check=True)


if __name__ == "__main__":
    main()

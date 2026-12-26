"use strict";
(() => {
  const input = byId("search"),
    panel = byId("lookup"),
    drug = byId("drug"),
    pkg = byId("package"),
    area = byId("state");
  const names = { EA: "unit", GM: "gram", ML: "mL" };
  let database, products, download;
  const normalized = (s) =>
    s
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, " ")
      .trim();
  const stateKeys = (ndc) => Object.keys(database.states[ndc] || {});
  const escapeCell = (value) => {
    let s = String(value);
    if (/^\s*[=+@-]/.test(s)) s = "'" + s;
    return '"' + s.replaceAll('"', '""') + '"';
  };
  function choose(select, items) {
    select.replaceChildren(...items.map(([key, label]) => new Option(label, key)));
  }
  function empty(message) {
    byId("matches").textContent = message;
    byId("options").hidden = true;
    byId("answer").hidden = true;
  }
  function display() {
    const product = database.products[drug.value];
    const ndc = pkg.value;
    const unit = product.clinical.endsWith("Tablet")
      ? "tablet"
      : product.clinical.endsWith("Capsule")
        ? "capsule"
        : names[product.code];
    const [nadac, classification, amount, units, quarters] = product.codes[ndc];
    const rows = database.states[ndc]?.[area.value] || [];
    const stats = byId("compare");
    stats.replaceChildren();
    function stat(title, value, description) {
      const block = add(stats, "div", title);
      add(block, "b", value == null ? "No data" : usd(value));
      add(block, "small", description);
    }
    stat(
      "Cost Plus delivered",
      +product.delivered / product.quantity,
      "Per " + unit + " · Dec 2026",
    );
    stat("Pharmacy benchmark", nadac ? +nadac : null, "Per " + unit + " · Dec 2026");
    stat(
      "Medicaid share",
      +units > 0 ? amount / units : null,
      "Per " + unit + " · U.S. 2025" + (quarters ? " · " + quarters + " of 4 quarters" : ""),
    );
    byId("breakdown").textContent =
      product.clinical +
      " · " +
      product.volume +
      " shipped alone. " +
      usd(+product.base) +
      " medicine + " +
      usd(+product.dispensing) +
      " dispensing + " +
      usd(+product.shipping) +
      " shipping = " +
      usd(+product.delivered) +
      ".";
    const ledger = byId("ledger");
    ledger.replaceChildren();
    const csv = [
      [
        "sku",
        "clinical_drug",
        "rxnorm",
        "ndc11",
        "pricing_unit",
        "sample_quantity",
        "costplus_base_dec2026",
        "dispensing",
        "shipping",
        "delivered",
        "nadac_dec2026",
        "nadac_class",
        "us_medicaid_share_usd_2025",
        "us_units",
        "us_visible_quarters",
        "state",
        "quarter_2025",
        "direct_prescriptions",
        "direct_units",
        "direct_total_usd",
        "plan_prescriptions",
        "plan_units",
        "plan_total_usd",
        "weekly_nadac_min",
        "weekly_nadac_max",
      ],
    ];
    const fixed = [
      drug.value,
      product.clinical,
      product.scd,
      ndc,
      product.code,
      product.quantity,
      product.base,
      product.dispensing,
      product.shipping,
      product.delivered,
      nadac,
      classification,
      amount,
      units,
      quarters,
      area.value,
    ];
    if (rows.length) {
      const table = add(ledger, "table");
      add(table, "caption", area.value + " · 2025 reimbursement including other payers");
      const mode = add(table.caption, "select");
      mode.setAttribute("aria-label", "Comparison basis");
      choose(mode, [
        ["rx", "Per prescription"],
        ["unit", "Per " + unit],
        ["size", unit + "s per prescription"],
      ]);
      const header = add(add(table, "thead"), "tr");
      for (const name of [
        "Quarter",
        "State pays directly",
        "Via health plan",
        "Direct / plan fills",
      ])
        add(header, "th", name);
      const body = add(table, "tbody");
      function showRows() {
        body.replaceChildren();
        for (const row of rows) {
          const [q, rx, u, total, planRx, planU, planTotal] = row;
          const line = add(body, "tr");
          for (const v of [
            "Q" + q,
            mode.value === "size"
              ? (u / rx).toFixed(2)
              : usd(total / (mode.value === "rx" ? rx : u)),
            mode.value === "size"
              ? (planU / planRx).toFixed(2)
              : usd(planTotal / (mode.value === "rx" ? planRx : planU)),
            count(rx) + " / " + count(planRx),
          ])
            add(line, "td", v);
        }
      }
      showRows();
      mode.onchange = showRows;
      for (const row of rows) csv.push([...fixed, ...row]);
    } else {
      ledger.textContent =
        "No state met the full-year comparison rules for this package. National figures are shown where available.";
      csv.push([...fixed, ...Array(9).fill("")]);
    }
    download = {
      name: "DoseTrace-" + ndc + "-" + area.value + ".csv",
      data: csv.map((r) => r.map(escapeCell).join(",")).join("\r\n") + "\r\n",
    };
  }
  function updateState() {
    const states = stateKeys(pkg.value);
    choose(area, states.length ? states.map((s) => [s, s + " · 2025"]) : [["", "National only"]]);
    area.disabled = !states.length;
    display();
  }
  function updatePackages() {
    const product = database.products[drug.value];
    const codes = Object.keys(product.codes).sort(
      (a, b) => stateKeys(b).length - stateKeys(a).length || a.localeCompare(b),
    );
    choose(
      pkg,
      codes.map((n) => [n, n + (stateKeys(n).length ? " · state data" : "")]),
    );
    const typed = input.value.replace(/[- ]/g, "");
    const exact = typed
      ? codes.find((n) => n.startsWith(typed))
      : codes.find((n) => n === "00093770456");
    if (exact) pkg.value = exact;
    updateState();
  }
  function filter() {
    if (!database) return;
    const text = input.value.trim();
    const terms = normalized(text).split(" ");
    const digits = text.replace(/[- ]/g, "");
    const results = products.filter(
      (p) =>
        terms.every((t) => p.text.includes(t)) ||
        (/^\d{5,}$/.test(digits) && p.codes.some((n) => n.startsWith(digits))),
    );
    if (text && results.length > 100)
      results.sort(
        (a, b) =>
          Number(b.text.startsWith(normalized(text))) - Number(a.text.startsWith(normalized(text))),
      );
    if (!results.length) {
      empty("No matching offer in this snapshot. Try an ingredient or an 11-digit package code.");
      return;
    }
    const options = results.slice(0, 100);
    byId("matches").textContent = text
      ? count(results.length) +
        " matching offer" +
        (results.length === 1 ? "" : "s") +
        (results.length > 100
          ? ". Showing the first 100. Keep typing to narrow the list."
          : ". Select a package to compare.")
      : "Try imatinib, atorvastatin or 00093770456. The Massachusetts example is selected.";
    choose(
      drug,
      options.map((p) => [p.id, p.label]),
    );
    byId("options").hidden = false;
    byId("answer").hidden = false;
    updatePackages();
  }
  async function open() {
    panel.hidden = false;
    if (!database) {
      empty("Loading the local price list…");
      try {
        database = await readData("catalog");
        products = Object.entries(database.products)
          .map(([id, p]) => ({
            id,
            codes: Object.keys(p.codes),
            text: normalized([p.clinical, p.medication_name, p.scd].join(" ")),
            label: p.clinical + " · " + p.volume + " · " + usd(+p.delivered),
          }))
          .sort(
            (a, b) =>
              Number(b.codes.includes("00093770456")) - Number(a.codes.includes("00093770456")) ||
              a.label.localeCompare(b.label),
          );
      } catch {
        database = null;
        empty(
          "Could not load the local catalog. Open the complete DoseTrace.html download or run make serve.",
        );
        return;
      }
    }
    filter();
  }
  function close() {
    panel.hidden = true;
    input.value = "";
    input.blur();
  }
  input.addEventListener("focus", open);
  input.addEventListener("input", open);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !byId("options").hidden) drug.focus();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !panel.hidden) close();
  });
  byId("close").onclick = close;
  drug.onchange = updatePackages;
  pkg.onchange = updateState;
  area.onchange = display;
  byId("csv").onclick = () => {
    const link = document.createElement("a");
    link.download = download.name;
    link.href = URL.createObjectURL(new Blob([download.data], { type: "text/csv;charset=utf-8" }));
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  };
})();

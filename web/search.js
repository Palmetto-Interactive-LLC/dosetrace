"use strict";
(() => {
  const input = byId("search"),
    panel = byId("lookup"),
    list = byId("suggestions"),
    pkg = byId("package"),
    area = byId("state");
  const names = { EA: "unit", GM: "gram", ML: "mL" };
  let database, loading, products, download, selected;
  const sizeButton = byId("switch-size");
  let ninety = false;
  const title = byId("selection");
  const matches = byId("matches");
  const unitOf = (product) =>
    product.code === "EA" && /Tablet$|Capsule$/.test(product.clinical)
      ? product.clinical.split(" ").pop().toLowerCase()
      : names[product.code];
  function quantityLabel(p) {
    const unit = unitOf(p);
    if (p.code !== "EA") return p.volume;
    return count(+p.quantity) + " " + unit + (+p.quantity === 1 ? "" : "s");
  }
  const label = (p) =>
    p.clinical
      .replace(/\b(MG|MCG|HR|GM)\b/g, (v) => v.toLowerCase())
      .replaceAll("ML", "mL")
      .replace(
        /^(\d+) hr (.+) Extended Release Oral (Capsule|Tablet)$/,
        "$2 · $1-hour extended-release $3",
      );
  const digits = () => input.value.trim().replace(/[- ]/g, "");
  const examples = ["403879", "197361", "476556"];
  const normalized = (s) =>
    s
      .toLowerCase()
      .replace(/(\d)(mg|mcg|ml|g)\b/g, "$1 $2")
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
  function reset(message) {
    title.textContent = "Check a med";
    matches.textContent = message;
    list.replaceChildren();
    byId("answer").hidden = true;
    selected = null;
    download = null;
  }
  function display() {
    const offer = database.products[selected];
    const product = ninety ? { ...offer, ...offer.ninety } : offer;
    sizeButton.hidden = !offer.ninety;
    sizeButton.textContent = ninety ? "Show 30 instead" : "Show 90 instead";
    const ndc = pkg.value;
    const unit = unitOf(product);
    const [nadac, classification, amount, units, quarters] = product.codes[ndc];
    const rows = database.states[ndc]?.[area.value] || [];
    function line(parent, name, value, description = "") {
      const dt = add(parent, "dt", name);
      if (description) add(dt, "small", description);
      const money =
        value == null ? "Unavailable" : value > 0 && value < 0.005 ? "Under $0.01" : usd(value);
      add(parent, "dd", money);
    }
    byId("order-size").textContent = quantityLabel(product) + " shipped alone · Dec 25, 2026";
    const order = byId("breakdown");
    order.replaceChildren();
    line(order, "Medicine", +product.base);
    line(order, "Fee to fill the prescription", +product.dispensing);
    line(order, "Standard shipping", +product.shipping);
    line(order, "Total delivered", +product.delivered);
    const stats = byId("compare");
    stats.replaceChildren();
    byId("unit-heading").textContent = "Cost per " + unit;
    line(
      stats,
      "Cost Plus",
      +product.delivered / product.quantity,
      "Total delivered ÷ " + count(+product.quantity),
    );
    line(stats, "Pharmacy purchase cost", nadac ? +nadac : null, "U.S. survey · Dec 23, 2026");
    line(
      stats,
      "Medicaid’s share",
      +units > 0 && amount !== "" ? amount / units : null,
      "U.S. before rebates · 2025" +
        (quarters && +quarters !== 4 ? " (" + quarters + " of 4 quarters)" : ""),
    );
    const ledger = byId("ledger");
    const basis = ledger.querySelector("select")?.value || "rx";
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
      selected,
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
      add(table, "caption", area.value + " · 2025 payments including other payers, before rebates");
      const mode = add(table.caption, "select");
      mode.setAttribute("aria-label", "Comparison basis");
      choose(mode, [
        ["rx", "Per prescription"],
        ["unit", "Per " + unit],
        ["size", unit + "s per prescription"],
      ]);
      mode.value = basis;
      const header = add(add(table, "thead"), "tr");
      for (const name of [
        "Quarter",
        "State pays directly",
        "Via health plan",
        "Fills (direct / plan)",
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
      csv.push([...fixed, ...Array(9).fill("")]);
    }
    download = {
      name:
        ["DoseTrace", ndc, area.value, "qty" + +product.quantity].filter(Boolean).join("-") +
        ".csv",
      data: csv.map((r) => r.map(escapeCell).join(",")).join("\r\n") + "\r\n",
    };
  }
  function updateState() {
    const states = stateKeys(pkg.value);
    choose(
      area,
      states.map((s) => [s, s + " · 2025"]),
    );
    byId("state-label").hidden = !states.length;
    byId("ledger").hidden = !states.length;
    byId("package-note").textContent =
      "The package code picks the public records. Cost Plus may ship an equivalent." +
      (states.length ? "" : " No state met the comparison rules for this package.");
    display();
  }

  function selectProduct(id, focus) {
    selected = id;
    ninety = false;
    const product = database.products[id];
    const codes = Object.keys(product.codes).sort(
      (a, b) => stateKeys(b).length - stateKeys(a).length || a.localeCompare(b),
    );
    choose(
      pkg,
      codes.map((n) => [n, n + (stateKeys(n).length ? " · state data" : "")]),
    );
    const code = digits();
    if (/^\d{5,}$/.test(code)) pkg.value = codes.find((n) => n.startsWith(code)) || codes[0];
    else if (product.codes["00093770456"]) pkg.value = "00093770456";
    title.textContent = product.medication_name;
    matches.textContent = label(product);
    list.replaceChildren();
    byId("answer").hidden = false;
    updateState();
    if (focus) {
      title.focus({ preventScroll: true });
      window.scrollTo(0, 0);
    }
  }
  function filter() {
    const query = normalized(input.value);
    const code = digits();
    const terms = query.split(" ");
    const results = query
      ? products.filter(
          (p) =>
            terms.every((t) => p.text.includes(t)) ||
            (/^\d{5,}$/.test(code) && p.codes.some((n) => n.startsWith(code))),
        )
      : examples.map((scd) => products.find((p) => p.scd === scd)).filter(Boolean);
    if (!results.length) {
      reset("No match in the December 2026 list. Try a generic name or an 11-digit package code.");
      return;
    }
    if (results.length === 1 && results[0].codes.includes(code)) {
      selectProduct(results[0].id, false);
      return;
    }
    reset(
      query
        ? count(results.length) +
            (results.length === 1 ? " match." : " matches.") +
            " Choose a strength to see the costs."
        : "Type a generic name, strength or package code above. Or try an example from the article.",
    );
    let shown = 0;
    function more() {
      const start = shown;
      for (const item of results.slice(start, start + 6)) {
        const p = database.products[item.id];
        const row = add(list, "button", "", "result");
        const name = add(row, "span");
        add(name, "strong", p.medication_name);
        add(name, "small", label(p));
        const price = add(row, "span");
        add(price, "strong", usd(+p.delivered));
        add(price, "small", quantityLabel(p) + " delivered");
        row.onclick = () => selectProduct(item.id, true);
        shown++;
      }
      if (start) list.children[start].focus();
      if (shown < results.length) {
        const next = add(
          list,
          "button",
          "More matches (" + count(results.length - shown) + " left)",
          "more",
        );
        next.onclick = () => {
          next.remove();
          more();
        };
      }
    }
    more();
  }
  async function open() {
    panel.hidden = false;
    if (!database) {
      reset("Loading the local price list…");
      try {
        loading ??= readData("catalog");
        const data = await loading;
        if (!database) {
          products = Object.entries(data.products)
            .map(([id, p]) => ({
              id,
              scd: p.scd,
              codes: Object.keys(p.codes),
              text: normalized([p.clinical, p.medication_name, p.scd].join(" ")),
              label: p.medication_name + " " + p.clinical,
            }))
            .sort((a, b) => a.label.localeCompare(b.label, "en", { numeric: true }));
          database = data;
        }
      } catch {
        loading = null;
        reset("The price list could not be opened. Use the complete DoseTrace.html download.");
        return;
      }
    }
    if (!panel.hidden) filter();
  }
  function close() {
    panel.hidden = true;
    input.value = "";
    input.blur();
  }
  input.addEventListener("focus", open);
  input.addEventListener("input", open);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === "ArrowDown") {
      e.preventDefault();
      if (selected) title.focus();
      else if (e.key === "Enter") list.firstElementChild?.click();
      else list.firstElementChild?.focus();
    }
  });
  list.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (e.key === "ArrowDown") e.target.nextElementSibling?.focus();
      else (e.target.previousElementSibling || input).focus();
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !panel.hidden) {
      e.preventDefault();
      close();
    }
  });
  byId("close").onclick = close;
  sizeButton.onclick = () => {
    ninety = !ninety;
    display();
  };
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

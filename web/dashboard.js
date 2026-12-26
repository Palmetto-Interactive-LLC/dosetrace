"use strict";
const byId = (id) => document.getElementById(id);
const count = (n) => n.toLocaleString("en-US");
const usd = (value) => value.toLocaleString("en-US", { style: "currency", currency: "USD" });
const desktop = matchMedia("(min-width: 681px)");

function chart(data, compact = false) {
  const { total, baseline, ontology } = data;
  const width = compact ? 400 : 1160;
  const left = compact ? 20 : 245;
  const length = compact ? 360 : 740;
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const height = compact ? 330 : 320;
  svg.setAttribute("viewBox", "0 0 " + width + " " + height);
  svg.setAttribute("width", width);
  svg.setAttribute("height", height);
  svg.setAttribute("role", "img");
  svg.setAttribute(
    "aria-label",
    "Medicare Part D matches out of " +
      total +
      " generic-offer names. Name matching " +
      baseline +
      ", RxNorm " +
      ontology +
      ".",
  );
  function add(type, attrs, content) {
    const el = document.createElementNS(svg.namespaceURI, type);
    Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v));
    if (content !== undefined) el.textContent = content;
    svg.append(el);
  }
  function label(x, y, value, size, fill = "#102e30", weight = 400, anchor = "start") {
    add(
      "text",
      {
        x,
        y,
        fill,
        "font-family": "Arial, Helvetica, sans-serif",
        "font-size": size,
        "font-weight": weight,
        "text-anchor": anchor,
      },
      value,
    );
  }
  add("rect", { width, height, fill: "#f8f7f0" });
  label(compact ? 20 : 36, 39, "Medicare Part D · 2024", compact ? 17 : 20, "#102e30", 700);
  label(
    compact ? 20 : 1124,
    compact ? 62 : 39,
    count(total) + " distinct Cost Plus generic names · Dec 2026",
    compact ? 13 : 16,
    "#485d5b",
    400,
    compact ? "start" : "end",
  );
  for (let i = 0; i <= 4; i++) {
    const x = left + (length * i) / 4;
    if (!compact) add("line", { x1: x, x2: x, y1: 92, y2: 268, stroke: "#c8d2cf" });
    label(
      x,
      compact ? 304 : 81,
      i * 25 + "%",
      14,
      "#526462",
      400,
      compact && i === 0 ? "start" : compact && i === 4 ? "end" : "middle",
    );
  }
  [
    ["Name only", baseline, "#526d83"],
    ["RxNorm", ontology, "#007663"],
  ].forEach(([name, n, color], i) => {
    const y = (compact ? 124 : 108) + i * (compact ? 104 : 94);
    label(compact ? 20 : 36, compact ? y - 28 : y + 23, name, compact ? 18 : 22, "#102e30", 700);
    label(
      compact ? 20 : 36,
      compact ? y - 9 : y + 48,
      count(n) + " matched",
      compact ? 14 : 16,
      "#526462",
    );
    const bar = { x: left, y, width: length, height: compact ? 38 : 54, rx: 5 };
    add("rect", { ...bar, fill: "#dce8df" });
    add("rect", { ...bar, width: (length * n) / total, fill: color });
    label(
      width - (compact ? 20 : 36),
      compact ? y - 12 : y + 39,
      ((100 * n) / total).toFixed(1) + "%",
      compact ? 28 : 36,
      color,
      700,
      "end",
    );
  });
  if (!compact)
    label(36, 298, "DoseTrace   /   Generic names matched to Medicare Part D", 15, "#526462");
  return svg;
}

function add(parent, tag, text = "", className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  parent.append(element);
  return element;
}
function share(node, ratio) {
  node.style.setProperty("--share", 100 * ratio + "%");
}
function bar(id, label, n, total, paired = false) {
  const item = add(byId(id), "div", "", "bar");
  add(item, "span", label);
  share(add(item, "span", "", "rail"), n / total);
  add(item, "strong", count(n));
  add(item, "b", ((n / total) * 100).toFixed(1) + "%");
  if (paired) item.setAttribute("aria-label", label + ", " + n + " of " + total + " offers");
}
function render(d) {
  const {
    total,
    baseline,
    ontology,
    recovered,
    quantity,
    base,
    dispensing,
    shipping,
    nadac,
    quarters,
    fees,
    sizes,
  } = d;
  if (
    ![total, baseline, ontology, recovered, d.statePairs, d.stateCount, ...fees, ...sizes].every(
      (n) => Number.isSafeInteger(n) && n >= 0,
    ) ||
    total === 0 ||
    baseline > total ||
    ontology > total ||
    recovered > ontology ||
    recovered > total - baseline ||
    ontology - recovered > baseline ||
    quantity !== 30 ||
    d.rx !== "403879" ||
    d.ndc !== "59651024130" ||
    ![base, dispensing, shipping, nadac].every((n) => Number.isFinite(n) && n >= 0) ||
    nadac === 0 ||
    quarters.length !== 4 ||
    !quarters.every(
      (r, i) => r.length === 4 && r[0] === i + 1 && r.every((n) => Number.isFinite(n) && n > 0),
    ) ||
    fees.length !== 4 ||
    sizes.length !== 4 ||
    !fees[0] ||
    !sizes[0]
  )
    throw new Error("The figures need a valid DoseTrace snapshot. Restore web/evidence.json.");
  const delivered = base + dispensing + shipping;
  const reference = nadac * quantity;
  for (const [key, value] of Object.entries({ base, dispensing, shipping, delivered, reference }))
    byId(key).textContent = usd(value);
  for (const [label, amount] of [
    ["Cost Plus before fees", base / quantity],
    ["Cost Plus with delivery", delivered / quantity],
    ["Pharmacy benchmark", nadac],
    ["Medicaid share, 2025", d.medicaid],
  ]) {
    add(byId("per-tablet"), "dt", label);
    add(byId("per-tablet"), "dd", amount === null ? "Unavailable" : usd(amount));
  }
  const max = Math.max(delivered, reference);
  share(byId("cash-strip"), delivered / max);
  share(byId("nadac-strip"), reference / max);
  byId("total").textContent = count(total);
  byId("new").textContent = count(recovered) + " names";
  byId("lost").textContent = count(baseline + recovered - ontology);
  const draw = () => byId("chart").replaceChildren(chart(d, !desktop.matches));
  draw();
  desktop.addEventListener("change", draw);
  byId("export").onclick = () => {
    const xml = new XMLSerializer().serializeToString(chart(d));
    const url = URL.createObjectURL(new Blob([xml], { type: "image/svg+xml;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "dosetrace-match-coverage.svg";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  };
  if (d.packages[0][0] !== "00093770456" || d.packages[1][0] !== "42385095330")
    throw new Error("Check the Massachusetts package codes.");
  byId("order-count").textContent = count(fees[3]) + " of " + count(fees[0]);
  byId("state-count").textContent = count(d.statePairs);
  byId("states-count").textContent = count(d.stateCount);
  byId("linked-count").textContent = count(ontology) + " of " + count(total);
  byId("name-count").textContent = count(baseline);
  byId("package-code").textContent = d.packages[0][0];
  const caption = document.querySelector("#quarters figcaption");
  const title = caption.textContent;
  caption.replaceChildren();
  add(caption, "span", title);
  const programs = ["State pays directly", "Through a health plan"];
  for (const program of programs) add(caption, "span", program, "key");
  const ceiling = Math.max(...quarters.flatMap((q) => q.slice(1, 3))) * 1.28;
  for (const [q, ffs, mco] of quarters) {
    const group = add(byId("quarter-bars"), "div", "", "quarter");
    const columns = add(group, "div", "", "columns");
    [ffs, mco].forEach((value, i) => {
      const column = add(columns, "div");
      share(column, value / ceiling);
      const text = add(column, "b", usd(value));
      text.setAttribute("aria-label", "Q" + q + " " + programs[i] + " " + usd(value));
    });
    add(group, "span", "Q" + q);
  }
  const [eligible, ...steps] = fees;
  byId("eligible").textContent = count(eligible);
  const labels = ["Medicine alone", "After the fee to fill it", "With standard shipping too"];
  steps.forEach((n, i) => bar("fee-bars", labels[i], n, eligible));
  const [paired, thirty, ninety, crossed] = sizes;
  byId("paired").textContent = count(paired);
  byId("crossed").textContent = count(crossed) + " offers";
  bar("duo", "30 count", thirty, paired, true);
  bar("duo", "90 count", ninety, paired, true);
  byId("status").hidden = true;
  document.querySelector("main").hidden = false;
}
async function readData(name) {
  const data = byId("offline-" + name);
  if (data) return JSON.parse(data.textContent);
  const response = await fetch(name + ".json", { cache: "no-store" });
  if (!response.ok) throw new Error("Missing " + name + ".json. Restore the data and reload.");
  return response.json();
}
readData("evidence")
  .then(render)
  .catch((error) => {
    byId("status").textContent =
      location.protocol === "file:"
        ? "Run make serve in the project folder and open http://127.0.0.1:18629/."
        : error.message;
  });

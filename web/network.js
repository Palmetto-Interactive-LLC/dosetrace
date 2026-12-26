"use strict";

async function renderNetwork() {
  const root = document.getElementById("network");
  if (!root) return;

  // The snapshot's top-level drug describes a different, cash-price comparison.
  const suppliers = [
    ["Teva", "00093770456"],
    ["Laurus", "42385095330"],
  ];
  const ingredients = [
    ["Emtricitabine", "200 mg"],
    ["Tenofovir DF", "300 mg"],
  ];
  const payments = ["State paid", "Via health plan"];
  const money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
  renderNetwork.observer?.disconnect();
  let year, rates;
  try {
    const evidence = await readData("evidence");
    year = evidence.year;
    rates = suppliers.map(([, code]) => {
      const row = evidence.packages.find(([ndc]) => ndc === code);
      if (!row || ![row[1], row[2]].every((n) => Number.isFinite(n) && n > 0))
        throw new Error("Missing Massachusetts rates");
      return [money.format(row[1]), money.format(row[2])];
    });
  } catch {
    root.textContent = "The Massachusetts Medicaid payment data could not be loaded.";
    return;
  }

  const heading = document.createElement("h2");
  heading.textContent = "Same tablet, different payments";
  const caption = document.createElement("p");
  caption.textContent =
    "Massachusetts Medicaid, " +
    year +
    ". Average payment per tablet, including fees and before rebates.";

  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("role", "img");
  svg.setAttribute(
    "aria-label",
    [
      "Teva and Laurus supply the same HIV tablet in bottles of 30.",
      "Each tablet contains 200 mg of emtricitabine and 300 mg of tenofovir disoproxil fumarate.",
      ...suppliers.map(
        ([name], i) =>
          name +
          " averaged " +
          rates[i][0] +
          " when the state paid directly and " +
          rates[i][1] +
          " through a health plan.",
      ),
    ].join(" "),
  );
  root.replaceChildren(heading, caption, svg);

  const cream = "#f8f7f0",
    teal = "#0c3031",
    soft = "#c1d9d2";
  const mint = "#9ff1c8",
    gold = "#ffcd81";
  const serif = "Newsreader, Georgia, serif";
  function draw(width) {
    if (!width) return;
    const compact = width < 690;
    const w = compact ? Math.max(300, Math.min(width, 440)) : Math.max(780, width);
    const h = compact ? 562 : 378;
    const cx = w / 2,
      cy = compact ? 156 : 208;
    const radius = compact ? 68 : Math.min(101, w * 0.102);
    svg.setAttribute("viewBox", "0 0 " + w + " " + h);
    svg.setAttribute("width", w);
    svg.setAttribute("height", h);
    svg.replaceChildren();

    function mark(tag, attrs, value) {
      const el = document.createElementNS(svg.namespaceURI, tag);
      for (const [key, attr] of Object.entries(attrs)) el.setAttribute(key, attr);
      if (value !== undefined) el.textContent = value;
      svg.append(el);
    }
    function text(x, y, value, size, color = cream, weight = 500, face = "Public, sans-serif") {
      mark(
        "text",
        {
          x,
          y,
          "text-anchor": "middle",
          fill: color,
          "font-family": face,
          "font-size": size,
          "font-weight": weight,
          "letter-spacing": size >= 24 ? "-0.035em" : 0,
        },
        value,
      );
    }
    function circle(x, y, r, fill, stroke = "none", line = 1) {
      mark("circle", { cx: x, cy: y, r, fill, stroke, "stroke-width": line });
    }
    function edge(d, color) {
      mark("path", { d, fill: "none", stroke: color, "stroke-width": 1.6, opacity: 0.66 });
    }
    function point(x, y, color) {
      circle(x, y, compact ? 8 : 10, teal, color);
      circle(x, y, compact ? 4.5 : 6, color);
    }

    // Mirror the suppliers around the shared tablet. On phones, fan both rates below each bottle.
    for (const [i, [supplier]] of suppliers.entries()) {
      const side = i ? 1 : -1;
      const ix = cx + side * w * (compact ? 0.25 : 0.155);
      const iy = compact ? 62 : 66;
      const sx = cx + side * w * (compact ? 0.25 : 0.2);
      const sy = compact ? 284 : 222;
      edge(`M${ix} ${iy} L${cx} ${cy} L${sx} ${sy}`, soft);
      point(ix, iy, soft);
      text(ix, 21, ingredients[i][0], compact ? 16 : 21, cream, 600);
      text(ix, 43, ingredients[i][1], compact ? 14 : 17, soft);

      const x = cx + side * (cx - (compact ? 19 : 158));
      const tx = compact ? sx - side * 5 : cx + side * (cx - 69);
      for (const [j, label] of payments.entries()) {
        const color = j ? gold : mint;
        const y = compact ? 425 + j * 94 : 123 + j * 198;
        if (compact) {
          const bend = x + side * (j ? 16 : -4);
          edge(
            `M${sx} ${sy} C${bend} ${sy} ${bend} ${sy + 42} ${bend} ${sy + 74}
                Q${bend} ${y - 32} ${x} ${y}`,
            color,
          );
        } else {
          edge(`M${sx} ${sy} Q${x} ${sy + (j ? 30 : -30)} ${x} ${y}`, color);
        }
        point(x, y, color);
        text(tx, y - 14, label, compact ? 14 : 16, soft);
        text(tx, y + 28, rates[i][j], compact ? 33 : 42, color, 600);
      }

      const scale = compact ? 0.8 : 1;
      circle(sx, sy, 34 * scale, "#204847", cream, 1.5);
      mark("path", {
        transform: `translate(${sx} ${sy}) scale(${scale})`,
        d: "M-10 -17H10V-11H-10Z M-7 -11V-8L-12 -3V14Q-12 17 -9 17H9Q12 17 12 14V-3L7 -8V-11 M-12 1H12 M-12 11H12",
        stroke: cream,
        "stroke-width": 2,
        "stroke-linejoin": "round",
        fill: "none",
      });
      text(
        sx,
        sy + (compact ? 61 : 78),
        supplier,
        compact ? 30 : Math.min(39, w / 23),
        cream,
        520,
        serif,
      );
      text(sx, sy + (compact ? 82 : 103), "30 tablets", compact ? 14 : 16, soft);
    }

    circle(cx, cy, radius + 8, teal, mint);
    circle(cx, cy, radius, mint);
    const transform = `translate(${cx} ${cy - radius * 0.24}) scale(${radius / 100}) rotate(-32)`;
    mark("rect", { transform, x: -44, y: -18, width: 88, height: 46, rx: 23, fill: teal });
    mark("rect", {
      transform,
      x: -42,
      y: -25,
      width: 84,
      height: 42,
      rx: 21,
      fill: cream,
      stroke: teal,
      "stroke-width": 4,
    });
    mark("path", { transform, d: "M0 -25V17", stroke: teal, "stroke-width": 4 });
    text(cx, cy + radius * 0.49, "HIV tablet", radius * 0.35, teal, 570, serif);
  }

  let lastWidth = root.getBoundingClientRect().width;
  draw(lastWidth);
  renderNetwork.observer = new ResizeObserver(([entry]) => {
    const { width } = entry.contentRect;
    if (width !== lastWidth) draw(width);
    lastWidth = width;
  });
  renderNetwork.observer.observe(root);
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", renderNetwork, { once: true });
} else {
  renderNetwork();
}

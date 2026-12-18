"""Interactive sales dashboard for the Online Retail II extract.

Filters recompute revenue, invoices, and the basket in the browser.
The comparison chart keeps both markets visible so the UK-volume claim can be tested.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "retail_dashboard.html"


def build(cohort_path: Path | None = None, dest: Path = OUT) -> Path:
    """Embed the invoice cohort and write one HTML file."""
    frame = pd.read_csv(cohort_path or ROOT / "outputs" / "analysis_cohort.csv")
    findings = json.loads((ROOT / "outputs" / "findings.json").read_text(encoding="utf-8"))
    rows = [
        {
            "c": country,
            "f": focus,
            "m": market,
            "mo": month,
            "r": round(float(revenue), 2),
            "rm": round(float(merch), 2),
            "n": int(lines),
            "k": recorded,
        }
        for country, focus, market, month, revenue, merch, lines, recorded in zip(
            frame["Country"],
            frame["country_focus"],
            frame["market"],
            frame["month_label"],
            frame["revenue"],
            frame["revenue_merch"],
            frame["lines"],
            frame["customer_recorded"],
        )
    ]
    payload = {
        "rows": rows,
        "months": sorted(frame["month_label"].unique()),
        "countries": sorted(frame["Country"].unique()),
        "products": findings["top_products"],
        "sensitivity": findings["sensitivity"],
        "unit_leader": findings["unit_leader"],
        "naive": findings["naive_revenue_leaders"][:4],
    }
    html = TEMPLATE.replace("/*__DATA__*/", json.dumps(payload, separators=(",", ":")))
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    return dest


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Online Retail II · basket value is not the line count</title>
<style>
  :root { --ink:#14323c; --muted:#5c6f76; --line:#d7e0e4; --paper:#f4f7f8; --card:#fff; --navy:#0b2430; --teal:#0f766e; --rose:#e11d48; --amber:#d97706; --violet:#7c3aed; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--paper); color:var(--ink); font-family:"Segoe UI", Calibri, sans-serif; }
  header { background:var(--navy); color:#fff; padding:22px 32px 18px; }
  header h1 { margin:0 0 6px; font-size:22px; font-weight:650; }
  header p { margin:0; color:#d6eef2; font-size:14px; max-width:980px; }
  .wrap { padding:18px 28px 40px; max-width:1240px; margin:0 auto; }
  .filters, .kpis, .grid, .story { display:grid; gap:12px; }
  .filters { grid-template-columns:repeat(4,1fr); margin-bottom:12px; }
  label { display:block; font-size:12px; color:var(--muted); margin-bottom:4px; }
  select { width:100%; background:#fff; border:1px solid var(--line); border-radius:8px; padding:8px 10px; font:inherit; color:var(--ink); }
  .kpis { grid-template-columns:repeat(4,1fr); margin-bottom:12px; }
  .card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; }
  .kpi b { display:block; font-size:26px; margin-top:4px; }
  .kpi span, .note { color:var(--muted); font-size:12px; }
  .insight { border-left:4px solid var(--amber); margin-bottom:12px; }
  .grid { grid-template-columns:1.15fr 0.85fr; }
  .chart h2 { margin:0 0 8px; font-size:15px; }
  .row { display:grid; grid-template-columns:214px 1fr 78px; gap:8px; align-items:center; margin:5px 0; font-size:13px; }
  .track { background:#e7eef0; border-radius:6px; height:14px; overflow:hidden; }
  .bar { height:14px; border-radius:6px; }
  .story { grid-template-columns:repeat(5,1fr); margin-top:12px; }
  button.step { text-align:left; background:#fff; border:1px solid var(--line); border-radius:10px; padding:10px 12px; font:inherit; cursor:pointer; color:var(--ink); }
  button.step.on { border-color:var(--teal); box-shadow:inset 0 0 0 1px var(--teal); }
  button.step small { display:block; color:var(--muted); }
  table { width:100%; border-collapse:collapse; font-size:13px; margin-top:6px; }
  th, td { text-align:left; padding:4px 6px; border-bottom:1px solid var(--line); }
  td.num, th.num { text-align:right; }
  footer { color:var(--muted); font-size:12px; margin-top:14px; }
  @media (max-width:980px) { .filters,.kpis,.grid,.story { grid-template-columns:1fr 1fr; } }
</style>
</head>
<body>
<header>
  <h1>Online Retail II: the UK has the lines. Overseas invoices have the basket.</h1>
  <p>Jaya Satya Aneesh Varma Sakhineti · Student ID 20371830 · Audience: commercial director · supplied Online Retail II extract, 1 December 2009 to 9 December 2010 · a basket is sales revenue divided by invoices</p>
</header>
<div class="wrap">
  <div class="filters">
    <div><label for="f-market">Market</label><select id="f-market"></select></div>
    <div><label for="f-country">Country</label><select id="f-country"></select></div>
    <div><label for="f-month">Month</label><select id="f-month"></select></div>
    <div><label for="f-customer">Customer ID</label><select id="f-customer"></select></div>
  </div>
  <div class="kpis" id="kpis"></div>
  <div class="card insight" id="insight"></div>
  <div class="grid">
    <section class="card chart"><h2>Revenue per invoice by country</h2><div id="c-country"></div><p class="note">Teal is the United Kingdom. Rose is an overseas market. Countries are the ten largest by revenue, with the rest grouped as Other markets.</p></section>
    <section class="card chart"><h2>UK lines against UK revenue</h2><div id="c-share"></div><p class="note" id="n-share"></p></section>
    <section class="card chart"><h2>Sales revenue by month</h2><div id="c-month"></div><p class="note">December 2010 runs only to 9 December. It is not a full month and it is not a collapse.</p></section>
    <section class="card chart">
      <h2>Merchandise revenue, not postage or manual adjustments</h2>
      <table id="c-product"></table>
      <p class="note" id="n-product"></p>
    </section>
  </div>
  <div class="card" id="sensitivity" style="margin-top:12px"></div>
  <div class="story" id="story"></div>
  <footer id="foot"></footer>
</div>
<script>
const DATA = /*__DATA__*/;
const money = (n) => "£" + n.toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const pct = (n) => (100 * n).toFixed(2) + "%";
function options(select, values, allLabel) {
  select.innerHTML = `<option value="All">${allLabel}</option>` + values.map(v => `<option value="${v}">${v}</option>`).join("");
}
options(document.getElementById("f-market"), ["United Kingdom", "Overseas"], "All markets");
options(document.getElementById("f-country"), DATA.countries, "All countries");
options(document.getElementById("f-month"), DATA.months, "All months");
options(document.getElementById("f-customer"), ["Recorded", "Missing"], "All customer IDs");
function selected() {
  return {
    market: document.getElementById("f-market").value,
    country: document.getElementById("f-country").value,
    month: document.getElementById("f-month").value,
    customer: document.getElementById("f-customer").value,
  };
}
function match(row, filters, ignoreMarket) {
  if (!ignoreMarket && filters.market !== "All" && row.m !== filters.market) return false;
  if (filters.country !== "All" && row.c !== filters.country) return false;
  if (filters.month !== "All" && row.mo !== filters.month) return false;
  if (filters.customer !== "All" && row.k !== filters.customer) return false;
  return true;
}
function summarise(rows) {
  let revenue = 0, lines = 0, invoices = 0;
  rows.forEach(row => { revenue += row.r; lines += row.n; invoices += 1; });
  return { revenue, lines, invoices, basket: invoices ? revenue / invoices : 0 };
}
function bars(target, items, colourOf, valueOf, labelOf) {
  const max = Math.max(...items.map(valueOf), 1);
  target.innerHTML = items.map(item => {
    const value = valueOf(item);
    const width = Math.max(2, 100 * value / max);
    return `<div class="row"><span>${labelOf(item)}</span><div class="track"><div class="bar" style="width:${width}%;background:${colourOf(item)}"></div></div><b>${money(value)}</b></div>`;
  }).join("");
}
function render() {
  const filters = selected();
  const rows = DATA.rows.filter(row => match(row, filters, false));
  const both = DATA.rows.filter(row => match(row, filters, true));
  const view = summarise(rows);
  const ukRows = both.filter(row => row.m === "United Kingdom");
  const osRows = both.filter(row => row.m === "Overseas");
  const uk = summarise(ukRows);
  const os = summarise(osRows);
  const all = summarise(both);
  document.getElementById("kpis").innerHTML = [
    ["Sales revenue", money(view.revenue)],
    ["Invoices", view.invoices.toLocaleString("en-GB")],
    ["Revenue per invoice", money(view.basket)],
    ["Sales lines", view.lines.toLocaleString("en-GB")],
  ].map(([label, value]) => `<div class="card kpi"><span>${label}</span><b>${value}</b></div>`).join("");
  const ukLine = all.lines ? uk.lines / all.lines : 0;
  const ukRev = all.revenue ? uk.revenue / all.revenue : 0;
  document.getElementById("insight").innerHTML = `<strong>Read the basket, not the line count.</strong> In this filtered comparison the United Kingdom is ${pct(ukLine)} of lines and ${pct(ukRev)} of revenue. The UK basket is ${money(uk.basket)} across ${uk.invoices.toLocaleString("en-GB")} invoices. The overseas basket is ${money(os.basket)} across ${os.invoices.toLocaleString("en-GB")} invoices.`;
  const byCountry = new Map();
  rows.forEach(row => {
    const key = row.f;
    const item = byCountry.get(key) || { name: key, revenue: 0, invoices: 0 };
    item.revenue += row.r;
    item.invoices += 1;
    byCountry.set(key, item);
  });
  const countryItems = [...byCountry.values()].map(item => ({ ...item, basket: item.revenue / item.invoices })).sort((a, b) => b.basket - a.basket);
  bars(
    document.getElementById("c-country"),
    countryItems,
    item => item.name === "United Kingdom" ? "#0F766E" : "#E11D48",
    item => item.basket,
    item => `${item.name} (${item.invoices.toLocaleString("en-GB")})`,
  );
  bars(
    document.getElementById("c-share"),
    [
      { name: "UK share of lines", value: ukLine * (all.revenue || 1), display: ukLine },
      { name: "UK share of revenue", value: ukRev * (all.revenue || 1), display: ukRev },
    ],
    item => item.name.startsWith("UK share of lines") ? "#0F766E" : "#E11D48",
    item => item.display,
    item => item.name,
  );
  document.querySelector("#c-share").querySelectorAll("b").forEach((node, index) => {
    node.textContent = pct([ukLine, ukRev][index] || 0);
  });
  document.getElementById("n-share").textContent = ukLine > ukRev
    ? "The UK share of lines is higher than the UK share of revenue. Volume is not value."
    : "In this cut the UK revenue share is at least the UK line share.";
  const byMonth = new Map();
  rows.forEach(row => byMonth.set(row.mo, (byMonth.get(row.mo) || 0) + row.r));
  const monthItems = DATA.months.filter(month => byMonth.has(month)).map(month => ({ name: month, revenue: byMonth.get(month) }));
  bars(document.getElementById("c-month"), monthItems, () => "#D97706", item => item.revenue, item => item.name);
  const productRows = DATA.products.slice(0, 6).map(item => `<tr><td>${item.description_clean}</td><td class="num">${money(item.revenue)}</td><td class="num">${item.units.toLocaleString("en-GB")}</td><td class="num">${item.unit_rank}</td></tr>`).join("");
  document.getElementById("c-product").innerHTML = `<tr><th>Merchandise</th><th class="num">Revenue</th><th class="num">Units</th><th class="num">Unit rank</th></tr>${productRows}`;
  const leader = DATA.unit_leader;
  const naive = DATA.naive[0];
  document.getElementById("n-product").textContent = `${leader.description} leads units (${leader.units.toLocaleString("en-GB")}) and is revenue rank ${leader.revenue_rank}. A sort that still includes adjustments puts ${naive.description_clean} first, at ${money(naive.revenue)}. That is not a product to reorder.`;
  const lines = DATA.sensitivity.map(item => `<tr><td>${item.name}</td><td class="num">${money(item.uk_basket)}</td><td class="num">${money(item.overseas_basket)}</td><td>${item.overseas_still_higher ? "Overseas stays higher" : "Comparison reverses"}</td></tr>`).join("");
  document.getElementById("sensitivity").innerHTML = `<h2 style="margin:0 0 6px;font-size:15px">Sensitivity: three cleaning changes</h2><table><tr><th>Check</th><th class="num">UK basket</th><th class="num">Overseas basket</th><th>Result</th></tr>${lines}</table><p class="note">The quantity fence is 28.5 units. Lines above it are about 5% of sales lines and about a third of sales revenue. They are wholesale orders, so the primary cohort keeps them.</p>`;
  document.getElementById("foot").textContent = `${view.invoices.toLocaleString("en-GB")} invoices in this view. Rates are per invoice in the sales cohort, not per customer and not a margin. December 2010 is nine days. The published UCI series also contains a second year, which is not in this file.`;
}
const steps = [
  { title: "1 · Overview", text: "Every market", filters: {} },
  { title: "2 · Overseas", text: "Fewer invoices, larger baskets", filters: { market: "Overseas" } },
  { title: "3 · The UK claim", text: "UK invoices only", filters: { market: "United Kingdom" } },
  { title: "4 · No customer ID", text: "Lines that cannot be retained", filters: { customer: "Missing" } },
  { title: "5 · November", text: "The peak month", filters: { month: "2010-11" } },
];
const story = document.getElementById("story");
story.innerHTML = steps.map((step, index) => `<button class="step" data-i="${index}"><b>${step.title}</b><small>${step.text}</small></button>`).join("");
function apply(filters) {
  document.getElementById("f-market").value = filters.market || "All";
  document.getElementById("f-country").value = filters.country || "All";
  document.getElementById("f-month").value = filters.month || "All";
  document.getElementById("f-customer").value = filters.customer || "All";
  render();
}
story.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  [...story.children].forEach(node => node.classList.remove("on"));
  button.classList.add("on");
  apply(steps[Number(button.dataset.i)].filters);
});
["f-market", "f-country", "f-month", "f-customer"].forEach(id => document.getElementById(id).addEventListener("change", render));
const params = new URLSearchParams(location.search);
const start = {
  market: params.get("market") || "All",
  country: params.get("country") || "All",
  month: params.get("month") || "All",
  customer: params.get("customer") || "All",
};
apply(start);
const matchIndex = steps.findIndex(step => {
  const filters = step.filters;
  return (filters.market || "All") === start.market && (filters.country || "All") === start.country && (filters.month || "All") === start.month && (filters.customer || "All") === start.customer;
});
story.children[matchIndex >= 0 ? matchIndex : 0].classList.add("on");
</script>
</body>
</html>
"""


if __name__ == "__main__":
    print(build())

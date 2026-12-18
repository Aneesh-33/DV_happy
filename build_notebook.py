"""Build and execute the DAS7000 notebook for the retail extract.

The notebook is self-contained. The first code cell only defines functions,
so it has no printed output. Results start at the audit cell.
"""

from __future__ import annotations

from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "st20371830_DAS7000_PORT.ipynb"


def strip_module(path: Path) -> str:
    """Inline a module, with the working folder as the notebook folder."""
    text = path.read_text(encoding="utf-8")
    text = text.replace("ROOT = Path(__file__).resolve().parents[1]", "ROOT = Path.cwd()")
    marker = '\nif __name__ == "__main__":'
    if marker in text:
        text = text[: text.index(marker)].rstrip() + "\n"
    return text


def build() -> nbformat.NotebookNode:
    analysis = strip_module(ROOT / "src" / "analysis.py")
    dashboard = strip_module(ROOT / "src" / "dashboard.py")
    cells = [
        new_markdown_cell(
            """# DAS7000 PORT1 · Online Retail II

**Dataset file:** `data/online_retail_II.csv`

**Student:** Jaya Satya Aneesh Varma Sakhineti · **Student ID:** 20371830

**Audience:** commercial director of a UK gift retailer.

**Question.** Management believes the United Kingdom drives the business because UK lines are almost the whole file. A second belief is that the products with the most units are the products to reorder. This notebook tests both beliefs on the supplied extract, which runs from 1 December 2009 to 9 December 2010.

**Decision metric.** Sales revenue is quantity times price. The basket is sales revenue divided by the number of invoices. Line share and revenue share are reported beside it.

The first code cell defines the audit, the cohort rules, and the checks. It does not print. The audit cell is the first cell with results. Run the notebook from this folder, with the CSV in `data/`.
"""
        ),
        new_code_cell(analysis),
        new_markdown_cell(
            """## 1. Audit the file before anything is dropped

Customer ID, cancellations, zero prices, and exact duplicate lines are large enough to change a revenue total. They are counted here on the raw file.
"""
        ),
        new_code_cell(
            """# Load the supplied extract and print the audit. Nothing has been dropped yet.
raw = load_raw()
audited = audit(raw)
for key, value in audited.items():
    if key != "columns":
        print(f"{key}: {value}")
"""
        ),
        new_markdown_cell(
            """## 2. Decision log

Cancellations and non-positive prices leave the sales cohort. Exact duplicate lines are dropped so the same units are not counted twice. Missing customer IDs stay, because the sale happened. Postage, fees, and Manual stay in the sales total and are removed only from the reorder list. Lines above the quantity fence stay: they are wholesale baskets.
"""
        ),
        new_code_cell(
            """# Apply the three cohort rules and print what each one removed, and why.
sales, decisions = prepare(raw)
for item in decisions:
    print(f"{item['rule']}: removed {item['rows_removed']:,} of {item['rows_before']:,} rows.")
    print(f"  Why: {item['why']}")
print(f"Sales lines kept: {len(sales):,}")
print(f"Sales revenue kept: {money(sales['line_value'].sum())}")
"""
        ),
        new_markdown_cell(
            """## 3. The UK has the lines. Overseas invoices have the basket.

The chart ranks countries by revenue per invoice. Teal would be a volume story. The rose bars are the overseas baskets.
"""
        ),
        new_code_cell(
            """# Write the findings, then show the country basket and the two shares.
from IPython.display import Image, display
findings = save_outputs(raw)
gap = findings["sales"]
print(f"Invoices {gap['invoices']:,}   revenue {money(gap['revenue'])}")
print(f"UK lines {100 * gap['uk_line_share']:.2f}%   UK revenue {100 * gap['uk_revenue_share']:.2f}%")
print(f"UK basket {money(gap['uk_basket'])} on {gap['uk_invoices']:,} invoices")
print(f"Overseas basket {money(gap['overseas_basket'])} on {gap['overseas_invoices']:,} invoices")
print(f"Gap £{gap['overseas_basket'] - gap['uk_basket']:,.2f}")
display(Image(filename=str(FIGURES / "basket_by_country.png")))
"""
        ),
        new_markdown_cell(
            """## 4. Units are not the reorder list

Manual and DOTCOM POSTAGE lead a naive revenue sort. They are not products. The merchandise list is the reorder list.
"""
        ),
        new_code_cell(
            """# Merchandise leaders, the unit leader, and the naive sort that still includes adjustments.
leader = findings["unit_leader"]
print(f"Unit leader: {leader['description']}  units {leader['units']:,}  revenue {money(leader['revenue'])}  revenue rank {leader['revenue_rank']}")
print("Merchandise by revenue:")
for item in findings["top_products"][:6]:
    print(f"  {item['description_clean']}: {money(item['revenue'])}  units {int(item['units']):,}  unit rank {item['unit_rank']}")
print("Naive revenue sort, adjustments included:")
for item in findings["naive_revenue_leaders"][:4]:
    print(f"  {item['description_clean']}: {money(item['revenue'])}")
print(
    f"Non-merchandise lines {findings['non_merchandise_lines']:,}  "
    f"revenue {money(findings['non_merchandise_revenue'])}  "
    f"share {100 * findings['non_merchandise_share']:.2f}%"
)
display(Image(filename=str(FIGURES / "product_revenue.png")))
"""
        ),
        new_markdown_cell(
            """## 5. The year, and the customers who cannot be seen

December 2010 is nine days because the file ends on 9 December. It is drawn, and it is not read as a full month. Missing customer IDs stay in the revenue, and they are reported as a retention gap.
"""
        ),
        new_code_cell(
            """# Month revenue, then the identified-customer concentration.
print(f"Peak month {findings['peak_month']}  {money(findings['peak_revenue'])}")
print(f"Trough month {findings['trough_month']}  {money(findings['trough_revenue'])}")
print(f"December 2010, nine days only: {money(findings['december_2010_revenue'])}")
display(Image(filename=str(FIGURES / "revenue_by_month.png")))
customers = findings["customers"]
print(f"Identified customers {customers['identified_customers']:,}")
print(f"Top 1% ({customers['top_1pct_customers']} customers) hold {100 * customers['top_1pct_share_of_identified']:.2f}% of identified revenue")
print(f"Top 10 hold {100 * customers['top_10_share_of_identified']:.2f}% of identified revenue and {100 * customers['top_10_share_of_sales']:.2f}% of sales revenue")
print(f"Missing customer ID: {100 * customers['missing_line_share']:.2f}% of sales lines, {100 * customers['missing_revenue_share']:.2f}% of sales revenue, {money(customers['missing_revenue'])}")
"""
        ),
        new_markdown_cell(
            """## 6. Sensitivity and the executive challenge

Each check moves the pounds. The question is whether the overseas basket is still higher. The claim under test is that the UK drives the business because it has the lines.
"""
        ),
        new_code_cell(
            """# Print the three checks and the claim they are testing.
for item in findings["sensitivity"]:
    direction = "overseas stays higher" if item["overseas_still_higher"] else "COMPARISON REVERSES"
    print(f"{item['name']}: UK {money(item['uk_basket'])}  overseas {money(item['overseas_basket'])}  {direction}")
    print(f"  {item['note']}")
link = findings["association"]
print(f"Median invoice {money(link['median_basket'])}. Chi-square {link['chi2']} on {link['dof']} degree of freedom.")
print("The decision is the basket gap in pounds, not the test statistic.")
print(findings["challenge"]["claim"])
print(findings["challenge"]["verdict"])
"""
        ),
        new_markdown_cell(
            """## 7. Interactive dashboard

The HTML dashboard recomputes revenue, invoices, and the basket when the market, country, month, or customer-ID filter changes. The comparison sentence keeps both markets in view, so the UK-volume claim can be tested rather than filtered away. Open `outputs/retail_dashboard.html`.
"""
        ),
        new_code_cell(dashboard + "\n# Write the one-file dashboard next to the findings.\nbuild()\n"),
    ]
    notebook = new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "pygments_lexer": "ipython3"},
        },
    )
    return notebook


def main() -> None:
    notebook = build()
    client = NotebookClient(
        notebook,
        timeout=900,
        kernel_name="python3",
        cwd=str(ROOT),
    )
    executed = client.execute()
    NOTEBOOK.write_text(nbformat.writes(executed), encoding="utf-8")
    errors = 0
    outputs = 0
    for cell in executed.cells:
        for output in cell.get("outputs", []):
            outputs += 1
            if output.get("output_type") == "error":
                errors += 1
                print("ERROR", output.get("ename"), output.get("evalue"))
    print("WROTE", NOTEBOOK, NOTEBOOK.stat().st_size, "outputs", outputs, "errors", errors)


if __name__ == "__main__":
    main()

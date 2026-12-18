"""Justified PDF report for the Online Retail II portfolio.

The marked body is Section A and Section B. The title page, contents, and
references are outside that count. The build stops if the body exceeds 1,600 words.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "outputs" / "report.html"
PDF = ROOT / "st20371830_DAS7000_PORT.pdf"
TOKEN = re.compile(r"[A-Za-z0-9]+(?:[.'’-][A-Za-z0-9]+)?")

SECTION_A = """
This review is for the commercial director of a UK non-store gift retailer. The decision is where buying effort and account effort should sit next. Management believes the United Kingdom drives the business, because UK lines are almost the whole file. A second belief is quieter and just as expensive: the products that sell the most units are the products to reorder. Both beliefs follow a count. The file can support a value comparison, and the value comparison changes the action.

The supplied file is Online Retail II (Chen, 2012). The UCI Machine Learning Repository (2019) describes a UK retailer of all-occasion gifts, many of them wholesale buyers, and a series from 1 December 2009 to 9 December 2011. An invoice code beginning with C is a cancellation. This extract is the first year only: 525,461 lines, 28,816 invoices, 4,632 stock codes and 40 countries, from 1 December 2009 to 9 December 2010. Chen, Sain and Guo (2012) studied 2011 for the same kind of retailer and treated the buyers as largely organisational. Their counts are not reused. That reading is why a large quantity stays in as a wholesale basket.

The cleaning changes the money. Customer ID is missing on 107,927 lines, 20.54% of the raw file. Description is missing on 2,928 lines, 0.56%. There are 6,865 exact duplicate lines. Invoices starting with C account for 10,206 lines, and 12,326 lines have a negative quantity. The cancellation hold-out is 12,327 lines and -£629,855.37. Zero prices appear on 3,687 lines and negative prices on 3. Every invoice date parsed.

Three rules define the sales cohort (Wickham, 2014). Cancellations leave because they reverse a sale, and they remain in the audit. Zero and negative prices then remove a further 1,569 lines. Exact duplicate lines are dropped, 6,835 of them, so the same units are not added twice. Missing customer IDs are kept (Little and Rubin, 2019), because dropping them would hide £1,473,528.92. Postage, fees and Manual stay in the sales total and leave only the reorder list. The quantity fence is 28.5 units (Tukey, 1977). The 27,089 lines above it are 5.37% of sales lines and 33.93% of sales revenue. They stay, because they are wholesale orders.

The sales cohort is 504,730 lines and 20,951 invoices. Sales revenue is £10,271,762.66.

The United Kingdom is 466,602 of those lines, 92.45%, and 19,290 invoices. UK revenue is £8,812,311.83, which is 85.79% of the sales cohort. The UK basket, revenue divided by invoices, is £456.83. Overseas invoices number 1,661 and the overseas basket is £878.66. The gap is £421.83. Table 1 puts the same comparison on the markets that can carry an account plan. The Netherlands is 135 invoices at £1,991.00. EIRE is 348 invoices at £1,094.57. Germany is 347 invoices at £582.21, and France is 241 invoices at £610.39. Denmark prints a basket of £1,957.96 from only 26 invoices, so it is a watch-list, not a programme. The UK claim explains the line count. It does not explain the value of an invoice.

The product list repeats the same mistake. On merchandise, the regency three-tier cakestand leads revenue at £169,912.76 from 13,685 units, and ranks 55th by units. The white hanging-heart T-light holder leads units, at 58,691, and is second by merchandise revenue at £160,345.63. A sort that still contains adjustments puts Manual first, at £262,589.86, then DOTCOM POSTAGE at £116,408.71. Neither can be reordered. Non-merchandise is 2,088 lines and £449,565.09, 4.38% of sales revenue.

November 2010 is the highest full month, at £1,464,293.14. February 2010 is the lowest full month, at £551,504.73. December 2010 is £437,631.02, and the file ends on 9 December, so that bar is nine days. It is not a failed Christmas. The seasonal action is the autumn build, which is already visible in September and peaks in November.

Customer ID is missing on 20.57% of sales lines and on 14.35% of sales revenue. Those invoices cannot enter a retention programme. Among the 4,312 customers who do have an ID, the highest-spending 43, about 1% of them, account for 28.58% of identified revenue. The top 10 account for 16.50% of identified revenue and for 14.13% of all sales revenue. The named account list is concentrated, and a large slice of revenue has no name attached.

The median invoice is £300.24. Splitting invoices by market and by whether they sit above that median gives a chi-square of 230.9 on 1 degree of freedom (Pearson, 1900). The decision is the £421.83 basket gap, not the test (Gelman and Stern, 2006; Wasserstein and Lazar, 2016).

Three alternative rules were run, and each one reports the two baskets. Putting the exact duplicate lines back raises revenue to £10,305,892.02. The baskets become £458.57 in the UK and £879.07 overseas. Removing every line above 28.5 units cuts revenue to £6,786,595.47. The baskets fall to £332.37 and £508.64, and the overseas basket remains higher. Removing postage, fees and Manual leaves merchandise revenue of £9,822,197.57, a UK basket of £443.60 and an overseas basket of £878.03. The level moves in every check. The comparison does not reverse, so the market to add is unchanged.

The actions follow those comparisons. Keep the UK operation, because that is where the revenue volume sits, and add an overseas wholesale desk for EIRE, the Netherlands, Germany and France, judged on basket and repeat invoices. Rebuild the reorder list from merchandise revenue, cakestand then heart holder, and exclude Manual and postage. Read the quantity fence as a wholesale signal. Repair missing customer IDs before any loyalty scheme. Buy into the September-to-November rise, and do not treat the nine days of December 2010 as a demand shock.
"""

SECTION_B = """
The Python notebook (McKinney, 2010; Hunter, 2007) is where the cohort is decided. It keeps the raw extract, writes down each rule with the rows removed, and recomputes both baskets under three alternative rules. The dashboard then lets the director change market, country, month, and whether a customer ID is present, and the tiles are recalculated for the invoices still in view. The comparison sentence stays on both markets, so the UK-volume claim can be tested beside the UK-only tiles. A chart that hid the dropped cancellations, or the other market, could not be challenged.

Tableau tells the same cohort as a Monday story. The workbook is an extract at invoice grain, which is the grain of a basket. The Overview is five tiles and four charts. Five story pages then separate the country baskets, the shape of the year, the UK claim set against total revenue, the missing customer ID, and the checks. Python answers whether a cleaning rule changed the action. Tableau answers what the room should look at first.

The grain is the design choice that matters. Python works on the invoice line, because that is where a duplicate, a cancellation, and the Manual code are visible. Tableau receives one row per invoice, the basket grain used for retail rules (Agrawal, Imieliński and Swami, 1993). A line-level picture of revenue makes the UK look like the entire business, since the UK is 92.45% of lines. The invoice picture makes the overseas bar the taller one, at £878.66 against £456.83. The PowerPoint states each sheet’s reading, so a slide is not left untitled.

Three lessons should survive the module. A dominant count is a weak brief: the UK line share and the UK basket are different facts, and the product list makes the same error when units, or an unfiltered revenue sort, pick Manual and postage. A sensitive rule should stay visible: the lines above 28.5 units are a third of revenue, and removing them changes the pounds without changing which market has the larger basket. A file that ends on 9 December will invent a Christmas slump if the last month is drawn as a complete month.

Two improvements need data this extract does not hold. A cost, even a coarse cost, should sit beside the cakestand before anyone calls it the most profitable line. The missing customer IDs should be split by country and month, because unnamed UK sales and unnamed overseas accounts are different jobs. Until that split exists, the available action is already specific. Defend the UK revenue base, work the overseas basket in the four markets that have enough invoices, and take Manual and postage off the reorder list.
"""

TABLE_ROWS = [
    ["Country", "Invoices", "Line share", "Revenue share", "Basket"],
    ["United Kingdom", "19,290", "92.45%", "85.79%", "£456.83"],
    ["EIRE", "348", "1.87%", "3.71%", "£1,094.57"],
    ["Netherlands", "135", "0.54%", "2.62%", "£1,991.00"],
    ["Germany", "347", "1.51%", "1.97%", "£582.21"],
    ["France", "241", "1.09%", "1.43%", "£610.39"],
    ["Denmark", "26", "0.08%", "0.50%", "£1,957.96"],
]

REFERENCES = [
    "Agrawal, R., Imieliński, T. and Swami, A. (1993) ‘Mining association rules between sets of items in large databases’, Proceedings of the 1993 ACM SIGMOD International Conference on Management of Data, pp. 207–216. Available at: https://doi.org/10.1145/170035.170072 (Accessed: 17 December 2026).",
    "Chen, D. (2012) Online Retail II [Dataset]. UCI Machine Learning Repository. Available at: https://doi.org/10.24432/C5CG6D (Accessed: 17 December 2026).",
    "Chen, D., Sain, S.L. and Guo, K. (2012) ‘Data mining for the online retail industry: a case study of RFM model-based customer segmentation using data mining’, Journal of Database Marketing &amp; Customer Strategy Management, 19(3), pp. 197–208. Available at: https://doi.org/10.1057/dbm.2012.17 (Accessed: 17 December 2026).",
    "Gelman, A. and Stern, H. (2006) ‘The difference between “significant” and “not significant” is not itself statistically significant’, The American Statistician, 60(4), pp. 328–331. Available at: https://doi.org/10.1198/000313006X152649 (Accessed: 17 December 2026).",
    "Hunter, J.D. (2007) ‘Matplotlib: a 2D graphics environment’, Computing in Science &amp; Engineering, 9(3), pp. 90–95. Available at: https://doi.org/10.1109/MCSE.2007.55 (Accessed: 17 December 2026).",
    "Little, R.J.A. and Rubin, D.B. (2019) Statistical analysis with missing data. 3rd edn. Hoboken, NJ: Wiley. Available at: https://doi.org/10.1002/9781119482260 (Accessed: 17 December 2026).",
    "McKinney, W. (2010) ‘Data structures for statistical computing in Python’, in van der Walt, S. and Millman, J. (eds.) Proceedings of the 9th Python in Science Conference. Austin, TX, pp. 56–61. Available at: https://doi.org/10.25080/Majora-92bf1922-00a (Accessed: 17 December 2026).",
    "Pearson, K. (1900) ‘On the criterion that a given system of deviations from the probable in the case of a correlated system of variables is such that it can be reasonably supposed to have arisen from random sampling’, Philosophical Magazine, series 5, 50(302), pp. 157–175. Available at: https://doi.org/10.1080/14786440009463897 (Accessed: 17 December 2026).",
    "Tukey, J.W. (1977) Exploratory data analysis. Reading, MA: Addison-Wesley.",
    "UCI Machine Learning Repository (2019) Online Retail II. Available at: https://archive.ics.uci.edu/dataset/502/online+retail+ii (Accessed: 17 December 2026).",
    "Wasserstein, R.L. and Lazar, N.A. (2016) ‘The ASA’s statement on p-values: context, process, and purpose’, The American Statistician, 70(2), pp. 129–133. Available at: https://doi.org/10.1080/00031305.2016.1154108 (Accessed: 17 December 2026).",
    "Wickham, H. (2014) ‘Tidy data’, Journal of Statistical Software, 59(10), pp. 1–23. Available at: https://doi.org/10.18637/jss.v059.i10 (Accessed: 17 December 2026).",
]


def words(text: str) -> int:
    return len(TOKEN.findall(text))


def edge_path() -> Path:
    for candidate in (
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ):
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Microsoft Edge was not found")


def blocks(text: str) -> list[str]:
    return [paragraphs(part) for part in text.split("\n\n") if part.strip()]


def html() -> str:
    a = blocks(SECTION_A)
    b = blocks(SECTION_B)
    if len(a) != 12 or len(b) != 5:
        raise SystemExit(f"Paragraph layout changed: A {len(a)} B {len(b)}")
    table = "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
        for row in TABLE_ROWS
    )
    references = "".join(f"<p class='ref'>{item}</p>" for item in REFERENCES)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>st20371830_DAS7000_PORT</title>
<style>
  @page {{ size: A4; margin: 16mm 16mm 18mm; }}
  body {{ font-family: Calibri, "Segoe UI", sans-serif; color: #14323c; font-size: 11.5pt; line-height: 1.38; text-align: justify; }}
  .cover {{ text-align: center; page-break-after: always; padding-top: 48mm; }}
  .cover h1 {{ font-size: 22pt; line-height: 1.25; margin: 8mm 12mm; text-align: center; }}
  .cover p {{ text-align: center; margin: 2mm 0; }}
  .kicker {{ font-size: 12pt; color: #0f766e; font-weight: 700; }}
  .contents {{ page-break-after: always; }}
  .contents ol {{ text-align: left; }}
  .contents .sub {{ margin-left: 8mm; }}
  h2 {{ font-size: 14pt; color: #0b2430; margin: 5mm 0 2mm; text-align: left; }}
  h3 {{ font-size: 12.5pt; color: #0f766e; margin: 4mm 0 1mm; text-align: left; }}
  table {{ width: 100%; border-collapse: collapse; margin: 3mm 0 4mm; font-size: 10.5pt; }}
  td {{ border: 1px solid #d7e4e8; padding: 4px 6px; text-align: right; }}
  td:first-child, tr:first-child td {{ text-align: left; }}
  tr:first-child td {{ background: #0b2430; color: white; font-weight: 700; }}
  .caption {{ font-size: 10pt; color: #5c6f76; text-align: left; margin-top: -2mm; }}
  .ref {{ text-align: left; padding-left: 8mm; text-indent: -8mm; margin: 0 0 2.5mm; }}
</style>
</head>
<body>
<section class="cover">
  <p class="kicker">CARDIFF METROPOLITAN UNIVERSITY</p>
  <p>DAS7000 Data Analytics and Visualisation</p>
  <p>Portfolio 1</p>
  <h1>Online Retail II: the line count is not the basket</h1>
  <p><strong>Jaya Satya Aneesh Varma Sakhineti</strong></p>
  <p>Student ID 20371830</p>
  <p>st20371830_DAS7000_PORT</p>
</section>
<section class="contents">
  <h2>Contents</h2>
  <ol>
    <li>Purpose and the decision</li>
    <li>The file and the cohort rules</li>
    <li>Findings
      <div class="sub">3.1 The UK claim, tested on the basket</div>
      <div class="sub">3.2 Units are not the reorder list</div>
      <div class="sub">3.3 Season, and the customers with no ID</div>
    </li>
    <li>Sensitivity</li>
    <li>What the commercial director can do</li>
    <li>Limits</li>
    <li>Reflection on the Python work and the Tableau story</li>
    <li>References</li>
  </ol>
</section>
<h2>1. Purpose and the decision</h2>
<p>{a[0]}</p>
<h2>2. The file and the cohort rules</h2>
<p>{a[1]}</p>
<p>{a[2]}</p>
<p>{a[3]}</p>
<p>{a[4]}</p>
<h2>3. Findings</h2>
<h3>3.1 The UK claim, tested on the basket</h3>
<p>{a[5]}</p>
<table>{table}</table>
<p class="caption">Table 1. Line share, revenue share and basket for the sales cohort. Denmark is shown because the basket is high and the invoice count is too small to brief as a programme.</p>
<h3>3.2 Units are not the reorder list</h3>
<p>{a[6]}</p>
<h3>3.3 Season, and the customers with no ID</h3>
<p>{a[7]}</p>
<p>{a[8]}</p>
<h2>4. Sensitivity</h2>
<p>{a[9]}</p>
<p>{a[10]}</p>
<h2>5. What the commercial director can do</h2>
<p>{a[11]}</p>
<h2>6. Limits</h2>
<p>There is no cost field, so the figures are revenue, not margin, and the cakestand cannot yet be called the most profitable line. There is no stock file, so a high seller may already be over-bought. Country is the country on the invoice. December 2010 is a partial month. The second year of the UCI series is absent, so nothing after 9 December 2010 can be seen. Cancellations are held out of the sales cohort; a returns review would put those lines back on the table. The chi-square does not name a cause.</p>
<h2>7. Reflection on the Python work and the Tableau story</h2>
<p>{b[0]}</p>
<p>{b[1]}</p>
<p>{b[2]}</p>
<p>{b[3]}</p>
<p>{b[4]}</p>
<h2>References</h2>
{references}
</body>
</html>
"""


def paragraphs(text: str) -> str:
    return " ".join(text.split())


def counted_body() -> str:
    parts = [block for block in SECTION_A.split("\n\n") if block.strip()]
    parts += [block for block in SECTION_B.split("\n\n") if block.strip()]
    parts.append(
        "There is no cost field, so the figures are revenue, not margin, and the cakestand cannot yet be called the most profitable line. "
        "There is no stock file, so a high seller may already be over-bought. Country is the country on the invoice. "
        "December 2010 is a partial month. The second year of the UCI series is absent, so nothing after 9 December 2010 can be seen. "
        "Cancellations are held out of the sales cohort; a returns review would put those lines back on the table. The chi-square does not name a cause."
    )
    parts.append("Table 1 " + " ".join(cell for row in TABLE_ROWS for cell in row))
    parts.append(
        "Table 1. Line share, revenue share and basket for the sales cohort. "
        "Denmark is shown because the basket is high and the invoice count is too small to brief as a programme."
    )
    return "\n".join(parts)


def main() -> None:
    section_a = words(SECTION_A) + words(TABLE_ROWS[0][0])  # placeholder, replaced below
    body = counted_body()
    # Recount A as the findings prose plus the table and the limits paragraph.
    a_text = SECTION_A + " " + " ".join(cell for row in TABLE_ROWS for cell in row)
    a_text += (
        " There is no cost field, so the figures are revenue, not margin, and the cakestand cannot yet be called the most profitable line. "
        "There is no stock file, so a high seller may already be over-bought. Country is the country on the invoice. "
        "December 2010 is a partial month. The second year of the UCI series is absent, so nothing after 9 December 2010 can be seen. "
        "Cancellations are held out of the sales cohort; a returns review would put those lines back on the table. The chi-square does not name a cause. "
        "Table 1. Line share, revenue share and basket for the sales cohort. Denmark is shown because the basket is high and the invoice count is too small to brief as a programme."
    )
    count_a = words(a_text)
    count_b = words(SECTION_B)
    total = count_a + count_b
    print(f"Section A {count_a}  Section B {count_b}  Total {total}")
    if total > 1600:
        raise SystemExit(f"Report body is {total} words, above the 1,600-word limit.")
    HTML.parent.mkdir(parents=True, exist_ok=True)
    HTML.write_text(html(), encoding="utf-8")
    if PDF.exists():
        PDF.unlink()
    subprocess.run(
        [
            str(edge_path()),
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={PDF}",
            HTML.resolve().as_uri(),
        ],
        check=True,
        timeout=90,
    )
    from pypdf import PdfReader, PdfWriter

    reader = PdfReader(str(PDF))
    writer = PdfWriter()
    writer.append(reader)
    writer.add_metadata({
        "/Author": "Jaya Satya Aneesh Varma Sakhineti",
        "/Title": "Online Retail II: the line count is not the basket",
        "/Subject": "DAS7000 PORT1 Student ID 20371830",
    })
    with PDF.open("wb") as handle:
        writer.write(handle)
    print("WROTE", PDF, PDF.stat().st_size, "pages", len(reader.pages))


if __name__ == "__main__":
    main()

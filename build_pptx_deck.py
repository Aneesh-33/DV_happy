"""Light slide deck for the Online Retail II portfolio.

The palette is linen, clay, sea and plum. It is a different template from a dark dashboard.
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
INK = RGBColor(0x3C, 0x2A, 0x4D)
CLAY = RGBColor(0xC6, 0x5D, 0x3B)
SEA = RGBColor(0x1F, 0x6A, 0x8A)
PLUM = RGBColor(0x6E, 0x4B, 0x7A)
LEAF = RGBColor(0x2E, 0x7D, 0x57)
GOLD = RGBColor(0xC4, 0x84, 0x1D)
BERRY = RGBColor(0x8E, 0x3D, 0x55)
PAPER = RGBColor(0xFB, 0xF7, 0xF2)
WHITE = RGBColor(0xFF, 0xFD, 0xF9)
MUTED = RGBColor(0x6B, 0x5A, 0x78)
FOOTER = "Jaya Satya Aneesh Varma Sakhineti    ·    20371830    ·    DAS7000 PORT1"


def fill(shape, colour: RGBColor) -> None:
    shape.fill.solid()
    shape.fill.fore_color.rgb = colour
    shape.line.fill.background()


def add_text(slide, text, x, y, w, h, size=18, bold=False, colour=INK, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    try:
        frame._txBody.bodyPr.set("anchor", "t")
    except Exception:
        pass
    for index, line in enumerate(text.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(6)
        run = paragraph.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = colour
        run.font.name = "Calibri"
    return box


def chrome(slide, kicker: str, title: str):
    back = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    fill(back, PAPER)
    rule = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.16), Inches(7.5))
    fill(rule, CLAY)
    add_text(slide, kicker, 0.48, 0.18, 12, 0.28, 12, True, CLAY)
    add_text(slide, title, 0.48, 0.46, 12.3, 0.55, 26, True, INK)
    line = slide.shapes.add_shape(1, Inches(0.48), Inches(7.12), Inches(12.3), Inches(0.015))
    fill(line, RGBColor(0xE4, 0xD8, 0xCC))
    add_text(slide, FOOTER, 0.48, 7.16, 12.3, 0.28, 11, False, MUTED)


def slide_of(prs, kicker: str, title: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(slide, kicker, title)
    return slide


def body(slide, lines: list[str], top: float = 1.25, size: int = 18) -> None:
    add_text(slide, "\n".join(lines), 0.5, top, 12.3, 5.7, size, False, INK)


def tile(slide, x, y, w, h, value, label, colour: RGBColor) -> None:
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    fill(shape, colour)
    add_text(slide, value, x + 0.12, y + 0.1, w - 0.24, 0.48, 20, True, WHITE)
    add_text(slide, label, x + 0.12, y + 0.58, w - 0.24, 0.42, 12, False, RGBColor(0xFF, 0xF8, 0xF3))


def write_deck(path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.author = "Jaya Satya Aneesh Varma Sakhineti"
    prs.core_properties.title = "Online Retail II basket value"
    prs.core_properties.subject = "DAS7000 PORT1 Student ID 20371830"

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    back = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    fill(back, PAPER)
    band = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    fill(band, CLAY)
    add_text(slide, "DAS7000   ·   PORTFOLIO 1", 0.7, 1.15, 11, 0.3, 14, True, CLAY)
    add_text(slide, "Online Retail II", 0.7, 1.6, 11.5, 0.7, 40, True, INK)
    add_text(slide, "The invoice count and the basket are different decisions.", 0.7, 2.45, 11, 0.6, 22, False, SEA)
    add_text(slide, "Jaya Satya Aneesh Varma Sakhineti", 0.7, 4.15, 11, 0.4, 22, True, INK)
    add_text(slide, "Student ID 20371830", 0.7, 4.6, 11, 0.3, 18, False, PLUM)
    add_text(slide, "Commercial director   ·   1 December 2009 to 9 December 2010", 0.7, 5.25, 11, 0.35, 16, False, MUTED)
    add_text(slide, FOOTER, 0.7, 6.85, 11, 0.3, 13, False, MUTED)

    slide = slide_of(prs, "HOW TO OPEN", "Tableau Public, then Overview, then Story 1 to Story 5")
    body(slide, [
        "Open st20371830_DAS7000_PORT.twbx in Tableau Public. The workbook is a 2024.1 extract, one row per invoice.",
        "Overview is a light page. Five tiles sit across the top: sales revenue, invoices, the UK basket, the overseas basket, and the £421.83 gap.",
        "Under the tiles are four charts: country baskets, the year, the market basket, and total revenue. The two maps are on Story 1.",
        "Then walk Story 1 to Story 5. If a sheet looks blank, click it once. If it is still empty, set Include row to Keep.",
        "The raw CSV is not inside the workbook. The notebook holds the line-level cleaning, and this deck states the reading of every sheet.",
    ], size=17)

    slide = slide_of(prs, "THE DECISION", "Two beliefs in the business both follow a count")
    body(slide, [
        "Management believes the United Kingdom drives the business, because UK lines are almost the whole file.",
        "A second belief is in the range: the products with the most units are the products to reorder.",
        "Sales revenue is quantity times price. The basket is sales revenue divided by invoices.",
        "The sales cohort is 504,730 lines, 20,951 invoices and £10,271,762.66.",
        "If the overseas basket is larger, or if the unit leader is not the revenue leader, the Monday action changes.",
    ])

    slide = slide_of(prs, "THE FILE", "The first year of Online Retail II, and only that year")
    tile(slide, 0.5, 1.3, 2.9, 1.15, "525,461", "Invoice lines", CLAY)
    tile(slide, 3.6, 1.3, 2.9, 1.15, "28,816", "Invoices in the raw file", SEA)
    tile(slide, 6.7, 1.3, 2.9, 1.15, "4,632", "Stock codes", PLUM)
    tile(slide, 9.8, 1.3, 2.9, 1.15, "40", "Countries", LEAF)
    body(slide, [
        "Every line falls between 1 December 2009 and 9 December 2010. The published series continues to 9 December 2011. That second year is not in this extract.",
        "The retailer sells all-occasion gifts, and many customers are wholesalers. An invoice code that starts with C is a cancellation.",
        "Customer ID is missing on 20.54% of the raw lines. That missingness is part of the result, not a reason to drop the revenue.",
    ], top=2.7, size=17)

    slide = slide_of(prs, "WHAT THE AUDIT FOUND", "The rows that change the money")
    body(slide, [
        "Customer ID missing: 107,927 lines, 20.54% of the raw file.",
        "Description missing: 2,928 lines, 0.56%. A blank name is not a reason to drop the line.",
        "Exact duplicate lines: 6,865 in the raw file. After the price rule, 6,835 copies are removed so the same units are not counted twice.",
        "Cancellations: 10,206 lines start with C, and 12,326 lines have a negative quantity. The hold-out is 12,327 lines and −£629,855.37.",
        "Zero prices: 3,687 lines. Negative prices: 3. A further 1,569 non-cancellation lines leave the sales cohort because they are not revenue.",
        "Every invoice date parsed. The file ends at 20:01 on 9 December 2010.",
    ], size=17)

    slide = slide_of(prs, "COHORT RULES", "What was kept, and the reason")
    body(slide, [
        "Cancellations leave the sales cohort and stay in the audit. They reverse a sale.",
        "Zero and negative prices leave. They are not revenue.",
        "Exact duplicate lines are dropped. Putting them back is a sensitivity, not the primary total.",
        "Missing customer IDs stay. Dropping them would hide £1,473,528.92.",
        "Postage, fees and Manual stay in the £10.27 million. They leave only the reorder list.",
        "The quantity fence is 28.5 units. Those 27,089 lines are 5.37% of sales lines and 33.93% of sales revenue. They are wholesale orders, so they stay.",
    ], size=17)

    slide = slide_of(prs, "SIX READINGS", "The numbers behind the decision")
    specs = [
        (0.45, "£10.27m", "Sales revenue", CLAY),
        (2.55, "20,951", "Invoices", SEA),
        (4.65, "£456.83", "UK basket", PLUM),
        (6.75, "£878.66", "Overseas basket", LEAF),
        (8.85, "£421.83", "Gap between baskets", GOLD),
        (10.95, "14.35%", "Revenue with no ID", BERRY),
    ]
    for x, value, label, colour in specs:
        tile(slide, x, 1.35, 1.95, 1.35, value, label, colour)
    body(slide, [
        "UK lines are 92.45% of the sales cohort. UK revenue is 85.79%, which is £8,812,311.83 on 19,290 invoices.",
        "Overseas is 1,661 invoices. The basket is almost twice the UK basket. The gap of £421.83 is the decision.",
        "The Overview puts five of these readings across the top, then the country, year, and market charts.",
    ], top=3.0, size=17)

    slide = slide_of(prs, "MAPS", "One map shows the count. The other shows the basket.")
    body(slide, [
        "Map of invoices. Each country is a circle sized by the number of invoices. The United Kingdom, 19,290 invoices, is the mark that dominates the map. That is the management claim, drawn in geography.",
        "Map of basket. The same countries are sized by revenue per invoice. Ireland, plotted from the file’s EIRE label, is 348 invoices at £1,094.57. The Netherlands is 135 invoices at £1,991.00. Those marks are the value.",
        "The Overview map is Europe, so the marks fill the page. EIRE is drawn as Ireland. Distant countries, and Channel Islands, West Indies and Unspecified, stay in the tables.",
        "A filled map of revenue would be almost entirely the United Kingdom. A symbol map is the chart that can show both facts.",
        "Story 1 places the basket map beside the country bars, with the invoice count on each bar’s reading in this deck.",
    ], size=16)

    slide = slide_of(prs, "COUNTRY BASKETS", "Enough invoices to brief, and one market that is only a watch-list")
    picture = ROOT / "outputs" / "figures" / "basket_by_country.png"
    if picture.exists():
        slide.shapes.add_picture(str(picture), Inches(0.4), Inches(1.25), Inches(7.2), Inches(5.5))
    add_text(slide, "\n".join([
        "Netherlands  135 invoices  £1,991.00",
        "EIRE  348 invoices  £1,094.57",
        "Germany  347 invoices  £582.21",
        "France  241 invoices  £610.39",
        "Denmark  26 invoices  £1,957.96",
        "Denmark is a watch-list. The desk is the four markets with a real invoice count.",
        "UK basket on the same cohort: £456.83.",
    ]), 7.7, 1.4, 5.2, 5.3, 16, False, INK)

    slide = slide_of(prs, "THE CHALLENGE", "The revenue total agrees with the claim. The basket does not.")
    tile(slide, 0.5, 1.35, 3.9, 1.4, "£8.81m", "UK sales revenue", CLAY)
    tile(slide, 4.7, 1.35, 3.9, 1.4, "£456.83", "UK basket", PLUM)
    tile(slide, 8.9, 1.35, 3.9, 1.4, "£878.66", "Overseas basket", LEAF)
    body(slide, [
        "Claim: the United Kingdom drives the business because UK lines are almost the whole file.",
        "Story 3 puts total revenue beside the basket. The revenue bar is long for the UK. The basket column is tall for overseas.",
        "A meeting that looks only at £8.81 million will staff the UK and miss the wholesale basket.",
        "The UK operation stays. The new work is an overseas desk, judged on basket and repeat invoices.",
    ], top=3.05, size=17)

    slide = slide_of(prs, "THE REORDER LIST", "Manual is an adjustment. The cakestand is the merchandise leader.")
    picture = ROOT / "outputs" / "figures" / "product_revenue.png"
    if picture.exists():
        slide.shapes.add_picture(str(picture), Inches(0.35), Inches(1.25), Inches(7.3), Inches(5.5))
    add_text(slide, "\n".join([
        "Naive sort, adjustments included:",
        "Manual  £262,589.86",
        "DOTCOM POSTAGE  £116,408.71",
        "Merchandise leader:",
        "Regency cakestand  £169,912.76",
        "13,685 units, unit rank 55",
        "Unit leader:",
        "White hanging heart  58,691 units",
        "£160,345.63, revenue rank 2",
        "Non-merchandise is £449,565.09, 4.38% of sales revenue.",
    ]), 7.75, 1.3, 5.15, 5.5, 15, False, INK)

    slide = slide_of(prs, "THE YEAR", "November is the peak. December 2010 is nine days.")
    picture = ROOT / "outputs" / "figures" / "revenue_by_month.png"
    if picture.exists():
        slide.shapes.add_picture(str(picture), Inches(0.35), Inches(1.25), Inches(7.4), Inches(5.4))
    add_text(slide, "\n".join([
        "November 2010",
        "£1,464,293.14",
        "February 2010",
        "£551,504.73",
        "December 2010",
        "£437,631.02",
        "The file ends on 9 December.",
        "That bar is not a failed Christmas.",
        "September and October are already the build. Buy before November.",
    ]), 7.9, 1.35, 5.0, 5.4, 16, False, INK)

    slide = slide_of(prs, "CUSTOMERS", "A large slice of revenue has no name")
    tile(slide, 0.5, 1.35, 4.0, 1.3, "£1.47m", "Revenue with no customer ID", BERRY)
    tile(slide, 4.7, 1.35, 4.0, 1.3, "4,312", "Customers with an ID", SEA)
    tile(slide, 8.9, 1.35, 4.0, 1.3, "28.58%", "Of named revenue in 43 customers", GOLD)
    body(slide, [
        "Missing ID: 20.57% of sales lines and 14.35% of sales revenue. Those invoices cannot enter a retention programme.",
        "The top 10 identified customers are 16.50% of identified revenue and 14.13% of all sales revenue.",
        "Repair the ID before the loyalty scheme. The named list is already concentrated enough to manage as accounts.",
        "The median invoice is £300.24. A chi-square of 230.9 on 1 degree of freedom says the market split is not a small-sample accident. The decision remains the £421.83 gap.",
    ], top=2.95, size=16)

    slide = slide_of(prs, "SENSITIVITY", "The pounds move. The overseas basket stays higher.")
    body(slide, [
        "Primary cohort. UK £456.83. Overseas £878.66. Revenue £10,271,762.66.",
        "Exact duplicates put back. UK £458.57. Overseas £879.07. Revenue £10,305,892.02.",
        "Lines above 28.5 units removed. UK £332.37. Overseas £508.64. Revenue £6,786,595.47. Those lines are a third of revenue, and they stay in the primary view.",
        "Postage, fees and Manual removed. UK £443.60. Overseas £878.03. Merchandise revenue £9,822,197.57.",
        "None of the three reverses the comparison. Story 5 states that under the charts.",
        "The level is sensitive. The market to add is not.",
    ], size=17)

    slide = slide_of(prs, "MONDAY", "Five actions that follow the comparisons")
    body(slide, [
        "1. Keep the UK revenue base. It is £8.81 million. Brief it as volume, and brief the basket separately.",
        "2. Open an overseas wholesale desk for EIRE, the Netherlands, Germany and France. Judge it on basket and repeat invoices.",
        "3. Rebuild the reorder list from merchandise revenue. Cakestand first, heart holder second. Manual and postage off the list.",
        "4. Treat a quantity above 28.5 as a wholesale signal. Do not delete a third of the revenue to tidy the file.",
        "5. Close the missing customer IDs before a retention campaign, and buy into the September-to-November rise.",
    ], size=18)

    slide = slide_of(prs, "PYTHON", "The notebook is where the cohort is decided")
    body(slide, [
        "The first code cell defines the audit and prints nothing. The audit cell is the first result: 525,461 lines, the missing IDs, the cancellations, and the duplicate lines.",
        "Each rule is printed with the rows removed and the reason. The country chart, the merchandise chart and the month chart are saved in the notebook.",
        "The dashboard recomputes revenue, invoices and the basket when market, country, month or customer ID changes.",
        "The comparison sentence keeps both markets on the screen, so the UK claim can be tested when the tiles show one market.",
        "The screen recording walks the filters, the overseas basket, the UK claim, November, the three checks, and the action.",
    ], size=17)

    slide = slide_of(prs, "TABLEAU PAGES", "What each page is there to show")
    body(slide, [
        "Overview. Five tiles, then country baskets, the year, and the two market charts. Light page, clay and leaf.",
        "Story 1. Basket map beside country bars. Netherlands £1,991.00. EIRE £1,094.57.",
        "Story 2. Revenue by month. Read December 2010 as nine days.",
        "Story 3. Basket by market beside total revenue by market. One chart fits the claim. The other does not.",
        "Story 4. Revenue split by whether a customer ID exists.",
        "Story 5. The three checks, stated under the country bars and the customer split.",
    ], size=17)

    slide = slide_of(prs, "LIMITS", "What this extract cannot support")
    body(slide, [
        "There is no cost, so the cakestand is a revenue ranking, not a profit ranking.",
        "There is no stock file, so a high seller may already be over-bought.",
        "Country is the country on the invoice. The map uses a small set of name corrections so EIRE can be drawn as Ireland.",
        "December 2010 is nine days. The second UCI year is not in the file.",
        "Cancellations are out of the sales cohort. A returns review would put those lines back. The chi-square does not name a cause.",
    ], size=18)

    slide = slide_of(prs, "CLOSE", "Count, basket, then the action")
    body(slide, [
        "The United Kingdom is 92.45% of sales lines, 85.79% of sales revenue, and a £456.83 basket.",
        "Overseas is 1,661 invoices and an £878.66 basket. The gap is £421.83.",
        "Units, and a revenue sort that still contains Manual, both pick the wrong reorder.",
        "Three cleaning changes move the level and leave the overseas basket higher.",
        "Defend the UK base. Work the overseas basket. Take Manual off the list.",
    ], size=20)

    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(path)


if __name__ == "__main__":
    dest = ROOT / "st20371830_DAS7000_PORT.pptx"
    write_deck(dest)
    print(dest, dest.stat().st_size, "slides", len(Presentation(dest).slides))

"""Sales audit for the supplied Online Retail II extract.

The file is invoice lines for a UK gift retailer, 1 December 2009 to
9 December 2010. Revenue is quantity times price. The decision metric
is revenue per invoice (the basket), set beside line share and revenue share.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

ROOT = Path(__file__).resolve().parents[1]
CSV_NAME = "online_retail_II.csv"
DATA = ROOT / "data" / CSV_NAME
OUT = ROOT / "outputs"
FIGURES = OUT / "figures"

# Stock codes and descriptions that are postage, fees, or manual adjustments.
# They are kept in the sales cohort and removed only from the merchandise view.
NON_CODES = {"POST", "DOT", "M", "D", "S", "AMAZONFEE", "BANK CHARGES", "B", "CRUK", "PADS"}


def money(value: float) -> str:
    """Format a sterling amount for tables and the report."""
    return f"£{value:,.2f}"


def load_raw(path: Path | None = None) -> pd.DataFrame:
    """Read the invoice-line file. Customer ID stays numeric so blanks stay missing."""
    frame = pd.read_csv(
        path or DATA,
        dtype={"Invoice": str, "StockCode": str, "Description": str, "Country": str},
    )
    frame["InvoiceDate"] = pd.to_datetime(frame["InvoiceDate"], errors="coerce")
    frame["line_value"] = frame["Quantity"] * frame["Price"]
    return frame


def _non_merchandise(stock: pd.Series, description: pd.Series) -> pd.Series:
    code = stock.fillna("").str.upper().str.strip()
    desc = description.fillna("").str.upper().str.strip()
    return (
        code.isin(NON_CODES)
        | code.str.startswith("DOT")
        | desc.eq("MANUAL")
        | desc.str.contains("POSTAGE", regex=False)
    )


def audit(raw: pd.DataFrame) -> dict:
    """Describe the file before any row is removed."""
    invoice = raw["Invoice"].fillna("")
    cancel_code = invoice.str.upper().str.startswith("C")
    negative_qty = raw["Quantity"] < 0
    return {
        "rows": int(len(raw)),
        "columns": list(raw.columns),
        "invoices": int(raw["Invoice"].nunique()),
        "products": int(raw["StockCode"].nunique()),
        "customers_recorded": int(raw["Customer ID"].nunique(dropna=True)),
        "countries": int(raw["Country"].nunique()),
        "start": str(raw["InvoiceDate"].min()),
        "end": str(raw["InvoiceDate"].max()),
        "bad_dates": int(raw["InvoiceDate"].isna().sum()),
        "description_missing": int(raw["Description"].isna().sum()),
        "description_missing_pct": round(100 * raw["Description"].isna().mean(), 2),
        "customer_missing": int(raw["Customer ID"].isna().sum()),
        "customer_missing_pct": round(100 * raw["Customer ID"].isna().mean(), 2),
        "cancel_code_rows": int(cancel_code.sum()),
        "negative_qty_rows": int(negative_qty.sum()),
        "cancel_union_rows": int((cancel_code | negative_qty).sum()),
        "cancel_value": round(float(raw.loc[cancel_code | negative_qty, "line_value"].sum()), 2),
        "zero_price_rows": int((raw["Price"] == 0).sum()),
        "negative_price_rows": int((raw["Price"] < 0).sum()),
        "exact_duplicate_rows": int(raw.duplicated().sum()),
    }


def prepare(raw: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """Build the sales cohort and record each keep-or-drop decision."""
    frame = raw.copy()
    frame["cancel"] = frame["Invoice"].fillna("").str.upper().str.startswith("C") | (frame["Quantity"] < 0)
    frame["non_merchandise"] = _non_merchandise(frame["StockCode"], frame["Description"])
    decisions = []

    def note(rule: str, before: int, after: pd.DataFrame, why: str) -> pd.DataFrame:
        decisions.append({
            "rule": rule,
            "rows_before": int(before),
            "rows_after": int(len(after)),
            "rows_removed": int(before - len(after)),
            "why": why,
        })
        return after

    sales = frame.loc[~frame["cancel"]].copy()
    sales = note(
        "Hold cancellations out of the sales cohort",
        len(frame),
        sales,
        "An invoice starting with C, or a negative quantity, reverses a sale. Those lines stay in the audit and are not treated as demand.",
    )
    priced = sales.loc[sales["Price"] > 0].copy()
    priced = note(
        "Hold out zero and negative prices",
        len(sales),
        priced,
        "A zero price is not revenue. The three negative prices are adjustments, not products sold.",
    )
    deduped = priced.drop_duplicates().copy()
    deduped = note(
        "Drop exact duplicate lines",
        len(priced),
        deduped,
        "An identical copy of a line would count the same units and the same revenue twice. The copies are a small share of revenue and are put back in a sensitivity check.",
    )
    deduped["description_clean"] = deduped["Description"].fillna("No description").str.strip()
    deduped["customer_recorded"] = np.where(deduped["Customer ID"].notna(), "Recorded", "Missing")
    deduped["market"] = np.where(deduped["Country"].eq("United Kingdom"), "United Kingdom", "Overseas")
    deduped["month_label"] = deduped["InvoiceDate"].dt.strftime("%Y-%m")
    return deduped, decisions


def _basket(frame: pd.DataFrame, value: str = "line_value") -> float:
    """Mean invoice value. Empty frames return zero so a filter cannot crash the dashboard."""
    if frame.empty:
        return 0.0
    return float(frame.groupby("Invoice")[value].sum().mean())


def country_table(sales: pd.DataFrame) -> pd.DataFrame:
    """Line share, revenue share, and basket for every country."""
    grouped = sales.groupby("Country", as_index=False).agg(
        lines=("Invoice", "size"),
        invoices=("Invoice", "nunique"),
        revenue=("line_value", "sum"),
        units=("Quantity", "sum"),
    )
    grouped["line_share"] = grouped["lines"] / grouped["lines"].sum()
    grouped["revenue_share"] = grouped["revenue"] / grouped["revenue"].sum()
    grouped["basket"] = grouped["revenue"] / grouped["invoices"]
    return grouped.sort_values("revenue", ascending=False)


def month_table(sales: pd.DataFrame) -> pd.DataFrame:
    """Revenue and basket by calendar month. December 2010 stops on the 9th."""
    grouped = sales.groupby("month_label", as_index=False).agg(
        lines=("Invoice", "size"),
        invoices=("Invoice", "nunique"),
        revenue=("line_value", "sum"),
    )
    grouped["basket"] = grouped["revenue"] / grouped["invoices"]
    return grouped.sort_values("month_label")


def product_table(sales: pd.DataFrame, merchandise_only: bool = True) -> pd.DataFrame:
    """Rank descriptions by revenue and by units."""
    frame = sales.loc[~sales["non_merchandise"]] if merchandise_only else sales
    grouped = frame.groupby("description_clean", as_index=False).agg(
        revenue=("line_value", "sum"),
        units=("Quantity", "sum"),
        lines=("Invoice", "size"),
    )
    grouped["revenue_rank"] = grouped["revenue"].rank(ascending=False, method="min").astype(int)
    grouped["unit_rank"] = grouped["units"].rank(ascending=False, method="min").astype(int)
    return grouped.sort_values("revenue", ascending=False)


def customer_summary(sales: pd.DataFrame) -> dict:
    """How concentrated identified-customer revenue is, and how much has no ID."""
    recorded = sales.loc[sales["customer_recorded"].eq("Recorded")]
    spend = recorded.groupby("Customer ID")["line_value"].sum().sort_values(ascending=False)
    top_n = max(1, int(round(0.01 * len(spend))))
    missing_revenue = float(sales.loc[sales["customer_recorded"].eq("Missing"), "line_value"].sum())
    return {
        "identified_customers": int(len(spend)),
        "top_1pct_customers": int(top_n),
        "top_1pct_share_of_identified": round(float(spend.head(top_n).sum() / spend.sum()), 4),
        "top_10_share_of_identified": round(float(spend.head(10).sum() / spend.sum()), 4),
        "top_10_share_of_sales": round(float(spend.head(10).sum() / sales["line_value"].sum()), 4),
        "missing_line_share": round(float((sales["customer_recorded"].eq("Missing")).mean()), 4),
        "missing_revenue_share": round(missing_revenue / float(sales["line_value"].sum()), 4),
        "missing_revenue": round(missing_revenue, 2),
    }


def quantity_fence(sales: pd.DataFrame) -> float:
    """Tukey upper fence on quantity. Wholesale lines sit above it and are kept."""
    q1, q3 = sales["Quantity"].quantile([0.25, 0.75])
    return float(q3 + 1.5 * (q3 - q1))


def market_gap(frame: pd.DataFrame) -> dict:
    """UK line share, UK revenue share, and the basket on each side of the market."""
    uk = frame["market"].eq("United Kingdom")
    revenue = float(frame["line_value"].sum())
    return {
        "lines": int(len(frame)),
        "invoices": int(frame["Invoice"].nunique()),
        "revenue": round(revenue, 2),
        "uk_line_share": round(float(uk.mean()), 4),
        "uk_revenue_share": round(float(frame.loc[uk, "line_value"].sum() / revenue), 4) if revenue else 0.0,
        "uk_invoices": int(frame.loc[uk, "Invoice"].nunique()),
        "overseas_invoices": int(frame.loc[~uk, "Invoice"].nunique()),
        "uk_basket": round(_basket(frame.loc[uk]), 2),
        "overseas_basket": round(_basket(frame.loc[~uk]), 2),
    }


def sensitivity(raw: pd.DataFrame, sales: pd.DataFrame) -> list[dict]:
    """Three cleaning changes. Each reports whether the overseas basket is still higher."""
    base = market_gap(sales)
    checks = []

    def add(name: str, frame: pd.DataFrame, note: str) -> None:
        gap = market_gap(frame)
        checks.append({
            "name": name,
            "note": note,
            "uk_basket": gap["uk_basket"],
            "overseas_basket": gap["overseas_basket"],
            "uk_revenue_share": gap["uk_revenue_share"],
            "overseas_still_higher": gap["overseas_basket"] > gap["uk_basket"],
            "revenue": gap["revenue"],
        })

    checks.append({
        "name": "Primary sales cohort",
        "note": "Cancellations and non-positive prices held out. Exact duplicate lines dropped. Missing customer IDs kept.",
        "uk_basket": base["uk_basket"],
        "overseas_basket": base["overseas_basket"],
        "uk_revenue_share": base["uk_revenue_share"],
        "overseas_still_higher": base["overseas_basket"] > base["uk_basket"],
        "revenue": base["revenue"],
    })

    with_duplicates = raw.loc[~raw["Invoice"].fillna("").str.upper().str.startswith("C") & (raw["Quantity"] >= 0) & (raw["Price"] > 0)].copy()
    with_duplicates["market"] = np.where(with_duplicates["Country"].eq("United Kingdom"), "United Kingdom", "Overseas")
    add(
        "Exact duplicate lines put back",
        with_duplicates,
        "The duplicate lines add revenue. They do not reverse which market has the larger basket.",
    )

    fence = quantity_fence(sales)
    trimmed = sales.loc[sales["Quantity"] <= fence]
    above = sales.loc[sales["Quantity"] > fence]
    add(
        "Lines above the quantity fence removed",
        trimmed,
        (
            f"The fence is {fence:.1f} units. {len(above):,} lines, "
            f"{100 * len(above) / len(sales):.2f}% of sales lines, hold "
            f"{100 * above['line_value'].sum() / sales['line_value'].sum():.2f}% of sales revenue. "
            "Those lines are wholesale baskets, so they stay in the primary cohort."
        ),
    )

    merchandise = sales.loc[~sales["non_merchandise"]]
    add(
        "Postage, fees, and manual adjustments removed",
        merchandise,
        "Manual and postage lines are not products to reorder. Removing them leaves the basket comparison in the same direction.",
    )
    return checks


def executive_challenge(sales: pd.DataFrame, countries: pd.DataFrame) -> dict:
    """Test the claim that the UK drives the business because it has the lines."""
    gap = market_gap(sales)
    focus = countries.head(10).copy()
    return {
        "claim": "Management believes the United Kingdom drives the business, because UK lines are almost the whole file.",
        "verdict": (
            "The claim explains the line count. It does not explain the basket. "
            "Overseas invoices are fewer and worth more."
        ),
        **gap,
        "focus_countries": focus[["Country", "lines", "invoices", "revenue", "line_share", "revenue_share", "basket"]].to_dict(orient="records"),
    }


def invoice_cohort(sales: pd.DataFrame) -> pd.DataFrame:
    """One row per invoice, which is the grain of a basket."""
    sales = sales.copy()
    sales["merch_value"] = np.where(sales["non_merchandise"], 0.0, sales["line_value"])
    sales["merch_lines"] = np.where(sales["non_merchandise"], 0, 1)
    grouped = sales.groupby("Invoice", as_index=False).agg(
        Country=("Country", "first"),
        market=("market", "first"),
        month_label=("month_label", "first"),
        customer_recorded=("customer_recorded", "first"),
        revenue=("line_value", "sum"),
        revenue_merch=("merch_value", "sum"),
        lines=("line_value", "size"),
        lines_merch=("merch_lines", "sum"),
    )
    order = {label: index + 1 for index, label in enumerate(sorted(grouped["month_label"].unique()))}
    grouped["month_order"] = grouped["month_label"].map(order).astype(int)
    top = (
        sales.groupby("Country")["line_value"].sum().sort_values(ascending=False).head(10).index
    )
    grouped["country_focus"] = np.where(grouped["Country"].isin(top), grouped["Country"], "Other markets")
    return grouped


def association(sales: pd.DataFrame) -> dict:
    """UK against overseas, split by whether the invoice is above the median basket.

    The pound gap is the decision. The chi-square only says the split is not noise.
    """
    baskets = sales.groupby("Invoice").agg(market=("market", "first"), revenue=("line_value", "sum"))
    median = float(baskets["revenue"].median())
    baskets["above"] = baskets["revenue"] > median
    table = pd.crosstab(baskets["market"], baskets["above"])
    chi2, p_value, dof, _ = chi2_contingency(table)
    return {
        "median_basket": round(median, 2),
        "chi2": round(float(chi2), 1),
        "dof": int(dof),
        "p_value": float(p_value),
    }


def build_findings(raw: pd.DataFrame) -> dict:
    """Run the audit, the cohort, and the checks, and return one record."""
    audited = audit(raw)
    sales, decisions = prepare(raw)
    countries = country_table(sales)
    months = month_table(sales)
    products = product_table(sales, merchandise_only=True)
    by_units = products.sort_values("units", ascending=False)
    naive = product_table(sales, merchandise_only=False).head(5)
    customers = customer_summary(sales)
    checks = sensitivity(raw, sales)
    challenge = executive_challenge(sales, countries)
    link = association(sales)
    fence = quantity_fence(sales)
    non_merch = sales.loc[sales["non_merchandise"]]
    full_months = months.loc[months["month_label"] != "2010-12"]
    peak = full_months.loc[full_months["revenue"].idxmax()]
    trough = full_months.loc[full_months["revenue"].idxmin()]
    return {
        "audit": audited,
        "decisions": decisions,
        "sales": market_gap(sales),
        "merchandise": market_gap(sales.loc[~sales["non_merchandise"]]),
        "non_merchandise_revenue": round(float(non_merch["line_value"].sum()), 2),
        "non_merchandise_share": round(float(non_merch["line_value"].sum() / sales["line_value"].sum()), 4),
        "non_merchandise_lines": int(len(non_merch)),
        "quantity_fence": fence,
        "months": months.to_dict(orient="records"),
        "peak_month": str(peak["month_label"]),
        "peak_revenue": round(float(peak["revenue"]), 2),
        "trough_month": str(trough["month_label"]),
        "trough_revenue": round(float(trough["revenue"]), 2),
        "december_2010_revenue": round(float(months.loc[months["month_label"].eq("2010-12"), "revenue"].iloc[0]), 2),
        "top_products": products.head(8)[["description_clean", "revenue", "units", "unit_rank"]].to_dict(orient="records"),
        "unit_leader": {
            "description": str(by_units.iloc[0]["description_clean"]),
            "units": int(by_units.iloc[0]["units"]),
            "revenue": round(float(by_units.iloc[0]["revenue"]), 2),
            "revenue_rank": int(by_units.iloc[0]["revenue_rank"]),
        },
        "naive_revenue_leaders": naive[["description_clean", "revenue"]].to_dict(orient="records"),
        "customers": customers,
        "sensitivity": checks,
        "challenge": {
            "claim": challenge["claim"],
            "verdict": challenge["verdict"],
            "uk_line_share": challenge["uk_line_share"],
            "uk_revenue_share": challenge["uk_revenue_share"],
            "uk_basket": challenge["uk_basket"],
            "overseas_basket": challenge["overseas_basket"],
            "uk_invoices": challenge["uk_invoices"],
            "overseas_invoices": challenge["overseas_invoices"],
        },
        "countries": countries.head(10).to_dict(orient="records"),
        "association": link,
    }


def save_outputs(raw: pd.DataFrame | None = None) -> dict:
    """Write the findings, the invoice cohort, and the chart images."""
    raw = load_raw() if raw is None else raw
    findings = build_findings(raw)
    sales, _ = prepare(raw)
    cohort = invoice_cohort(sales)
    OUT.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    (OUT / "findings.json").write_text(json.dumps(findings, indent=2, default=str), encoding="utf-8")
    cohort.to_csv(OUT / "analysis_cohort.csv", index=False)
    _write_figures(findings)
    return findings


def _write_figures(findings: dict) -> None:
    """Static charts for the notebook and the PowerPoint. The HTML dashboard is separate."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    countries = pd.DataFrame(findings["countries"]).sort_values("basket")
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    colours = ["#E11D48" if name != "United Kingdom" else "#0F766E" for name in countries["Country"]]
    ax.barh(countries["Country"], countries["basket"], color=colours)
    ax.set_xlabel("Revenue per invoice (£)")
    ax.set_title("Basket value by country")
    fig.tight_layout()
    fig.savefig(FIGURES / "basket_by_country.png", dpi=140)
    plt.close(fig)

    months = pd.DataFrame(findings["months"])
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.fill_between(months["month_label"], months["revenue"] / 1e6, color="#F4A261", alpha=0.85)
    ax.plot(months["month_label"], months["revenue"] / 1e6, color="#C56A32")
    ax.set_ylabel("Sales revenue (£ million)")
    ax.set_title("Sales revenue by month")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(FIGURES / "revenue_by_month.png", dpi=140)
    plt.close(fig)

    products = pd.DataFrame(findings["top_products"]).sort_values("revenue")
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    ax.barh(products["description_clean"], products["revenue"] / 1e3, color="#2563EB")
    ax.set_xlabel("Merchandise revenue (£ thousand)")
    ax.set_title("Highest merchandise revenue")
    fig.tight_layout()
    fig.savefig(FIGURES / "product_revenue.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    result = save_outputs()
    print(json.dumps({
        "sales": result["sales"],
        "merchandise": result["merchandise"],
        "customers": result["customers"],
        "sensitivity": result["sensitivity"],
        "association": result["association"],
        "peak": [result["peak_month"], result["peak_revenue"]],
        "trough": [result["trough_month"], result["trough_revenue"]],
        "december_2010": result["december_2010_revenue"],
        "unit_leader": result["unit_leader"],
        "naive": result["naive_revenue_leaders"],
        "top_products": result["top_products"],
        "countries": result["countries"],
        "non_merch": [result["non_merchandise_lines"], result["non_merchandise_revenue"], result["non_merchandise_share"]],
        "fence": result["quantity_fence"],
        "audit": result["audit"],
    }, indent=2, default=str))

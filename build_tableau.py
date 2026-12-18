"""Tableau 2024.1 packaged workbook for the Online Retail II invoice cohort.

Tableau Public opens an extract, not a live text file. The extract is one row
per invoice, which is the grain of a basket. The raw CSV is not packed inside.
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "outputs" / "analysis_cohort.csv"
TWBX = ROOT / "st20371830_DAS7000_PORT.twbx"
PPTX = ROOT / "st20371830_DAS7000_PORT.pptx"
DS = "federated.cohort"
HYPER_NAME = "hyper.cohort"
EXTRACT_DB = "Data/Extracts/analysis_cohort.hyper"
INTEGER_COLUMNS = {"month_order", "lines", "lines_merch"}
REAL_COLUMNS = {"revenue", "revenue_merch"}
INCLUDE = (
    "IF (([Parameters].[Parameter 1] = &quot;All markets&quot; OR [market] = [Parameters].[Parameter 1]) "
    "AND ([Parameters].[Parameter 2] = &quot;All months&quot; OR [month_label] = [Parameters].[Parameter 2]) "
    "AND ([Parameters].[Parameter 3] = &quot;All customer IDs&quot; OR [customer_recorded] = [Parameters].[Parameter 3])) "
    "THEN &quot;Keep&quot; ELSE &quot;Drop&quot; END"
)


def q(text: str) -> str:
    return escape(str(text), {'"': "&quot;"})


def column_defs(header: list[str]) -> tuple[str, str]:
    relation, semantic = [], []
    for index, name in enumerate(header):
        if name in INTEGER_COLUMNS:
            kind = "integer"
        elif name in REAL_COLUMNS:
            kind = "real"
        else:
            kind = "string"
        relation.append(f'<column datatype="{kind}" name="{q(name)}" ordinal="{index}" />')
        role = "measure" if kind != "string" else "dimension"
        typed = "quantitative" if kind != "string" else "nominal"
        geo = ' semantic-role="[Country].[Name]"' if name == "map_country" else ""
        semantic.append(f'<column datatype="{kind}" name="[{q(name)}]" role="{role}" type="{typed}"{geo} />')
    return "\n".join(relation), "\n".join(semantic)


def parameter(number: int, caption: str, default: str, members: list[str]) -> str:
    member_xml = "\n".join(f'<member value="&quot;{q(member)}&quot;" />' for member in members)
    return f'''<column caption="{q(caption)}" datatype="string" name="[Parameter {number}]" param-domain-type="list" role="measure" type="nominal" value="&quot;{q(default)}&quot;">
      <calculation class="tableau" formula="&quot;{q(default)}&quot;" />
      <members>{member_xml}</members>
    </column>'''


def worksheet(name: str, dimension: str, claim: str, mark: str, orientation: str, color: str, measure: str) -> str:
    field = f"[none:{dimension}:nk]"
    instance = f'<column-instance column="[{q(dimension)}]" derivation="None" name="{field}" pivot="key" type="nominal" />'
    rate = f"[usr:{measure}:qk]"
    if orientation == "horizontal":
        rows, cols = f"[{DS}].{field}", f"[{DS}].{rate}"
    else:
        rows, cols = f"[{DS}].{rate}", f"[{DS}].{field}"
    formula = "SUM([revenue]) / COUNT([Invoice])" if measure == "Basket" else "SUM([revenue])"
    return f'''<worksheet name="{q(name)}">
      <layout-options><title><formatted-text><run fontcolor="#14323C" fontsize="11">{q(claim)}</run></formatted-text></title></layout-options>
      <table>
        <view>
          <datasources>
            <datasource caption="Sales cohort" name="{DS}" />
            <datasource name="Parameters" />
          </datasources>
          <datasource-dependencies datasource="{DS}">
            <column datatype="string" name="[{q(dimension)}]" role="dimension" type="nominal" />
            <column datatype="real" default-format="n#,##0.00" name="[{measure}]" role="measure" type="quantitative">
              <calculation class="tableau" formula="{formula}" />
            </column>
            <column datatype="string" name="[Include row]" role="dimension" type="nominal">
              <calculation class="tableau" formula="{INCLUDE}" />
            </column>
            {instance}
            <column-instance column="[{measure}]" derivation="User" name="{rate}" pivot="key" type="quantitative" />
            <column-instance column="[Include row]" derivation="None" name="[none:Include row:nk]" pivot="key" type="nominal" />
          </datasource-dependencies>
          <filter class="categorical" column="[{DS}].[none:Include row:nk]">
            <groupfilter function="member" level="[none:Include row:nk]" member="&quot;Keep&quot;" />
          </filter>
          <aggregation value="true" />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option="selection-relaxation-allow">
            <view><breakdown value="auto" /></view>
            <mark class="{mark}" />
            <style><style-rule element="mark"><format attr="mark-color" value="#{color}" /></style-rule></style>
          </pane>
        </panes>
        <rows>{rows}</rows>
        <cols>{cols}</cols>
      </table>
    </worksheet>'''


def window_for_sheet(name: str) -> str:
    return f'''<window class="worksheet" name="{q(name)}">
      <cards>
        <edge name="left"><strip size="160"><card type="pages" /><card type="filters" /><card type="marks" /></strip></edge>
        <edge name="top"><strip size="2147483647"><card type="columns" /></strip><strip size="2147483647"><card type="rows" /></strip><strip size="48"><card type="title" /></strip></edge>
      </cards>
      <viewpoint />
    </window>'''


def zone_style() -> str:
    return '''<zone-style><format attr="border-color" value="#000000" /><format attr="border-style" value="none" /><format attr="border-width" value="0" /><format attr="margin" value="4" /></zone-style>'''


def tile_style(fill: str) -> str:
    return (
        f'<zone-style><format attr="background-color" value="#{fill}" />'
        f'<format attr="border-color" value="#{fill}" />'
        f'<format attr="border-style" value="solid" /><format attr="border-width" value="0" />'
        f'<format attr="margin" value="8" /></zone-style>'
    )


def chart_card_style() -> str:
    return (
        '<zone-style><format attr="background-color" value="#FFFFFF" />'
        '<format attr="border-color" value="#E4D8CC" />'
        '<format attr="border-style" value="solid" /><format attr="border-width" value="1" />'
        '<format attr="margin" value="4" /></zone-style>'
    )


def kpi_card(zone_id: int, x: int, value: str, label: str, fill: str) -> str:
    return (
        f'<zone forceUpdate="true" h="14000" id="{zone_id}" type-v2="text" w="18400" x="{x}" y="11800">'
        f'<formatted-text>'
        f'<run fontcolor="#FFF8F3" fontsize="22" bold="true">{q(value)}</run>'
        f'<run fontcolor="#FFF8F3" fontsize="12">&#10;{q(label)}</run>'
        f"</formatted-text>"
        f"{tile_style(fill)}</zone>"
    )


def map_worksheet(name: str, claim: str, measure: str, color: str) -> str:
    """Symbol map. map_country carries the country geographic role."""
    formula = "COUNT([Invoice])" if measure == "Invoices" else "SUM([revenue]) / COUNT([Invoice])"
    size_name = "Invoice size" if measure == "Invoices" else measure
    size_formula = "SQRT(COUNT([Invoice]))" if measure == "Invoices" else formula
    rate = f"[usr:{measure}:qk]"
    size = f"[usr:{size_name}:qk]"
    size_column = ""
    if size_name != measure:
        size_column = (
            f'<column datatype="real" name="[{size_name}]" role="measure" type="quantitative">'
            f'<calculation class="tableau" formula="{size_formula}" /></column>'
            f'<column-instance column="[{size_name}]" derivation="User" name="{size}" pivot="key" type="quantitative" />'
        )
    return f'''<worksheet name="{q(name)}">
      <layout-options><title><formatted-text><run fontcolor="#3C2A4D" fontsize="11">{q(claim)}</run></formatted-text></title></layout-options>
      <table>
        <view>
          <datasources>
            <datasource caption="Sales cohort" name="{DS}" />
            <datasource name="Parameters" />
          </datasources>
          <datasource-dependencies datasource="{DS}">
            <column datatype="string" name="[map_country]" role="dimension" semantic-role="[Country].[Name]" type="nominal" />
            <column datatype="real" default-format="n#,##0.00" name="[{measure}]" role="measure" type="quantitative">
              <calculation class="tableau" formula="{formula}" />
            </column>
            <column datatype="string" name="[Include row]" role="dimension" type="nominal">
              <calculation class="tableau" formula="{INCLUDE}" />
            </column>
            <column datatype="string" name="[On map]" role="dimension" type="nominal">
              <calculation class="tableau" formula="IF ([map_country] = &quot;United Kingdom&quot; OR [map_country] = &quot;Ireland&quot; OR [map_country] = &quot;Netherlands&quot; OR [map_country] = &quot;Germany&quot; OR [map_country] = &quot;France&quot; OR [map_country] = &quot;Switzerland&quot; OR [map_country] = &quot;Sweden&quot; OR [map_country] = &quot;Spain&quot; OR [map_country] = &quot;Denmark&quot; OR [map_country] = &quot;Belgium&quot; OR [map_country] = &quot;Portugal&quot; OR [map_country] = &quot;Austria&quot; OR [map_country] = &quot;Italy&quot; OR [map_country] = &quot;Norway&quot; OR [map_country] = &quot;Finland&quot; OR [map_country] = &quot;Poland&quot;) THEN &quot;Keep&quot; ELSE &quot;Drop&quot; END" />
            </column>
            <column-instance column="[map_country]" derivation="None" name="[none:map_country:nk]" pivot="key" type="nominal" />
            <column-instance column="[{measure}]" derivation="User" name="{rate}" pivot="key" type="quantitative" />
            {size_column}
            <column-instance column="[Include row]" derivation="None" name="[none:Include row:nk]" pivot="key" type="nominal" />
            <column-instance column="[On map]" derivation="None" name="[none:On map:nk]" pivot="key" type="nominal" />
          </datasource-dependencies>
          <filter class="categorical" column="[{DS}].[none:Include row:nk]">
            <groupfilter function="member" level="[none:Include row:nk]" member="&quot;Keep&quot;" />
          </filter>
          <filter class="categorical" column="[{DS}].[none:On map:nk]">
            <groupfilter function="member" level="[none:On map:nk]" member="&quot;Keep&quot;" />
          </filter>
          <aggregation value="true" />
        </view>
        <style>
          <style-rule element="map"><format attr="washout" value="0" /><format attr="map-style" value="light" /></style-rule>
          <style-rule element="axis-title"><format attr="display" value="off" /></style-rule>
          <style-rule element="gridline"><format attr="display" value="off" /></style-rule>
          <style-rule element="zeroline"><format attr="display" value="off" /></style-rule>
        </style>
        <panes>
          <pane selection-relaxation-option="selection-relaxation-allow">
            <view><breakdown value="auto" /></view>
            <mark class="Circle" />
            <encodings>
              <lod column="[{DS}].[none:map_country:nk]" />
              <size column="[{DS}].{size}" />
              <color column="[{DS}].{rate}" />
            </encodings>
            <style><style-rule element="mark"><format attr="mark-color" value="#{color}" /></style-rule></style>
          </pane>
        </panes>
        <rows>([{DS}].[Latitude (generated)])</rows>
        <cols>([{DS}].[Longitude (generated)])</cols>
      </table>
    </worksheet>'''


def overview_dashboard(names: list[str]) -> str:
    cards = [
        kpi_card(30, 2400, "£10.27m", "Sales revenue", "C65D3B"),
        kpi_card(31, 21600, "20,951", "Invoices", "1F6A8A"),
        kpi_card(32, 40800, "£456.83", "UK basket", "6E4B7A"),
        kpi_card(33, 60000, "£878.66", "Overseas basket", "2E7D57"),
        kpi_card(34, 79200, "£421.83", "Basket gap", "C4841D"),
    ]
    chart = chart_card_style()
    zones = [
        '<zone forceUpdate="true" h="7000" id="10" type-v2="text" w="56000" x="1500" y="400">'
        '<formatted-text>'
        '<run fontcolor="#3C2A4D" fontsize="22" bold="true">Gift wholesale</run>'
        "</formatted-text>"
        f"{tile_style('F7F3EC')}</zone>",
        '<zone forceUpdate="true" h="4500" id="15" type-v2="text" w="56000" x="1500" y="6800">'
        '<formatted-text>'
        '<run fontcolor="#6B5A78" fontsize="12">The UK has the invoices. Overseas has the basket.</run>'
        "</formatted-text>"
        f"{tile_style('F7F3EC')}</zone>",
        '<zone h="5000" id="11" mode="compact" param="[Parameters].[Parameter 1]" type-v2="paramctrl" w="18000" x="62000" y="800">' + zone_style() + "</zone>",
        '<zone h="5000" id="12" mode="compact" param="[Parameters].[Parameter 2]" type-v2="paramctrl" w="18000" x="81000" y="800">' + zone_style() + "</zone>",
        *cards,
        f'<zone h="30000" id="20" name="{q(names[0])}" w="52000" x="800" y="27500">{chart}</zone>',
        f'<zone h="30000" id="21" name="{q(names[1])}" w="44000" x="54800" y="27500">{chart}</zone>',
        f'<zone h="38000" id="22" name="{q(names[2])}" w="47000" x="800" y="59000">{chart}</zone>',
        f'<zone h="38000" id="23" name="{q(names[3])}" w="49000" x="49800" y="59000">{chart}</zone>',
    ]
    inner = "\n".join(zones)
    return f'''<dashboard name="Overview">
      <style>
        <style-rule element="dash-container"><format attr="background-color" value="#F7F3EC" /></style-rule>
      </style>
      <size maxheight="900" maxwidth="1200" minheight="900" minwidth="1200" />
      <datasources><datasource name="Parameters" /></datasources>
      <zones><zone h="100000" id="4" type-v2="layout-basic" w="100000" x="0" y="0">{inner}{tile_style("F7F3EC")}</zone></zones>
    </dashboard>'''


def dashboard(name: str, title: str, sheets: list[tuple[str, int, int, int, int]], caption: str) -> str:
    zones = [
        f'<zone forceUpdate="true" h="7000" id="10" type-v2="text" w="98400" x="800" y="800"><formatted-text><run fontcolor="#3C2A4D" fontsize="18">{q(title)}</run></formatted-text>{zone_style()}</zone>',
        '<zone h="6000" id="11" mode="compact" param="[Parameters].[Parameter 1]" type-v2="paramctrl" w="24000" x="800" y="8000">' + zone_style() + "</zone>",
        '<zone h="6000" id="12" mode="compact" param="[Parameters].[Parameter 2]" type-v2="paramctrl" w="24000" x="25200" y="8000">' + zone_style() + "</zone>",
        '<zone h="6000" id="13" mode="compact" param="[Parameters].[Parameter 3]" type-v2="paramctrl" w="24000" x="49600" y="8000">' + zone_style() + "</zone>",
    ]
    next_id = 20
    for sheet_name, x, y, w, h in sheets:
        zones.append(f'<zone h="{h}" id="{next_id}" name="{q(sheet_name)}" w="{w}" x="{x}" y="{y}">{zone_style()}</zone>')
        next_id += 1
    zones.append(
        f'<zone forceUpdate="true" h="8000" id="{next_id}" type-v2="text" w="98400" x="800" y="90000">'
        f'<formatted-text><run fontsize="12">{q(caption)}</run></formatted-text>{zone_style()}</zone>'
    )
    inner = "\n".join(zones)
    return f'''<dashboard name="{q(name)}">
      <style /><size maxheight="900" maxwidth="1200" minheight="900" minwidth="1200" />
      <datasources><datasource name="Parameters" /></datasources>
      <zones><zone h="100000" id="4" type-v2="layout-basic" w="100000" x="0" y="0">{inner}{zone_style()}</zone></zones>
    </dashboard>'''


def dashboard_window(name: str, sheets: list[str]) -> str:
    views = "\n".join(f'<viewpoint name="{q(sheet)}" />' for sheet in sheets)
    return (
        f'<window class="dashboard" name="{q(name)}">'
        f"<viewpoints>{views}</viewpoints>"
        f'<active id="4" />'
        f"<device-preview />"
        f"</window>"
    )


SHEETS = [
    ("Basket by country", "country_focus", "Revenue per invoice. Overseas markets sit above the UK.", "Bar", "horizontal", "C65D3B", "Basket"),
    ("Revenue by month", "month_label", "November is the peak. December 2010 is nine days, not a collapse.", "Area", "vertical", "1F6A8A", "Sales revenue"),
    ("Basket by market", "market", "The overseas column is the value. The UK column is the count.", "Bar", "vertical", "2E7D57", "Basket"),
    ("Revenue by market", "market", "Total sales revenue. Here the UK bar is the long one.", "Bar", "horizontal", "6E4B7A", "Sales revenue"),
    ("Revenue by customer ID", "customer_recorded", "Revenue with a customer ID, and revenue with none.", "Bar", "vertical", "C4841D", "Sales revenue"),
]
MAPS = [
    ("Map of invoices", "Invoice map. The United Kingdom is the large mark.", "Invoices", "C65D3B"),
    ("Map of basket", "Basket map. Ireland and the Netherlands lead.", "Basket", "2E7D57"),
]


def augment(frame: pd.DataFrame) -> pd.DataFrame:
    """Names Tableau can place on a country map. Unknown labels are left blank."""
    rename = {"EIRE": "Ireland", "USA": "United States", "RSA": "South Africa", "Korea": "South Korea"}
    skip = {"Unspecified", "Channel Islands", "West Indies"}
    out = frame.copy()
    out["map_country"] = [None if country in skip else rename.get(country, country) for country in out["Country"]]
    return out


def workbook_xml(frame: pd.DataFrame) -> str:
    _relation, semantic_cols = column_defs(list(frame.columns))
    months = ["All months"] + sorted(frame["month_label"].dropna().unique())
    parameters = "\n".join([
        parameter(1, "Market", "All markets", ["All markets", "United Kingdom", "Overseas"]),
        parameter(2, "Month", "All months", months),
        parameter(3, "Customer ID", "All customer IDs", ["All customer IDs", "Recorded", "Missing"]),
    ])
    include = f'''<column datatype="string" name="[Include row]" role="dimension" type="nominal">
        <calculation class="tableau" formula="{INCLUDE}" />
      </column>
      <column datatype="real" default-format="n#,##0.00" name="[Basket]" role="measure" type="quantitative">
        <calculation class="tableau" formula="SUM([revenue]) / COUNT([Invoice])" />
      </column>
      <column datatype="real" default-format="n#,##0.00" name="[Sales revenue]" role="measure" type="quantitative">
        <calculation class="tableau" formula="SUM([revenue])" />
      </column>
      <column datatype="integer" default-format="n#,##0" name="[Invoices]" role="measure" type="quantitative">
        <calculation class="tableau" formula="COUNT([Invoice])" />
      </column>'''
    names = [spec[0] for spec in SHEETS] + [spec[0] for spec in MAPS]
    sheets_xml = "\n".join(worksheet(*spec) for spec in SHEETS)
    sheets_xml += "\n" + "\n".join(map_worksheet(*spec) for spec in MAPS)
    dashboards = "\n".join([
        overview_dashboard(names),
        dashboard(
            "Story 1 Country baskets",
            "Story point 1. The overseas basket is the finding",
            [(names[6], 800, 16000, 48000, 70000), (names[0], 50000, 16000, 48000, 70000)],
            "United Kingdom: 19,290 invoices, basket £456.83, 92.45% of lines and 85.79% of revenue. Overseas: 1,661 invoices, basket £878.66. Netherlands £1,991.00 on 135 invoices. EIRE £1,094.57 on 348 invoices.",
        ),
        dashboard(
            "Story 2 The year",
            "Story point 2. November is the peak. December 2010 is nine days",
            [(names[1], 800, 16000, 98400, 70000)],
            "November 2010 sales revenue is £1,464,293.14. February 2010 is £551,504.73. December 2010 is £437,631.02 and the file ends on 9 December, so that month is not a failed Christmas.",
        ),
        dashboard(
            "Story 3 Executive challenge",
            "Story point 3. The UK claim explains the revenue total, not the basket",
            [(names[2], 800, 16000, 48000, 70000), (names[3], 50000, 16000, 48000, 70000)],
            "Management said the UK drives the business because UK lines are almost the whole file. The revenue bar agrees: the UK is £8.81 million. The basket bar does not: £456.83 against £878.66 overseas. The gap is £421.83.",
        ),
        dashboard(
            "Story 4 Missing customer ID",
            "Story point 4. A retention programme cannot see 14.35% of revenue",
            [(names[4], 800, 16000, 98400, 70000)],
            "Customer ID is missing on 20.57% of sales lines and 14.35% of sales revenue, £1,473,528.92. Among 4,312 identified customers, the top 43 account for 28.58% of identified revenue.",
        ),
        dashboard(
            "Story 5 What else was tested",
            "Story point 5. Three cleaning changes move the pounds and leave the action",
            [(names[0], 800, 16000, 48000, 70000), (names[4], 50000, 16000, 48000, 70000)],
            "Duplicates put back: UK £458.57, overseas £879.07. Quantity fence of 28.5 removed: UK £332.37, overseas £508.64. Merchandise only: UK £443.60, overseas £878.03. None reverses the comparison.",
        ),
    ])
    windows = "\n".join(window_for_sheet(name) for name in names)
    windows += "\n" + "\n".join([
        dashboard_window("Overview", [names[0], names[1], names[2], names[3]]),
        dashboard_window("Story 1 Country baskets", [names[6], names[0]]),
        dashboard_window("Story 2 The year", [names[1]]),
        dashboard_window("Story 3 Executive challenge", [names[2], names[3]]),
        dashboard_window("Story 4 Missing customer ID", [names[4]]),
        dashboard_window("Story 5 What else was tested", [names[0], names[4]]),
    ])
    return f'''<?xml version='1.0' encoding='utf-8' ?>
<workbook original-version='18.1' source-build='2024.1.0 (20241.24.0105.1212)' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <document-format-change-manifest />
  <preferences />
  <datasources>
    <datasource hasconnection='false' inline='true' name='Parameters' version='18.1'>{parameters}</datasource>
    <datasource caption='Sales cohort' inline='true' name='{DS}' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='analysis_cohort' name='{HYPER_NAME}'>
            <connection authentication='auth-none' class='hyper' dbname='{EXTRACT_DB}' schema='Extract' tablename='Extract' username='' />
          </named-connection>
        </named-connections>
        <relation connection="{HYPER_NAME}" name="Extract" table="[Extract].[Extract]" type="table" />
      </connection>
      {semantic_cols}
      {include}
      <extract count='-1' enabled='true' units='records'>
        <connection authentication='auth-none' class='hyper' dbname='{EXTRACT_DB}' schema='Extract' tablename='Extract' update-time='12/17/2026 01:40:00 PM' username=''>
          <relation name='Extract' table='[Extract].[Extract]' type='table' />
        </connection>
      </extract>
      <layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' dim-percentage='0.5' measure-percentage='0.4' />
    </datasource>
  </datasources>
  <worksheets>{sheets_xml}</worksheets>
  <dashboards>{dashboards}</dashboards>
  <windows saved-dpi-scale-factor='1.0' source-height='30'>{windows}</windows>
</workbook>
'''


def write_extract(frame: pd.DataFrame, hyper_path: Path) -> None:
    import math

    from tableauhyperapi import (
        Connection,
        CreateMode,
        HyperProcess,
        Inserter,
        Nullability,
        SqlType,
        TableDefinition,
        TableName,
        Telemetry,
    )

    hyper_path.parent.mkdir(parents=True, exist_ok=True)
    if hyper_path.exists():
        hyper_path.unlink()
    columns = []
    for name in frame.columns:
        if name in INTEGER_COLUMNS:
            kind = SqlType.big_int()
        elif name in REAL_COLUMNS:
            kind = SqlType.double()
        else:
            kind = SqlType.text()
        columns.append(TableDefinition.Column(name, kind, Nullability.NULLABLE))
    table = TableDefinition(TableName("Extract", "Extract"), columns)

    def cell(name: str, value):
        if value is None or (isinstance(value, float) and math.isnan(value)):
            return None
        if isinstance(value, str) and value == "":
            return None
        if name in INTEGER_COLUMNS:
            return int(value)
        if name in REAL_COLUMNS:
            return float(value)
        return str(value)

    with HyperProcess(telemetry=Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as hyper:
        with Connection(hyper.endpoint, str(hyper_path), CreateMode.CREATE_AND_REPLACE) as connection:
            connection.catalog.create_schema("Extract")
            connection.catalog.create_table(table)
            with Inserter(connection, table) as inserter:
                for row in frame.itertuples(index=False, name=None):
                    inserter.add_row([cell(name, value) for name, value in zip(frame.columns, row)])
                inserter.execute()


def main() -> None:
    frame = augment(pd.read_csv(CSV))
    xml = workbook_xml(frame)
    staging = ROOT / "outputs" / "tableau_pack"
    if staging.exists():
        shutil.rmtree(staging)
    hyper_path = staging / "Data" / "Extracts" / "analysis_cohort.hyper"
    write_extract(frame, hyper_path)
    twb_name = "st20371830_DAS7000_PORT.twb"
    (staging / twb_name).write_text(xml, encoding="utf-8")
    if TWBX.exists():
        TWBX.unlink()
    with zipfile.ZipFile(TWBX, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(staging / twb_name, twb_name)
        archive.write(hyper_path, EXTRACT_DB)
    try:
        from build_pptx_deck import write_deck
    except ImportError:
        from src.build_pptx_deck import write_deck
    write_deck(PPTX)
    print("WROTE", TWBX, TWBX.stat().st_size)
    print("WROTE", PPTX, PPTX.stat().st_size)


if __name__ == "__main__":
    main()

"""Build index.html, the project showcase page.

Run:  .venv/bin/python build_showcase.py

Code and outputs come from Airline_Loyalty_Program.ipynb and chart data from the CSV files,
so re-running this keeps the page in step with the project. Design files are in showcase/.
"""
import base64
import html
import io
import json
import re

import pandas as pd
from PIL import Image
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import DaxLexer, PythonLexer

from loyalty_dashboard import F, HERE, MONTHLY, TYPES

SRC = HERE / "showcase"
DATASET_URL = "https://maven-datasets.s3.amazonaws.com/Airline+Loyalty+Program/Airline+Loyalty+Program.zip"
NAV = [("dataset", "Dataset"), ("brief", "Brief"), ("objective-1", "Objective 1"), ("objective-2", "Objective 2"),
       ("objective-3", "Objective 3"), ("dashboard", "Dashboard"), ("answer", "Answer")]
TABLES = [("Customer Loyalty History", "members"), ("Customer Flight Activity", "monthly records"), ("Calendar", "days")]
DOWN = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" '
        'aria-hidden="true"><path d="M12 4v11M7 10.5l5 5 5-5M5 20h14"/></svg>')
PLANE = "M22 0C22-2.5 17-3 14-3H5L-4-16H-8L-3-3H-11L-15-8H-18L-16 0L-18 8H-15L-11 3H-3L-8 16H-4L5 3H14C17 3 22 2.5 22 0Z"
ROUTE = ('<div class="route" aria-hidden="true"><svg viewBox="0 0 1600 96" fill="none"><path d="M-40 60C220 10 420 90 700 48S1240 12 1640 56" '
         'stroke="rgba(143,196,189,.4)" stroke-width="1.5" stroke-dasharray="3 9" stroke-linecap="round"/></svg></div>')

# ---------------------------------------------------------------- notebook
NOTEBOOK = json.loads((HERE / "Airline_Loyalty_Program.ipynb").read_text())["cells"]
CELLS = [c for c in NOTEBOOK if c["cell_type"] == "code"]
DAX = re.findall(r"```dax\n(.*?)```", "\n".join("".join(c["source"]) for c in NOTEBOOK if c["cell_type"] == "markdown"), re.S)


def source(c):
    return "".join(c["source"])


def cell(start):
    """The one code cell containing this text."""
    found = [c for c in CELLS if start in source(c)]
    assert len(found) == 1, f"{len(found)} cells contain {start!r}"
    return found[0]


def data_uri(data, kind):
    return f"data:image/{kind};base64," + base64.b64encode(data).decode()


def file_uri(name, kind):
    return data_uri((SRC / name).read_bytes(), kind)


def code_panel(text, title="Python", lexer=PythonLexer):
    body = highlight(text.strip(), lexer(), HtmlFormatter(nowrap=True)).rstrip()
    return (f'<div class="code"><header>{title}<button class="copy" type="button">Copy</button></header>'
            f'<pre tabindex="0" aria-label="{title} code">{body}</pre></div>')


def dax(start):
    """The DAX block that begins with this measure."""
    return code_panel(next(d for d in DAX if d.startswith(start + " =")), "DAX", DaxLexer)


def outputs(c, alt=""):
    parts = []
    for out in c["outputs"]:
        data = out.get("data", {})
        if out["output_type"] == "stream":
            parts.append(f'<pre tabindex="0" aria-label="Output">{html.escape("".join(out["text"]).strip())}</pre>')
        elif "image/png" in data:
            image = Image.open(io.BytesIO(base64.b64decode(data["image/png"]))).convert("RGB")
            buffer = io.BytesIO()
            image.save(buffer, "WEBP", quality=88)
            parts.append(f'<img src="{data_uri(buffer.getvalue(), "webp")}" width="{image.width}" height="{image.height}" loading="lazy" alt="{alt}">')
        elif "text/html" in data:
            table = re.search(r"<table.*</table>", "".join(data["text/html"]), re.S)[0]
            clean = re.sub(r' (border|class|style)="[^"]*"', "", table)
            parts.append(f'<div class="tbl" tabindex="0" role="region" aria-label="Output table">{clean}</div>')
        elif "text/plain" in data:
            parts.append(f'<pre tabindex="0" aria-label="Output">{html.escape("".join(data["text/plain"]))}</pre>')
    return f'<div class="out"><span>Output</span>{"".join(parts)}</div>' if parts else ""


def full(start, alt=""):
    c = cell(start)
    return code_panel(source(c)) + outputs(c, alt)


def more(title, *panels):
    return f'<details class="more"><summary>{title}</summary><div class="how">{"".join(panels)}</div></details>'


def task(title, text, *panels):
    tick = ('<svg class="tick" viewBox="0 0 28 28" fill="none" aria-hidden="true"><circle cx="14" cy="14" r="13" stroke="#48747a" stroke-width="2"/>'
            '<path pathLength="1" d="M8 14.5l4 4 8-9" stroke="#dcc48d" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return (f'<article class="task rv"><div class="what"><div class="q">{tick}<h3>{title}</h3></div><p>{text}</p></div>'
            f'<div class="how">{"".join(panels)}</div></article>')


def tasks():
    """Task wording as given in the project, beside the notebook code that answers it."""
    one = [
        task("Explore and QA the data, and ensure that column headers and data types are accurate",
             "Two types needed fixing: dates stored as text, and cancellation dates stored as decimals. The keys are sound. Salary is missing for every College-educated member and negative for 20 others, but no objective uses it.",
             more("Loading the tables and profiling every column", full("calendar = pd.read_csv"), full("def profile")),
             full("calendar = calendar.apply"), full("checks = {")),
        task("Add columns to the Customer Loyalty History table to calculate the enrollment start of month and cancellation start of month",
             "One helper turns a year and a month into the first day of that month. Members who never cancelled stay blank, and a check confirms that nobody cancels before enrolling.",
             full("def month_start")),
        task("Add a column to Customer Flight Activity to calculate the flight booked start of month",
             "The same helper does this one, so all three date columns follow the same rule.",
             full('activity["Flight Booked Start of Month"] = month_start')),
        task("Add a binary column to Customer Loyalty History to flag if a customer has canceled",
             "A cancellation date means 1 and a blank means 0. Adding up the flag then counts the cancellations.",
             full('loyalty["Cancelled Flag"] = ')),
    ]
    two = [
        task("Build a data model to connect the Calendar, Customer Loyalty History and Customer Flight Activity tables all the “start of month” fields",
             "Each relationship becomes a checked join. If a member number ever repeated, or a month were missing from the Calendar, the notebook would stop with an error.",
             full("flights = activity.merge")),
        task("Create DAX measures to calculate total enrollments (based on loyalty number) and total flights booked (based on flight activity). BONUS: Create a measures table!",
             "I wrote each measure twice: in DAX for Power BI and in pandas for this analysis. The measures table has one row per calendar month and one column per measure.",
             dax("Total Enrollments"), full("measures = pd.DataFrame(index=months)")),
        task("Create measures to calculate total cancellations and net loyalty members (new – canceled)",
             "Cancellations use the cancellation date, not the enrollment date, so each one lands in the month it happened.",
             dax("Total Cancellations"), full('measures["Total Cancellations"] =')),
        task("Create a measure to calculate the running total of net loyalty members over time",
             "The last month has to equal the number of members who never cancelled. It does: 14,670.",
             dax("Running Total Net Members"), full(".cumsum()")),
        task("Create measures to calculate flights booked by loyalty members (based on start of month) and flights booked by loyalty members the previous year",
             "Some customers booked flights before they joined. Those 8,251 flights were not loyalty flights, so the measure starts counting in the enrollment month.",
             dax("Loyalty Flights Booked"), full("is_member =")),
    ]
    three = [
        task("Insert line charts to show total enrollments and cancellations by month. What patterns or trends do you notice?",
             "Enrollments held at about 200 a month for five years, then jumped to 295, 330 and 346 during the promotion. They did not slump afterward. Cancellations have climbed every year as the program has grown.",
             more("Chart styles shared by every chart", code_panel(source(cell("def chart(title")))),
             full('chart("Enrollments and cancellations', "Line chart of monthly enrollments and cancellations, 2012 to 2018, with enrollments peaking at 346 in April 2018")),
        task("Insert column charts to show net loyalty members and the running total of net loyalty members by month. BONUS: Add a date hierarchy to show a yearly or quarterly view.",
             "Net growth had slowed every year since 2013. The promotion turned that around: 2018 added 2,365 net members, the most of any year.",
             full("for column, title, height", "Column chart of loyalty members by month"), full("def roll_up", "Column charts of net members and the running total by year")),
        task("Insert a line chart to show loyalty member flights booked for the current and previous year, trended by month. Adjust layout &amp; formatting for clarity.",
             "The two years track each other until April. From May to August, 2018 runs 44% to 48% ahead.",
             full("flights_2018 =", "Line chart of loyalty flights booked by month in 2018 and 2017, with 2018 peaking at 37,699 in July")),
        task("Insert a stacked column chart to show loyalty member flights booked by enrollment type, trended by month, and add a slicer to filter the page by enrollment type",
             'The promotion members are the orange layer. The slicer is the row of Enrollment type buttons in the <a href="#dashboard">live dashboard</a>, which filters the whole page.',
             full("by_type =", "Stacked columns of loyalty flights booked by enrollment type, January 2017 to December 2018")),
        task("Based on your analysis, how would you summarize the promotion’s impact to NLA leadership, in terms of enrollment volume and loyalty flights booked?",
             'I compared the promotion with the same months of 2017, then checked how much its members fly and whether they stay. The <a href="#answer">answer is below</a>.',
             full("def compare"), full("def active_members")),
    ]
    return "".join(one), "".join(two), "".join(three)


# ---------------------------------------------------------------- data
def preview(rows=8):
    """Tabs with the first rows of each raw file, every column."""
    tabs, panels = [], []
    for n, (name, unit) in enumerate(TABLES):
        df = pd.read_csv(HERE / f"{name}.csv", encoding="utf-8-sig", dtype=str)
        head = "".join(f'<th scope="col">{html.escape(c)}</th>' for c in df.columns)
        body = "".join("<tr>" + "".join(
            f'<th scope="row">{html.escape(v)}</th>' if i == 0 else '<td class="blank">blank</td>' if pd.isna(v) else f"<td>{html.escape(v)}</td>"
            for i, v in enumerate(row)) + "</tr>" for row in df.head(rows).itertuples(index=False))
        tabs.append(f'<button class="chip" type="button" role="tab" id="tab{n}" aria-controls="tp{n}" aria-selected="{str(n == 0).lower()}" tabindex="{0 if n == 0 else -1}">{name}</button>')
        panels.append(f'<div role="tabpanel" id="tp{n}" aria-labelledby="tab{n}"{"" if n == 0 else " hidden"}><p class="cap">{name}.csv: first {rows} of {len(df):,} {unit}, {df.shape[1]} columns</p>'
                      f'<div class="sheet" tabindex="0" role="region" aria-label="{name} preview, scrolls sideways"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div></div>')
    return f'<div class="chips" role="tablist" aria-label="Tables in the dataset">{"".join(tabs)}</div>{"".join(panels)}'


def example_members():
    """Real rows for the boarding pass: one of each kind."""
    df = pd.read_csv(HERE / "Customer Loyalty History.csv", encoding="utf-8-sig")
    promo, gone = df["Enrollment Type"].eq("2018 Promotion"), df["Cancellation Year"].notna()
    picks = [("Cancelled", ~promo & gone), ("Active", ~promo & ~gone), ("Promotion, active", promo & ~gone), ("Promotion, cancelled", promo & gone)]
    out = []
    for label, rows in picks:
        r = df[rows].iloc[0]
        left = pd.notna(r["Cancellation Year"])
        out.append({"label": label, "id": int(r["Loyalty Number"]), "city": f"{r['City']}, {r['Province']}", "card": r["Loyalty Card"], "type": r["Enrollment Type"],
                    "enrolled": [int(r["Enrollment Year"]), int(r["Enrollment Month"])],
                    "cancelled": [int(r["Cancellation Year"]), int(r["Cancellation Month"])] if left else None})
    return out


def page_data():
    joined, left, flights = (MONTHLY[k] for k in ("Enrollments", "Cancellations", "Flights"))
    total = joined.sum(axis=1), left.sum(axis=1)
    # Members who joined by this month and had not cancelled before it
    active = joined.cumsum() - left.cumsum().shift(1, fill_value=0)
    rate = (flights / active).loc["2018-05":]
    summer = flights.loc["2018-06":"2018-08"].sum() / active.loc["2018-06":"2018-08"].sum()
    times = summer["2018 Promotion"] / summer["Standard"]
    assert round(times) == 4, times
    raw = pd.read_csv(HERE / "Customer Flight Activity.csv", encoding="utf-8-sig")

    cohort = {y: left.loc[f"{y}"] for y in (2017, 2018)}
    promo_left = cohort[2018]["2018 Promotion"].sum() / joined["2018 Promotion"].sum()
    findings = [(f"+{F['signups'] / F['signups_2017'] - 1:.0%}", f"sign-ups in February to April 2018, from {F['signups_2017']:,} in the same months of 2017 to {F['signups']:,}."),
                (f"{F['summer_promo'] / (F['summer'] - F['summer_2017']):.0%}", "is how much of the summer increase in flights the promotion members account for."),
                (f"{promo_left:.1%}", "of promotion members cancelled by December, in line with 12.1% for the 2017 group.")]
    data = {"months": [f"{m:%Y-%m}" for m in MONTHLY.index], "joined": total[0].tolist(), "left": total[1].tolist(),
            "flights": flights.sum(axis=1).tolist(),
            "booked": raw.groupby(["Year", "Month"])["Total Flights"].sum().tolist(),
            "rate": {t: rate[t].round(3).tolist() for t in TYPES}, "members": example_members(), "plane": PLANE}
    return {
        "data": json.dumps(data, separators=(",", ":")).replace("<", "\\u003c"), "preview": preview(),
        "findings": "".join(f"<li><b>{v}</b>{t}</li>" for v, t in findings),
        "signups": f"{F['signups'] / F['signups_2017'] - 1:.0%}", "flights": f"{F['summer'] / F['summer_2017'] - 1:.0%}",
        "bars": "".join(
            f'<figure><figcaption>{title}</figcaption>' + "".join(
                f'<div class="hb {kind}"><span>{year}</span><i style="--w:{v / now:.4f}"></i><b>{v:,}</b></div>' for year, v, kind in ((2017, then, "was"), (2018, now, "now")))
            + "</figure>" for title, then, now in (("Enrollments, February to April", F["signups_2017"], F["signups"]),
                                                    ("Loyalty flights booked, June to August", F["summer_2017"], F["summer"]))),
    }


def build():
    one, two, three = tasks()
    values = page_data() | {
        "css": (SRC / "style.css").read_text(), "js": (SRC / "app.js").read_text(),
        "photo": file_uri("photo.jpg", "jpeg"), "python": file_uri("python.png", "png"), "logo": file_uri("logo.png", "png"),
        "nav": "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in NAV),
        "down": DOWN, "route": ROUTE, "dataset_url": DATASET_URL, "tasks1": one, "tasks2": two, "tasks3": three,
    }
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], (SRC / "template.html").read_text())
    (HERE / "index.html").write_text(page, encoding="utf-8")
    print(f"Wrote index.html ({len(page) / 1e3:,.0f} KB)")


if __name__ == "__main__":
    build()

"""Airline Loyalty Program: the Python (Dash) version of the dashboard.

Run:   .venv/bin/python loyalty_dashboard.py
Open:  http://127.0.0.1:8052

build_html.py imports the data and text below, so the HTML version shows the same numbers.
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import ALL, Dash, Input, Output, State, ctx, html, dcc

HERE = Path(__file__).resolve().parent
TYPES = ["Standard", "2018 Promotion"]
COLORS = {"Enrollments": "#6a4ce2", "Cancellations": "#ec4647", "Net members": "#00b894", "Running total": "#00b894",
          "Standard": "#257de0", "2018 Promotion": "#f47230", "2018": "#191919", "2017": "#9c9c9c"}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'
FILTERS = {"type": ["All members", *TYPES], "period": ["All dates", "2017–2018", "2018"], "view": ["Month", "Quarter", "Year"]}
FIRST_MONTH = {"All dates": "2012-04", "2017–2018": "2017-01", "2018": "2018-01"}


# ---------------------------------------------------------------- data
def month_start(year, month):
    return pd.to_datetime(pd.DataFrame({"year": year, "month": month, "day": 1}))


def load_monthly():
    """One row per month; columns are (measure, enrollment type)."""
    members = pd.read_csv(HERE / "Customer Loyalty History.csv", encoding="utf-8-sig")
    activity = pd.read_csv(HERE / "Customer Flight Activity.csv", encoding="utf-8-sig")
    members["Enrolled"] = month_start(members["Enrollment Year"], members["Enrollment Month"])
    members["Cancelled"] = month_start(members["Cancellation Year"], members["Cancellation Month"])
    activity["Booked"] = month_start(activity["Year"], activity["Month"])

    flights = activity.merge(members[["Loyalty Number", "Enrollment Type", "Enrolled"]], on="Loyalty Number", validate="m:1")
    # A flight counts as a loyalty flight from the month the customer enrolled
    flights = flights[flights["Booked"] >= flights["Enrolled"]]

    months = pd.date_range(f"{FIRST_MONTH['All dates']}-01", "2018-12-01", freq="MS")
    tables = {
        "Enrollments": members.groupby(["Enrolled", "Enrollment Type"]).size().unstack(),
        "Cancellations": members.groupby(["Cancelled", "Enrollment Type"]).size().unstack(),
        "Flights": flights.groupby(["Booked", "Enrollment Type"])["Total Flights"].sum().unstack(),
    }
    return pd.concat({k: t.reindex(months).fillna(0).astype(int)[TYPES] for k, t in tables.items()}, axis=1)


MONTHLY = load_monthly()


def types_in(choice):
    return TYPES if choice == "All members" else [choice]


def membership(choice, period, view):
    """Enrollments, cancellations, net members and running total for each month, quarter or year."""
    out = pd.DataFrame({m: MONTHLY[m][types_in(choice)].sum(axis=1) for m in ("Enrollments", "Cancellations")})
    out["Net members"] = out["Enrollments"] - out["Cancellations"]
    # Accumulate before filtering, so a shorter period still starts from the members already enrolled
    out["Running total"] = out["Net members"].cumsum()
    out = out[out.index >= FIRST_MONTH[period]]
    groups = out.index.to_period(view[0])
    out = out.groupby(groups).agg({"Enrollments": "sum", "Cancellations": "sum", "Net members": "sum", "Running total": "last"})
    out.index = [f"{p:%b %Y}" if view == "Month" else f"Q{p.quarter} {p.year}" if view == "Quarter" else str(p.year) for p in out.index]
    return out


def flights_by_type(choice):
    out = MONTHLY["Flights"].loc["2017":, types_in(choice)]
    return out.set_axis(out.index.strftime("%b %Y"))


def flights_by_year(choice):
    total = MONTHLY["Flights"][types_in(choice)].sum(axis=1)
    return pd.DataFrame({y: total[y].to_numpy() for y in ("2018", "2017")}, index=total["2018"].index.strftime("%b"))


def kpis(choice):
    m, f = membership(choice, "All dates", "Month"), flights_by_year(choice).sum()
    change = f"{f['2018'] / f['2017'] - 1:+.1%}" if f["2017"] else "n/a"
    return {"Total enrollments": f"{m['Enrollments'].sum():,}", "Total cancellations": f"{m['Cancellations'].sum():,}",
            "Net members, Dec 2018": f"{m['Running total'].iloc[-1]:,}", "Loyalty flights, 2018": f"{f['2018']:,}",
            "Change from 2017": change}


def promotion_facts():
    """The figures behind the summary sentence, compared with the same months of 2017."""
    enrolled = MONTHLY["Enrollments"].sum(axis=1)
    flights = MONTHLY["Flights"]
    summer = {y: flights.loc[f"{y}-06":f"{y}-08"].sum() for y in (2017, 2018)}
    return {"signups": enrolled["2018-02":"2018-04"].sum(), "signups_2017": enrolled["2017-02":"2017-04"].sum(),
            "summer": summer[2018].sum(), "summer_2017": summer[2017].sum(), "summer_promo": summer[2018]["2018 Promotion"]}


F = promotion_facts()
TITLE = "Northern Lights Air Loyalty Program"
LEDE = (f"The February to April 2018 promotion signed up {F['signups']:,} members, "
        f"{F['signups'] / F['signups_2017'] - 1:.0%} more than joined in the same months of 2017. "
        f"Loyalty members then booked {F['summer'] / F['summer_2017'] - 1:.0%} more flights in June to August than a year earlier, "
        f"and promotion members account for {F['summer_promo'] / (F['summer'] - F['summer_2017']):.0%} of that increase.")
# key: (title, note, full width, series)
CHARTS = {
    "trend": ("Enrollments and cancellations", "New and cancelled memberships in each period.", True, ["Enrollments", "Cancellations"]),
    "net": ("Net loyalty members", "Enrollments minus cancellations in each period.", False, ["Net members"]),
    "running": ("Running total of net loyalty members", "Members at the end of each period, counted from April 2012.", False, ["Running total"]),
    "yoy": ("Loyalty flights booked, 2018 and 2017", "Flights booked by members from their enrollment month onward.", True, ["2018", "2017"]),
    "types": ("Loyalty flights booked by enrollment type", "Monthly, January 2017 to December 2018.", True, TYPES),
}
NOTES = ("Flight records cover 2017 and 2018 only. Loyalty flights leave out 8,251 flights booked before the customer’s enrollment month. "
         "The shaded band marks the promotion, February to April 2018. "
         "Promotion members have no 2017 flights to compare with, because they all joined in 2018.")


# ---------------------------------------------------------------- charts
def draw(data, key):
    """Lines for trend and yoy, columns for the rest."""
    lines, n = key in ("trend", "yoy"), len(data)
    fig = go.Figure()
    # Lines drawn last sit on top, so the first series goes last
    for name in data.columns[::-1] if lines else data.columns:
        hover = "<b>%{y:,}</b> " + name + "<extra></extra>"
        if lines:
            fig.add_scatter(x=data.index, y=data[name], name=name, mode="lines+markers" if n < 13 else "lines",
                            line=dict(color=COLORS[name], width=2), marker=dict(size=8, line=dict(color="#fff", width=2)), hovertemplate=hover)
        else:
            fig.add_bar(x=data.index, y=data[name], name=name, marker_color=COLORS[name], width=min(0.8, 24 * n / 1100),
                        marker_line=dict(color="#fff", width=1 if len(data.columns) > 1 else 0), hovertemplate=hover)
    promo = [i for i, x in enumerate(data.index) if x in ("Feb 2018", "Mar 2018", "Apr 2018") or (key == "yoy" and x in ("Feb", "Mar", "Apr"))]
    if promo:
        fig.add_vrect(x0=promo[0] - 0.5, x1=promo[-1] + 0.5, fillcolor=INK, opacity=0.07, line_width=0, layer="below")
    totals = data[data.columns[0]] if lines else data.sum(axis=1)
    mark = totals.index[-1] if key == "running" else totals.idxmax()
    fig.add_annotation(x=mark, y=totals[mark], text=f"{totals[mark]:,}", showarrow=False, yshift=12,
                       xanchor="right" if key == "running" else "center", xshift=8 if key == "running" else 0, font=dict(size=13, color=INK))
    fig.update_layout(barmode="stack", showlegend=False, hovermode="x unified", height=300, margin=dict(l=48, r=12, t=20, b=28),
                      plot_bgcolor="#fff", paper_bgcolor="#fff", font=dict(family=FONT, size=12, color=INK2),
                      hoverlabel=dict(bgcolor="#fff", bordercolor=AXIS, font=dict(color=INK, size=13)))
    step = next(s for s in (1, 2, 3, 6, 12, 24) if n / s <= 13)
    offset = next((i for i, x in enumerate(data.index) if x.startswith("Jan")), 0) % step if n > 12 else 0
    fig.update_xaxes(type="category", range=[-0.5, n - 0.5], tickvals=list(range(offset, n, step)), tickangle=0,
                     linecolor=AXIS, showgrid=False, showspikes=False, fixedrange=True)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=AXIS, tickformat=",", nticks=6, fixedrange=True)
    if data.min().min() >= 0:
        fig.update_yaxes(range=[0, totals.max() * 1.12])
    return fig


def table(data):
    if len(data.columns) > 1 and data.columns[0] in TYPES:
        data = data.assign(Total=data.sum(axis=1))
    head = html.Tr([html.Th("Period", scope="col"), *[html.Th(c, scope="col") for c in data.columns]])
    return html.Table([html.Thead(head), html.Tbody([html.Tr([html.Td(i), *[html.Td(f"{v:,}") for v in row]])
                                                     for i, row in zip(data.index, data.to_numpy())])])


def legend(columns, blocks):
    items = [html.Span([html.I(style={"background": COLORS[c]}), c]) for c in columns] if len(columns) > 1 else []
    return html.Div(items, className="legend blocks" if blocks else "legend")


# ---------------------------------------------------------------- page
def filter_buttons(name, label):
    return html.Div(className="filter", role="group", **{"aria-label": label}, children=[
        html.Span(label, className="filter-name"),
        html.Div([html.Button(o, id={"filter": name, "value": o}, n_clicks=0) for o in FILTERS[name]], className="options")])


def card(key):
    title, note, wide, _ = CHARTS[key]
    return html.Section(className="card wide" if wide else "card", children=[
        html.H3(title), html.P(note, className="note"), html.Div(id=f"{key}-legend"),
        dcc.Graph(id=f"{key}-chart", config={"displayModeBar": False}),
        html.Details([html.Summary("Show the table"), html.Div(id=f"{key}-table", className="table-wrap")])])


app = Dash(__name__, title=TITLE)
app.layout = html.Main(className="page", children=[
    dcc.Store(id="choice", data={k: v[0] for k, v in FILTERS.items()}),
    html.H1(TITLE), html.P(LEDE, className="lede"),
    html.Div(filter_buttons("type", "Enrollment type"), className="filters"),
    html.Div(id="kpis", className="kpis"),
    html.H2("Membership"),
    html.Div([filter_buttons("period", "Dates"), filter_buttons("view", "View by")], className="filters"),
    html.Div([card(k) for k in ("trend", "net", "running")], className="cards"),
    html.H2("Flights"),
    html.Div([card(k) for k in ("yoy", "types")], className="cards"),
    html.Footer(NOTES, className="note"),
])


@app.callback(Output("choice", "data"), Output({"filter": ALL, "value": ALL}, "className"),
              Input({"filter": ALL, "value": ALL}, "n_clicks"), State("choice", "data"))
def choose(_, choice):
    if ctx.triggered_id:
        choice[ctx.triggered_id["filter"]] = ctx.triggered_id["value"]
    return choice, ["on" if choice[o["id"]["filter"]] == o["id"]["value"] else "" for o in ctx.outputs_list[1]]


@app.callback(Output("kpis", "children"),
              *[Output(f"{k}-{part}", prop) for k in CHARTS for part, prop in
                (("legend", "children"), ("chart", "figure"), ("table", "children"))],
              Input("choice", "data"))
def update(choice):
    members = membership(choice["type"], choice["period"], choice["view"])
    by_year = flights_by_year(choice["type"])
    if not by_year["2017"].any():
        by_year = by_year[["2018"]]
    data = {k: members[CHARTS[k][3]] for k in ("trend", "net", "running")} | {"yoy": by_year, "types": flights_by_type(choice["type"])}
    out = [[html.Div([html.Span(k, className="kpi-label"), html.Span(v, className="kpi-value")], className="kpi")
            for k, v in kpis(choice["type"]).items()]]
    for key, d in data.items():
        out += [legend(d.columns, key == "types"), draw(d, key), table(d)]
    return out


if __name__ == "__main__":
    app.run(port=8052)

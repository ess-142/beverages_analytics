# src/app.py
import pandas as pd
from dash import Dash, dcc, html, Input, Output, callback, dash_table
import plotly.express as px
import dash_bootstrap_components as dbc
from measures import total_revenue, total_cost, total_profit, profit_margin, CALCULATE
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "demo_sales.csv")

# Read data
df = pd.read_csv(DATA_PATH, parse_dates=['date'])
df['month'] = df['date'].dt.to_period('M').dt.to_timestamp()
# Example target settings (you could load these from DB later)
monthly_target_revenue = 15000  # example target per month
overall_target_margin = 0.25

app = Dash(__name__, external_stylesheets=[dbc.themes.SOLAR])

server = app.server

def make_kpi_card(title, value, subtitle):
    return dbc.Card(
        dbc.CardBody([
            html.H6(title, className="card-title"),
            html.H3(value, className="card-value"),
            html.Small(subtitle, className="text-muted")
        ]),
        className="m-1 p-2", style={"minWidth": "12rem"}
    )

app.layout = dbc.Container([
    dbc.Row([
        # ==== SIDEBAR ====
        dbc.Col(
            [
                html.Div([
    html.H3("Beverage Co.", className="sidebar-title"),
    html.Img(
        src="/assets/pf.jpg",   # ✅ Local image in your assets folder
        style={"width": "80px", "marginBottom": "20px", "borderRadius": "50%"}
    ),
                    html.Hr(),
                    dbc.Nav([
                        dbc.NavLink("Overview", href="#", active=True, className="sidebar-link"),
                        dbc.NavLink("KPIs & Performance", href="#", className="sidebar-link"),
                        dbc.NavLink("Regional Sales", href="#", className="sidebar-link"),
                        dbc.NavLink("Products & Channels", href="#", className="sidebar-link"),
                        dbc.NavLink("Data Table", href="#", className="sidebar-link")
                    ], vertical=True, pills=True)
                ], className="sidebar-container")
            ],
            width=2, className="sidebar-column"
        ),

        # ==== MAIN CONTENT ====
        dbc.Col(
            [
                dbc.Container([
                    dbc.Row([
                        dbc.Col(html.H2("Beverage Sales Analytics Dashboard"), width=8),
                        dbc.Col(dbc.Button("Refresh Data", id="refresh-btn", color="primary"),
                                width=4, style={"textAlign": "right"})
                    ], align="center", className="my-2"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Filter by Region"),
                            dcc.Dropdown(options=[{"label": r, "value": r} for r in sorted(df['region'].unique())],
                                         multi=True, id="filter-region")
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Filter by Channel"),
                            dcc.Dropdown(options=[{"label": c, "value": c} for c in sorted(df['channel'].unique())],
                                         multi=True, id="filter-channel")
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Filter by Product"),
                            dcc.Dropdown(options=[{"label": p, "value": p} for p in sorted(df['product_name'].unique())],
                                         multi=True, id="filter-product")
                        ], width=4),
                        dbc.Col([
                            dbc.Label("Date Range"),
                            dcc.DatePickerRange(
                                id='date-range',
                                min_date_allowed=df['date'].min().date(),
                                max_date_allowed=df['date'].max().date(),
                                start_date=df['date'].min().date(),
                                end_date=df['date'].max().date()
                            )
                        ], width=2),
                    ], className="mb-3"),
                    dbc.Row(id="kpi-row", className="mb-3"),
                    dbc.Row([
                        dbc.Col(dcc.Graph(id="revenue-trend"), width=8),
                        dbc.Col(dcc.Graph(id="product-pie"), width=4)
                    ]),
                    dbc.Row([
                        dbc.Col(dcc.Graph(id="region-channel-bar"), width=12)
                    ]),
                    dbc.Row([
                        dbc.Col(html.H5("Sales Table & Export"), width=12)
                    ]),
                    dbc.Row([
                        dbc.Col(dash_table.DataTable(
                            id='sales-table',
                            columns=[{"name": c, "id": c} for c in df.columns],
                            page_size=10,
                            sort_action="native",
                            filter_action="native",
                            style_table={'overflowX': 'auto'}
                        ), width=12)
                    ]),
                    html.Div(id="hidden-div", style={"display": "none"})
                ], fluid=True)
            ],
            width=10
        )
    ])
], fluid=True)


# Callbacks
@app.callback(
    Output("kpi-row", "children"),
    Output("revenue-trend", "figure"),
    Output("product-pie", "figure"),
    Output("region-channel-bar", "figure"),
    Output("sales-table", "data"),
    Input("filter-region", "value"),
    Input("filter-channel", "value"),
    Input("filter-product", "value"),
    Input("date-range", "start_date"),
    Input("date-range", "end_date"),
    Input("refresh-btn", "n_clicks")
)
def update_dashboard(region_vals, channel_vals, product_vals, start_date, end_date, _):
    dff = df.copy()
    # date filter
    if start_date:
        dff = dff[dff['date'] >= pd.to_datetime(start_date)]
    if end_date:
        dff = dff[dff['date'] <= pd.to_datetime(end_date)]
    # region filter
    if region_vals:
        dff = dff[dff['region'].isin(region_vals)]
    if channel_vals:
        dff = dff[dff['channel'].isin(channel_vals)]
    if product_vals:
        dff = dff[dff['product_name'].isin(product_vals)]

    # Measures (mimic DAX using our measures module)
    rev = total_revenue(dff)
    cost = total_cost(dff)
    profit = total_profit(dff)
    margin = profit / rev if rev != 0 else 0

    # Target comparisons
    # Compute monthly revenue and compare to monthly_target_revenue
    month_rev = dff.groupby('month').revenue.sum()
    latest_month = month_rev.index.max() if not month_rev.empty else None
    latest_month_rev = month_rev.loc[latest_month] if latest_month is not None else 0
    diff_target = latest_month_rev - monthly_target_revenue
    pct_target = (diff_target / monthly_target_revenue) if monthly_target_revenue != 0 else 0

    # KPI cards
    kpis = [
        make_kpi_card("Total Revenue", f"${rev:,.2f}", f"Total cost ${cost:,.2f}"),
        make_kpi_card("Total Profit", f"${profit:,.2f}", f"Profit margin {margin:.2%}"),
        make_kpi_card("Latest Month Revenue", f"${latest_month_rev:,.2f}", f"Diff vs target ${diff_target:,.2f} ({pct_target:.2%})"),
    ]

    # revenue trend
    trend = dff.groupby('month').revenue.sum().reset_index()
    if trend.empty:
        fig_trend = {}
    else:
        fig_trend = px.line(trend, x='month', y='revenue', title="Revenue by Month", markers=True)
        # add target line
        fig_trend.add_hline(y=monthly_target_revenue, line_dash="dash", annotation_text="Monthly Target")

    # product pie
    prod = dff.groupby('product_name').revenue.sum().reset_index()
    if prod.empty:
        fig_pie = {}
    else:
        fig_pie = px.pie(prod, names='product_name', values='revenue', title="Revenue by Product")

    # region-channel bar
    regch = dff.groupby(['region','channel']).revenue.sum().reset_index()
    if regch.empty:
        fig_bar = {}
    else:
        fig_bar = px.bar(regch, x='region', y='revenue', color='channel', barmode='group',
                         title='Revenue by Region and Channel')

    # table data (convert to dicts)
    table_data = dff.sort_values(['date'], ascending=False).to_dict('records')

    return kpis, fig_trend, fig_pie, fig_bar, table_data

if __name__ == "__main__":
    app.run(debug=True, port=8050)



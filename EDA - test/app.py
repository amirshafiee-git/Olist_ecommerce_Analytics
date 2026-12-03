import sys
from pathlib import Path

import pandas as pd
from dash import Dash, dcc, html, dash_table, Input, Output, State
from dash.exceptions import PreventUpdate

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import data
import pages
import figures as F

DATA = data.load_data()

MIN_DATE = DATA["orders"]["purchase_date"].min().date().isoformat()
MAX_DATE = DATA["orders"]["purchase_date"].max().date().isoformat()

STATUSES = sorted(DATA["orders"]["order_status"].dropna().unique())
PAYMENT_TYPES = sorted(DATA["payments"]["payment_type"].dropna().unique())
STATES = sorted(DATA["orders"]["customer_state"].dropna().unique())
CATEGORIES = sorted(DATA["items"]["category"].dropna().unique())
SELLER_STATES = sorted(DATA["items"]["seller_state"].dropna().unique())
ORIGINS = sorted(DATA["acquisitions"]["origin"].dropna().unique())
SEGMENTS = sorted(DATA["acquisitions"]["business_segment"].dropna().unique())

DEFAULT_FILTERS = {
    "start": MIN_DATE,
    "end": MAX_DATE,
    "statuses": None,
    "payment_types": None,
    "states": None,
    "categories": None,
    "seller_states": None,
    "origins": None,
    "segments": None
}

PAGE_MAP = {
    "overview": pages.overview,
    "quality": pages.quality,
    "sales": pages.sales,
    "customers": pages.customers,
    "sellers": pages.sellers,
    "payments": pages.payments,
    "delivery": pages.delivery,
    "reviews": pages.reviews,
    "acquisition": pages.acquisition
}

DEFAULT_COLUMNS = {
    "orders": ["order_id", "order_status", "purchase_date", "customer_state", "revenue"],
    "items": ["order_id", "category", "price", "seller_state", "distance_km"],
    "payments": ["order_id", "payment_type", "payment_value", "purchase_date", "order_status"],
    "reviews": ["review_id", "order_id", "review_score", "review_date"],
    "acquisitions": ["lead_key", "origin", "business_segment", "is_converted", "days_to_won"],
    "customers": ["customer_unique_id", "customer_city", "customer_state"],
    "products": ["product_id", "product_category_name_english", "product_weight_g"],
    "sellers": ["seller_id", "geography_key"],
    "geographies": ["zip_code_prefix", "city", "state", "latitude", "longitude"],
    "leads": ["mql_id", "origin", "business_segment", "lead_type"]
}

ID_COLUMNS = {
    "order_id", "review_id", "product_id", "customer_id",
    "customer_unique_id", "seller_id", "mql_id"
}

COLUMN_OPTIONS = {
    key: [{"label": column, "value": column} for column in frame.columns]
    for key, frame in DATA.items()
    if key not in ("quality", "missing")
}

app = Dash(__name__, suppress_callback_exceptions=True, title="Olist EDA")
server = app.server

TABS = [
    ("overview", "نمای کلی"),
    ("quality", "کیفیت"),
    ("sales", "فروش"),
    ("customers", "مشتریان"),
    ("sellers", "فروشندگان"),
    ("payments", "پرداخت"),
    ("delivery", "تحویل"),
    ("reviews", "نظرات"),
    ("acquisition", "جذب"),
    ("explorer", "کاوش")
]

app.layout = html.Div([
    dcc.Store(id="filters", data=DEFAULT_FILTERS),
    html.Div([
        html.Div([
            html.Div("Olist EDA Dashboard", className="brand"),
            html.Div("کاوش تعاملی داده‌های فروشگاه برزیل", className="brand-sub")
        ], className="brand-wrap"),
        html.Div([
            html.Span("MySQL", className="badge"),
            html.Span(f"{len(DATA['orders']):,} orders", className="badge"),
            html.Span(f"{len(DATA['items']):,} items", className="badge")
        ], className="header-meta")
    ], className="header"),
    html.Div([
        html.Aside([
            html.Div("فیلترها", className="sidebar-title"),
            html.Div([
                html.Label("بازه تاریخ خرید"),
                dcc.DatePickerRange(
                    id="date-range",
                    start_date=MIN_DATE,
                    end_date=MAX_DATE,
                    display_format="YYYY-MM-DD",
                    minimum_nights=0,
                    className="date-range"
                )
            ], className="filter"),
            html.Div([
                html.Label("وضعیت سفارش"),
                dcc.Dropdown(id="status-filter", options=STATUSES, multi=True, placeholder="همه")
            ], className="filter"),
            html.Div([
                html.Label("روش پرداخت"),
                dcc.Dropdown(id="payment-filter", options=PAYMENT_TYPES, multi=True, placeholder="همه")
            ], className="filter"),
            html.Div([
                html.Label("ایالت مشتری"),
                dcc.Dropdown(id="state-filter", options=STATES, multi=True, placeholder="همه")
            ], className="filter"),
            html.Div([
                html.Label("دسته محصول"),
                dcc.Dropdown(id="category-filter", options=CATEGORIES, multi=True, placeholder="همه")
            ], className="filter"),
            html.Div([
                html.Label("ایالت فروشنده"),
                dcc.Dropdown(id="seller-state-filter", options=SELLER_STATES, multi=True, placeholder="همه")
            ], className="filter"),
            html.Details([
                html.Summary("فیلترهای جذب فروشنده"),
                html.Div([
                    html.Label("Origin"),
                    dcc.Dropdown(id="origin-filter", options=ORIGINS, multi=True, placeholder="همه")
                ], className="filter"),
                html.Div([
                    html.Label("Business Segment"),
                    dcc.Dropdown(id="segment-filter", options=SEGMENTS, multi=True, placeholder="همه")
                ], className="filter")
            ], className="details"),
            html.Button("پاک کردن فیلترها", id="reset-button", className="btn ghost")
        ], className="sidebar"),
        html.Main([
            dcc.Tabs(
                id="tabs",
                value="overview",
                children=[dcc.Tab(label=label, value=value) for value, label in TABS]
            ),
            html.Div(id="page-content")
        ], className="main")
    ], className="app")
], dir="rtl")


@app.callback(
    Output("filters", "data"),
    Input("date-range", "start_date"),
    Input("date-range", "end_date"),
    Input("status-filter", "value"),
    Input("payment-filter", "value"),
    Input("state-filter", "value"),
    Input("category-filter", "value"),
    Input("seller-state-filter", "value"),
    Input("origin-filter", "value"),
    Input("segment-filter", "value")
)
def update_filters(start, end, statuses, payment_types, states, categories, seller_states, origins, segments):
    return {
        "start": start or MIN_DATE,
        "end": end or MAX_DATE,
        "statuses": statuses,
        "payment_types": payment_types,
        "states": states,
        "categories": categories,
        "seller_states": seller_states,
        "origins": origins,
        "segments": segments
    }


@app.callback(
    Output("date-range", "start_date"),
    Output("date-range", "end_date"),
    Output("status-filter", "value"),
    Output("payment-filter", "value"),
    Output("state-filter", "value"),
    Output("category-filter", "value"),
    Output("seller-state-filter", "value"),
    Output("origin-filter", "value"),
    Output("segment-filter", "value"),
    Input("reset-button", "n_clicks"),
    prevent_initial_call=True
)
def reset_filters(n_clicks):
    if not n_clicks:
        raise PreventUpdate
    return MIN_DATE, MAX_DATE, None, None, None, None, None, None, None


@app.callback(
    Output("page-content", "children"),
    Input("tabs", "value"),
    Input("filters", "data")
)
def render_page(tab, filters):
    if tab == "quality":
        return PAGE_MAP[tab](DATA)
    filtered = data.filter_data(DATA, filters)
    if tab == "explorer":
        return pages.explorer(
            filtered,
            COLUMN_OPTIONS["orders"],
            DEFAULT_COLUMNS["orders"]
        )
    return PAGE_MAP[tab](filtered)


@app.callback(
    Output("explorer-columns", "options"),
    Output("explorer-columns", "value"),
    Input("explorer-dataset", "value"),
    prevent_initial_call=True
)
def update_columns(dataset):
    if not dataset:
        raise PreventUpdate
    return COLUMN_OPTIONS[dataset], DEFAULT_COLUMNS.get(dataset, list(COLUMN_OPTIONS[dataset])[:8])


def explorer_frame(dataset, filters):
    filtered = data.filter_data(DATA, filters)
    if dataset in filtered:
        frame = filtered[dataset]
    else:
        frame = DATA[dataset]
    return frame


@app.callback(
    Output("explorer-table", "children"),
    Input("tabs", "value"),
    Input("filters", "data"),
    Input("explorer-dataset", "value"),
    Input("explorer-columns", "value")
)
def update_explorer(tab, filters, dataset, columns):
    if tab != "explorer" or not dataset:
        raise PreventUpdate

    frame = explorer_frame(dataset, filters)
    columns = [column for column in (columns or []) if column in frame.columns]
    if not columns:
        columns = DEFAULT_COLUMNS.get(dataset, list(frame.columns)[:5])
    frame = frame[list(columns)].head(5000).copy()

    for column in frame.columns:
        if pd.api.types.is_datetime64_any_dtype(frame[column]):
            frame[column] = frame[column].dt.strftime("%Y-%m-%d %H:%M")
        elif frame[column].dtype == "object" or str(frame[column].dtype) == "string":
            frame[column] = frame[column].astype(str)

    columns_meta = [
        {
            "name": column,
            "id": column,
            "width": "220px" if column in ID_COLUMNS else "90px",
            "type": "numeric" if pd.api.types.is_numeric_dtype(frame[column]) else "text"
        }
        for column in frame.columns
    ]

    return dash_table.DataTable(
        data=frame.to_dict("records"),
        columns=columns_meta,
        page_size=15,
        page_action="native",
        sort_action="native",
        filter_action="native",
        export_format="csv",
        **pages.TABLE_STYLE
    )


@app.callback(
    Output("download", "data"),
    Input("download-button", "n_clicks"),
    State("filters", "data"),
    State("explorer-dataset", "value"),
    State("explorer-columns", "value"),
    prevent_initial_call=True
)
def download_csv(n_clicks, filters, dataset, columns):
    if not n_clicks or not dataset:
        raise PreventUpdate

    frame = explorer_frame(dataset, filters)
    columns = [column for column in (columns or []) if column in frame.columns]
    if not columns:
        columns = DEFAULT_COLUMNS.get(dataset, list(frame.columns)[:5])
    frame = frame[list(columns)]
    return dcc.send_data_frame(frame, f"{dataset}.csv", index=False)


if __name__ == "__main__":
    app.run(debug=False, port=8050)

import pandas as pd
import numpy as np
from dash import dcc, html, dash_table

import figures as F

DATASETS = [
    {"label": "سفارش‌ها", "value": "orders"},
    {"label": "اقلام سفارش", "value": "items"},
    {"label": "پرداخت‌ها", "value": "payments"},
    {"label": "نظرات", "value": "reviews"},
    {"label": "جذب فروشنده", "value": "acquisitions"},
    {"label": "مشتریان", "value": "customers"},
    {"label": "محصولات", "value": "products"},
    {"label": "فروشندگان", "value": "sellers"},
    {"label": "جغرافیا", "value": "geographies"},
    {"label": "لیدها", "value": "leads"}
]

DATE_RANGES = {
    "orders": ["purchase_date", "approved_date", "carrier_date", "delivered_date", "estimated_delivery_date"],
    "items": ["shipping_limit_date"],
    "reviews": ["review_date", "answer_date"],
    "acquisitions": ["first_contact_date", "won_date"]
}

TABLE_STYLE = dict(
    style_table={"width": "100%", "overflowX": "auto"},
    style_header={
        "backgroundColor": "#F3F5F8",
        "fontWeight": "600",
        "border": "none",
        "fontSize": "12px"
    },
    style_cell={
        "textAlign": "right",
        "padding": "9px 10px",
        "fontFamily": "Segoe UI, Tahoma, sans-serif",
        "fontSize": "12px",
        "border": "none",
        "whiteSpace": "normal",
        "height": "auto",
        "minWidth": "70px",
        "maxWidth": "220px",
        "overflow": "hidden",
        "textOverflow": "ellipsis",
        "wordBreak": "break-all"
    },
    style_data_conditional=[
        {"if": {"row_index": "odd"}, "backgroundColor": "#FAFBFC"}
    ]
)


def num(value):
    if value is None or pd.isna(value):
        return "-"
    return f"{value:,.0f}"


def money(value):
    if value is None or pd.isna(value):
        return "-"
    return f"R$ {value:,.0f}"


def pct(value):
    if value is None or pd.isna(value):
        return "-"
    return f"{value:.1%}"


def graph(fig):
    return dcc.Graph(figure=fig, config={"displayModeBar": False})


def card(title, fig, note=None, wide=False):
    children = [html.Div(title, className="card-title"), graph(fig)]
    if note:
        children.append(html.Div(note, className="note"))
    return html.Div(children, className="card wide" if wide else "card")


def grid(children):
    return html.Div(children, className="grid")


def kpi_grid(items):
    cards = []
    for label, value, note in items:
        cards.append(html.Div([
            html.Div(label, className="kpi-label"),
            html.Div(value, className="kpi-value"),
            html.Div(note, className="kpi-note")
        ], className="kpi"))
    return html.Div(cards, className="kpi-grid")


def section(title, subtitle=None):
    children = [html.Div(title, className="section-title")]
    if subtitle:
        children.append(html.Div(subtitle, className="section-subtitle"))
    return html.Div(children, className="section")


def overview(d):
    orders = d["orders"]
    payments = d["payments"]
    reviews = d["reviews"]
    delivered = orders[orders["order_status"] == "delivered"]
    revenue = orders["revenue"].sum()
    orders_count = orders["order_id"].nunique()
    late_rate = delivered["is_late"].mean()

    return html.Div([
        section("نمای کلی کسب‌وکار", "خلاصه‌ی شاخص‌های کلیدی سفارش، درآمد، تحویل و رضایت"),
        kpi_grid([
            ("سفارش‌ها", num(orders_count), "تعداد سفارش یکتا"),
            ("نرخ تحویل", pct(len(delivered) / orders_count if orders_count else np.nan), "سفارش‌های delivered"),
            ("درآمد اقلام", money(revenue), "جمع price اقلام"),
            ("میانگین ارزش سفارش", money(revenue / orders_count if orders_count else np.nan), "AOV"),
            ("میانگین امتیاز", f"{reviews['review_score'].mean():.2f}" if len(reviews) else "-", "Review score"),
            ("نرخ تأخیر", pct(late_rate), "تحویل بعد از تاریخ تخمینی")
        ]),
        grid([
            card("روند سفارش‌ها", F.orders_month(orders)),
            card("روند درآمد", F.revenue_month(orders)),
            card("وضعیت سفارش", F.status_pie(orders)),
            card("روش پرداخت", F.payment_bar(payments))
        ]),
        card("ماتریس همبستگی متغیرهای عددی", F.correlation(orders), wide=True)
    ])


def quality(d):
    quality = d["quality"].copy()
    quality["missing_pct"] = (quality["missing_pct"] * 100).round(2)

    quality_table = dash_table.DataTable(
        data=quality.to_dict("records"),
        columns=[
            {"name": "جدول", "id": "table", "width": "18%"},
            {"name": "ردیف", "id": "rows", "width": "12%"},
            {"name": "ستون", "id": "columns", "width": "12%"},
            {"name": "مقادیر خالی", "id": "missing", "width": "16%"},
            {"name": "درصد خالی (%)", "id": "missing_pct", "width": "20%"},
            {"name": "تکرار کلید", "id": "duplicates", "width": "22%"}
        ],
        page_size=10,
        **TABLE_STYLE
    )

    rows = []
    for table, columns in DATE_RANGES.items():
        df = d[table]
        for column in columns:
            if column in df.columns:
                rows.append({
                    "table": table,
                    "column": column,
                    "min": df[column].min(),
                    "max": df[column].max(),
                    "nulls": int(df[column].isna().sum())
                })
    dates = pd.DataFrame(rows)
    dates["min"] = dates["min"].astype(str).str.slice(0, 10)
    dates["max"] = dates["max"].astype(str).str.slice(0, 10)

    dates_table = dash_table.DataTable(
        data=dates.to_dict("records"),
        columns=[
            {"name": "جدول", "id": "table", "width": "14%"},
            {"name": "ستون", "id": "column", "width": "30%"},
            {"name": "کمینه", "id": "min", "width": "18%"},
            {"name": "بیشینه", "id": "max", "width": "18%"},
            {"name": "Null", "id": "nulls", "width": "10%"}
        ],
        page_size=10,
        **TABLE_STYLE
    )

    return html.Div([
        section("کیفیت داده", "بررسی Missing، تکرار کلیدها و بازه‌ی زمانی روی کل داده، مستقل از فیلترها"),
        grid([
            html.Div([html.Div("خلاصه‌ی جداول", className="card-title"), quality_table], className="card wide"),
            card("بیشترین Missing", F.missing_bar(d["missing"]), wide=True)
        ]),
        html.Div([html.Div("بازه‌ی ستون‌های تاریخ", className="card-title"), dates_table], className="card wide")
    ])


def products_table(items):
    if items.empty:
        return html.Div("داده‌ای برای نمایش نیست", className="empty")
    data = (
        items.groupby(["product_id", "category"], as_index=False)
        .agg(items=("order_item_id", "count"), revenue=("item_total", "sum"), avg_price=("price", "mean"))
        .nlargest(20, "revenue")
    )
    data["revenue"] = data["revenue"].round(2)
    data["avg_price"] = data["avg_price"].round(2)
    return dash_table.DataTable(
        data=data.to_dict("records"),
        columns=[
            {"name": "Product ID", "id": "product_id", "width": "34%"},
            {"name": "Category", "id": "category", "width": "28%"},
            {"name": "Items", "id": "items", "width": "10%"},
            {"name": "Revenue", "id": "revenue", "width": "14%"},
            {"name": "Average Price", "id": "avg_price", "width": "14%"}
        ],
        page_size=10,
        sort_action="native",
        **TABLE_STYLE
    )


def sales(d):
    items = d["items"]
    revenue = items["item_total"].sum()
    return html.Div([
        section("فروش و محصولات", "تمرکز بر دسته‌بندی، قیمت، هزینه ارسال و محصولات پرفروش"),
        kpi_grid([
            ("اقلام", num(len(items)), "ردیف‌های order_items"),
            ("دسته‌ها", num(items["category"].nunique()), "دسته‌ی یکتا"),
            ("درآمد اقلام", money(revenue), "price + freight"),
            ("میانگین قیمت", money(items["price"].mean()), "price"),
            ("میانگین ارسال", money(items["freight_value"].mean()), "freight")
        ]),
        grid([
            card("درآمد دسته‌ها", F.category_bar(items)),
            card("سهم دسته‌ها", F.category_treemap(items)),
            card("توزیع قیمت", F.price_hist(items)),
            card("قیمت در دسته‌های برتر", F.price_by_category(items)),
            card("قیمت در برابر ارسال", F.price_freight(items)),
            card("تعداد اقلام هر سفارش", F.items_per_order(d["orders"]))
        ]),
        html.Div([html.Div("محصولات برتر", className="card-title"), products_table(items)], className="card wide")
    ])


def customers(d):
    orders = d["orders"]
    per_customer = orders.groupby("customer_unique_id", as_index=False).agg(orders=("order_id", "count"))
    repeat = (per_customer["orders"] > 1).mean() if len(per_customer) else np.nan
    top_state = orders["customer_state"].value_counts().idxmax() if len(orders) else "-"

    return html.Div([
        section("مشتریان و جغرافیا", "پراکندگی مشتریان، تکرار خرید و ارزش سفارش در ایالت‌ها"),
        kpi_grid([
            ("مشتریان", num(orders["customer_unique_id"].nunique()), "customer_unique_id"),
            ("نرخ خرید مجدد", pct(repeat), "بیش از یک سفارش"),
            ("سفارش به ازای مشتری", f"{per_customer['orders'].mean():.2f}" if len(per_customer) else "-", "میانگین"),
            ("ایالت برتر", top_state, "بیشترین سفارش")
        ]),
        grid([
            card("سفارش به تفکیک ایالت", F.state_bar(orders)),
            card("تعداد سفارش هر مشتری", F.orders_per_customer(orders)),
            card("میانگین ارزش سفارش در ایالت", F.aov_state(orders)),
            card("شهرهای برتر", F.city_bar(orders))
        ]),
        card("پراکندگی جغرافیایی مشتریان", F.customer_map(orders), wide=True)
    ])


def sellers(d):
    items = d["items"]
    seller_revenue = items.groupby("seller_key", as_index=False).agg(revenue=("item_total", "sum"))
    top_share = (
        seller_revenue["revenue"].max() / seller_revenue["revenue"].sum()
        if len(seller_revenue) else np.nan
    )
    return html.Div([
        section("فروشندگان", "تمرکز فروش، سهم درآمد و عملکرد تحویل"),
        kpi_grid([
            ("فروشندگان", num(items["seller_key"].nunique()), "seller_key"),
            ("سهم بزرگ‌ترین فروشنده", pct(top_share), "از درآمد اقلام"),
            ("اقلام به ازای فروشنده", f"{len(items) / max(items['seller_key'].nunique(), 1):.1f}", "میانگین"),
            ("میانگین روز تحویل", f"{items['delivery_days'].mean():.1f}" if items['delivery_days'].notna().any() else "-", "روز")
        ]),
        grid([
            card("فروشندگان برتر", F.seller_top(items)),
            card("توزیع فروشندگان در ایالت‌ها", F.seller_state(items)),
            card("درآمد در برابر تعداد اقلام", F.seller_scatter(items)),
            card("سهم تجمعی درآمد", F.seller_pareto(items)),
            card(
                "کندترین فروشندگان در تحویل",
                F.seller_delivery(items),
                note="فقط فروشندگانی با حداقل ۲۰ قلم؛ امتیاز Review در سطح سفارش است و به فروشنده‌ی خاص قابل انتساب نیست."
            )
        ])
    ])


def payments(d):
    payments_df = d["payments"]
    orders = d["orders"]
    return html.Div([
        section("پرداخت‌ها", "روش پرداخت، اقساط، ووچر و ارتباط مبلغ پرداخت با ارزش سفارش"),
        kpi_grid([
            ("کل پرداخت", money(payments_df["payment_value"].sum()), "payment_value"),
            ("میانگین پرداخت", money(payments_df["payment_value"].mean()), "به ازای هر پرداخت"),
            ("سهم ووچر", pct(orders["has_voucher"].mean() if len(orders) else np.nan), "سفارش‌های دارای ووچر"),
            ("میانگین اقساط", f"{payments_df['payment_installments'].mean():.2f}", "payment_installments")
        ]),
        grid([
            card("سهم روش‌های پرداخت", F.payment_donut(payments_df)),
            card("توزیع تعداد اقساط", F.installments_hist(payments_df)),
            card("مبلغ پرداخت به تفکیک روش", F.payment_value_box(payments_df)),
            card("درآمد با و بدون ووچر", F.voucher_bar(orders)),
            card("مبلغ پرداخت در برابر ارزش سفارش", F.payment_vs_order(payments_df, orders)),
            card("روند روش‌های پرداخت", F.payment_month(payments_df))
        ])
    ])


def delivery(d):
    orders = d["orders"]
    items = d["items"]
    delivered = orders[(orders["order_status"] == "delivered") & orders["is_late"].notna()]
    late_rate = delivered["is_late"].mean()
    return html.Div([
        section("تحویل و لجستیک", "زمان تحویل، تأخیر، فاصله و هزینه ارسال"),
        kpi_grid([
            ("میانگین روز تحویل", f"{delivered['delivery_days'].mean():.1f}", "delivered - purchase"),
            ("نرخ تحویل به‌موقع", pct(1 - late_rate if not pd.isna(late_rate) else np.nan), "قبل از تاریخ تخمینی"),
            ("میانگین فاصله", f"{items['distance_km'].mean():,.0f} km", "Haversine"),
            ("میانگین ارسال", money(items["freight_value"].mean()), "freight_value")
        ]),
        grid([
            card("توزیع روزهای تحویل", F.delivery_hist(orders)),
            card("نرخ تأخیر ماهانه", F.late_month(orders)),
            card("نرخ تأخیر در ایالت‌ها", F.late_state(orders)),
            card("توزیع فاصله", F.distance_hist(items)),
            card("فاصله در برابر هزینه ارسال", F.distance_freight(items)),
            card("مراحل زمانی سفارش", F.delivery_stage(orders))
        ]),
        card("نرخ تأخیر در دسته‌ها", F.late_category(items), wide=True)
    ])


def reviews(d):
    reviews_df = d["reviews"]
    delivered = reviews_df.dropna(subset=["response_days"])
    return html.Div([
        section("نظرات مشتریان", "امتیاز، زمان پاسخ، طول متن و تفاوت بین ایالت‌ها"),
        kpi_grid([
            ("میانگین امتیاز", f"{reviews_df['review_score'].mean():.2f}" if len(reviews_df) else "-", "از ۵"),
            ("سهم ۵ ستاره", pct((reviews_df["review_score"] == 5).mean() if len(reviews_df) else np.nan), "review_score = 5"),
            ("نرخ پاسخ", pct((reviews_df["answer_date"].notna()).mean() if len(reviews_df) else np.nan), "دارای answer_date"),
            ("میانگین پاسخ", f"{delivered['response_days'].mean():.1f} روز" if len(delivered) else "-", "review تا answer")
        ]),
        grid([
            card("توزیع امتیاز", F.review_score_bar(reviews_df)),
            card("میانگین امتیاز ماهانه", F.review_month_line(reviews_df)),
            card("امتیاز در برابر زمان تحویل", F.review_delivery_box(reviews_df)),
            card("زمان پاسخ به نظر", F.review_response_hist(reviews_df)),
            card("طول متن نظر", F.review_comment_hist(reviews_df)),
            card("میانگین امتیاز در ایالت‌ها", F.review_state(reviews_df))
        ])
    ])


def acquisition(d):
    acquisitions = d["acquisitions"]
    converted = acquisitions[acquisitions["is_converted"] == 1]
    won = converted["days_to_won"].dropna()
    return html.Div([
        section("جذب فروشنده", "قیف تبدیل لید به فروشنده و کیفیت لیدها"),
        kpi_grid([
            ("لیدها", num(len(acquisitions)), "marketing_leads"),
            ("تبدیل‌شده", num(len(converted)), "closed deals"),
            ("نرخ تبدیل", pct(len(converted) / len(acquisitions) if len(acquisitions) else np.nan), "converted / leads"),
            ("میانگین روز تا تبدیل", f"{won.mean():.1f}" if len(won) else "-", "first contact تا won")
        ]),
        grid([
            card("قیف جذب", F.acquisition_funnel(acquisitions, d["items"])),
            card("لیدها بر اساس Origin", F.acquisition_origin(acquisitions)),
            card("لیدهای تبدیل‌شده بر اساس Segment", F.acquisition_segment(acquisitions)),
            card("روند نرخ تبدیل", F.acquisition_month(acquisitions)),
            card("توزیع روزهای تبدیل", F.acquisition_days(acquisitions)),
            card("میانگین زمان تبدیل در Segmentها", F.acquisition_segment_rate(acquisitions))
        ])
    ])


def explorer(d, column_options=None, column_values=None):
    return html.Div([
        section("کاوشگر داده", "دیتاست و ستون‌ها را انتخاب کن، فیلتر و صفحه‌بندی کن"),
        html.Div([
            html.Div([
                html.Label("دیتاست"),
                dcc.Dropdown(id="explorer-dataset", options=DATASETS, value="orders", clearable=False)
            ], className="control"),
            html.Div([
                html.Label("ستون‌ها"),
                dcc.Dropdown(id="explorer-columns", multi=True, options=column_options or [], value=column_values or [])
            ], className="control"),
            html.Div([
                html.Label("خروجی"),
                html.Button("دانلود CSV", id="download-button", className="btn")
            ], className="control")
        ], className="controls"),
        html.Div([
            html.Div("پیش‌نمایش داده", className="card-title"),
            html.Div(id="explorer-table")
        ], className="card wide"),
        dcc.Download(id="download")
    ])

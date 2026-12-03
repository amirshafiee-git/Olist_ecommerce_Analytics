import numpy as np
import pandas as pd
import plotly.express as px

PALETTE = ["#5B8FF9", "#5AD8A6", "#F6BD16", "#E8684A", "#6F5EF9", "#6DC8EC"]


def base(fig, height=360):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=12, r=12, t=48, b=12),
        colorway=PALETTE,
        font=dict(family="Segoe UI, Tahoma, sans-serif", size=11),
        title_font=dict(size=13),
        paper_bgcolor="white",
        plot_bgcolor="white",
        legend=dict(font=dict(size=10), title=None)
    )
    return fig


def cartesian(fig, height=360):
    base(fig, height)
    fig.update_xaxes(showgrid=True, gridcolor="#EEF0F3", zeroline=False, title=None)
    fig.update_yaxes(showgrid=True, gridcolor="#EEF0F3", zeroline=False, title=None)
    return fig


def empty(message="داده‌ای برای نمایش نیست", height=320):
    fig = px.scatter(x=[0], y=[0])
    fig.update_layout(
        template="plotly_white",
        height=height,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        annotations=[dict(text=message, x=0.5, y=0.5, showarrow=False, font=dict(size=13, color="#8A94A6"))],
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin=dict(l=10, r=10, t=10, b=10)
    )
    return fig


def orders_month(orders):
    if orders.empty:
        return empty()
    data = orders.groupby("order_month", as_index=False).agg(orders=("order_id", "count"))
    fig = px.line(data, x="order_month", y="orders", markers=True, title="Orders per Month")
    return cartesian(fig)


def revenue_month(orders):
    if orders.empty:
        return empty()
    data = orders.groupby("order_month", as_index=False).agg(revenue=("revenue", "sum"))
    fig = px.area(data, x="order_month", y="revenue", title="Revenue per Month")
    return cartesian(fig)


def status_pie(orders):
    if orders.empty:
        return empty()
    data = orders["order_status"].value_counts().reset_index()
    data.columns = ["status", "orders"]
    fig = px.pie(data, names="status", values="orders", hole=0.55, title="Order Status")
    return base(fig)


def payment_bar(payments):
    if payments.empty:
        return empty()
    data = payments["payment_type"].value_counts().reset_index()
    data.columns = ["payment_type", "payments"]
    fig = px.bar(data, x="payment_type", y="payments", title="Payments by Type", text_auto=".2s")
    return cartesian(fig)


def correlation(orders):
    columns = [
        "revenue", "freight", "total_payment", "item_count",
        "seller_count", "delivery_days", "avg_review_score"
    ]
    if orders.empty:
        return empty()
    data = orders[columns].corr(numeric_only=True)
    fig = px.imshow(
        data, text_auto=".2f", aspect="auto", zmin=-1, zmax=1,
        color_continuous_scale="RdBu_r", title="Correlation Matrix"
    )
    return base(fig, 420)


def category_bar(items, top=15):
    if items.empty:
        return empty()
    data = (
        items.groupby("category", as_index=False)
        .agg(revenue=("item_total", "sum"))
        .nlargest(top, "revenue")
        .sort_values("revenue")
    )
    fig = px.bar(data, x="revenue", y="category", orientation="h", title=f"Top {top} Categories by Revenue")
    return cartesian(fig, 420)


def category_treemap(items):
    if items.empty:
        return empty()
    data = items.groupby("category", as_index=False).agg(revenue=("item_total", "sum"))
    fig = px.treemap(
        data, path=["category"], values="revenue", color="revenue",
        color_continuous_scale="Blues", title="Category Revenue Share"
    )
    return base(fig, 420)


def price_hist(items):
    if items.empty:
        return empty()
    fig = px.histogram(items, x="price", nbins=60, title="Price Distribution")
    fig.update_yaxes(title="Items")
    return cartesian(fig)


def price_by_category(items, top=10):
    if items.empty:
        return empty()
    categories = items["category"].value_counts().nlargest(top).index
    data = items[items["category"].isin(categories)]
    fig = px.box(data, x="price", y="category", color="category", points=False, title=f"Price by Top {top} Categories")
    return cartesian(fig, 420)


def price_freight(items):
    if items.empty:
        return empty()
    data = items.dropna(subset=["price", "freight_value"]).sample(
        min(5000, len(items)), random_state=42
    )
    fig = px.scatter(data, x="price", y="freight_value", opacity=0.3, title="Price vs Freight")
    return cartesian(fig)


def items_per_order(orders):
    if orders.empty:
        return empty()
    fig = px.histogram(orders, x="item_count", nbins=20, title="Items per Order")
    fig.update_yaxes(title="Orders")
    return cartesian(fig)


def state_bar(orders, top=15):
    if orders.empty:
        return empty()
    data = orders["customer_state"].value_counts().nlargest(top).reset_index()
    data.columns = ["state", "orders"]
    fig = px.bar(data, x="state", y="orders", title=f"Top {top} States by Orders")
    return cartesian(fig)


def customer_map(orders):
    data = orders.dropna(subset=["customer_latitude", "customer_longitude"])
    if data.empty:
        return empty()
    data = data.sample(min(3000, len(data)), random_state=42)
    fig = px.scatter_map(
        data, lat="customer_latitude", lon="customer_longitude",
        color="revenue", hover_name="order_id", opacity=0.6,
        zoom=3.2, center={"lat": -15.8, "lon": -47.9}, height=480,
        map_style="open-street-map", title="Customer Locations"
    )
    return base(fig, 480)


def orders_per_customer(orders):
    if orders.empty:
        return empty()
    data = orders.groupby("customer_unique_id", as_index=False).agg(orders=("order_id", "count"))
    fig = px.histogram(data, x="orders", nbins=30, log_y=True, title="Orders per Customer")
    return cartesian(fig)


def aov_state(orders, top=15):
    if orders.empty:
        return empty()
    data = (
        orders.groupby("customer_state", as_index=False)
        .agg(orders=("order_id", "count"), revenue=("revenue", "sum"))
    )
    data["aov"] = data["revenue"] / data["orders"]
    data = data[data["orders"] >= 30].nlargest(top, "orders").sort_values("aov")
    fig = px.bar(data, x="aov", y="customer_state", orientation="h", title="Average Order Value by State")
    return cartesian(fig, 420)


def city_bar(orders, top=15):
    if orders.empty:
        return empty()
    data = orders["customer_city"].value_counts().nlargest(top).reset_index()
    data.columns = ["city", "orders"]
    fig = px.bar(data, x="city", y="orders", title=f"Top {top} Cities by Orders")
    return cartesian(fig, 420)


def seller_top(items, top=15):
    if items.empty:
        return empty()
    data = (
        items.groupby("seller_key", as_index=False)
        .agg(revenue=("item_total", "sum"), items=("order_item_id", "count"))
        .nlargest(top, "revenue")
        .sort_values("revenue")
    )
    data["seller"] = data["seller_key"].astype(str).str.slice(0, 8)
    fig = px.bar(data, x="revenue", y="seller", orientation="h", title=f"Top {top} Sellers by Revenue")
    return cartesian(fig, 420)


def seller_state(items):
    if items.empty:
        return empty()
    data = items.groupby("seller_state", as_index=False).agg(sellers=("seller_key", "nunique"))
    data = data.nlargest(15, "sellers")
    fig = px.bar(data, x="seller_state", y="sellers", title="Sellers by State")
    return cartesian(fig)


def seller_scatter(items):
    if items.empty:
        return empty()
    data = (
        items.groupby("seller_key", as_index=False)
        .agg(revenue=("item_total", "sum"), items=("order_item_id", "count"))
    )
    fig = px.scatter(data, x="items", y="revenue", opacity=0.35, title="Seller Revenue vs Items")
    return cartesian(fig)


def seller_pareto(items):
    if items.empty:
        return empty()
    data = items.groupby("seller_key", as_index=False).agg(revenue=("item_total", "sum"))
    data = data.sort_values("revenue", ascending=False).reset_index(drop=True)
    data["share"] = data["revenue"].cumsum() / data["revenue"].sum()
    data["rank"] = np.arange(1, len(data) + 1)
    fig = px.area(data, x="rank", y="share", title="Cumulative Revenue Share")
    fig.update_yaxes(tickformat=".0%")
    return cartesian(fig)


def seller_delivery(items, top=15):
    data = items.dropna(subset=["delivery_days"])
    if data.empty:
        return empty()
    data = (
        data.groupby("seller_key", as_index=False)
        .agg(delivery_days=("delivery_days", "mean"), items=("order_item_id", "count"))
    )
    data = data[data["items"] >= 20].nlargest(top, "delivery_days").sort_values("delivery_days")
    data["seller"] = data["seller_key"].astype(str).str.slice(0, 8)
    fig = px.bar(data, x="delivery_days", y="seller", orientation="h", title="Slowest Sellers by Delivery Days")
    return cartesian(fig, 420)


def payment_donut(payments):
    if payments.empty:
        return empty()
    data = payments["payment_type"].value_counts().reset_index()
    data.columns = ["payment_type", "payments"]
    fig = px.pie(data, names="payment_type", values="payments", hole=0.55, title="Payment Method Share")
    return base(fig)


def installments_hist(payments):
    if payments.empty:
        return empty()
    data = payments[payments["payment_installments"].between(1, 24)]
    fig = px.histogram(data, x="payment_installments", nbins=24, title="Installments Distribution")
    return cartesian(fig)


def payment_value_box(payments):
    if payments.empty:
        return empty()
    limit = payments["payment_value"].quantile(0.99)
    data = payments[payments["payment_value"] <= limit]
    fig = px.box(data, x="payment_type", y="payment_value", color="payment_type", points=False, title="Payment Value by Type")
    return cartesian(fig)


def voucher_bar(orders):
    if orders.empty:
        return empty()
    data = (
        orders.assign(voucher=orders["has_voucher"].map({0: "Without Voucher", 1: "With Voucher"}))
        .groupby("voucher", as_index=False)
        .agg(average_revenue=("revenue", "mean"), orders=("order_id", "count"))
    )
    fig = px.bar(data, x="voucher", y="average_revenue", title="Average Revenue by Voucher Usage")
    return cartesian(fig)


def payment_vs_order(payments, orders):
    data = payments[["order_id", "payment_value"]].merge(
        orders[["order_id", "revenue"]], on="order_id", how="inner"
    )
    if data.empty:
        return empty()
    data = data.sample(min(5000, len(data)), random_state=42)
    fig = px.scatter(data, x="payment_value", y="revenue", opacity=0.3, title="Payment vs Order Value")
    return cartesian(fig)


def payment_month(payments):
    if payments.empty:
        return empty()
    data = payments.groupby(["order_month", "payment_type"], as_index=False).agg(payments=("payment_key", "count"))
    fig = px.area(data, x="order_month", y="payments", color="payment_type", title="Payment Methods over Time")
    return cartesian(fig)


def delivery_hist(orders):
    data = orders[orders["order_status"] == "delivered"].dropna(subset=["delivery_days"])
    if data.empty:
        return empty()
    data = data[data["delivery_days"].between(0, 60)]
    fig = px.histogram(data, x="delivery_days", nbins=40, title="Delivery Days Distribution")
    return cartesian(fig)


def late_month(orders):
    data = orders[(orders["order_status"] == "delivered") & orders["is_late"].notna()]
    if data.empty:
        return empty()
    data = data.groupby("order_month", as_index=False).agg(
        late_rate=("is_late", "mean"),
        orders=("order_id", "count")
    )
    data = data[data["orders"] >= 50]
    fig = px.line(data, x="order_month", y="late_rate", markers=True, title="Late Delivery Rate per Month")
    fig.update_yaxes(tickformat=".0%")
    return cartesian(fig)


def late_state(orders, top=15):
    data = orders[(orders["order_status"] == "delivered") & orders["is_late"].notna()]
    if data.empty:
        return empty()
    data = (
        data.groupby("customer_state", as_index=False)
        .agg(late_rate=("is_late", "mean"), orders=("order_id", "count"))
    )
    data = data[data["orders"] >= 100].nlargest(top, "late_rate").sort_values("late_rate")
    fig = px.bar(data, x="late_rate", y="customer_state", orientation="h", title="Late Rate by State")
    fig.update_xaxes(tickformat=".0%")
    return cartesian(fig, 420)


def distance_hist(items):
    data = items.dropna(subset=["distance_km"])
    data = data[data["distance_km"].between(0, 4000)]
    if data.empty:
        return empty()
    fig = px.histogram(data, x="distance_km", nbins=50, title="Distance Distribution")
    return cartesian(fig)


def distance_freight(items):
    data = items.dropna(subset=["distance_km", "freight_value"])
    if data.empty:
        return empty()
    data = data.sample(min(8000, len(data)), random_state=42)
    fig = px.scatter(data, x="distance_km", y="freight_value", opacity=0.3, title="Distance vs Freight")
    return cartesian(fig)


def delivery_stage(orders):
    data = orders[["approval_days", "carrier_days", "delivery_days"]].dropna()
    if data.empty:
        return empty()
    data = data.sample(min(20000, len(data)), random_state=42)
    data = data.melt(var_name="stage", value_name="days")
    data["stage"] = data["stage"].map({
        "approval_days": "Approval",
        "carrier_days": "To Carrier",
        "delivery_days": "Delivered"
    })
    fig = px.box(data, x="stage", y="days", color="stage", points=False, title="Order Timeline Stages")
    fig.update_yaxes(range=[0, 40])
    return cartesian(fig)


def late_category(items, top=15):
    data = items[(items["order_status"] == "delivered") & items["is_late"].notna()]
    if data.empty:
        return empty()
    data = (
        data.groupby("category", as_index=False)
        .agg(late_rate=("is_late", "mean"), items=("order_item_id", "count"))
    )
    data = data[data["items"] >= 200].nlargest(top, "late_rate").sort_values("late_rate")
    fig = px.bar(data, x="late_rate", y="category", orientation="h", title="Late Rate by Category")
    fig.update_xaxes(tickformat=".0%")
    return cartesian(fig, 420)


def review_score_bar(reviews):
    if reviews.empty:
        return empty()
    data = reviews["review_score"].value_counts().sort_index().reset_index()
    data.columns = ["score", "reviews"]
    fig = px.bar(data, x="score", y="reviews", title="Review Score Distribution")
    fig.update_xaxes(dtick=1)
    return cartesian(fig)


def review_month_line(reviews):
    if reviews.empty:
        return empty()
    data = reviews.groupby("review_month", as_index=False).agg(avg_score=("review_score", "mean"))
    fig = px.line(data, x="review_month", y="avg_score", markers=True, title="Average Review Score per Month")
    fig.update_yaxes(range=[1, 5])
    return cartesian(fig)


def review_delivery_box(reviews):
    data = reviews.dropna(subset=["delivery_days"]).copy()
    if data.empty:
        return empty()
    data = data[data["delivery_days"].between(0, 60)]
    data["delivery_bucket"] = pd.cut(data["delivery_days"], bins=[-1, 3, 7, 14, 21, 30, 60], labels=["0-3", "4-7", "8-14", "15-21", "22-30", "31-60"])
    fig = px.box(data, x="delivery_bucket", y="review_score", color="delivery_bucket", points=False, title="Review Score by Delivery Time")
    return cartesian(fig)


def review_response_hist(reviews):
    data = reviews.dropna(subset=["response_days"])
    data = data[data["response_days"].between(0, 30)]
    if data.empty:
        return empty()
    fig = px.histogram(data, x="response_days", nbins=30, title="Review Response Time")
    return cartesian(fig)


def review_comment_hist(reviews):
    if reviews.empty:
        return empty()
    data = reviews[reviews["comment_length"].between(0, 1000)]
    fig = px.histogram(data, x="comment_length", nbins=40, title="Review Comment Length")
    return cartesian(fig)


def review_state(reviews):
    if reviews.empty:
        return empty()
    data = (
        reviews.groupby("customer_state", as_index=False)
        .agg(avg_score=("review_score", "mean"), reviews=("review_key", "count"))
    )
    data = data[data["reviews"] >= 50].nlargest(15, "reviews").sort_values("avg_score")
    fig = px.bar(data, x="avg_score", y="customer_state", orientation="h", title="Average Review Score by State")
    fig.update_xaxes(range=[1, 5])
    return cartesian(fig, 420)


def acquisition_funnel(acquisitions, items):
    if acquisitions.empty:
        return empty()
    converted = acquisitions[acquisitions["is_converted"] == 1]
    sellers = set(items["seller_key"].dropna().unique())
    with_sales = converted[converted["seller_key"].isin(sellers)]
    data = pd.DataFrame({
        "stage": ["Leads", "Converted", "Sellers with sales"],
        "leads": [len(acquisitions), len(converted), len(with_sales)]
    })
    fig = px.funnel(data, x="leads", y="stage", title="Acquisition Funnel")
    return base(fig)


def acquisition_origin(acquisitions):
    if acquisitions.empty:
        return empty()
    data = acquisitions["origin"].fillna("Unknown").value_counts().nlargest(12).reset_index()
    data.columns = ["origin", "leads"]
    fig = px.bar(data, x="origin", y="leads", title="Leads by Origin")
    return cartesian(fig, 420)


def acquisition_segment(acquisitions):
    if acquisitions.empty:
        return empty()
    data = acquisitions[acquisitions["is_converted"] == 1]
    data = data["business_segment"].fillna("Unknown").value_counts().nlargest(12).reset_index()
    data.columns = ["segment", "leads"]
    fig = px.bar(data, x="segment", y="leads", title="Converted Leads by Business Segment")
    return cartesian(fig, 420)


def acquisition_month(acquisitions):
    if acquisitions.empty:
        return empty()
    data = acquisitions.groupby("month", as_index=False).agg(conversion=("is_converted", "mean"))
    fig = px.line(data, x="month", y="conversion", markers=True, title="Conversion Rate per Month")
    fig.update_yaxes(tickformat=".0%")
    return cartesian(fig)


def acquisition_days(acquisitions):
    data = acquisitions[acquisitions["is_converted"] == 1].dropna(subset=["days_to_won"])
    if data.empty:
        return empty()
    fig = px.histogram(data, x="days_to_won", nbins=40, title="Days to Won")
    return cartesian(fig)


def acquisition_segment_rate(acquisitions):
    data = acquisitions[(acquisitions["is_converted"] == 1) & acquisitions["days_to_won"].notna()]
    if data.empty:
        return empty()
    data = (
        data.groupby("business_segment", as_index=False)
        .agg(avg_days=("days_to_won", "mean"), deals=("lead_key", "count"))
    )
    data = data[data["deals"] >= 10].sort_values("avg_days")
    fig = px.bar(data, x="avg_days", y="business_segment", orientation="h", title="Average Days to Won by Segment")
    return cartesian(fig, 420)


def missing_bar(missing, top=15):
    if missing.empty:
        return empty()
    data = missing.nlargest(top, "missing_pct").sort_values("missing_pct").copy()
    data["label"] = data["table"] + "." + data["column"]
    fig = px.bar(data, x="missing_pct", y="label", orientation="h", title="Top Missing Columns", text_auto=".1%")
    fig.update_xaxes(tickformat=".1%")
    return cartesian(fig, 420)

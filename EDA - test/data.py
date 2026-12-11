import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from Config.Database import database_url

engine = create_engine(database_url, pool_pre_ping=True, echo=False)

ORDERS_QUERY = """
SELECT
    o.order_id,
    o.customer_key,
    o.customer_geography_key,
    o.order_status,
    o.purchase_date,
    o.approved_date,
    o.carrier_date,
    o.delivered_date,
    o.estimated_delivery_date,
    c.customer_unique_id,
    c.customer_city,
    c.customer_state,
    c.customer_zip_code_prefix,
    g.latitude AS customer_latitude,
    g.longitude AS customer_longitude
FROM orders o
JOIN customers c ON c.customer_key = o.customer_key
LEFT JOIN geographies g ON g.geography_key = o.customer_geography_key
"""

PAYMENT_SUMMARY_QUERY = """
SELECT
    order_id,
    SUM(payment_value) AS total_payment,
    COUNT(*) AS payment_count,
    SUM(payment_type = 'voucher') AS voucher_payments,
    SUBSTRING_INDEX(
        GROUP_CONCAT(payment_type ORDER BY payment_value DESC, payment_sequential SEPARATOR '|'),
        '|', 1
    ) AS main_payment_type,
    CAST(SUBSTRING_INDEX(
        GROUP_CONCAT(payment_installments ORDER BY payment_value DESC, payment_sequential SEPARATOR '|'),
        '|', 1
    ) AS UNSIGNED) AS main_installments
FROM payments
GROUP BY order_id
"""

REVIEW_SUMMARY_QUERY = """
SELECT
    order_id,
    COUNT(*) AS review_count,
    AVG(review_score) AS avg_review_score
FROM reviews
GROUP BY order_id
"""

ITEM_SUMMARY_QUERY = """
SELECT
    order_id,
    COUNT(*) AS item_count,
    COUNT(DISTINCT seller_key) AS seller_count,
    COUNT(DISTINCT product_key) AS product_count,
    SUM(price) AS revenue,
    SUM(freight_value) AS freight
FROM order_items
GROUP BY order_id
"""

ITEMS_QUERY = """
SELECT
    i.order_item_key,
    i.order_id,
    i.order_item_id,
    i.product_key,
    i.seller_key,
    i.shipping_limit_date,
    i.price,
    i.freight_value,
    o.order_status,
    o.purchase_date,
    o.delivered_date,
    o.estimated_delivery_date,
    c.customer_state,
    c.customer_city,
    p.product_id,
    p.product_category_name,
    p.product_category_name_english,
    p.product_weight_g,
    p.product_length_cm,
    p.product_height_cm,
    p.product_width_cm,
    gs.state AS seller_state,
    gs.city AS seller_city,
    gs.latitude AS seller_latitude,
    gs.longitude AS seller_longitude,
    gc.latitude AS customer_latitude,
    gc.longitude AS customer_longitude
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
JOIN products p ON p.product_key = i.product_key
JOIN sellers s ON s.seller_key = i.seller_key
JOIN customers c ON c.customer_key = o.customer_key
LEFT JOIN geographies gs ON gs.geography_key = s.geography_key
LEFT JOIN geographies gc ON gc.geography_key = o.customer_geography_key
"""

PAYMENTS_QUERY = """
SELECT
    p.payment_key,
    p.order_id,
    p.payment_sequential,
    p.customer_key,
    p.payment_type,
    p.payment_installments,
    p.payment_value,
    o.purchase_date,
    o.order_status,
    c.customer_state
FROM payments p
JOIN orders o ON o.order_id = p.order_id
JOIN customers c ON c.customer_key = p.customer_key
"""

REVIEWS_QUERY = """
SELECT
    r.review_key,
    r.review_id,
    r.order_id,
    r.customer_key,
    r.review_date,
    r.answer_date,
    r.review_score,
    r.review_comment_title,
    r.review_comment_message,
    o.purchase_date,
    o.delivered_date,
    o.order_status,
    c.customer_state
FROM reviews r
JOIN orders o ON o.order_id = r.order_id
JOIN customers c ON c.customer_key = r.customer_key
"""

ACQUISITIONS_QUERY = """
SELECT
    a.acquisition_key,
    a.lead_key,
    a.seller_key,
    a.first_contact_date,
    a.won_date,
    a.is_converted,
    l.mql_id,
    l.origin,
    l.business_segment,
    l.lead_type,
    l.has_company,
    l.has_gtin,
    l.declared_monthly_revenue
FROM seller_acquisitions a
JOIN leads l ON l.lead_key = a.lead_key
"""

CUSTOMERS_QUERY = "SELECT * FROM customers"
PRODUCTS_QUERY = "SELECT * FROM products"
SELLERS_QUERY = "SELECT * FROM sellers"
GEOGRAPHIES_QUERY = "SELECT * FROM geographies"
LEADS_QUERY = "SELECT * FROM leads"

KEYS = {
    "customers": ["customer_unique_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "geographies": ["zip_code_prefix", "city", "state"],
    "leads": ["mql_id"],
    "orders": ["order_id"],
    "items": ["order_id", "order_item_id"],
    "payments": ["order_id", "payment_sequential"],
    "reviews": ["review_id"],
    "acquisitions": ["lead_key"]
}

DATE_COLUMNS = {
    "orders": ["purchase_date", "approved_date", "carrier_date", "delivered_date", "estimated_delivery_date"],
    "items": ["shipping_limit_date"],
    "reviews": ["review_date", "answer_date"],
    "acquisitions": ["first_contact_date", "won_date"]
}


def read_sql(query):
    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


def haversine(lat1, lon1, lat2, lon2):
    radius = 6371
    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    a = np.clip(a, 0, 1)
    return 2 * radius * np.arcsin(np.sqrt(a))


def to_number(df, columns):
    for column in columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")
    return df


def build_quality(frames):
    rows = []
    for name, df in frames.items():
        missing = int(df.isna().sum().sum())
        cells = max(len(df) * max(len(df.columns), 1), 1)
        duplicates = int(df.duplicated(subset=KEYS[name]).sum()) if KEYS.get(name) else 0
        rows.append({
            "table": name,
            "rows": len(df),
            "columns": len(df.columns),
            "missing": missing,
            "missing_pct": missing / cells,
            "duplicates": duplicates
        })
    return pd.DataFrame(rows)


def build_missing(frames):
    rows = []
    for name, df in frames.items():
        for column in df.columns:
            pct = df[column].isna().mean()
            if pct > 0:
                rows.append({"table": name, "column": column, "missing_pct": pct})
    return pd.DataFrame(rows).sort_values("missing_pct", ascending=False)


@lru_cache(maxsize=1)
def load_data():
    orders = read_sql(ORDERS_QUERY)
    items = read_sql(ITEMS_QUERY)
    payments = read_sql(PAYMENTS_QUERY)
    reviews = read_sql(REVIEWS_QUERY)
    acquisitions = read_sql(ACQUISITIONS_QUERY)
    customers = read_sql(CUSTOMERS_QUERY)
    products = read_sql(PRODUCTS_QUERY)
    sellers = read_sql(SELLERS_QUERY)
    geographies = read_sql(GEOGRAPHIES_QUERY)
    leads = read_sql(LEADS_QUERY)

    orders = orders.merge(read_sql(PAYMENT_SUMMARY_QUERY), on="order_id", how="left")
    orders = orders.merge(read_sql(REVIEW_SUMMARY_QUERY), on="order_id", how="left")
    orders = orders.merge(read_sql(ITEM_SUMMARY_QUERY), on="order_id", how="left")

    orders = to_number(orders, [
        "total_payment", "payment_count", "voucher_payments", "main_installments",
        "review_count", "avg_review_score", "item_count", "seller_count",
        "product_count", "revenue", "freight", "customer_latitude", "customer_longitude"
    ])

    for column in ["purchase_date", "approved_date", "carrier_date", "delivered_date", "estimated_delivery_date"]:
        orders[column] = pd.to_datetime(orders[column], errors="coerce")

    orders["delivery_days"] = (orders["delivered_date"] - orders["purchase_date"]).dt.days
    orders["approval_days"] = (orders["approved_date"] - orders["purchase_date"]).dt.days
    orders["carrier_days"] = (orders["carrier_date"] - orders["purchase_date"]).dt.days
    orders["is_late"] = pd.Series(
        np.where(
            orders["delivered_date"].notna(),
            orders["delivered_date"] > orders["estimated_delivery_date"],
            np.nan
        ),
        index=orders.index
    )
    orders["is_late"] = pd.to_numeric(orders["is_late"], errors="coerce")
    orders["has_voucher"] = (orders["voucher_payments"].fillna(0) > 0).astype(int)
    orders["order_month"] = orders["purchase_date"].dt.to_period("M").astype(str)
    orders["item_count"] = orders["item_count"].fillna(0)
    orders["seller_count"] = orders["seller_count"].fillna(0)
    orders["product_count"] = orders["product_count"].fillna(0)
    orders["revenue"] = orders["revenue"].fillna(0)
    orders["freight"] = orders["freight"].fillna(0)

    for column in ["purchase_date", "delivered_date", "estimated_delivery_date", "shipping_limit_date"]:
        items[column] = pd.to_datetime(items[column], errors="coerce")

    items["category"] = (
        items["product_category_name_english"]
        .fillna(items["product_category_name"])
        .fillna("Unknown")
    )
    items["item_total"] = items["price"] + items["freight_value"]
    items["product_volume_cm3"] = (
        items["product_length_cm"] * items["product_width_cm"] * items["product_height_cm"]
    )
    items["delivery_days"] = (items["delivered_date"] - items["purchase_date"]).dt.days
    items["is_late"] = pd.Series(
        np.where(
            items["delivered_date"].notna(),
            items["delivered_date"] > items["estimated_delivery_date"],
            np.nan
        ),
        index=items.index
    )
    items["is_late"] = pd.to_numeric(items["is_late"], errors="coerce")
    items["distance_km"] = haversine(
        items["customer_latitude"], items["customer_longitude"],
        items["seller_latitude"], items["seller_longitude"]
    )
    items = to_number(items, [
        "price", "freight_value", "item_total", "product_weight_g",
        "product_length_cm", "product_width_cm", "product_height_cm",
        "product_volume_cm3", "seller_latitude", "seller_longitude",
        "customer_latitude", "customer_longitude", "distance_km"
    ])

    payments["purchase_date"] = pd.to_datetime(payments["purchase_date"], errors="coerce")
    payments = to_number(payments, ["payment_installments", "payment_value"])
    payments["order_month"] = payments["purchase_date"].dt.to_period("M").astype(str)
    payments["has_voucher"] = payments["payment_type"].eq("voucher").astype(int)

    reviews["review_date"] = pd.to_datetime(reviews["review_date"], errors="coerce")
    reviews["answer_date"] = pd.to_datetime(reviews["answer_date"], errors="coerce")
    reviews["purchase_date"] = pd.to_datetime(reviews["purchase_date"], errors="coerce")
    reviews["delivered_date"] = pd.to_datetime(reviews["delivered_date"], errors="coerce")
    reviews["response_days"] = (reviews["answer_date"] - reviews["review_date"]).dt.days
    reviews["delivery_days"] = (reviews["delivered_date"] - reviews["purchase_date"]).dt.days
    reviews["comment_length"] = reviews["review_comment_message"].fillna("").str.len()
    reviews["review_month"] = reviews["review_date"].dt.to_period("M").astype(str)
    reviews = to_number(reviews, ["review_score", "response_days", "delivery_days", "comment_length"])

    acquisitions["first_contact_date"] = pd.to_datetime(acquisitions["first_contact_date"], errors="coerce")
    acquisitions["won_date"] = pd.to_datetime(acquisitions["won_date"], errors="coerce")
    acquisitions["days_to_won"] = (acquisitions["won_date"] - acquisitions["first_contact_date"]).dt.days
    acquisitions["month"] = acquisitions["first_contact_date"].dt.to_period("M").astype(str)
    acquisitions["is_converted"] = acquisitions["is_converted"].astype(int)
    acquisitions = to_number(acquisitions, ["declared_monthly_revenue", "days_to_won"])

    frames = {
        "customers": customers,
        "products": products,
        "sellers": sellers,
        "geographies": geographies,
        "leads": leads,
        "orders": orders,
        "items": items,
        "payments": payments,
        "reviews": reviews,
        "acquisitions": acquisitions
    }

    return {
        **frames,
        "quality": build_quality(frames),
        "missing": build_missing(frames)
    }


def filter_data(data, filters):
    start = pd.to_datetime(filters.get("start"))
    end = pd.to_datetime(filters.get("end")) + pd.Timedelta(days=1)

    orders = data["orders"].copy()
    items = data["items"].copy()
    payments = data["payments"].copy()
    reviews = data["reviews"].copy()
    acquisitions = data["acquisitions"].copy()

    orders = orders[(orders["purchase_date"] >= start) & (orders["purchase_date"] < end)]
    items = items[(items["purchase_date"] >= start) & (items["purchase_date"] < end)]
    payments = payments[(payments["purchase_date"] >= start) & (payments["purchase_date"] < end)]
    reviews = reviews[(reviews["purchase_date"] >= start) & (reviews["purchase_date"] < end)]
    acquisitions = acquisitions[
        (acquisitions["first_contact_date"] >= start) & (acquisitions["first_contact_date"] < end)
    ]

    statuses = filters.get("statuses")
    if statuses:
        orders = orders[orders["order_status"].isin(statuses)]
        items = items[items["order_status"].isin(statuses)]
        payments = payments[payments["order_status"].isin(statuses)]
        reviews = reviews[reviews["order_status"].isin(statuses)]

    states = filters.get("states")
    if states:
        orders = orders[orders["customer_state"].isin(states)]
        items = items[items["customer_state"].isin(states)]
        payments = payments[payments["customer_state"].isin(states)]
        reviews = reviews[reviews["customer_state"].isin(states)]

    payment_types = filters.get("payment_types")
    if payment_types:
        orders = orders[orders["main_payment_type"].isin(payment_types)]
        payments = payments[payments["payment_type"].isin(payment_types)]

    categories = filters.get("categories")
    if categories:
        items = items[items["category"].isin(categories)]

    seller_states = filters.get("seller_states")
    if seller_states:
        items = items[items["seller_state"].isin(seller_states)]

    if categories or seller_states:
        orders = orders[orders["order_id"].isin(items["order_id"].unique())]

    order_ids = orders["order_id"].unique()
    items = items[items["order_id"].isin(order_ids)]
    payments = payments[payments["order_id"].isin(order_ids)]
    reviews = reviews[reviews["order_id"].isin(order_ids)]

    origins = filters.get("origins")
    if origins:
        acquisitions = acquisitions[acquisitions["origin"].isin(origins)]

    segments = filters.get("segments")
    if segments:
        acquisitions = acquisitions[acquisitions["business_segment"].isin(segments)]

    return {
        **data,
        "orders": orders,
        "items": items,
        "payments": payments,
        "reviews": reviews,
        "acquisitions": acquisitions
    }

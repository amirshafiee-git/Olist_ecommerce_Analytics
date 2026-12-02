
import pandas as pd
from decimal import Decimal

from ETL.Transform_dimensions import (
    normalize_zip_code,
    normalize_city,
    normalize_state
)


def transform_order_items(data, dimensions):

    df = data["order_items"].copy()

    df = df.merge(dimensions["products"], on="product_id", how="left", validate="many_to_one")

    df = df.merge(dimensions["sellers"], on="seller_id", how="left", validate="many_to_one")

    df["shipping_limit_date"] = pd.to_datetime(df["shipping_limit_date"], errors="coerce")

    df["price"] = df["price"].map(
        lambda value: Decimal(str(value)).quantize(Decimal("0.01")))

    df["freight_value"] = df["freight_value"].map(
        lambda value: Decimal(str(value)).quantize(Decimal("0.01")))

    result = df[
        [
            "order_id",
            "order_item_id",
            "product_key",
            "seller_key",
            "shipping_limit_date",
            "price",
            "freight_value"]].copy()

    if len(result) != len(data['order_items']):
        raise ValueError("Fact row count does not match source order items.")
    if result.duplicated(["order_id", "order_item_id"]).any():
        raise ValueError("Duplicate order item records found.")
    if result[["product_key", "seller_key"]].isna().any().any():
        raise ValueError("Missing required dimension keys found.")
    return result



def transform_orders(data, dimensions):

    orders = data["orders"].copy()
    customers = data["customers"][
        [
            "customer_id",
            "customer_unique_id",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state"
        ]
    ].copy()

    df = orders.merge(
        customers,
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    df = df.merge(
        dimensions["customers"],
        on="customer_unique_id",
        how="left",
        validate="many_to_one"
    )

    df["customer_zip_code_prefix"] = normalize_zip_code(
        df["customer_zip_code_prefix"]
    )

    df["customer_city"] = normalize_city(df["customer_city"]).fillna("")

    df["customer_state"] = normalize_state(df["customer_state"])

    df = df.merge(
        dimensions["geographies"],
        left_on=[
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state"
        ],
        right_on=[
            "zip_code_prefix",
            "city",
            "state"
        ],
        how="left",
        validate="many_to_one"
    )

    date_columns = {
        "purchase_date": "order_purchase_timestamp",
        "approved_date": "order_approved_at",
        "carrier_date": "order_delivered_carrier_date",
        "delivered_date": "order_delivered_customer_date",
        "estimated_delivery_date": "order_estimated_delivery_date"
    }

    for target_column, source_column in date_columns.items():
        df[target_column] = pd.to_datetime(
            df[source_column],
            errors="coerce"
        )

    result = df[
        [
            "order_id",
            "customer_id",
            "customer_key",
            "geography_key",
            "purchase_date",
            "approved_date",
            "carrier_date",
            "delivered_date",
            "estimated_delivery_date",
            "order_status"
        ]
    ].copy()

    result = result.rename(
        columns={"geography_key": "customer_geography_key"}
    )

    if len(result) != len(orders):
        raise ValueError("Fact row count does not match source orders.")

    if result["order_id"].duplicated().any():
        raise ValueError("Duplicate order records found.")

    if result[["customer_key", "purchase_date"]].isna().any().any():
        raise ValueError("Missing required dimension keys found.")

    return result




def transform_payments(data, dimensions):

    payments = data["payments"].copy()

    df = payments.merge(
        dimensions["orders"],
        on="order_id",
        how="left",
        validate="many_to_one"
    )

    df["payment_value"] = df["payment_value"].map(
        lambda value: Decimal(str(value)).quantize(Decimal("0.01"))
    )

    result = df[
        [
            "order_id",
            "payment_sequential",
            "customer_key",
            "payment_type",
            "payment_installments",
            "payment_value"
        ]
    ].copy()

    if len(result) != len(payments):
        raise ValueError("Fact row count does not match source payments.")

    if result["customer_key"].isna().any():
        raise ValueError("Missing customer keys found in payments.")

    return result



def transform_reviews(data, dimensions):

    reviews = data["reviews"].copy()

    df = reviews.merge(
        dimensions["orders"],
        on="order_id",
        how="left",
        validate="many_to_one"
    )

    df["review_date"] = pd.to_datetime(
        df["review_creation_date"],
        errors="coerce"
    )

    df["answer_date"] = pd.to_datetime(
        df["review_answer_timestamp"],
        errors="coerce"
    )

    result = df[
        [
            "review_id",
            "order_id",
            "customer_key",
            "review_date",
            "answer_date",
            "review_score",
            "review_comment_title",
            "review_comment_message"
        ]
    ].copy()

    if len(result) != len(reviews):
        raise ValueError("Fact row count does not match source reviews.")

    if result[["customer_key", "review_date"]].isna().any().any():
        raise ValueError("Missing customer keys or review dates found.")

    return result



def transform_seller_acquisitions(data, dimensions):

    leads = data["marketing_leads"].copy()

    closed_deals = data["closed_deals"][
        ["mql_id", "seller_id", "sdr_id", "sr_id", "won_date"]
    ].copy()

    df = leads.merge(closed_deals,on="mql_id",how="left",validate="one_to_one")

    df = df.merge(dimensions["leads"],on="mql_id",how="left",validate="one_to_one")

    df = df.merge(dimensions["sellers"],on="seller_id",how="left",validate="many_to_one")

    df["first_contact_date"] = pd.to_datetime(
        df["first_contact_date"],
        errors="coerce"
    )

    df["won_date"] = pd.to_datetime(
        df["won_date"],
        errors="coerce"
    )

    df["is_converted"] = df["seller_id"].notna()

    result = df[
        [
            "lead_key",
            "seller_key",
            "first_contact_date",
            "won_date",
            "is_converted",
            "sdr_id",
            "sr_id"
        ]].copy()

    if len(result) != len(leads):
        raise ValueError("Fact row count does not match source marketing leads.")

    if result[["lead_key", "first_contact_date"]].isna().any().any():
        raise ValueError("Missing required lead keys or dates found.")

    return result

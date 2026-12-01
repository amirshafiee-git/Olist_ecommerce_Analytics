
import pandas as pd
from decimal import Decimal


def transform_fact_order_items(data, dimensions):

    df = data["order_items"].copy()

    df = df.merge(dimensions["products"], on="product_id", how="left", validate="many_to_one")

    df = df.merge(dimensions["sellers"], on="seller_id", how="left", validate="many_to_one")

    # df = df.merge(dimensions["geography"],
    #     on=[
    #         "seller_zip_code_prefix","seller_city","seller_state"],
    #     how="left", validate="many_to_one")

    date_mapping = dimensions["dates"].set_index("full_date")["date_key"]

    date_columns = {
        "shipping_limit_date_key": "shipping_limit_date"
    }

    for key_column, source_column in date_columns.items():
        dates = pd.to_datetime(df[source_column],errors="coerce").dt.normalize()
        df[key_column] = dates.map(date_mapping).astype("Int64")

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
            "shipping_limit_date_key",
            "price",
            "freight_value"]].copy()

    if len(result) != len(data['order_items']):
        raise ValueError("Fact row count does not match source order items.")
    if result.duplicated(["order_id", "order_item_id"]).any():
        raise ValueError("Duplicate order item records found.")
    return result



def transform_fact_orders(data, dimensions):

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
    df["customer_zip_code_prefix"] = (
    df["customer_zip_code_prefix"]
    .astype("string")
    .str.zfill(5)
    )

    dimensions["geography"]["zip_code_prefix"] = (
        dimensions["geography"]["zip_code_prefix"]
        .astype("string")
        .str.zfill(5)
    )
    df = df.merge(
        dimensions["geography"],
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

    date_mapping = dimensions["dates"].set_index("full_date")["date_key"]

    date_columns = {
        "purchase_date_key": "order_purchase_timestamp",
        "approved_date_key": "order_approved_at",
        "carrier_date_key": "order_delivered_carrier_date",
        "delivered_date_key": "order_delivered_customer_date",
        "estimated_delivery_date_key": "order_estimated_delivery_date"
    }

    for key_column, source_column in date_columns.items():
        dates = pd.to_datetime(
            df[source_column],
            errors="coerce"
        ).dt.normalize()

        df[key_column] = dates.map(date_mapping).astype("Int64")

    result = df[
        [
            "order_id",
            "customer_id",
            "customer_key",
            "geography_key",
            "purchase_date_key",
            "approved_date_key",
            "carrier_date_key",
            "delivered_date_key",
            "estimated_delivery_date_key",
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

    if result[["customer_key", "purchase_date_key"]].isna().any().any():
        raise ValueError("Missing required dimension keys found.")

    return result




def transform_fact_payments(data, dimensions):

    payments = data["payments"].copy()

    orders = data["orders"][["order_id", "customer_id", "order_purchase_timestamp"]].copy()

    customers = data["customers"][["customer_id", "customer_unique_id"]].copy()

    df = payments.merge(orders, on="order_id", how="left", validate="many_to_one")

    df = df.merge(customers, on="customer_id", how="left", validate="many_to_one")

    df = df.merge(dimensions["customers"], on="customer_unique_id", how="left", validate="many_to_one")

    date_mapping = dimensions["dates"].set_index("full_date")["date_key"]

    dates = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce").dt.normalize()
    df["purchase_date_key"] = dates.map(date_mapping).astype("Int64")

    df["payment_value"] = df["payment_value"].map(
        lambda value: Decimal(str(value)).quantize(Decimal("0.01"))
    )

    result = df[
        [
            "order_id",
            "payment_sequential",
            "customer_key",
            "purchase_date_key",
            "payment_type",
            "payment_installments",
            "payment_value"
        ]
    ].copy()

    if len(result) != len(payments):
        raise ValueError("Fact row count does not match source payments.")

    return result



def transform_fact_reviews(data, dimensions):

    reviews = data["reviews"].copy()

    orders = data["orders"][["order_id", "customer_id"]].copy()

    customers = data["customers"][["customer_id", "customer_unique_id"]].copy()

    df = reviews.merge(orders, on="order_id", how="left", validate="many_to_one")

    df = df.merge(customers, on="customer_id", how="left", validate="many_to_one")

    df = df.merge(dimensions["customers"], on="customer_unique_id", how="left", validate="many_to_one")

    date_mapping = dimensions["dates"].set_index("full_date")["date_key"]

    creation_dates = pd.to_datetime(df["review_creation_date"], errors="coerce").dt.normalize()
    answer_dates = pd.to_datetime(df["review_answer_timestamp"], errors="coerce").dt.normalize()

    df["review_date_key"] = creation_dates.map(date_mapping).astype("Int64")
    df["answer_date_key"] = answer_dates.map(date_mapping).astype("Int64")

    result = df[
        [
            "review_id",
            "order_id",
            "customer_key",
            "review_date_key",
            "answer_date_key",
            "review_score",
            "review_comment_title",
            "review_comment_message"
        ]
    ].copy()

    if len(result) != len(reviews):
        raise ValueError("Fact row count does not match source reviews.")

    return result



def transform_fact_seller_acquisition(data, dimensions):

    leads = data["marketing_leads"].copy()

    closed_deals = data["closed_deals"][
        ["mql_id", "seller_id", "sdr_id", "sr_id", "won_date"]
    ].copy()

    df = leads.merge(closed_deals,on="mql_id",how="left",validate="one_to_one")

    df = df.merge(dimensions["leads"],on="mql_id",how="left",validate="one_to_one")

    df = df.merge(dimensions["sellers"],on="seller_id",how="left",validate="many_to_one")

    date_mapping = dimensions["dates"].set_index("full_date")["date_key"]

    first_contact_dates = pd.to_datetime(df["first_contact_date"], errors="coerce").dt.normalize()
    won_dates = pd.to_datetime(df["won_date"], errors="coerce").dt.normalize()

    df["first_contact_date_key"] = first_contact_dates.map(date_mapping).astype("Int64")
    df["won_date_key"] = won_dates.map(date_mapping).astype("Int64")

    df["is_converted"] = df["seller_id"].notna()

    result = df[
        [
            "lead_key",
            "seller_key",
            "first_contact_date_key",
            "won_date_key",
            "is_converted",
            "sdr_id",
            "sr_id"
        ]].copy()

    if len(result) != len(leads):
        raise ValueError("Fact row count does not match source marketing leads.")

    return result

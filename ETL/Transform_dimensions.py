
import pandas as pd


def transform_dim_date(data):
    date_columns = [
        data["orders"]["order_purchase_timestamp"],
        data["orders"]["order_approved_at"],
        data["orders"]["order_delivered_carrier_date"],
        data["orders"]["order_delivered_customer_date"],
        data["orders"]["order_estimated_delivery_date"],
        data["order_items"]["shipping_limit_date"],
        data["reviews"]["review_creation_date"],
        data["reviews"]["review_answer_timestamp"],
        data["marketing_leads"]["first_contact_date"],
        data["closed_deals"]["won_date"]
    ]

    all_dates = pd.concat(
        [pd.to_datetime(column, errors="coerce") for column in date_columns],
        ignore_index=True
    )

    all_dates = all_dates.dropna().dt.normalize()

    date_range = pd.date_range(
        start=all_dates.min(),
        end=all_dates.max(),
        freq="D"
    )

    df = pd.DataFrame({
        "full_date": date_range
    })

    df["date_key"] = df["full_date"].dt.strftime("%Y%m%d").astype("int32")
    df["day"] = df["full_date"].dt.day
    df["month"] = df["full_date"].dt.month
    df["quarter"] = df["full_date"].dt.quarter
    df["year"] = df["full_date"].dt.year
    df["day_of_week"] = df["full_date"].dt.dayofweek
    df["month_name"] = df["full_date"].dt.month_name()
    df["is_weekend"] = df["day_of_week"] >= 5

    return df




def transform_dim_customers(data):
    customers = data["customers"].copy()

    customers["customer_unique_id"] = (customers["customer_unique_id"].astype("string").str.strip())

    customers["customer_zip_code_prefix"] = (customers["customer_zip_code_prefix"].astype("string").str.strip())

    if customers["customer_unique_id"].isna().any():
        raise ValueError("customer_unique_id contains null values.")

    address_columns = [
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state"
    ]

    grouped_customers = (
        customers.groupby(
            ["customer_unique_id"] + address_columns,
            dropna=False
        )
        .size()
        .reset_index(name="frequency")
    )

    grouped_customers = grouped_customers.sort_values(
        [
            "customer_unique_id",
            "frequency",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state"
        ],
        ascending=[True, False, True, True, True],
        na_position="last"
    )

    dim_customers = (
        grouped_customers
        .drop_duplicates(
            subset=["customer_unique_id"],
            keep="first"
        )
        [
            [
                "customer_unique_id",
                "customer_zip_code_prefix",
                "customer_city",
                "customer_state"
            ]
        ]
        .reset_index(drop=True)
    )

    return dim_customers



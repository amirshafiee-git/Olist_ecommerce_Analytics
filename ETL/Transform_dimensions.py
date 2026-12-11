import pandas as pd
from decimal import Decimal


def normalize_zip_code(series):
    return (
        series
        .astype("string")
        .str.strip()
        .str.zfill(5)
    )


def normalize_city(series):
    return (
        series
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.lower()
    )


def normalize_state(series):
    return (
        series
        .astype("string")
        .str.strip()
        .str.upper()
    )


def transform_customers(data):
    customers = data["customers"].copy()

    customers["customer_unique_id"] = (customers["customer_unique_id"].astype("string").str.strip())

    customers["customer_zip_code_prefix"] = normalize_zip_code(customers["customer_zip_code_prefix"])

    customers["customer_city"] = normalize_city(customers["customer_city"])

    customers["customer_state"] = normalize_state(customers["customer_state"])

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

    result_customers = (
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

    return result_customers



def transform_products(data):
    products = data["products"].copy()
    categories = data["category_translation"].copy()

    products = products.rename(
        columns={
            "product_name_lenght": "product_name_length",
            "product_description_lenght": "product_description_length"
        }
    )

    products["product_id"] = (products["product_id"].astype("string").str.strip())
    categories["product_category_name"] = (categories["product_category_name"].astype("string").str.strip())

    products = products.merge(
        categories,
        on="product_category_name",
        how="left",
        validate="many_to_one"
    )

    numeric_columns = [
        "product_name_length",
        "product_description_length",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    for column in numeric_columns:
        products[column] = pd.to_numeric(products[column], errors="coerce").astype("Int64")

    products = products[
        [
            "product_id",
            "product_category_name",
            "product_category_name_english",
            "product_name_length",
            "product_description_length",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm"
        ]
    ]

    return products.reset_index(drop=True)


def transform_geographies(data):
    geolocation = data["geolocation"].copy()

    geolocation["zip_code_prefix"] = normalize_zip_code(
        geolocation["geolocation_zip_code_prefix"]
    )

    geolocation["city"] = (
        normalize_city(geolocation["geolocation_city"])
        .fillna("")
    )

    geolocation["state"] = normalize_state(
        geolocation["geolocation_state"]
    )

    geolocation["latitude"] = pd.to_numeric(
        geolocation["geolocation_lat"],
        errors="coerce"
    )

    geolocation["longitude"] = pd.to_numeric(
        geolocation["geolocation_lng"],
        errors="coerce"
    )

    geography = (
        geolocation.groupby(
            ["zip_code_prefix", "city", "state"],
            as_index=False,
            dropna=False
        )
        .agg(
            latitude=("latitude", "median"),
            longitude=("longitude", "median")
        )
    )

    customers = data["customers"].copy()

    customer_addresses = pd.DataFrame({
        "zip_code_prefix": normalize_zip_code(customers["customer_zip_code_prefix"]),
        "city": normalize_city(customers["customer_city"]).fillna(""),
        "state": normalize_state(customers["customer_state"]),
        "latitude": pd.NA,
        "longitude": pd.NA
    })

    sellers = data["sellers"].copy()

    seller_addresses = pd.DataFrame({
        "zip_code_prefix": normalize_zip_code(sellers["seller_zip_code_prefix"]),
        "city": normalize_city(sellers["seller_city"]).fillna(""),
        "state": normalize_state(sellers["seller_state"]),
        "latitude": pd.NA,
        "longitude": pd.NA
    })

    addresses = pd.concat(
        [geography, customer_addresses, seller_addresses],
        ignore_index=True
    )

    addresses = addresses.drop_duplicates(
        subset=["zip_code_prefix", "city", "state"],
        keep="first"
    )

    addresses["latitude"] = pd.to_numeric(addresses["latitude"], errors="coerce")
    addresses["longitude"] = pd.to_numeric(addresses["longitude"], errors="coerce")

    addresses = addresses[
        [
            "zip_code_prefix",
            "city",
            "state",
            "latitude",
            "longitude"
        ]
    ]

    if addresses.duplicated(subset=["zip_code_prefix", "city", "state"]).any():
        raise ValueError("Duplicate geography combinations found.")

    if not addresses["zip_code_prefix"].str.fullmatch(r"\d{5}").all():
        raise ValueError("Invalid ZIP Code found.")

    return addresses.reset_index(drop=True)


def transform_sellers(data, geographies):
    sellers = data["sellers"].copy()

    sellers["seller_id"] = (sellers["seller_id"].astype("string").str.strip())

    sellers["seller_zip_code_prefix"] = normalize_zip_code(
        sellers["seller_zip_code_prefix"]
    )

    sellers["seller_city"] = normalize_city(sellers["seller_city"]).fillna("")

    sellers["seller_state"] = normalize_state(sellers["seller_state"])

    if sellers["seller_id"].isna().any():
        raise ValueError("seller_id contains null values.")

    if sellers["seller_id"].duplicated().any():
        raise ValueError("Duplicate seller_id values found.")

    if not sellers["seller_zip_code_prefix"].str.fullmatch(r"\d{5}").all():
        raise ValueError("Invalid seller ZIP Code found.")

    sellers = sellers.merge(
        geographies,
        left_on=[
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state"
        ],
        right_on=[
            "zip_code_prefix",
            "city",
            "state"
        ],
        how="left",
        validate="many_to_one"
    )

    sellers = sellers[
        [
            "seller_id",
            "geography_key"
        ]
    ]

    return sellers.reset_index(drop=True)


def transform_leads(data):
    mqls = data["marketing_leads"].copy()
    deals = data["closed_deals"].copy()

    string_columns = [
        "mql_id",
        "landing_page_id",
        "origin"
    ]

    for column in string_columns:
        mqls[column] = (
            mqls[column]
            .astype("string")
            .str.strip()
        )

    deal_string_columns = [
        "mql_id",
        "business_segment",
        "lead_type",
        "lead_behaviour_profile",
        "average_stock",
        "business_type"
    ]

    for column in deal_string_columns:
        deals[column] = (
            deals[column]
            .astype("string")
            .str.strip()
        )

    deals["has_company"] = (
        deals["has_company"]
        .astype("boolean")
        .astype("object")
    )

    deals["has_gtin"] = (
        deals["has_gtin"]
        .astype("boolean")
        .astype("object")
    )

    deals["declared_product_catalog_size"] = pd.to_numeric(
        deals["declared_product_catalog_size"],
        errors="coerce"
    ).astype("Int64").astype("object")

    deals["declared_monthly_revenue"] = deals[
        "declared_monthly_revenue"
    ].map(
        lambda value: Decimal(str(value)) if pd.notna(value) else None
    )

    leads = mqls.merge(
        deals[
            [
                "mql_id",
                "business_segment",
                "lead_type",
                "lead_behaviour_profile",
                "has_company",
                "has_gtin",
                "average_stock",
                "business_type",
                "declared_product_catalog_size",
                "declared_monthly_revenue"
            ]
        ],
        on="mql_id",
        how="left",
        validate="one_to_one"
    )

    leads = leads[
        [
            "mql_id",
            "landing_page_id",
            "origin",
            "business_segment",
            "lead_type",
            "lead_behaviour_profile",
            "has_company",
            "has_gtin",
            "average_stock",
            "business_type",
            "declared_product_catalog_size",
            "declared_monthly_revenue"
        ]
    ]

    if leads["mql_id"].isna().any():
        raise ValueError("MQL ID contains null values.")

    if leads["mql_id"].duplicated().any():
        raise ValueError("Duplicate MQL IDs found.")

    if len(leads) != len(mqls):
        raise ValueError("Unexpected number of rows after merging.")

    return leads.reset_index(drop=True)

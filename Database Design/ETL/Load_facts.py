
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.dialects.mysql import insert

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Config.Database import engine
from ETL.Extract import extract_all
from ETL.Column_policy import validate_dataframe

from ETL.Transform_facts import (
    transform_orders,
    transform_order_items,
    transform_payments,
    transform_reviews,
    transform_seller_acquisitions)

from Models.Facts import (
    Order,
    OrderItem,
    Payment,
    Review,
    SellerAcquisition)


def load_dimension_lookups():

    with engine.connect() as connection:

        customers = pd.read_sql_query(
            text("SELECT customer_key, customer_unique_id FROM customers"),
            connection
        )

        products = pd.read_sql_query(
            text("SELECT product_key, product_id FROM products"),
            connection
        )

        sellers = pd.read_sql_query(
            text("""
                SELECT seller_key, seller_id
                FROM sellers
            """),
            connection
        )

        geography = pd.read_sql_query(
            text("""
                SELECT geography_key, zip_code_prefix, city, state
                FROM geographies
            """),
            connection
        )

        leads = pd.read_sql_query(
            text("SELECT lead_key, mql_id FROM leads"),
            connection
        )

    return {
        "customers": customers,
        "products": products,
        "sellers": sellers,
        "geographies": geography,
        "leads": leads
    }


def load_orders_lookup():

    with engine.connect() as connection:
        orders = pd.read_sql_query(
            text("SELECT order_id, customer_key FROM orders"),
            connection
        )

    return orders


def load_dataframe(df, model, refresh=False, batch_size=1000):

    table = model.__table__

    validate_dataframe(df, table.name)

    records = df.astype(object).where(pd.notna(df), None).to_dict("records")

    if not records:
        print(f"No records to load into {table.name}")
        return

    with engine.begin() as connection:

        if refresh:
            connection.execute(table.delete())

        primary_keys = {column.name for column in table.primary_key.columns}

        for start in range(0, len(records), batch_size):

            batch = records[start:start + batch_size]

            statement = insert(table).values(batch)

            update_values = {
                column.name: statement.inserted[column.name]
                for column in table.columns
                if column.name not in primary_keys and column.name in df.columns
            }

            if refresh:
                connection.execute(statement)
            else:
                statement = statement.on_duplicate_key_update(**update_values)
                connection.execute(statement)

    print(f"Loaded {len(records)} rows into {table.name}")


def load_orders(data, dimensions):

    df = transform_orders(data, dimensions)

    load_dataframe(df, Order)



def load_order_items(data, dimensions):

    df = transform_order_items(data, dimensions)

    load_dataframe(df, OrderItem)


def load_payments(data, dimensions):

    df = transform_payments(data, dimensions)

    load_dataframe(df, Payment)


def load_reviews(data, dimensions):

    df = transform_reviews(data, dimensions)

    load_dataframe(df, Review, refresh=True)


def load_seller_acquisitions(data, dimensions):

    df = transform_seller_acquisitions(data, dimensions)

    load_dataframe(df, SellerAcquisition)


def load_all_facts():

    data = extract_all()

    dimensions = load_dimension_lookups()

    load_orders(data, dimensions)
    load_order_items(data, dimensions)

    dimensions["orders"] = load_orders_lookup()

    load_payments(data, dimensions)
    load_reviews(data, dimensions)
    load_seller_acquisitions(data, dimensions)

    print("All facts loaded successfully.")


if __name__ == "__main__":
    load_all_facts()

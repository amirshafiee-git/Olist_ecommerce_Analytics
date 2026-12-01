
import pandas as pd
from sqlalchemy import text
from sqlalchemy.dialects.mysql import insert

from Config.Database import engine
from ETL.Extract import extract_all

from ETL.Transform_facts import (
    transform_fact_orders,
    transform_fact_order_items,
    transform_fact_payments,
    transform_fact_reviews,
    transform_fact_seller_acquisition)

from Models.Facts import (
    FactOrders,
    FactOrderItems,
    FactPayments,
    FactReviews,
    FactSellerAcquisition)


def load_dimension_lookups():

    with engine.connect() as connection:

        customers = pd.read_sql_query(
            text("SELECT customer_key, customer_unique_id FROM dim_customers"),
            connection
        )

        products = pd.read_sql_query(
            text("SELECT product_key, product_id FROM dim_products"),
            connection
        )

        sellers = pd.read_sql_query(
            text("""
                SELECT seller_key, seller_id, seller_zip_code_prefix,
                       seller_city, seller_state
                FROM dim_sellers
            """),
            connection
        )

        geography = pd.read_sql_query(
            text("""
                SELECT geography_key, zip_code_prefix, city, state
                FROM dim_geography
            """),
            connection
        )

        dates = pd.read_sql_query(
            text("SELECT date_key, full_date FROM dim_date"),
            connection
        )

        leads = pd.read_sql_query(
            text("SELECT lead_key, mql_id FROM dim_leads"),
            connection
        )

    dates["full_date"] = pd.to_datetime(dates["full_date"]).dt.normalize()

    return {
        "customers": customers,
        "products": products,
        "sellers": sellers,
        "geography": geography,
        "dates": dates,
        "leads": leads
    }


def load_dataframe(df, model, refresh=False, batch_size=1000):

    table = model.__table__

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


def load_fact_orders(data, dimensions):

    df = transform_fact_orders(data, dimensions)

    load_dataframe(df, FactOrders)



def load_fact_order_items(data, dimensions):

    df = transform_fact_order_items(data, dimensions)

    load_dataframe(df, FactOrderItems)


def load_fact_payments(data, dimensions):

    df = transform_fact_payments(data, dimensions)

    load_dataframe(df, FactPayments)


def load_fact_reviews(data, dimensions):

    df = transform_fact_reviews(data, dimensions)

    load_dataframe(df, FactReviews, refresh=True)


def load_fact_seller_acquisition(data, dimensions):

    df = transform_fact_seller_acquisition(data, dimensions)

    load_dataframe(df, FactSellerAcquisition)


def load_all_facts():

    data = extract_all()

    dimensions = load_dimension_lookups()

    load_fact_orders(data, dimensions)
    load_fact_order_items(data, dimensions)
    load_fact_payments(data, dimensions)
    load_fact_reviews(data, dimensions)
    load_fact_seller_acquisition(data, dimensions)

    print("All facts loaded successfully.")



if __name__ == "__main__":
    load_all_facts()

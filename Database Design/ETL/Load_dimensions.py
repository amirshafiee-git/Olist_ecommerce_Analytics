
import sys
from pathlib import Path

import pandas as pd

from sqlalchemy import text
from sqlalchemy.dialects.mysql import insert

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Config.Database import engine
from Models.Dimensions import (
    Customer,
    Product,
    Seller,
    Geography,
    Lead
)

from ETL.Extract import extract_all
from ETL.Column_policy import validate_dataframe
from ETL.Transform_dimensions import (
    transform_customers,
    transform_products,
    transform_geographies,
    transform_sellers,
    transform_leads
)


def load_dimension(data, table_name, model, transform_function, *transform_args):
    df = transform_function(data, *transform_args)

    validate_dataframe(df, table_name)

    table = model.__table__

    records = df.astype(object).where(pd.notna(df), None).to_dict(orient="records")

    with engine.begin() as connection:
        for start in range(0, len(records), 1000):
            batch = records[start:start + 1000]

            statement = insert(table).values(batch)

            update_values = {
                column.name: statement.inserted[column.name]
                for column in table.columns
                if column.name != table.primary_key.columns.keys()[0]
                and column.name in df.columns
            }

            statement = statement.on_duplicate_key_update(
                **update_values
            )

            connection.execute(statement)

    print(f"Loaded {len(df)} rows into {table_name}")


def load_geography_lookup():
    with engine.connect() as connection:
        geography = pd.read_sql_query(
            text("""
                SELECT geography_key, zip_code_prefix, city, state
                FROM geographies
            """),
            connection
        )

    return geography


def load_all_dimensions():
    data = extract_all()

    load_dimension(
        data,
        "customers",
        Customer,
        transform_customers
    )

    load_dimension(
        data,
        "products",
        Product,
        transform_products
    )

    load_dimension(
        data,
        "leads",
        Lead,
        transform_leads
    )

    load_dimension(
        data,
        "geographies",
        Geography,
        transform_geographies
    )

    geographies = load_geography_lookup()

    load_dimension(
        data,
        "sellers",
        Seller,
        transform_sellers,
        geographies
    )

    print("All dimensions loaded successfully.")


if __name__ == "__main__":
    load_all_dimensions()


import pandas as pd

from sqlalchemy import Table
from sqlalchemy.dialects.mysql import insert

from Config.Database import engine
from Models.Dimensions import (
    DimCustomers,
    DimProducts,
    DimSellers,
    DimGeography,
    DimDate,
    DimLeads
)

from ETL.Extract import extract_all
from ETL.Transform_dimensions import (
    transform_dim_customers,
    transform_dim_products,
    transform_dim_sellers,
    transform_dim_geography,
    transform_dim_date,
    transform_dim_leads
)


DIMENSIONS = [
    (
        "dim_customers",
        DimCustomers,
        transform_dim_customers
    ),
    (
        "dim_products",
        DimProducts,
        transform_dim_products
    ),
    (
        "dim_sellers",
        DimSellers,
        transform_dim_sellers
    ),
    (
        "dim_geography",
        DimGeography,
        transform_dim_geography
    ),
    (
        "dim_date",
        DimDate,
        transform_dim_date
    ),
    (
        "dim_leads",
        DimLeads,
        transform_dim_leads
    )
]


def load_dimension(data, table_name, model, transform_function):
    df = transform_function(data)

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


def load_all_dimensions():
    data = extract_all()

    for table_name, model, transform_function in DIMENSIONS:
        load_dimension(
            data,
            table_name,
            model,
            transform_function
        )

    print("All dimensions loaded successfully.")


if __name__ == "__main__":
    load_all_dimensions()

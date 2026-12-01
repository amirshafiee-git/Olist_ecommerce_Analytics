
from sqlalchemy import URL, create_engine, text, inspect

from Config.Database import engine, DATABASE_NAME, database_url
from Models.Base import Base

from Models.Dimensions import (
    DimCustomers,
    DimProducts,
    DimSellers,
    DimGeography,
    DimDate,
    DimLeads
)

from Models.Facts import (
    FactOrders,
    FactOrderItems,
    FactPayments,
    FactReviews,
    FactSellerAcquisition
)


def initialize_database():

    server_url = URL.create(
        drivername=database_url.drivername,
        username=database_url.username,
        password=database_url.password,
        host=database_url.host,
        port=database_url.port,
        query=database_url.query
    )

    server_engine = create_engine(server_url)

    try:
        with server_engine.begin() as connection:
            connection.execute(
                text(
                    f"CREATE DATABASE IF NOT EXISTS `{DATABASE_NAME}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            )
    finally:
        server_engine.dispose()

    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    print(f"Database: {DATABASE_NAME}")
    print(f"Tables created: {len(tables)}")

    for table in tables:
        print(f"- {table}")



if __name__ == "__main__":
    initialize_database()

from config.Database import engine , DATABASE_NAME, database_url
from models.Base import Base
from sqlalchemy import create_engine, text

from models.Facts import (
    FactOrderItems ,
    FactPayments, 
    FactReviews, 
    FactSellerAcquisition)

from models.Dimensions import (
    DimCustomers,
    DimProducts,
    DimSellers,
    DimGeography,
    DimDate,
    DimLeads
)
def initialize_database():

    server_url = database_url.set(database=None)
    server_engine = create_engine(server_url)

    with server_engine.connect() as connection:
        connection.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{DATABASE_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )
        connection.commit()

    server_engine.dispose()

    Base.metadata.create_all(bind=engine)

    print("Database initialization completed!")


if __name__ == "__main__":
    initialize_database()





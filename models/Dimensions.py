from Models.Base import Base

from sqlalchemy import (
    BigInteger, Integer, Float, SmallInteger , DECIMAL,
    String, Text, CHAR,
    Boolean,
    Date, UniqueConstraint
)

from sqlalchemy.orm import Mapped , mapped_column
from datetime import date
from decimal import Decimal

class DimCustomers(Base):
    __tablename__ = "dim_customers"

    customer_key : Mapped[int] = mapped_column(
        BigInteger , primary_key= True , autoincrement=True
    )

    customer_unique_id : Mapped[str] = mapped_column(
        CHAR(32) , nullable= False , unique= True
    )
    
    customer_zip_code_prefix: Mapped[str | None] = mapped_column(
        CHAR(5), nullable=True
    )

    customer_city: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    customer_state: Mapped[str | None] = mapped_column(
        CHAR(2), nullable=True
    )
class DimProducts(Base):
    __tablename__ = "dim_products"

    product_key : Mapped[int] = mapped_column(
        BigInteger, primary_key= True , autoincrement= True
    )

    product_id : Mapped[str] = mapped_column(
        CHAR(32) , nullable= False , unique= True
    )

    product_category_name: Mapped[str | None] = mapped_column(
        String(100) , nullable= True
    )

    product_category_name_english : Mapped[str | None] = mapped_column(
        String(100) , nullable= True
    )

    product_name_length: Mapped[int | None] = mapped_column(Integer)
    product_description_length: Mapped[int | None] = mapped_column(Integer)
    product_photos_qty: Mapped[int | None] = mapped_column(Integer)

    product_weight_g: Mapped[int | None] = mapped_column(Integer)
    product_length_cm: Mapped[int | None] = mapped_column(Integer)
    product_height_cm: Mapped[int | None] = mapped_column(Integer)
    product_width_cm: Mapped[int | None] = mapped_column(Integer)

class DimSellers(Base) :
    __tablename__ = "dim_sellers"

    seller_key: Mapped[int] = mapped_column(
        BigInteger , nullable= False , autoincrement= True , primary_key= True
    )

    seller_id : Mapped[str] = mapped_column(
        CHAR(32) , nullable= False , unique= True
    )
    
    seller_zip_code_prefix : Mapped[str | None] = mapped_column(
        String(10) , nullable= True
    )

    seller_city: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    seller_state: Mapped[str | None] = mapped_column(
        CHAR(2),
        nullable=True
    )



class DimGeography(Base):
    __tablename__ = "dim_geography"

    __table_args__ = (
        UniqueConstraint(
            "zip_code_prefix",
            "city",
            "state",
            name="uq_geography_location"
        ),
    )

    geography_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    zip_code_prefix: Mapped[str] = mapped_column(
        CHAR(5), nullable=False
    )

    city: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    state: Mapped[str | None] = mapped_column(
        CHAR(2), nullable=True
    )

    latitude: Mapped[float | None] = mapped_column(Float)

    longitude: Mapped[float | None] = mapped_column(Float)
    
    
class DimDate(Base) :
    __tablename__ = "dim_date"

    date_key : Mapped[int] = mapped_column(
        Integer , primary_key= True
    )

    full_date : Mapped[date] = mapped_column(
        Date , nullable= False , unique= True
    )

    day : Mapped[int] = mapped_column(
        SmallInteger , nullable= False
    )

    month: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    month_name: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    quarter: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    year: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    day_of_week: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    is_weekend: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )


class DimLeads(Base) :
    __tablename__ = "dim_leads"

    lead_key: Mapped[int] = mapped_column(
        BigInteger , primary_key= True , autoincrement= True
    )

    mql_id : Mapped[str] = mapped_column(
        CHAR(32) , unique= True , nullable= False
    )

    landing_page_id: Mapped[str | None] = mapped_column(
        CHAR(32), nullable=True
    )

    origin: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    business_segment: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    lead_type: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    lead_behaviour_profile: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    has_company: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True
    )

    has_gtin: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True
    )

    average_stock: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    business_type: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    declared_product_catalog_size: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    declared_monthly_revenue: Mapped[Decimal | None] = mapped_column(
        DECIMAL(15, 2), nullable=True
    )
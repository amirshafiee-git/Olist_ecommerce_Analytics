from Models.Base import Base

from sqlalchemy import (
    BigInteger, Integer, Float,
    String, CHAR,
    UniqueConstraint, ForeignKey
)

from sqlalchemy.orm import Mapped , mapped_column

class Customer(Base):
    __tablename__ = "customers"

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


class Product(Base):
    __tablename__ = "products"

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


class Geography(Base):
    __tablename__ = "geographies"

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
        String(100, collation="utf8mb4_bin"), nullable=True
    )

    state: Mapped[str | None] = mapped_column(
        CHAR(2), nullable=True
    )

    latitude: Mapped[float | None] = mapped_column(Float)

    longitude: Mapped[float | None] = mapped_column(Float)


class Seller(Base) :
    __tablename__ = "sellers"

    seller_key: Mapped[int] = mapped_column(
        BigInteger , nullable= False , autoincrement= True , primary_key= True
    )

    seller_id : Mapped[str] = mapped_column(
        CHAR(32) , nullable= False , unique= True
    )

    geography_key : Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("geographies.geography_key"),
        nullable=True
    )


class Lead(Base) :
    __tablename__ = "leads"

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


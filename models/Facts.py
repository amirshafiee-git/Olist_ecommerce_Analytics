from Models.Base import Base

from sqlalchemy import (
    BigInteger, Integer, Float, SmallInteger , DECIMAL,
    String, Text, CHAR,
    Boolean,
    Date, DateTime,
    UniqueConstraint , ForeignKey
)

from sqlalchemy.orm import Mapped , mapped_column
from datetime import date
from decimal import Decimal


class FactOrders(Base):
    __tablename__ = "fact_orders"

    __table_args__ = (
        UniqueConstraint("order_id", name="uq_fact_orders_order_id"),
    )

    order_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    order_id: Mapped[str] = mapped_column(
        String(32), nullable=False
    )

    customer_id: Mapped[str] = mapped_column(
        String(32), nullable=False
    )

    customer_key: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("dim_customers.customer_key"),
        nullable=False
    )

    customer_geography_key: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("dim_geography.geography_key"),
        nullable=True
    )

    purchase_date_key: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("dim_date.date_key"),
        nullable=False
    )

    approved_date_key: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("dim_date.date_key"),
        nullable=True
    )

    carrier_date_key: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("dim_date.date_key"),
        nullable=True
    )

    delivered_date_key: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("dim_date.date_key"),
        nullable=True
    )

    estimated_delivery_date_key: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("dim_date.date_key"),
        nullable=True
    )

    order_status: Mapped[str] = mapped_column(String(30), nullable=False)



class FactOrderItems(Base):
    __tablename__ = "fact_order_items"

    __table_args__ = (
        UniqueConstraint(
            "order_id",
            "order_item_id",
            name="uq_order_item"
        ),
    )

    order_item_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    order_id: Mapped[str] = mapped_column(
        CHAR(32), nullable=False
    )

    order_item_id: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    product_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("dim_products.product_key"), nullable=False
    )

    seller_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("dim_sellers.seller_key"), nullable=False
    )

    shipping_limit_date_key: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("dim_date.date_key"), nullable=True
    )

    price: Mapped[Decimal] = mapped_column(
        DECIMAL(10, 2), nullable=False
    )

    freight_value: Mapped[Decimal] = mapped_column(
        DECIMAL(10, 2), nullable=False
    )




class FactPayments(Base):
    __tablename__ = "fact_payments"

    __table_args__ = (
        UniqueConstraint(
            "order_id",
            "payment_sequential",
            name="uq_order_payment"
        ),
    )

    payment_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    order_id: Mapped[str] = mapped_column(
        CHAR(32), nullable=False
    )

    payment_sequential: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    customer_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("dim_customers.customer_key"), nullable=False
    )

    purchase_date_key: Mapped[int] = mapped_column(
        Integer, ForeignKey("dim_date.date_key"), nullable=False
    )

    payment_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    payment_installments: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    payment_value: Mapped[Decimal] = mapped_column(
        DECIMAL(10, 2), nullable=False
    )




class FactReviews(Base):
    __tablename__ = "fact_reviews"

    review_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    review_id: Mapped[str] = mapped_column(
        CHAR(32), nullable=False
    )

    order_id: Mapped[str] = mapped_column(
        CHAR(32), nullable=False
    )

    customer_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("dim_customers.customer_key"), nullable=False
    )

    review_date_key: Mapped[int] = mapped_column(
        Integer, ForeignKey("dim_date.date_key"), nullable=False
    )

    answer_date_key: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("dim_date.date_key"), nullable=True
    )

    review_score: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    review_comment_title: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    review_comment_message: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )



class FactSellerAcquisition(Base):
    __tablename__ = "fact_seller_acquisition"

    __table_args__ = (
        UniqueConstraint(
            "lead_key",
            name="uq_acquisition_lead"
        ),
    )

    acquisition_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    lead_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("dim_leads.lead_key"), nullable=False
    )

    seller_key: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("dim_sellers.seller_key"), nullable=True
    )

    first_contact_date_key: Mapped[int] = mapped_column(
        Integer, ForeignKey("dim_date.date_key"), nullable=False
    )

    won_date_key: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("dim_date.date_key"), nullable=True
    )

    is_converted: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )

    sdr_id: Mapped[str | None] = mapped_column(
        CHAR(32), nullable=True
    )

    sr_id: Mapped[str | None] = mapped_column(
        CHAR(32), nullable=True
    )

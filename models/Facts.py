from Models.Base import Base

from sqlalchemy import (
    BigInteger, Integer, SmallInteger , DECIMAL,
    String, Text, CHAR,
    Boolean,
    DateTime,
    UniqueConstraint , ForeignKey , ForeignKeyConstraint
)

from sqlalchemy.orm import Mapped , mapped_column
from datetime import datetime
from decimal import Decimal


class Order(Base):
    __tablename__ = "orders"

    __table_args__ = (
        UniqueConstraint(
            "order_id",
            "customer_key",
            name="uq_orders_order_customer"
        ),
    )

    order_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    order_id: Mapped[str] = mapped_column(
        CHAR(32), nullable=False, unique=True
    )

    customer_id: Mapped[str] = mapped_column(
        CHAR(32), nullable=False
    )

    customer_key: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("customers.customer_key"),
        nullable=False
    )

    customer_geography_key: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("geographies.geography_key"),
        nullable=True
    )

    purchase_date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    approved_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    carrier_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    delivered_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    estimated_delivery_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    order_status: Mapped[str] = mapped_column(String(30), nullable=False)



class OrderItem(Base):
    __tablename__ = "order_items"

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
        CHAR(32),
        ForeignKey("orders.order_id"),
        nullable=False
    )

    order_item_id: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    product_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("products.product_key"), nullable=False
    )

    seller_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("sellers.seller_key"), nullable=False
    )

    shipping_limit_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    price: Mapped[Decimal] = mapped_column(
        DECIMAL(10, 2), nullable=False
    )

    freight_value: Mapped[Decimal] = mapped_column(
        DECIMAL(10, 2), nullable=False
    )




class Payment(Base):
    __tablename__ = "payments"

    __table_args__ = (
        UniqueConstraint(
            "order_id",
            "payment_sequential",
            name="uq_order_payment"
        ),
        ForeignKeyConstraint(
            ["order_id", "customer_key"],
            ["orders.order_id", "orders.customer_key"],
            name="fk_payments_order_customer"
        ),
    )

    payment_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    order_id: Mapped[str] = mapped_column(
        CHAR(32),
        ForeignKey("orders.order_id"),
        nullable=False
    )

    payment_sequential: Mapped[int] = mapped_column(
        SmallInteger, nullable=False
    )

    customer_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("customers.customer_key"), nullable=False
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




class Review(Base):
    __tablename__ = "reviews"

    __table_args__ = (
        ForeignKeyConstraint(
            ["order_id", "customer_key"],
            ["orders.order_id", "orders.customer_key"],
            name="fk_reviews_order_customer"
        ),
    )

    review_key: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    review_id: Mapped[str] = mapped_column(
        CHAR(32), nullable=False
    )

    order_id: Mapped[str] = mapped_column(
        CHAR(32),
        ForeignKey("orders.order_id"),
        nullable=False
    )

    customer_key: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("customers.customer_key"), nullable=False
    )

    review_date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    answer_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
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



class SellerAcquisition(Base):
    __tablename__ = "seller_acquisitions"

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
        BigInteger,
        ForeignKey("leads.lead_key"),
        nullable=False
    )

    seller_key: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("sellers.seller_key"), nullable=True
    )

    first_contact_date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    won_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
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

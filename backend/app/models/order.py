
import uuid

from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    ForeignKey,
    DateTime,
    CheckConstraint
)

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class OrderConfirmation(Base):

    __tablename__ = "order_confirmations"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    cart_hash = Column(String(64), nullable=False)

    total_amount = Column(Integer, nullable=False)

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    used = Column(
        Boolean,
        default=False,
        nullable=False
    )

    extra_confirmed = Column(
        Boolean,
        default=False,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Order(Base):

    __tablename__ = "orders"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    restaurant_id = Column(
        String(20),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    total_amount = Column(Integer, nullable=False)

    status = Column(
        String(30),
        default="PLACED",
        nullable=False
    )

    eta_minutes = Column(Integer, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )

    restaurant = relationship("Restaurant")

    __table_args__ = (
        CheckConstraint(
            "status IN ('PLACED', 'ACCEPTED', "
            "'PREPARING', 'OUT_FOR_DELIVERY', "
            "'DELIVERED', 'CANCELLED')",
            name="valid_order_status"
        ),
        CheckConstraint(
            "total_amount > 0",
            name="positive_order_amount"
        )
    )


class OrderItem(Base):

    __tablename__ = "order_items"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    order_id = Column(
        String(36),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    dish_id = Column(
        String(20),
        ForeignKey("dishes.id"),
        nullable=False
    )

    dish_name = Column(String(200), nullable=False)

    quantity = Column(Integer, nullable=False)

    unit_price = Column(Integer, nullable=False)

    subtotal = Column(Integer, nullable=False)

    order = relationship(
        "Order",
        back_populates="items"
    )


import uuid

from sqlalchemy import (
    Column,
    String,
    Integer,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    CheckConstraint
)

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class CartItem(Base):

    __tablename__ = "cart_items"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id = Column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    dish_id = Column(
        String(20),
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity = Column(
        Integer,
        default=1,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    dish = relationship("Dish")

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "dish_id",
            name="unique_user_cart_dish"
        ),

        CheckConstraint(
            "quantity > 0 AND quantity <= 99",
            name="valid_cart_quantity"
        )
    )

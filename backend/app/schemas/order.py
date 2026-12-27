
from datetime import datetime
from pydantic import BaseModel, Field

from app.schemas.cart import CartResponse


class PreviewOrderResponse(BaseModel):

    confirmation_id: str
    expires_at: datetime
    cart: CartResponse
    requires_extra_confirmation: bool
    message: str


class PlaceOrderRequest(BaseModel):

    confirmation_id: str = Field(min_length=1)
    confirmed: bool


class ExtraConfirmationRequest(BaseModel):

    confirmation_id: str = Field(min_length=1)
    confirmed: bool


class OrderItemResponse(BaseModel):

    dish_id: str
    dish_name: str
    quantity: int
    unit_price: int
    subtotal: int


class OrderResponse(BaseModel):

    order_id: str
    restaurant_id: str
    restaurant_name: str
    status: str
    total_amount: int
    eta_minutes: int
    remaining_minutes: int
    created_at: datetime
    items: list[OrderItemResponse]

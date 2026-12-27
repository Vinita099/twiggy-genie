
from pydantic import BaseModel, Field


class AddCartItem(BaseModel):

    dish_id: str = Field(min_length=1)
    quantity: int = Field(default=1, ge=1, le=99)


class UpdateCartItem(BaseModel):

    quantity: int = Field(ge=1, le=99)


class CartItemResponse(BaseModel):

    dish_id: str
    dish_name: str
    restaurant_id: str
    restaurant_name: str
    quantity: int
    unit_price: int
    subtotal: int
    veg_type: str
    allergens: list[str]
    eta_minutes: int


class CartResponse(BaseModel):

    items: list[CartItemResponse]
    total_items: int
    total_amount: int
    budget: int
    within_budget: bool
    requires_extra_confirmation: bool
    eta_minutes: int

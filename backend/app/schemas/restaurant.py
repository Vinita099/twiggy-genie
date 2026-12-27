
from pydantic import BaseModel, ConfigDict


class RestaurantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    city: str
    cuisine: str
    rating: float
    is_open: bool
    price_band: int
    open_hours: str
    distance_km: float
    matching_dishes: int
    min_price: int
    min_eta_minutes: int


class DishResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    restaurant_id: str
    restaurant_name: str
    name: str
    veg_type: str
    jain_friendly: bool
    spice_level: int
    allergens: list[str]
    price: int
    prep_minutes: int
    rating: float
    distance_km: float
    eta_minutes: int


class MenuResponse(BaseModel):
    restaurant_id: str
    restaurant_name: str
    is_open: bool
    dishes: list[DishResponse]

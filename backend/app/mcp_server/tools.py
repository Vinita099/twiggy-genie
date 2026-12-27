
from fastapi import HTTPException

from app.mcp_server.server import mcp
from app.mcp_server.auth import authenticated_session

from app.services import (
    restaurant_service,
    cart_service,
    order_service
)

from app.schemas.restaurant import (
    RestaurantResponse,
    MenuResponse
)

from app.schemas.cart import CartResponse

from app.schemas.order import (
    PreviewOrderResponse,
    OrderResponse
)


def execute_service(service, **kwargs):

    try:
        with authenticated_session() as (db, user):
            return service(db, user, **kwargs)

    except HTTPException as exc:
        raise ValueError(str(exc.detail)) from exc


# TOOL 1

@mcp.tool()
def search_restaurants(
    cuisine: str | None = None,
    min_rating: float | None = None,
    max_price: int | None = None,
    min_spice: int | None = None,
    max_spice: int | None = None,
    max_eta: int | None = None,
    query: str | None = None,
    limit: int = 10
) -> list[RestaurantResponse]:
    """
    Search open restaurants with matching safe dishes.

Cuisine refers to culinary categories such as North Indian,
South Indian or Chinese. It does not refer to dietary
preferences such as vegetarian, Jain or nonveg.

Omit cuisine unless a specific culinary category is requested.

Dietary preferences and allergens are automatically enforced
using the authenticated user's profile.

max_price is the maximum price per dish.
max_eta is the maximum delivery time in minutes.
min_spice and max_spice range from 1 to 5.
    """

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")

    if min_rating is not None and not 0 <= min_rating <= 5:
        raise ValueError("Rating must be between 0 and 5")

    if max_price is not None and max_price <= 0:
        raise ValueError("Price must be positive")

    if max_eta is not None and max_eta <= 0:
        raise ValueError("ETA must be positive")

    for spice in (min_spice, max_spice):
        if spice is not None and not 1 <= spice <= 5:
            raise ValueError("Spice must be between 1 and 5")

    if (
        min_spice is not None
        and max_spice is not None
        and min_spice > max_spice
    ):
        raise ValueError("Invalid spice range")

    result = execute_service(
        restaurant_service.search_restaurants,
        cuisine=cuisine,
        min_rating=min_rating,
        max_price=max_price,
        min_spice=min_spice,
        max_spice=max_spice,
        max_eta=max_eta,
        query=query,
        limit=limit
    )

    return [
        RestaurantResponse.model_validate(item)
        for item in result
    ]


# TOOL 2

@mcp.tool()
def get_menu(
    restaurant_id: str
) -> MenuResponse:
    """
    Retrieve a restaurant's menu using its restaurant ID.
    Only dishes compatible with the user's diet and
    registered allergens are returned.
    Check price, spice level and ETA before selecting.
    """

    result = execute_service(
        restaurant_service.get_menu,
        restaurant_id=restaurant_id
    )

    if result is None:
        raise ValueError("Restaurant not found")

    return MenuResponse.model_validate(result)


# TOOL 3

@mcp.tool()
def add_to_cart(
    dish_id: str,
    quantity: int = 1,
    operation: str = "add"
) -> CartResponse:
    """
    Manage the authenticated user's cart.

    operation='add' adds the specified quantity.
    operation='update' sets the absolute quantity.
    operation='remove' removes the specified dish.
    operation='clear' empties the cart.

    Diet, allergens and restaurant availability
    are enforced by the backend.
    """

    if operation == "clear":

        result = execute_service(
            cart_service.clear_cart
        )

    elif operation == "remove":

        result = execute_service(
            cart_service.remove_cart_item,
            dish_id=dish_id
        )

    elif operation == "update":

        result = execute_service(
            cart_service.update_cart_item,
            dish_id=dish_id,
            quantity=quantity
        )

    elif operation == "add":

        result = execute_service(
            cart_service.add_to_cart,
            dish_id=dish_id,
            quantity=quantity
        )

    else:
        raise ValueError("Invalid cart operation")

    return CartResponse.model_validate(result)


# TOOL 4

@mcp.tool()
def view_cart() -> CartResponse:
    """
    View the authenticated user's current cart,
    quantities, total amount, budget and delivery ETA.
    Does not modify the cart.
    """

    result = execute_service(
        cart_service.view_cart
    )

    return CartResponse.model_validate(result)


# TOOL 5

@mcp.tool()
def preview_order() -> PreviewOrderResponse:
    """
    Validate the cart and generate a confirmation ID.

    Always show the cart contents, total and ETA
    to the user and wait for explicit confirmation.

    Confirmation IDs expire after five minutes.
    Orders above Rs. 2000 require an additional
    explicit user confirmation.
    This tool does not place an order.
    """

    result = execute_service(
        order_service.preview_order
    )

    return PreviewOrderResponse.model_validate(result)


# TOOL 6

@mcp.tool()
def place_order(
    confirmation_id: str,
    confirmed: bool = False,
    extra_confirmed: bool = False
) -> OrderResponse:
    """
    Place an order using a valid confirmation ID.

    Call only after the user explicitly approves
    the order preview.

    For orders above Rs. 2000, ask the user again
    and set extra_confirmed=True only after receiving
    that additional approval.

    Never invent confirmation or approval.
    """

    if not confirmed:
        raise ValueError(
            "Explicit user confirmation is required"
        )

    if extra_confirmed:

        execute_service(
            order_service.confirm_high_value_order,
            confirmation_id=confirmation_id,
            confirmed=True
        )

    result = execute_service(
        order_service.place_order,
        confirmation_id=confirmation_id,
        confirmed=confirmed
    )

    return OrderResponse.model_validate(result)


# TOOL 7

@mcp.tool()
def track_order(
    order_id: str
) -> OrderResponse:
    """
    Retrieve the current status and remaining
    delivery time of the user's own order.
    """

    result = execute_service(
        order_service.track_order,
        order_id=order_id
    )

    return OrderResponse.model_validate(result)


# TOOL 8

@mcp.tool()
def cancel_order(
    order_id: str
) -> OrderResponse:
    """
    Cancel the authenticated user's own order.

    Cancellation is allowed before the order
    goes out for delivery.
    Only call when the user requests cancellation.
    """

    result = execute_service(
        order_service.cancel_order,
        order_id=order_id
    )

    return OrderResponse.model_validate(result)

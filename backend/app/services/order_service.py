
from fastapi import HTTPException
from sqlalchemy.orm import Session, selectinload

from app.models import (
    User,
    Dish,
    CartItem,
    Order,
    OrderItem,
    OrderConfirmation
)

from app.services.cart_service import (
    view_cart,
    validate_cart_dish,
    lock_user_cart
)

from app.services.confirmation import (
    generate_cart_hash,
    get_confirmation_expiry,
    is_confirmation_expired,
    needs_extra_confirmation
)

from app.services.order_status import (
    calculate_order_status,
    calculate_remaining_minutes
)


def validate_checkout_cart(db, user):

    cart = view_cart(db, user)

    if not cart["items"]:
        raise HTTPException(
            status_code=400,
            detail="Cart is empty"
        )

    restaurant_ids = set()

    for item in cart["items"]:

        dish = db.get(Dish, item["dish_id"])

        if dish is None:
            raise HTTPException(
                status_code=404,
                detail="Dish no longer exists"
            )

        validate_cart_dish(user, dish)

        restaurant_ids.add(dish.restaurant_id)

    if len(restaurant_ids) != 1:
        raise HTTPException(
            status_code=400,
            detail="Cart must contain items from one restaurant"
        )

    return cart


def preview_order(db: Session, user: User):

    lock_user_cart(db, user)

    cart = validate_checkout_cart(db, user)

    # Invalidate previous unused previews
    db.query(OrderConfirmation).filter(
        OrderConfirmation.user_id == user.id,
        OrderConfirmation.used.is_(False)
    ).update(
        {"used": True},
        synchronize_session=False
    )

    confirmation = OrderConfirmation(
        user_id=user.id,
        cart_hash=generate_cart_hash(cart),
        total_amount=cart["total_amount"],
        expires_at=get_confirmation_expiry(),
        used=False,
        extra_confirmed=False
    )

    db.add(confirmation)
    db.flush()

    result = {
        "confirmation_id": confirmation.id,
        "expires_at": confirmation.expires_at,
        "cart": cart,
        "requires_extra_confirmation":
            needs_extra_confirmation(
                cart["total_amount"]
            ),
        "message":
            "Review your cart and confirm before placing the order."
    }

    db.commit()

    return result


def validate_confirmation(
    db,
    user,
    confirmation_id
):

    confirmation = (
        db.query(OrderConfirmation)
        .filter(
            OrderConfirmation.id == confirmation_id,
            OrderConfirmation.user_id == user.id
        )
        .with_for_update()
        .first()
    )

    if confirmation is None:
        raise HTTPException(
            status_code=404,
            detail="Invalid confirmation ID"
        )

    if confirmation.used:
        raise HTTPException(
            status_code=409,
            detail="Confirmation already used or invalidated"
        )

    if is_confirmation_expired(confirmation):
        raise HTTPException(
            status_code=400,
            detail="Confirmation expired. Preview order again."
        )

    cart = validate_checkout_cart(db, user)

    if (
        generate_cart_hash(cart) != confirmation.cart_hash
        or cart["total_amount"] != confirmation.total_amount
    ):
        raise HTTPException(
            status_code=409,
            detail="Cart has changed. Preview order again."
        )

    return confirmation, cart


def confirm_high_value_order(
    db: Session,
    user: User,
    confirmation_id: str,
    confirmed: bool
):

    if not confirmed:
        raise HTTPException(
            status_code=400,
            detail="Additional confirmation required"
        )

    lock_user_cart(db, user)

    confirmation, cart = validate_confirmation(
        db, user, confirmation_id
    )

    if not needs_extra_confirmation(
        cart["total_amount"]
    ):
        raise HTTPException(
            status_code=400,
            detail="Extra confirmation is not required"
        )

    confirmation.extra_confirmed = True

    db.commit()

    return {
        "confirmation_id": confirmation_id,
        "extra_confirmed": True,
        "message": "Additional confirmation recorded"
    }


def build_order_response(order):

    return {
        "order_id": order.id,
        "restaurant_id": order.restaurant_id,
        "restaurant_name": order.restaurant.name,
        "status": order.status,
        "total_amount": order.total_amount,
        "eta_minutes": order.eta_minutes,
        "remaining_minutes":
            calculate_remaining_minutes(order),
        "created_at": order.created_at,
        "items": [
            {
                "dish_id": item.dish_id,
                "dish_name": item.dish_name,
                "quantity": item.quantity,
                "unit_price": item.unit_price,
                "subtotal": item.subtotal
            }
            for item in order.items
        ]
    }


def place_order(
    db: Session,
    user: User,
    confirmation_id: str,
    confirmed: bool = False
):

    if not confirmed:
        raise HTTPException(
            status_code=400,
            detail="User confirmation is required"
        )

    lock_user_cart(db, user)

    confirmation, cart = validate_confirmation(
        db, user, confirmation_id
    )

    if (
        needs_extra_confirmation(cart["total_amount"])
        and not confirmation.extra_confirmed
    ):
        raise HTTPException(
            status_code=400,
            detail="Additional confirmation required for orders above Rs. 2000"
        )

    order = Order(
        user_id=user.id,
        restaurant_id=cart["items"][0]["restaurant_id"],
        total_amount=cart["total_amount"],
        status="PLACED",
        eta_minutes=cart["eta_minutes"]
    )

    db.add(order)
    db.flush()

    for item in cart["items"]:

        order_item = OrderItem(
            order_id=order.id,
            dish_id=item["dish_id"],
            dish_name=item["dish_name"],
            quantity=item["quantity"],
            unit_price=item["unit_price"],
            subtotal=item["subtotal"]
        )

        db.add(order_item)

    confirmation.used = True

    db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).delete(synchronize_session=False)

    db.flush()

    order_id = order.id

    db.commit()

    return track_order(db, user, order_id)


def get_user_order(db, user, order_id):

    order = (
        db.query(Order)
        .options(selectinload(Order.items))
        .filter(
            Order.id == order_id,
            Order.user_id == user.id
        )
        .with_for_update()
        .first()
    )

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


def track_order(
    db: Session,
    user: User,
    order_id: str
):

    order = get_user_order(db, user, order_id)

    order.status = calculate_order_status(order)

    result = build_order_response(order)

    db.commit()

    return result


def cancel_order(
    db: Session,
    user: User,
    order_id: str
):

    order = get_user_order(db, user, order_id)

    current_status = calculate_order_status(order)

    if current_status == "CANCELLED":

        result = build_order_response(order)
        db.commit()

        return result

    if current_status not in (
        "PLACED",
        "ACCEPTED",
        "PREPARING"
    ):
        raise HTTPException(
            status_code=400,
            detail="Order can no longer be cancelled"
        )

    order.status = "CANCELLED"

    result = build_order_response(order)

    db.commit()

    return result

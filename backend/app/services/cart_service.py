
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models import CartItem, Dish, User
from app.services.safety import check_dish_safety
from app.services.delivery import calculate_delivery_eta


def lock_user_cart(db, user):

    db.query(User).filter(
        User.id == user.id
    ).with_for_update().one()


def validate_cart_dish(user, dish):

    restaurant = dish.restaurant

    if restaurant.city != user.city:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is outside your city"
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is currently closed"
        )

    safety = check_dish_safety(user, dish)

    if not safety["safe"]:
        raise HTTPException(
            status_code=400,
            detail=safety
        )


def view_cart(db: Session, user: User):

    cart_items = (
        db.query(CartItem)
        .options(
            joinedload(CartItem.dish)
            .joinedload(Dish.restaurant)
        )
        .filter(CartItem.user_id == user.id)
        .order_by(CartItem.created_at, CartItem.id)
        .all()
    )

    items = []
    total_amount = 0
    total_items = 0
    max_eta = 0

    for item in cart_items:

        dish = item.dish
        restaurant = dish.restaurant

        subtotal = dish.price * item.quantity

        delivery = calculate_delivery_eta(
            user,
            restaurant,
            dish.prep_minutes
        )

        items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "restaurant_id": restaurant.id,
            "restaurant_name": restaurant.name,
            "quantity": item.quantity,
            "unit_price": dish.price,
            "subtotal": subtotal,
            "veg_type": dish.veg_type,
            "allergens": dish.allergens,
            "eta_minutes": delivery["eta_minutes"]
        })

        total_amount += subtotal
        total_items += item.quantity

        max_eta = max(
            max_eta,
            delivery["eta_minutes"]
        )

    return {
        "items": items,
        "total_items": total_items,
        "total_amount": total_amount,
        "budget": user.budget,
        "within_budget": total_amount <= user.budget,
        "requires_extra_confirmation": total_amount > 2000,
        "eta_minutes": max_eta
    }


def add_to_cart(
    db: Session,
    user: User,
    dish_id: str,
    quantity: int = 1
):

    if not 1 <= quantity <= 99:
        raise HTTPException(
            status_code=400,
            detail="Invalid quantity"
        )

    lock_user_cart(db, user)

    dish = db.get(Dish, dish_id)

    if dish is None:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    validate_cart_dish(user, dish)

    existing_items = (
        db.query(CartItem)
        .options(joinedload(CartItem.dish))
        .filter(CartItem.user_id == user.id)
        .all()
    )

    for item in existing_items:

        if item.dish.restaurant_id != dish.restaurant_id:
            raise HTTPException(
                status_code=409,
                detail="Cart contains items from another restaurant"
            )

    existing = next(
        (
            item for item in existing_items
            if item.dish_id == dish_id
        ),
        None
    )

    if existing:

        if existing.quantity + quantity > 99:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity is 99"
            )

        existing.quantity += quantity

    else:

        cart_item = CartItem(
            user_id=user.id,
            dish_id=dish_id,
            quantity=quantity
        )

        db.add(cart_item)

    db.commit()

    return view_cart(db, user)


def update_cart_item(
    db: Session,
    user: User,
    dish_id: str,
    quantity: int
):

    if not 1 <= quantity <= 99:
        raise HTTPException(
            status_code=400,
            detail="Invalid quantity"
        )

    lock_user_cart(db, user)

    item = (
        db.query(CartItem)
        .filter(
            CartItem.user_id == user.id,
            CartItem.dish_id == dish_id
        )
        .first()
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    validate_cart_dish(user, item.dish)

    item.quantity = quantity

    db.commit()

    return view_cart(db, user)


def remove_cart_item(
    db: Session,
    user: User,
    dish_id: str
):

    lock_user_cart(db, user)

    item = (
        db.query(CartItem)
        .filter(
            CartItem.user_id == user.id,
            CartItem.dish_id == dish_id
        )
        .first()
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    db.delete(item)
    db.commit()

    return view_cart(db, user)


def clear_cart(db: Session, user: User):

    lock_user_cart(db, user)

    db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).delete(synchronize_session=False)

    db.commit()

    return view_cart(db, user)

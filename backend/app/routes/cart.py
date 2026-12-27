
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core.dependencies import get_current_user

from app.schemas.cart import (
    AddCartItem,
    UpdateCartItem,
    CartResponse
)

from app.services.cart_service import (
    add_to_cart,
    view_cart,
    update_cart_item,
    remove_cart_item,
    clear_cart
)


router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"]
)


@router.get("", response_model=CartResponse)
def get_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return view_cart(db, user)


@router.post("/items", response_model=CartResponse)
def add_item(
    data: AddCartItem,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return add_to_cart(
        db,
        user,
        data.dish_id,
        data.quantity
    )


@router.patch(
    "/items/{dish_id}",
    response_model=CartResponse
)
def update_item(
    dish_id: str,
    data: UpdateCartItem,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return update_cart_item(
        db,
        user,
        dish_id,
        data.quantity
    )


@router.delete(
    "/items/{dish_id}",
    response_model=CartResponse
)
def delete_item(
    dish_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return remove_cart_item(
        db,
        user,
        dish_id
    )


@router.delete("", response_model=CartResponse)
def delete_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return clear_cart(db, user)

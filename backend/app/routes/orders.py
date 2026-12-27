
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core.dependencies import get_current_user

from app.schemas.order import (
    PreviewOrderResponse,
    PlaceOrderRequest,
    ExtraConfirmationRequest,
    OrderResponse
)

from app.services.order_service import (
    preview_order,
    place_order,
    track_order,
    cancel_order,
    confirm_high_value_order
)


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


@router.post(
    "/preview",
    response_model=PreviewOrderResponse
)
def preview_endpoint(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return preview_order(db, user)


@router.post("/extra-confirmation")
def extra_confirmation_endpoint(
    data: ExtraConfirmationRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return confirm_high_value_order(
        db,
        user,
        data.confirmation_id,
        data.confirmed
    )


@router.post(
    "/place",
    response_model=OrderResponse,
    status_code=201
)
def place_endpoint(
    data: PlaceOrderRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return place_order(
        db,
        user,
        data.confirmation_id,
        data.confirmed
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
def track_endpoint(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return track_order(db, user, order_id)


@router.post(
    "/{order_id}/cancel",
    response_model=OrderResponse
)
def cancel_endpoint(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return cancel_order(db, user, order_id)


from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core.dependencies import get_current_user

from app.schemas.restaurant import (
    RestaurantResponse,
    DishResponse,
    MenuResponse
)

from app.services.restaurant_service import (
    search_restaurants,
    get_menu,
    search_dishes
)


router = APIRouter(
    prefix="/api",
    tags=["Restaurants and Menus"]
)


@router.get(
    "/restaurants",
    response_model=list[RestaurantResponse]
)
def restaurants_endpoint(
    cuisine: str | None = None,
    min_rating: float | None = Query(None, ge=0, le=5),
    max_price: int | None = Query(None, gt=0),
    min_spice: int | None = Query(None, ge=1, le=5),
    max_spice: int | None = Query(None, ge=1, le=5),
    max_eta: int | None = Query(None, gt=0),
    query: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    if (
        min_spice is not None
        and max_spice is not None
        and min_spice > max_spice
    ):
        raise HTTPException(
            status_code=422,
            detail="min_spice cannot exceed max_spice"
        )

    return search_restaurants(
        db=db,
        user=user,
        cuisine=cuisine,
        min_rating=min_rating,
        max_price=max_price,
        min_spice=min_spice,
        max_spice=max_spice,
        max_eta=max_eta,
        query=query,
        limit=limit
    )


@router.get(
    "/restaurants/{restaurant_id}/menu",
    response_model=MenuResponse
)
def menu_endpoint(
    restaurant_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    menu = get_menu(db, user, restaurant_id)

    if menu is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found in your city"
        )

    return menu


@router.get(
    "/dishes/search",
    response_model=list[DishResponse]
)
def dishes_endpoint(
    query: str | None = None,
    cuisine: str | None = None,
    max_price: int | None = Query(None, gt=0),
    min_spice: int | None = Query(None, ge=1, le=5),
    max_spice: int | None = Query(None, ge=1, le=5),
    max_eta: int | None = Query(None, gt=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    if (
        min_spice is not None
        and max_spice is not None
        and min_spice > max_spice
    ):
        raise HTTPException(
            status_code=422,
            detail="min_spice cannot exceed max_spice"
        )

    return search_dishes(
        db=db,
        user=user,
        query=query,
        cuisine=cuisine,
        max_price=max_price,
        min_spice=min_spice,
        max_spice=max_spice,
        max_eta=max_eta,
        limit=limit
    )

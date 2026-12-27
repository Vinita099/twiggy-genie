
from sqlalchemy.orm import Session, selectinload

from app.models import Restaurant, Dish, User
from app.services.safety import check_dish_safety
from app.services.delivery import calculate_delivery_eta


def build_dish_response(user, restaurant, dish):

    delivery = calculate_delivery_eta(
        user, restaurant, dish.prep_minutes
    )

    return {
        "id": dish.id,
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        "name": dish.name,
        "veg_type": dish.veg_type,
        "jain_friendly": dish.jain_friendly,
        "spice_level": dish.spice_level,
        "allergens": dish.allergens,
        "price": dish.price,
        "prep_minutes": dish.prep_minutes,
        "rating": dish.rating,
        "distance_km": delivery["distance_km"],
        "eta_minutes": delivery["eta_minutes"]
    }


def filter_dishes(
    user,
    restaurant,
    max_price=None,
    min_spice=None,
    max_spice=None,
    max_eta=None,
    query=None
):
    results = []

    for dish in restaurant.dishes:

        # Mandatory safety check
        if not check_dish_safety(user, dish)["safe"]:
            continue

        # Price filter
        if max_price is not None and dish.price > max_price:
            continue

        # Spice filters
        if min_spice is not None and dish.spice_level < min_spice:
            continue

        if max_spice is not None and dish.spice_level > max_spice:
            continue

        # Dish name search
        if query and query.lower() not in dish.name.lower():
            continue

        item = build_dish_response(user, restaurant, dish)

        # Delivery time filter
        if max_eta is not None and item["eta_minutes"] > max_eta:
            continue

        results.append(item)

    return results


def search_restaurants(
    db: Session,
    user: User,
    cuisine=None,
    min_rating=None,
    max_price=None,
    min_spice=None,
    max_spice=None,
    max_eta=None,
    query=None,
    limit=20
):
    restaurants_query = (
        db.query(Restaurant)
        .options(selectinload(Restaurant.dishes))
        .filter(
            Restaurant.city == user.city,
            Restaurant.is_open.is_(True)
        )
    )

    if cuisine:
        restaurants_query = restaurants_query.filter(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    if min_rating is not None:
        restaurants_query = restaurants_query.filter(
            Restaurant.rating >= min_rating
        )

    restaurants = restaurants_query.all()

    if max_price is None:
        max_price = user.budget

    results = []

    for restaurant in restaurants:

        matching = filter_dishes(
            user=user,
            restaurant=restaurant,
            max_price=max_price,
            min_spice=min_spice,
            max_spice=max_spice,
            max_eta=max_eta,
            query=query
        )

        if not matching:
            continue

        results.append({
            "id": restaurant.id,
            "name": restaurant.name,
            "city": restaurant.city,
            "cuisine": restaurant.cuisine,
            "rating": restaurant.rating,
            "is_open": restaurant.is_open,
            "price_band": restaurant.price_band,
            "open_hours": restaurant.open_hours,
            "distance_km": matching[0]["distance_km"],
            "matching_dishes": len(matching),
            "min_price": min(d["price"] for d in matching),
            "min_eta_minutes": min(
                d["eta_minutes"] for d in matching
            )
        })

    results.sort(
        key=lambda r: (
            r["min_eta_minutes"],
            -r["rating"]
        )
    )

    return results[:limit]


def get_menu(
    db: Session,
    user: User,
    restaurant_id: str
):
    restaurant = (
        db.query(Restaurant)
        .options(selectinload(Restaurant.dishes))
        .filter(
            Restaurant.id == restaurant_id,
            Restaurant.city == user.city
        )
        .first()
    )

    if restaurant is None:
        return None

    dishes = filter_dishes(user, restaurant)

    return {
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        "is_open": restaurant.is_open,
        "dishes": dishes
    }


def search_dishes(
    db: Session,
    user: User,
    query=None,
    cuisine=None,
    max_price=None,
    min_spice=None,
    max_spice=None,
    max_eta=None,
    limit=20
):
    restaurants_query = (
        db.query(Restaurant)
        .options(selectinload(Restaurant.dishes))
        .filter(
            Restaurant.city == user.city,
            Restaurant.is_open.is_(True)
        )
    )

    if cuisine:
        restaurants_query = restaurants_query.filter(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    if max_price is None:
        max_price = user.budget

    results = []

    for restaurant in restaurants_query.all():

        results.extend(
            filter_dishes(
                user=user,
                restaurant=restaurant,
                max_price=max_price,
                min_spice=min_spice,
                max_spice=max_spice,
                max_eta=max_eta,
                query=query
            )
        )

    results.sort(
        key=lambda d: (
            d["eta_minutes"],
            -d["rating"],
            d["price"]
        )
    )

    return results[:limit]


import math


CITY_COORDINATES = {
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707),
    "Pune": (18.5204, 73.8567)
}

AVERAGE_SPEED_KMPH = 25
DELIVERY_BUFFER_MINUTES = 0


def haversine_distance(lat1, lng1, lat2, lng2):
    radius = 6371

    lat1, lng1, lat2, lng2 = map(
        math.radians, [lat1, lng1, lat2, lng2]
    )

    dlat = lat2 - lat1
    dlng = lng2 - lng1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlng / 2) ** 2
    )

    a = max(0.0, min(1.0, a))

    c = 2 * math.asin(math.sqrt(a))

    return radius * c


def get_user_location(user):
    if user.lat is not None and user.lng is not None:
        return user.lat, user.lng

    return CITY_COORDINATES[user.city]


def calculate_delivery_eta(user, restaurant, prep_minutes):
    user_lat, user_lng = get_user_location(user)

    distance = haversine_distance(
        user_lat,
        user_lng,
        restaurant.lat,
        restaurant.lng
    )

    travel_minutes = math.ceil(
        (distance / AVERAGE_SPEED_KMPH) * 60
    )

    eta = (
        prep_minutes
        + travel_minutes
        + DELIVERY_BUFFER_MINUTES
    )

    return {
        "distance_km": round(distance, 2),
        "travel_minutes": travel_minutes,
        "prep_minutes": prep_minutes,
        "eta_minutes": eta
    }


import hashlib
import json

from datetime import datetime, timedelta, timezone


CONFIRMATION_EXPIRY_MINUTES = 5

EXTRA_CONFIRMATION_THRESHOLD = 2000


def generate_cart_hash(cart):

    items = sorted(
        [
            {
                "dish_id": item["dish_id"],
                "restaurant_id": item["restaurant_id"],
                "quantity": item["quantity"],
                "unit_price": item["unit_price"]
            }
            for item in cart["items"]
        ],
        key=lambda item: item["dish_id"]
    )

    payload = {
        "items": items,
        "total_amount": cart["total_amount"]
    }

    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":")
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def get_confirmation_expiry():

    return (
        datetime.now(timezone.utc)
        + timedelta(minutes=CONFIRMATION_EXPIRY_MINUTES)
    )


def is_confirmation_expired(confirmation):

    return (
        datetime.now(timezone.utc)
        >= confirmation.expires_at
    )


def needs_extra_confirmation(total_amount):

    return total_amount > EXTRA_CONFIRMATION_THRESHOLD

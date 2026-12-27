
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.services.confirmation import (
    generate_cart_hash,
    get_confirmation_expiry,
    is_confirmation_expired,
    needs_extra_confirmation
)


cart = {
    "items": [
        {
            "dish_id": "D0618",
            "restaurant_id": "R025",
            "quantity": 1,
            "unit_price": 272
        }
    ],
    "total_amount": 272
}


original_hash = generate_cart_hash(cart)

assert original_hash == generate_cart_hash(cart)
print("Test 1 PASSED: Same cart produces same hash")


modified_cart = deepcopy(cart)

modified_cart["items"][0]["quantity"] = 2
modified_cart["total_amount"] = 544

assert original_hash != generate_cart_hash(modified_cart)
print("Test 2 PASSED: Quantity change detected")


price_changed = deepcopy(cart)

price_changed["items"][0]["unit_price"] = 300
price_changed["total_amount"] = 300

assert original_hash != generate_cart_hash(price_changed)
print("Test 3 PASSED: Price change detected")


valid_confirmation = SimpleNamespace(
    expires_at=get_confirmation_expiry()
)

assert not is_confirmation_expired(valid_confirmation)
print("Test 4 PASSED: Fresh confirmation is valid")


expired_confirmation = SimpleNamespace(
    expires_at=datetime.now(timezone.utc)
    - timedelta(minutes=1)
)

assert is_confirmation_expired(expired_confirmation)
print("Test 5 PASSED: Expired confirmation detected")


assert not needs_extra_confirmation(2000)
assert needs_extra_confirmation(2001)

print("Test 6 PASSED: Extra confirmation threshold")

print("\nAll confirmation tests passed!")

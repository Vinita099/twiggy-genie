
import math

from datetime import datetime, timezone


SIMULATION_DURATION_SECONDS = 180


def get_elapsed_seconds(order):

    now = datetime.now(timezone.utc)

    created_at = order.created_at

    if created_at.tzinfo is None:
        created_at = created_at.replace(
            tzinfo=timezone.utc
        )

    return max(
        0,
        (now - created_at).total_seconds()
    )


def calculate_order_status(order):

    if order.status in ("CANCELLED", "DELIVERED"):
        return order.status

    elapsed = get_elapsed_seconds(order)

    duration = SIMULATION_DURATION_SECONDS

    if elapsed < duration / 6:
        return "PLACED"

    if elapsed < duration / 3:
        return "ACCEPTED"

    if elapsed < duration * 2 / 3:
        return "PREPARING"

    if elapsed < duration:
        return "OUT_FOR_DELIVERY"

    return "DELIVERED"


def calculate_remaining_minutes(order):

    if order.status in ("CANCELLED", "DELIVERED"):
        return 0

    elapsed = get_elapsed_seconds(order)

    progress = min(
        elapsed / SIMULATION_DURATION_SECONDS,
        1.0
    )

    remaining = order.eta_minutes * (1 - progress)

    return max(0, math.ceil(remaining))

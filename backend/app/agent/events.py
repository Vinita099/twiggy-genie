
import json

from typing import Any, Awaitable, Callable


EventCallback = Callable[
    [str, dict[str, Any]],
    Awaitable[None]
]


async def emit_event(
    callback: EventCallback | None,
    event_type: str,
    data: dict[str, Any]
):

    if callback is not None:

        await callback(event_type, data)


def format_sse(
    event_type: str,
    data: dict[str, Any]
) -> str:

    return (
        f"event: {event_type}\n"
        f"data: {json.dumps(data, default=str)}\n\n"
    )

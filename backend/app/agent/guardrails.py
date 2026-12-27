
import re


MAX_AGENT_STEPS = 12

ALLOWED_TOOLS = {
    "search_restaurants",
    "get_menu",
    "add_to_cart",
    "view_cart",
    "preview_order",
    "place_order",
    "track_order",
    "cancel_order"
}


CONFIRMATION_PHRASES = {
    "yes",
    "yes please",
    "confirm",
    "confirm order",
    "yes place the order",
    "place the order",
    "go ahead",
    "haan",
    "ha",
    "han",
    "haan kar do",
    "order kar do"
}


def is_explicit_confirmation(message: str) -> bool:

    normalized = message.strip().lower()

    normalized = re.sub(
        r"[.!?]+$",
        "",
        normalized
    ).strip()

    return normalized in CONFIRMATION_PHRASES


def is_tool_allowed(tool_name: str) -> bool:

    return tool_name in ALLOWED_TOOLS


def get_safe_llm_tools(tools: list) -> list:

    return [
        tool
        for tool in tools
        if is_tool_allowed(tool["function"]["name"])
        and tool["function"]["name"] != "place_order"
    ]

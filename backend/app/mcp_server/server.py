
from mcp.server.fastmcp import FastMCP


mcp = FastMCP(
    name="Twiggy Genie",
    instructions=(
        "Twiggy is a food delivery service. "
        "Use the available tools to discover restaurants, "
        "browse menus, manage carts and place orders. "
        "Always respect user dietary preferences and allergens. "
        "Never place an order without explicit user confirmation. "
        "Orders above Rs. 2000 require additional confirmation."
    ),
    stateless_http=True,
    json_response=True,
    streamable_http_path="/mcp"
)

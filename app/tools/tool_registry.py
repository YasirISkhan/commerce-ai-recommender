from app.tools.product_tools import (
    get_product_details,
    search_products,
)

TOOLS = [search_products, get_product_details]
TOOL_MAP = {tool.name: tool for tool in TOOLS}

"""Tool registry — the assistant's hands.

Add a new capability by writing one self-contained function, describing
it, and registering it with @register below. Never edit the agent loop
in main.py to add a tool.
"""

import json
import os
from datetime import datetime, timedelta, timezone

import requests

_TOOLS = {}
SPECS = []


def register(name, description, input_schema):
    def decorator(func):
        _TOOLS[name] = func
        SPECS.append(
            {
                "name": name,
                "description": description,
                "input_schema": input_schema,
            }
        )
        return func

    return decorator


def run(name, tool_input):
    """Execute a registered tool by name. Never raises — failures come back
    as a plain-language string so the model can explain them instead of the
    app crashing."""
    func = _TOOLS.get(name)
    if func is None:
        return f"Error: no tool named '{name}' is registered."
    try:
        return func(**tool_input)
    except Exception as e:
        return f"Error running '{name}': {e}"


@register(
    name="get_shopify_sales_status",
    description=(
        "Check how the Shopify store is doing: order count, revenue, and "
        "average order value over a recent period. Use this whenever Wesley "
        "asks how the store, sales, or business is doing."
    ),
    input_schema={
        "type": "object",
        "properties": {
            "days": {
                "type": "integer",
                "description": "How many days back to look. Defaults to 7 (this week).",
            }
        },
        "required": [],
    },
)
def get_shopify_sales_status(days=7):
    domain = os.getenv("SHOPIFY_STORE_DOMAIN")
    token = os.getenv("SHOPIFY_ACCESS_TOKEN")
    if not domain or not token:
        return (
            "Shopify isn't connected yet — SHOPIFY_STORE_DOMAIN and "
            "SHOPIFY_ACCESS_TOKEN aren't set in .env. Tell Wesley how to "
            "connect it if he asks."
        )

    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    url = f"https://{domain}/admin/api/2024-10/orders.json"
    params = {"status": "any", "created_at_min": since, "limit": 250}
    headers = {"X-Shopify-Access-Token": token}

    resp = requests.get(url, headers=headers, params=params, timeout=15)
    resp.raise_for_status()
    orders = resp.json().get("orders", [])

    order_count = len(orders)
    revenue = sum(float(o.get("total_price", 0)) for o in orders)
    avg_order = revenue / order_count if order_count else 0

    return json.dumps(
        {
            "period_days": days,
            "orders": order_count,
            "revenue": round(revenue, 2),
            "average_order_value": round(avg_order, 2),
        }
    )

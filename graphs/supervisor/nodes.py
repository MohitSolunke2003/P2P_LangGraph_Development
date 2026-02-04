from schemas.ui_events import UIEvent
from .state import SupervisorState
from graphs.intake.graph import build_intake_graph

intake_app = build_intake_graph()



#PRE-ROUTER NODE
async def pre_router_node(state: SupervisorState) -> dict:
    """
    Pre-router should NOT decide final route.
    It only prepares state.
    """
    return {
        "ui_events": [
            UIEvent(
                type="status",
                data="Analyzing request and deciding route..."
            ).model_dump()
        ]
    }
    
    # """
    # Pre-router should NOT decide final route.
    # It only prepares state.
    # """
    # print("SUPERVISOR pre_router IN:", state)   
    # ui_events = state.get("ui_events", []) + [
    #     UIEvent(
    #         type="status",
    #         data="Analyzing request and deciding route..."
    #     ).model_dump()
    # ]
    # print("SUPERVISOR pre_router OUT:", ui_events)
    # return {"ui_events": ui_events}

    # ui_events = state.get("ui_events", []) + [
    #     UIEvent(type="status", data=f"Routing to: {route}").model_dump()
    # ]
    # out = {"route": route, "ui_events": ui_events}
    # print("SUPERVISOR pre_router OUT:", out)
    # return out


#INTAKE NODE
async def run_intake_node(state: SupervisorState) -> dict:
    # Call the intake subgraph
    result = await intake_app.ainvoke({
        "query": state["user_message"],
        "normalized_query": "",
        "results": [],
        "ui_events": []
    })

    # Merge UI events upward
    ui_events = state.get("ui_events", []) + result.get("ui_events", [])
    return {"ui_events": ui_events}



#NOT IMPLEMENTED NODE
async def not_implemented_node(state):
    from schemas.ui_events import UIEvent

    route = state.get("route", "unknown")

    return {
        "ui_events": state.get("ui_events", []) + [
            UIEvent(
                type="status",
                data=f"Routing to: {route}"
            ).model_dump(),
            UIEvent(
                type="text",
                data="⚠️ This flow is not implemented yet. Coming soon."
            ).model_dump()
        ]
    }


# async def not_implemented_node(state):
#     from schemas.ui_events import UIEvent

#     route = state.get("route", "unknown")

#     ui_events = state.get("ui_events", []) + [
#             UIEvent(
#                 type="status",
#                 data=f"Routing to: {route}"
#             ).model_dump(),
#             UIEvent(
#                 type="text",
#                 data="⚠️ This flow is not implemented yet. Coming soon."
#             ).model_dump()
#         ]
#     print("SUPERVISOR not_implemented OUT:", ui_events)
#     return {"ui_events": ui_events}


# async def not_implemented_node(state: SupervisorState) -> dict:
#     from schemas.ui_events import UIEvent

#     print("SUPERVISOR not_implemented IN:", state)
#     ui_events = state.get("ui_events", []) + [
#             UIEvent(
#                 type="text",
#                 data="⚠️ This flow is not implemented yet. Coming soon."
#             ).model_dump()
#         ]
#     print("SUPERVISOR not_implemented OUT:", ui_events)
#     return {"ui_events": ui_events}

#SET ROUTE NODE
async def set_route_node(state: SupervisorState, route: str) -> SupervisorState:
    """
    Persist selected route into state for UI/debugging.
    """
    state["route"] = route
    return state


def route_selector(state: SupervisorState) -> str:
    """
    Decide which path to take based on user message.
    This is FAST, deterministic routing.
    """
    msg = (state.get("user_message") or "").lower()

    if "po" in msg or "purchase order" in msg:
        return "po"
    elif "event" in msg or "pr" in msg:
        return "event"
    elif "contract" in msg or "clause" in msg:
        return "doc"
    else:
        return "intake"



from schemas.ui_events import UIEvent
from graphs.intake.nodes import search_node

# ---------- INTAKE ----------
async def intake_node(state):
    state["route"] = "intake"
    return await run_intake_node(state)


# ---------- EVENT ----------
async def event_node(state):
    state["route"] = "event"
    return {
        "ui_events": state.get("ui_events", []) + [
            UIEvent(type="status", data="Routing to: event").model_dump(),
            UIEvent(type="text", data="⚠️ Event flow not implemented yet.").model_dump()
        ]
    }


# ---------- PO ----------
async def po_node(state):
    state["route"] = "po"
    return {
        "ui_events": state.get("ui_events", []) + [
            UIEvent(type="status", data="Routing to: po").model_dump(),
            UIEvent(type="text", data="⚠️ PO flow not implemented yet.").model_dump()
        ]
    }


# ---------- DOC ----------
async def doc_node(state):
    state["route"] = "doc"
    return {
        "ui_events": state.get("ui_events", []) + [
            UIEvent(type="status", data="Routing to: doc").model_dump(),
            UIEvent(type="text", data="⚠️ Document flow not implemented yet.").model_dump()
        ]
    }



## CART FLOW

def detect_cart_intent(state: SupervisorState):
    text = (state.get("user_message") or "").lower()

    if "show cart" in text or "view cart" in text:
        return "view_cart"

    if text.startswith("add"):
        return "add_to_cart"

    if text.startswith("remove"):
        return "remove_from_cart"

    return "intake"


async def add_to_cart_node(state: SupervisorState) -> dict:
    from schemas.ui_events import UIEvent

    item_id, qty = parse_add_command(state["user_message"])

    if not item_id:
        return {
            "ui_events": [
                UIEvent(
                    type="text",
                    data="❌ I couldn't understand which item to add."
                ).model_dump()
            ]
        }

    cart = list(state.get("cart", []))
    found = False

    for item in cart:
        if item["item_id"] == item_id:
            item["quantity"] += qty
            found = True
            break

    if not found:
        cart.append({
            "item_id": item_id,
            "item_name": f"Item {item_id}",  # name resolution later
            "quantity": qty
        })

    return {
        "cart": cart,
        "ui_events": [
            UIEvent(
                type="status",
                data=f"✅ Added {qty} × item {item_id} to cart."
            ).model_dump()
        ]
    }


async def remove_from_cart_node(state: SupervisorState) -> dict:
    from schemas.ui_events import UIEvent

    item_id = parse_remove_command(state["user_message"])

    if not item_id:
        return {
            "ui_events": [
                UIEvent(
                    type="text",
                    data="❌ I couldn't understand which item to remove."
                ).model_dump()
            ]
        }

    cart = [item for item in state.get("cart", []) if item["item_id"] != item_id]

    return {
        "cart": cart,
        "ui_events": [
            UIEvent(
                type="status",
                data=f"🗑️ Removed item {item_id} from cart."
            ).model_dump()
        ]
    }


async def view_cart_node(state: SupervisorState) -> dict:
    from schemas.ui_events import UIEvent

    cart = state.get("cart", [])

    if not cart:
        return {
            "ui_events": [
                UIEvent(
                    type="text",
                    data="🛒 Your cart is empty."
                ).model_dump()
            ]
        }

    # Send cart as structured data for better UI rendering
    return {
        "ui_events": [
            UIEvent(
                type="cart_view",
                data=cart,
                meta={
                    "total_items": sum(item.get("quantity", 0) for item in cart),
                    "unique_items": len(cart)
                }
            ).model_dump()
        ]
    }



import re
#parse add command
def parse_add_command(text: str):
    """
    Supports:
    - add item 2422
    - add 2 of item 2422
    """
    text = text.lower()

    qty_match = re.search(r"add\s+(\d+)\s+of\s+item\s+(\d+)", text)
    if qty_match:
        return int(qty_match.group(2)), int(qty_match.group(1))

    simple_match = re.search(r"add\s+item\s+(\d+)", text)
    if simple_match:
        return int(simple_match.group(1)), 1

    return None, None


#parse remove command
def parse_remove_command(text: str):
    match = re.search(r"remove\s+item\s+(\d+)", text.lower())
    if match:
        return int(match.group(1))
    return None



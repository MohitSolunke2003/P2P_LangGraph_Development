from schemas.ui_events import UIEvent
from .state import SupervisorState
from graphs.intake.graph import build_intake_graph

intake_app = build_intake_graph()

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

async def run_intake_node(state: SupervisorState) -> dict:
    print("SUPERVISOR run_intake_node IN:", state)
    # Call the intake subgraph
    result = await intake_app.ainvoke({
        "query": state["user_message"],
        "normalized_query": "",
        "results": [],
        "ui_events": []
    })
    print("SUPERVISOR run_intake_node RESULT:", result)

    # Merge UI events upward
    ui_events = state.get("ui_events", []) + result.get("ui_events", [])
    return {"ui_events": ui_events}



async def not_implemented_node(state):
    from schemas.ui_events import UIEvent

    # route = state.get("route", "unknown")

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

async def set_route_node(state: SupervisorState, route: str) -> SupervisorState:
    """
    Persist selected route into state for UI/debugging.
    """
    print("SUPERVISOR set_route_node IN:", state, route)
    state["route"] = route
    print("SUPERVISOR set_route_node OUT:", state)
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



## THESE WILL NOT WORK IN LANGGRAPH CORRECTLY

# async def intake_node(state):
#     state["route"] = "intake"
#     return await run_intake_node(state)

# async def event_node(state):
#     return {"route": "event", **(await not_implemented_node(state))}

# async def po_node(state):
#     return {"route": "po", **(await not_implemented_node(state))}

# async def doc_node(state):
#     return {"route": "doc", **(await not_implemented_node(state))}



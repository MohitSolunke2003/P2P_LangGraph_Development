from langgraph.graph import StateGraph, END
from .state import SupervisorState
from .nodes import (
    pre_router_node,
    intake_node,
    event_node,
    po_node,
    doc_node,
    route_selector
)

from .state import ui_event_reducer
def build_supervisor_graph():
    # g = StateGraph(SupervisorState)
    g = StateGraph(
    SupervisorState,
    state_reducers={
        "ui_events": ui_event_reducer
    }
)

    #add nodes
    g.add_node("pre_router", pre_router_node)
    g.add_node("intake", intake_node)
    g.add_node("event", event_node)
    g.add_node("po", po_node)
    g.add_node("doc", doc_node)

    #set entry point
    g.set_entry_point("pre_router")

    #add conditional edges
    g.add_conditional_edges(
        "pre_router",
        route_selector,
        {
            "intake": "intake",
            "event": "event",
            "po": "po",
            "doc": "doc"
        }
    )

    #add end edges
    g.add_edge("intake", END)
    g.add_edge("event", END)
    g.add_edge("po", END)
    g.add_edge("doc", END)

    #compile graph
    return g.compile()




# from langgraph.graph import StateGraph, END
# from .state import SupervisorState
# from .nodes import (
#     pre_router_node,
#     run_intake_node,
#     not_implemented_node,
#     route_selector
# )

# def build_supervisor_graph():
#     g = StateGraph(SupervisorState)

#     # Nodes
#     g.add_node("pre_router", pre_router_node)
#     g.add_node("intake", run_intake_node)
#     g.add_node("event", not_implemented_node)
#     g.add_node("po", not_implemented_node)
#     g.add_node("doc", not_implemented_node)

#     # Entry
#     g.set_entry_point("pre_router")

#     # Conditional routing
#     g.add_conditional_edges(
#         "pre_router",
#         route_selector,
#         {
#             "intake": "intake",
#             "event": "event",
#             "po": "po",
#             "doc": "doc"
#         }
#     )

#     # End edges
#     g.add_edge("intake", END)
#     g.add_edge("event", END)
#     g.add_edge("po", END)
#     g.add_edge("doc", END)

#     return g.compile()


# from langgraph.graph import StateGraph, END
# from .state import SupervisorState
# from .nodes import pre_router_node, run_intake_node

# def build_supervisor_graph():
#     g = StateGraph(SupervisorState)

#     g.add_node("pre_router", pre_router_node)
#     g.add_node("intake", run_intake_node)

#     g.set_entry_point("pre_router")
#     g.add_edge("pre_router", "intake")
#     g.add_edge("intake", END)

#     return g.compile()

from langgraph.graph import StateGraph, END, START
from .state import IntakeState
from .nodes import (
    normalize_node,
    search_node,
    clarify_query_node,
    is_query_too_broad,
    ask_filter_node,
    apply_filter_node
)


# check if the input is a filter
def is_filter_input(state: IntakeState):
    text = (state.get("query") or "").lower()

    if "=" in text:
        key = text.split("=")[0].strip()
        if key in {"category", "industry", "subcategory"}:
            return "apply_filter"

    return "search"


# define a function to route after normalize
def route_after_normalize(state: IntakeState):
    if is_query_too_broad(state["normalized_query"]):
        return "clarify"
    return "search"


# define a function to route after search
def route_after_search(state: IntakeState):
    # 1️⃣ Hard failure → stop
    if state.get("error"):
        return END

    # 2️⃣ Retry once if needed
    if state.get("retry_count", 0) > 0:
        return "search"

    # 3️⃣ Ask for filter if facets are broad
    facets = state.get("facets", {})
    for values in facets.values():
        if len(values) > 1:
            return "ask_filter"

    # 4️⃣ Otherwise done
    return END


# build the intake graph
def build_intake_graph():
    g = StateGraph(IntakeState)

    # add nodes
    g.add_node("normalize", normalize_node)
    g.add_node("search", search_node)
    g.add_node("clarify", clarify_query_node)
    g.add_node("ask_filter", ask_filter_node)
    g.add_node("apply_filter", apply_filter_node)

    # ✅ START routing (filter vs normal search)
    g.add_conditional_edges(
        START,
        is_filter_input,
        {
            "apply_filter": "apply_filter",
            "search": "normalize"
        }
    )

    # ✅ after applying filter → run search directly
    g.add_edge("apply_filter", "search")

    # normalize → clarify OR search
    g.add_conditional_edges(
        "normalize",
        route_after_normalize,
        {
            "clarify": "clarify",
            "search": "search"
        }
    )

    # search → retry OR ask_filter OR end
    g.add_conditional_edges(
        "search",
        route_after_search,
        {
            "search": "search",
            "ask_filter": "ask_filter",
            END: END
        }
    )

    # end nodes
    g.add_edge("clarify", END)
    g.add_edge("ask_filter", END)

    return g.compile()


##OLD Version
# from langgraph.graph import StateGraph, END, START
# from .state import IntakeState
# from .nodes import normalize_node, search_node, clarify_query_node, is_query_too_broad, ask_filter_node, apply_filter_node




# #check if the input is a filter
# def is_filter_input(state: IntakeState):
#     text = (state.get("query") or "").lower()

#     if "=" in text:
#         key = text.split("=")[0].strip()
#         if key in {"category", "industry", "subcategory"}:
#             return "apply_filter"

#     return "search"




# #define a function to route after normalize
# def route_after_normalize(state: IntakeState):
#     if is_query_too_broad(state["normalized_query"]):
#         return "clarify"
#     return "search"

# #define a function to route after search

# def route_after_search(state):
#     # 1️⃣ Hard failure → stop
#     if state.get("error"):
#         return END

#     # 2️⃣ Retry once if needed
#     if state.get("retry_count", 0) > 0:
#         return "search"

#     # 3️⃣ Ask for filter if facets are broad
#     facets = state.get("facets", {})
#     for values in facets.values():
#         if len(values) > 1:
#             return "ask_filter"

#     # 4️⃣ Otherwise done
#     return END


# #build the intake graph
# def build_intake_graph():
#     g = StateGraph(IntakeState)

#     #add nodes
#     g.add_node("normalize", normalize_node)
#     g.add_node("search", search_node)
#     g.add_node("clarify", clarify_query_node)
#     g.add_node("ask_filter", ask_filter_node)
#     g.add_node("apply_filter", apply_filter_node)


#     #set entry point
#     # g.set_entry_point("normalize")
#     g.add_conditional_edges(
#     START,
#     is_filter_input,
#     {
#         "apply_filter": "apply_filter",
#         "search": "normalize"
#     }
#     )

#     g.add_edge("apply_filter", "search")


#     #add conditional edges
#     g.add_conditional_edges(
#         "normalize",
#         route_after_normalize,
#         {
#             "clarify": "clarify",
#             "search": "search"
#         }
#     )


#     #add conditional edges after search
#     g.add_conditional_edges(
#     "search",
#     route_after_search,
#     {   
#         "search": "search",
#         "ask_filter": "ask_filter",
#         END: END
#     }
#     )

#     #add end edges
#     g.add_edge("clarify", END)
#     g.add_edge("ask_filter", END)

#     #compile graph
#     return g.compile()

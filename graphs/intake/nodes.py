from schemas.ui_events import UIEvent
from tools.elastic_search import elastic_hybrid_search
from .state import IntakeState


#apply filter to the search
async def apply_filter_node(state: IntakeState) -> dict:
    text = state["query"]
    key, value = text.split("=", 1)

    key = key.strip().lower()
    value = value.strip()

    filters = dict(state.get("filters", {}))
    filters[key] = value

    return {
        "filters": filters,
        "ui_events": [
            {
                "type": "status",
                "data": f"Applied filter: {key} = {value}"
            }
        ]
    }



#ask user to narrow results
async def ask_filter_node(state: IntakeState) -> dict:
    from schemas.ui_events import UIEvent

    return {
        "ui_events": [
            UIEvent(
                type="text",
                data="Results are broad. Would you like to narrow by category or industry?"
            ).model_dump()
        ],
        "error": "FILTER_SELECTION_REQUIRED"

    }


# check if query is too broad
def is_query_too_broad(query: str) -> bool:
    return len(query.split()) <= 1


# convert jsonb specs into readable text
def _pretty_specs(specs):
    """
    Convert jsonb specs into readable text.
    """
    if not specs or not isinstance(specs, list):
        return ""
    out = []
    for x in specs[:3]:
        name = x.get("name")
        value = x.get("value")
        if name or value:
            out.append(f"{name}: {value}")
    return " | ".join(out)


# normalize query and preserve filters
async def normalize_node(state: IntakeState) -> dict:
    return {
        "normalized_query": (state.get("query") or "").strip(),
        "filters": state.get("filters", {})  
    }

# # perform search with filters

async def search_node(state: IntakeState) -> dict:
    from schemas.ui_events import UIEvent
    from tools.elastic_search import elastic_hybrid_search

    query = state["normalized_query"]
    filters = state.get("filters", {})
    retry_count = state.get("retry_count", 0)



    try:
        results, facets, total_hits = elastic_hybrid_search(query, filters=filters, size=10)

        return {
            "results": results,
            "facets": facets,      # store facets
            "total_hits": total_hits,
            "retry_count": 0,
            "ui_events": [
                UIEvent(
                    type="status",
                    data="Search completed. You can refine results using filters."
                ).model_dump(),
                UIEvent(
                    type="product_results",
                    data=results,
                    meta={
                        "shown": len(results),
                        "total": total_hits
                    }
                ).model_dump(),
                UIEvent(
                    type="filter_suggestions",
                    data=facets
                ).model_dump()
            ]
        }
        # return {
        #     "results": results,
        #     "retry_count": 0,
        #     "ui_events": [
        #         UIEvent(
        #             type="status",
        #             data="Search completed. You can refine results using filters."
        #         ).model_dump(),
        #         UIEvent(
        #             type="product_results",
        #             data=results,
        #             meta={"count": len(results)}
        #         ).model_dump(),
        #         UIEvent(
        #             type="filter_suggestions",
        #             data=facets
        #         ).model_dump()
        #     ]
        # }

    except Exception:
        if retry_count < 1:
            return {
                "retry_count": retry_count + 1,
                "ui_events": [
                    UIEvent(
                        type="status",
                        data="Temporary issue detected. Retrying search once..."
                    ).model_dump()
                ]
            }

        return {
            "error": "SEARCH_FAILED",
            "ui_events": [
                UIEvent(
                    type="text",
                    data="⚠️ Search failed. Please try again."
                ).model_dump()
            ]
        }




# async def search_node(state: IntakeState) -> dict:
#     from schemas.ui_events import UIEvent
#     from tools.elastic_search import elastic_hybrid_search

#     query = state["normalized_query"]
#     retry_count = state.get("retry_count", 0)

#     try:
#         results = elastic_hybrid_search(query, size=10)

#         return {
#             "results": results,
#             "retry_count": 0,
#             "ui_events": [
#                 UIEvent(
#                     type="status",
#                     data="Search completed successfully."
#                 ).model_dump(),
#                 UIEvent(
#                     type="product_results",
#                     data=results,
#                     meta={"count": len(results)}
#                 ).model_dump()
#             ]
#         }

#     except Exception as e:
#         if retry_count < 1:
            
#             # 🔁 retry once
#             return {
#                 "retry_count": retry_count + 1,
#                 "ui_events": [
#                     UIEvent(
#                         type="status",
#                         data="Temporary issue detected. Retrying search once..."
#                     ).model_dump()
#                 ]
#             }

#         # ❌ fallback
#         return {
#             "error": "SEARCH_FAILED",
#             "ui_events": [
#                 UIEvent(
#                     type="text",
#                     data="⚠️ Sorry, something went wrong while searching. Please try again."
#                 ).model_dump()
#             ]
#         }




# ask user to clarify query
async def clarify_query_node(state: IntakeState) -> dict:
    from schemas.ui_events import UIEvent

    return {
        "ui_events": [
            UIEvent(
                type="text",
                data="Can you be more specific? For example: brand, category, or specification."
            ).model_dump()
        ],
        "error": "CLARIFICATION_REQUIRED"
    }



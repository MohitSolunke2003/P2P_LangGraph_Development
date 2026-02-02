from typing import TypedDict, List, Optional, Dict, Any

class IntakeState(TypedDict):
    query: str
    normalized_query: str

    # search results
    results: List[dict]

    # filters applied to search
    facets: Dict[str, List[dict]]
    filters: Dict[str, Any]

    # UI events (reducer-enabled already)
    ui_events: List[dict]

    # retry & safety
    retry_count: int
    error: Optional[str]


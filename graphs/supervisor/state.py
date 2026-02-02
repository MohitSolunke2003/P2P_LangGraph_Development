from typing import TypedDict, List, Optional
from langgraph.graph import add_messages

def ui_event_reducer(old, new):
    if old is None:
        return new or []
    return old + (new or [])
    

class SupervisorState(TypedDict):
    session_id: str
    user_message: str
    route: Optional[str]

    # 🔥 reducer-enabled field
    ui_events: List[dict]

    error: Optional[str]




# from typing import TypedDict, List, Optional
# from schemas.ui_events import UIEvent

# class SupervisorState(TypedDict):
#     session_id: str
#     user_message: str

#     route: Optional[str]  # "intake" for now
#     ui_events: List[dict]
#     error: Optional[str]

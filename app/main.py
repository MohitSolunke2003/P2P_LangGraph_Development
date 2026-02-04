from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Dict, Any
from graphs.supervisor.graph import build_supervisor_graph
from app.sse import sse_stream
from fastapi.responses import StreamingResponse

app = FastAPI()
supervisor_app = build_supervisor_graph()


class ChatRequest(BaseModel):
    session_id: str
    message: str
    state: Optional[Dict[str, Any]] = None


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    # ✅ START FROM PREVIOUS STATE (CRITICAL)
    state = req.state or {}

    # ✅ ALWAYS UPDATE THESE
    state["session_id"] = req.session_id
    state["user_message"] = req.message

    # ✅ ENSURE REQUIRED KEYS EXIST (DO NOT RESET)
    state.setdefault("cart", [])
    state.setdefault("ui_events", [])
    state.setdefault("error", None)
    state.setdefault("route", None)

    # 🔥 RUN LANGGRAPH
    result_state = await supervisor_app.ainvoke(state)

    # 🔥 STREAM UI EVENTS
    events = result_state.get("ui_events", [])

    # 🔥 IMPORTANT: SEND BACK UPDATED STATE IN HEADERS
    return StreamingResponse(
        sse_stream(events, final_state=result_state),
        media_type="text/event-stream"
    )



# from fastapi import FastAPI
# from pydantic import BaseModel
# from typing import Optional, Dict, Any
# from graphs.supervisor.graph import build_supervisor_graph
# from app.sse import sse_stream
# from fastapi.responses import StreamingResponse

# app = FastAPI()
# supervisor_app = build_supervisor_graph()

# class ChatRequest(BaseModel):
#     session_id: str
#     message: str
#     state: Optional[Dict[str, Any]] = None

# @app.post("/chat/stream")
# async def chat_stream(req: ChatRequest):
#     # ✅ take state from request if present
#     state = req.state or {}

#     # ✅ always update these two fields
#     state["session_id"] = req.session_id
#     state["user_message"] = req.message

#     # ✅ ensure required keys exist (ONLY if missing)
#     state.setdefault("cart", [])
#     state.setdefault("ui_events", [])
#     state.setdefault("error", None)
#     state.setdefault("route", None)


#     result = await supervisor_app.ainvoke(state)
#     events = result.get("ui_events", [])

#     return StreamingResponse(
#         sse_stream(events),
#         media_type="text/event-stream"
#     )

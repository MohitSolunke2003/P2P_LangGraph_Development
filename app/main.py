from fastapi import FastAPI
from pydantic import BaseModel
from graphs.supervisor.graph import build_supervisor_graph
from app.sse import sse_stream
from fastapi.responses import StreamingResponse

app = FastAPI()
supervisor_app = build_supervisor_graph()

class ChatRequest(BaseModel):
    session_id: str
    message: str

@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    state = {
        "session_id": req.session_id,
        "user_message": req.message,
        "route": None,
        "ui_events": [],
        "error": None
    }

    result = await supervisor_app.ainvoke(state)
    events = result.get("ui_events", [])

    return StreamingResponse(
        sse_stream(events),
        media_type="text/event-stream"
    )

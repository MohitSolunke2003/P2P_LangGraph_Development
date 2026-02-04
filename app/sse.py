import json
from typing import Optional, Dict, Any
from fastapi.responses import StreamingResponse

def sse_event(data: dict) -> str:
    return f"data: {json.dumps(data, default=str)}\n\n"

def sse_stream(events: list[dict], final_state: Optional[Dict[str, Any]] = None):
    # Simple: stream each event line-by-line
    for ev in events:
        yield sse_event(ev)
    
    # Send final state if provided
    if final_state is not None:
        yield sse_event({"type": "final_state", "state": final_state})

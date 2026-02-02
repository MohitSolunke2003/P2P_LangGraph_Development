import json
from fastapi.responses import StreamingResponse

def sse_event(data: dict) -> str:
    return f"data: {json.dumps(data, default=str)}\n\n"

def sse_stream(events: list[dict]):
    # Simple: stream each event line-by-line
    for ev in events:
        yield sse_event(ev)

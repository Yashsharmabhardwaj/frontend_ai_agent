from pydantic import BaseModel
from typing import Optional, Literal


class StreamEvent(BaseModel):
    type: Literal["status", "token", "done", "error"]
    text: Optional[str] = None
    session_id: Optional[str] = None
    snapshot_url: Optional[str] = None


class SessionResponse(BaseModel):
    session_id: str
    messages: list[dict]
    last_code: Optional[str] = None
    last_snapshot_url: Optional[str] = None
    framework: Optional[str] = None
    complexity: Optional[int] = None

from pydantic import BaseModel


class EventPayload(BaseModel):
    user_id: int | None = None
    event_type: str
    payload: dict
    session_id: str | None = None

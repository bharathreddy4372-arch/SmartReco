from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.models.event import Event
from app.core.security import get_current_active_user

router = APIRouter(prefix="/events", tags=["events"])


class EventPayload(BaseModel):
    user_id: int | None = None
    event_type: str
    payload: dict
    session_id: str | None = None


@router.post("/")
async def track_event(event: EventPayload, db: AsyncSession = Depends(get_db), user=Depends(get_current_active_user)) -> dict[str, str]:
    db_event = Event(
        user_id=event.user_id,
        event_type=event.event_type,
        payload=event.payload,
        session_id=event.session_id,
    )
    db.add(db_event)
    await db.commit()
    return {"status": "event recorded"}

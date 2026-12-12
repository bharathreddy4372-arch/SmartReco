from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.recommendation import Recommendation
from app.models.user import User
from app.api.routes.auth import get_user_by_email

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/user/{email}")
async def get_recommendations(email: str, db: AsyncSession = Depends(get_db)) -> list[dict]:
    user = await get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    query = select(Recommendation).where(Recommendation.user_id == user.id)
    result = await db.execute(query)
    recommendations = result.scalars().all()
    return [
        {
            "id": rec.id,
            "narrative": rec.narrative,
            "reason": rec.reason,
            "confidence_score": rec.confidence_score,
            "learning_goal": rec.learning_goal,
            "created_at": rec.created_at,
            "updated_at": rec.updated_at,
        }
        for rec in recommendations
    ]

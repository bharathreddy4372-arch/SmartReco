from pydantic import BaseModel


class RecommendationResponse(BaseModel):
    id: int
    narrative: str
    reason: str | None = None
    confidence_score: float
    learning_goal: str | None = None
    created_at: str
    updated_at: str


class RecommendationCreate(BaseModel):
    user_id: int
    event_context: dict

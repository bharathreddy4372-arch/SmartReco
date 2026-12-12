from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class BehavioralProfile(Base):
    __tablename__ = "behavioral_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    primary_interest: Mapped[str | None] = mapped_column(String(255), nullable=True)
    secondary_interest: Mapped[str | None] = mapped_column(String(255), nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)
    preferred_price_range: Mapped[str | None] = mapped_column(String(100), nullable=True)
    skill_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    category_affinity: Mapped[str | None] = mapped_column(String(255), nullable=True)
    search_intent: Mapped[str | None] = mapped_column(String(512), nullable=True)
    learning_goal: Mapped[str | None] = mapped_column(String(512), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="behavioral_profile")

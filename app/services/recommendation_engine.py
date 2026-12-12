from collections import Counter
from datetime import datetime
from typing import Any

import openai
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import get_settings
from app.models.event import Event
from app.models.product import Product
from app.models.recommendation import Recommendation
from app.models.recommendation_product import RecommendationProduct
from app.services.vector_sync import VectorSyncService

settings = get_settings()
openai.api_key = settings.openai_api_key


class RecommendationEngine:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.vector_service = VectorSyncService(db)

    async def load_recent_events(self, user_id: int) -> list[Event]:
        result = await self.db.execute(
            select(Event).where(Event.user_id == user_id).order_by(Event.created_at.desc()).limit(30)
        )
        return result.scalars().all()

    def build_behavior_profile(self, events: list[Event]) -> dict[str, Any]:
        categories = Counter()
        search_terms = Counter()
        interests = Counter()
        price_ranges = Counter()
        difficulties = Counter()

        for event in events:
            payload = event.payload or {}
            if event.event_type in ["product_viewed", "product_clicked", "add_wishlist"]:
                category = payload.get("category")
                if category:
                    categories[category] += 1
                difficulty = payload.get("difficulty")
                if difficulty:
                    difficulties[difficulty] += 1
                price = payload.get("price")
                if price is not None:
                    if price < 50:
                        price_ranges["budget"] += 1
                    elif price < 150:
                        price_ranges["midrange"] += 1
                    else:
                        price_ranges["premium"] += 1
            if event.event_type == "search_query":
                query = payload.get("query")
                if query:
                    search_terms.update(query.lower().split())
            if event.event_type == "search_filter_applied":
                interests.update(payload.get("tags", []))

        primary = categories.most_common(1)[0][0] if categories else None
        secondary = categories.most_common(2)[1][0] if len(categories) > 1 else None
        top_search = " ".join([term for term, _ in search_terms.most_common(5)])
        top_interest = ", ".join([tag for tag, _ in interests.most_common(3)])
        difficulty = difficulties.most_common(1)[0][0] if difficulties else "Intermediate"
        price = price_ranges.most_common(1)[0][0] if price_ranges else "midrange"
        confidence = min(1.0, 0.25 + (len(events) * 0.05))

        return {
            "primary_interest": primary,
            "secondary_interest": secondary,
            "confidence_score": confidence,
            "preferred_price_range": price,
            "skill_level": difficulty,
            "category_affinity": top_interest or primary,
            "search_intent": top_search,
            "learning_goal": f"Advance in {primary or 'AI'} with targeted courses.",
        }

    async def retrieve_top_products(self, profile: dict[str, Any], top_k: int = 5) -> list[Product]:
        query = profile.get("search_intent") or profile.get("primary_interest") or "AI learning"
        try:
            hits = await self.vector_service.search_semantic(query, top_k)
            product_ids = [int(hit["metadata"]["id"]) for hit in hits if hit["metadata"].get("id")]
            result = await self.db.execute(select(Product).where(Product.id.in_(product_ids)))
            return result.scalars().all()
        except Exception:
            fallback = await self.db.execute(select(Product).where(Product.is_published == True).limit(top_k))
            return fallback.scalars().all()

    async def generate_recommendation(self, profile: dict[str, Any], products: list[Product]) -> dict[str, Any]:
        product_lines = []
        for product in products:
            product_lines.append(f"- {product.title} ({product.category}, {product.difficulty})")
        prompt = (
            "You are a behavioral recommendation engine for online learning products."
            " Build a persuasive recommendation narrative based on the user's behavior profile and the selected products. "
            "Include why the products match the user's goals and a confidence summary.\n\n"
            f"Behavior profile:\n{profile}\n\n"
            f"Products:\n{product_lines}\n\n"
            "Return the answer as a short, user-friendly recommendation narrative and a one-line reason."
        )
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": "You are a helpful recommendation assistant."},
                      {"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=250,
        )
        narrative = response.choices[0].message.content.strip()
        return {
            "narrative": narrative,
            "reason": "Based on recent user behavior and semantic retrieval.",
            "confidence_score": profile.get("confidence_score", 0.75),
            "learning_goal": profile.get("learning_goal"),
        }

    async def store_recommendation(self, user_id: int, recommendation_data: dict[str, Any], products: list[Product]) -> Recommendation:
        recommendation = Recommendation(
            user_id=user_id,
            narrative=recommendation_data["narrative"],
            reason=recommendation_data["reason"],
            confidence_score=recommendation_data["confidence_score"],
            learning_goal=recommendation_data.get("learning_goal"),
        )
        self.db.add(recommendation)
        await self.db.commit()
        await self.db.refresh(recommendation)

        for product in products:
            link = RecommendationProduct(recommendation_id=recommendation.id, product_id=product.id)
            self.db.add(link)
        await self.db.commit()
        return recommendation

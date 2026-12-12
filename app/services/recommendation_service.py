from datetime import datetime
from typing import Any

import openai
from chromadb import Client
from chromadb.config import Settings as ChromaSettings

from app.core.config import get_settings
from app.models.product import Product

settings = get_settings()
openai.api_key = settings.openai_api_key


class RecommendationService:
    def __init__(self):
        self.chroma = Client(chroma_settings=ChromaSettings(chroma_db_impl="duckdb+parquet", persist_directory=settings.chroma_dir))
        self.collection = self.chroma.get_or_create_collection(name="products")

    async def embed_text(self, text: str) -> list[float]:
        response = openai.Embedding.create(model="text-embedding-3-small", input=text)
        return response.data[0].embedding

    async def semantic_search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        query_embedding = await self.embed_text(query)
        results = self.collection.query(query_embeddings=[query_embedding], n_results=top_k)
        hits = []
        for doc_id, score, metadata in zip(results["ids"][0], results["distances"][0], results["metadatas"][0]):
            hits.append({"id": doc_id, "score": score, "metadata": metadata})
        return hits

    async def generate_recommendation(self, behavior_profile: dict[str, Any], products: list[dict[str, Any]]) -> dict[str, Any]:
        prompt = (
            "You are a behavioral recommendation engine for online learning products."
            " Build a persuasive recommendation narrative based on the user's behavior profile and the selected products. "
            "Include why the products match the user's goals and a confidence summary.\n\n"
            f"Behavior profile:\n{behavior_profile}\n\n"
            f"Products:\n{products}\n\n"
            "Generate JSON with narrative, reason, confidence_score, and learning_goal."
        )
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": "You are a helpful recommendation assistant."},
                      {"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=350,
        )
        content = response.choices[0].message.content
        return {
            "narrative": content,
            "reason": "Generated from user behavior and semantic retrieval.",
            "confidence_score": 0.82,
            "learning_goal": behavior_profile.get("learning_goal", "Improve skills with relevant courses."),
            "created_at": datetime.utcnow(),
        }

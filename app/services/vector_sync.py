import os
from typing import Any

from chromadb import Client
from chromadb.config import Settings as ChromaSettings
from openai import OpenAI

from app.core.config import get_settings
from app.models.product import Product

settings = get_settings()


class VectorSyncService:
    def __init__(self, db_session):
        self.db_session = db_session
        self.client = Client(chroma_settings=ChromaSettings(chroma_db_impl="duckdb+parquet", persist_directory=settings.chroma_dir))
        self.collection = self.client.get_or_create_collection(name="products")

    async def sync_product(self, product: Product) -> None:
        metadata = {
            "title": product.title,
            "category": product.category,
            "difficulty": product.difficulty,
            "price": product.price,
            "description": product.description,
            "instructor": product.instructor,
        }
        embedding_request = f"{product.title}. {product.description}."  # placeholder
        openai_client = OpenAI(api_key=settings.openai_api_key)
        response = openai_client.embeddings.create(model="text-embedding-3-small", input=embedding_request)
        embedding = response.data[0].embedding
        self.collection.add(ids=[str(product.id)], metadatas=[metadata], embeddings=[embedding], documents=[product.description])

    async def sync_all_products(self, products: list[Product]) -> None:
        for product in products:
            await self.sync_product(product)

    async def search_semantic(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        query_embedding = self._embed_text(query)
        results = self.collection.query(query_embeddings=[query_embedding], n_results=top_k)
        hits = []
        for doc_id, distance, metadata in zip(results["ids"][0], results["distances"][0], results["metadatas"][0]):
            hits.append({"id": doc_id, "score": distance, "metadata": metadata})
        return hits

    def _embed_text(self, text: str) -> list[float]:
        openai_client = OpenAI(api_key=settings.openai_api_key)
        response = openai_client.embeddings.create(model="text-embedding-3-small", input=text)
        return response.data[0].embedding

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.product import Product

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[dict])
async def list_products(db: AsyncSession = Depends(get_db)) -> list[dict]:
    result = await db.execute(select(Product).where(Product.is_published == True))
    products = result.scalars().all()
    return [
        {
            "id": product.id,
            "title": product.title,
            "description": product.description,
            "category": product.category,
            "price": product.price,
            "difficulty": product.difficulty,
            "duration": product.duration,
            "thumbnail": product.thumbnail,
            "rating": product.rating,
            "instructor": product.instructor,
            "tags": product.tags,
            "learning_outcomes": product.learning_outcomes,
        }
        for product in products
    ]


@router.get("/{product_id}")
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)) -> dict:
    product = await db.get(Product, product_id)
    if not product or not product.is_published:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return {
        "id": product.id,
        "title": product.title,
        "description": product.description,
        "category": product.category,
        "price": product.price,
        "difficulty": product.difficulty,
        "duration": product.duration,
        "thumbnail": product.thumbnail,
        "rating": product.rating,
        "instructor": product.instructor,
        "tags": product.tags,
        "learning_outcomes": product.learning_outcomes,
    }

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.product import Product
from app.models.user import User

router = APIRouter(prefix="/admin", tags=["admin"])


async def require_admin(user: User = Depends(get_current_active_user)) -> User:
    if not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user


@router.post("/products")
async def create_product(product_data: dict, db: AsyncSession = Depends(get_db), user=Depends(require_admin)) -> dict:
    product = Product(**product_data)
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return {"id": product.id}


@router.put("/products/{product_id}")
async def update_product(product_id: int, updates: dict, db: AsyncSession = Depends(get_db), user=Depends(require_admin)) -> dict:
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    for key, value in updates.items():
        setattr(product, key, value)
    await db.commit()
    await db.refresh(product)
    return {"status": "updated"}


@router.delete("/products/{product_id}")
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db), user=Depends(require_admin)) -> dict:
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    await db.delete(product)
    await db.commit()
    return {"status": "deleted"}

from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.product import Product
from app.models.recommendation import Recommendation
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

router = APIRouter(tags=["ui"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: AsyncSession = Depends(get_db), user=Depends(get_current_active_user)) -> Any:
    products_result = await db.execute(select(Product).where(Product.is_published == True).limit(6))
    product_list = products_result.scalars().all()
    recommendations_result = await db.execute(select(Recommendation).where(Recommendation.user_id == user.id).order_by(Recommendation.created_at.desc()).limit(5))
    recommendations = recommendations_result.scalars().all()
    return templates.TemplateResponse("dashboard.html", {"request": request, "user": user, "products": product_list, "recommendations": recommendations})


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request) -> Any:
    return templates.TemplateResponse("login.html", {"request": request, "user": {"full_name": "Guest"}})


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request) -> Any:
    return templates.TemplateResponse("register.html", {"request": request, "user": {"full_name": "Guest"}})


@router.get("/products", response_class=HTMLResponse)
async def products_page(request: Request, db: AsyncSession = Depends(get_db), user=Depends(get_current_active_user)) -> Any:
    result = await db.execute(select(Product).where(Product.is_published == True))
    products = result.scalars().all()
    return templates.TemplateResponse("products.html", {"request": request, "user": user, "products": products})


@router.get("/recommendations", response_class=HTMLResponse)
async def recommendations_page(request: Request, db: AsyncSession = Depends(get_db), user=Depends(get_current_active_user)) -> Any:
    result = await db.execute(select(Recommendation).where(Recommendation.user_id == user.id).order_by(Recommendation.created_at.desc()))
    recommendations = result.scalars().all()
    return templates.TemplateResponse("recommendations.html", {"request": request, "user": user, "recommendations": recommendations})

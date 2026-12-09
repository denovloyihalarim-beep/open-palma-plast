"""Mini App (mijoz) uchun REST API."""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from . import notify, store
from .auth import get_tg_user, get_user, is_admin
from .config import BRAND
from .db import get_session
from .models import ORDER_STATUSES, PAYMENT_METHODS, Category, Image, Order, Product, User
from .orders import OrderError, enabled_payments, place_order
from .serializers import order_dict, product_dict, user_dict

router = APIRouter()


@router.get("/img/{image_id}")
async def get_image(image_id: int, session: AsyncSession = Depends(get_session)):
    img = await session.get(Image, image_id)
    if not img:
        raise HTTPException(404)
    return Response(img.data, media_type=img.mime, headers={"Cache-Control": "public, max-age=31536000, immutable"})


@router.get("/api/config")
async def app_config(tg_user: dict = Depends(get_tg_user)):
    pays = enabled_payments()
    return {
        "brand": BRAND,
        "is_admin": is_admin(tg_user["id"]),
        "statuses": ORDER_STATUSES,
        "payments": {k: PAYMENT_METHODS[k] for k in pays},
        "settings": store.public_settings(),
    }


@router.get("/api/me")
async def me(user: User = Depends(get_user)):
    return user_dict(user)


class ProfileIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=128)
    company_name: str | None = Field(default=None, max_length=128)
    inn: str | None = Field(default=None, max_length=16)
    address: str | None = Field(default=None, max_length=255)


@router.patch("/api/me")
async def update_me(data: ProfileIn, user: User = Depends(get_user), session: AsyncSession = Depends(get_session)):
    user.full_name = data.full_name.strip()
    user.company_name = (data.company_name or "").strip() or None
    user.inn = (data.inn or "").strip() or None
    user.address = (data.address or "").strip() or None
    session.add(user)
    await session.commit()
    return user_dict(user)


@router.get("/api/catalog")
async def catalog(_: User = Depends(get_user), session: AsyncSession = Depends(get_session)):
    cats = (await session.scalars(select(Category).order_by(Category.sort, Category.id))).all()
    prods = (
        await session.scalars(select(Product).where(Product.is_active.is_(True)).order_by(Product.sort, Product.id))
    ).all()
    used = {p.category_id for p in prods}
    return {
        "categories": [{"id": c.id, "name": c.name, "icon": c.icon} for c in cats if c.id in used],
        "products": [product_dict(p) for p in prods],
    }


class CartItemIn(BaseModel):
    product_id: int
    qty: float = Field(gt=0, le=1_000_000)
    options: dict[str, str] = Field(default_factory=dict)


class OrderIn(BaseModel):
    items: list[CartItemIn] = Field(min_length=1, max_length=50)
    delivery_type: str = "delivery"
    address: str | None = Field(default=None, max_length=255)
    lat: float | None = None
    lon: float | None = None
    payment_method: str = "cash"
    comment: str | None = Field(default=None, max_length=1000)


@router.post("/api/orders")
async def create_order(
    data: OrderIn,
    background: BackgroundTasks,
    user: User = Depends(get_user),
    session: AsyncSession = Depends(get_session),
):
    try:
        order = await place_order(
            session, user, [i.model_dump() for i in data.items], data.delivery_type, data.address,
            data.lat, data.lon, data.payment_method, data.comment,
        )
    except OrderError as e:
        raise HTTPException(400, str(e))
    background.add_task(notify.new_order, order.id)
    return order_dict(order)


@router.get("/api/orders")
async def my_orders(user: User = Depends(get_user), session: AsyncSession = Depends(get_session)):
    orders = (
        await session.scalars(
            select(Order).where(Order.user_id == user.id).options(selectinload(Order.items))
            .order_by(Order.id.desc()).limit(100)
        )
    ).all()
    return [order_dict(o) for o in orders]


@router.post("/api/orders/{order_id}/cancel")
async def cancel_order(
    order_id: int,
    background: BackgroundTasks,
    user: User = Depends(get_user),
    session: AsyncSession = Depends(get_session),
):
    order = await session.scalar(
        select(Order).where(Order.id == order_id, Order.user_id == user.id).options(selectinload(Order.items))
    )
    if not order:
        raise HTTPException(404, "Buyurtma topilmadi")
    if order.status != "new":
        raise HTTPException(400, "Ishlab chiqarishga o'tgan buyurtmani bekor qilib bo'lmaydi. Admin bilan bog'laning.")
    order.status = "cancelled"
    await session.commit()
    background.add_task(notify.order_cancelled_by_client, order.id)
    return order_dict(order)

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
from .models import ORDER_STATUSES, PAYMENT_METHODS, Category, Image, Order, OrderItem, Product, User
from .serializers import calc_line, order_dict, product_dict, user_dict

router = APIRouter()


@router.get("/img/{image_id}")
async def get_image(image_id: int, session: AsyncSession = Depends(get_session)):
    img = await session.get(Image, image_id)
    if not img:
        raise HTTPException(404)
    return Response(img.data, media_type=img.mime, headers={"Cache-Control": "public, max-age=31536000, immutable"})


@router.get("/api/config")
async def app_config(tg_user: dict = Depends(get_tg_user)):
    pays = [p for p in store.get("payments").split(",") if p in PAYMENT_METHODS] or ["cash"]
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
    if store.get("shop_open") != "1":
        raise HTTPException(400, store.get("closed_text") or "Hozircha buyurtma qabul qilinmayapti")
    if data.delivery_type not in ("delivery", "pickup"):
        raise HTTPException(400, "Yetkazib berish turi noto'g'ri")
    if data.payment_method not in PAYMENT_METHODS or data.payment_method not in store.get("payments").split(","):
        raise HTTPException(400, "To'lov turi noto'g'ri")
    if data.delivery_type == "delivery" and not (data.address or "").strip() and data.lat is None:
        raise HTTPException(400, "Manzilni kiriting yoki lokatsiya yuboring")

    ids = {i.product_id for i in data.items}
    products = {
        p.id: p
        for p in (await session.scalars(select(Product).where(Product.id.in_(ids), Product.is_active.is_(True)))).all()
    }
    order = Order(
        user_id=user.id,
        delivery_type=data.delivery_type,
        address=(data.address or "").strip() or None,
        lat=data.lat,
        lon=data.lon,
        payment_method=data.payment_method,
        comment=(data.comment or "").strip() or None,
    )
    subtotal = discount_total = 0
    for item in data.items:
        p = products.get(item.product_id)
        if not p:
            raise HTTPException(400, "Mahsulot topilmadi yoki sotuvda yo'q")
        if item.qty < (p.min_qty or 0):
            raise HTTPException(400, f"«{p.name}» uchun minimal miqdor: {p.min_qty:g} {p.unit}")
        allowed = {
            "Kod": p.code_options or [], "Qalinlik": p.thickness_options or [],
            "Eni": p.width_options or [], "Rang": p.color_options or [],
        }
        options = {k: v for k, v in item.options.items() if k in allowed and v in allowed[k]}
        gross, disc, total = calc_line(p, item.qty)
        subtotal += gross
        discount_total += disc
        order.items.append(
            OrderItem(
                product_id=p.id, product_name=p.name, unit=p.unit, options=options, qty=item.qty,
                unit_price=p.price, discount=disc, total=total,
            )
        )
    order.subtotal = subtotal
    order.discount = discount_total
    order.total = subtotal - discount_total
    min_sum = store.get_int("min_order_sum")
    if min_sum and order.total < min_sum:
        raise HTTPException(400, f"Minimal buyurtma summasi: {min_sum:,} so'm".replace(",", " "))

    if data.delivery_type == "delivery" and order.address and not user.address:
        user.address = order.address
    session.add(order)
    await session.commit()
    await session.refresh(order, ["items", "user"])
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

"""Admin API — web panel (/admin) va Mini App'dagi admin bo'limi uchun."""
import asyncio
import base64
import csv
import io
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from . import notify, store
from .auth import check_password, get_admin, make_panel_token
from .config import ADMIN_PASSWORD
from .db import get_session
from .models import ORDER_STATUSES, PAYMENT_METHODS, UNITS, Category, Image, Order, OrderItem, Product, User
from .serializers import iso, order_dict, product_dict, user_dict

router = APIRouter(prefix="/api/admin")
TZ = timezone(timedelta(hours=5))  # Toshkent vaqti
ACTIVE = ["new", "production", "ready", "delivering"]

# ---------- Kirish ----------

_fails: dict[str, list] = defaultdict(lambda: [0, 0.0])


class LoginIn(BaseModel):
    password: str = Field(max_length=200)


@router.post("/login")
async def login(data: LoginIn, request: Request):
    ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "?").split(",")[0].strip()
    fails, until = _fails[ip]
    if until > time.time():
        raise HTTPException(429, f"Ko'p urinish. {int(until - time.time())} soniyadan keyin qayta urining")
    if not ADMIN_PASSWORD:
        raise HTTPException(400, "ADMIN_PASSWORD sozlanmagan")
    if not check_password(data.password):
        fails += 1
        _fails[ip] = [fails, time.time() + 60 if fails >= 5 else 0]
        await asyncio.sleep(1)
        raise HTTPException(401, "Parol noto'g'ri")
    _fails.pop(ip, None)
    return {"token": make_panel_token()}


@router.get("/me")
async def admin_me(admin: dict = Depends(get_admin)):
    return {"ok": True, "panel": bool(admin.get("panel"))}


# ---------- Statistika ----------

@router.get("/stats")
async def stats(days: int = 30, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    days = max(7, min(days, 365))
    now_local = datetime.now(TZ)
    today = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
    start = today - timedelta(days=days - 1)
    prev_start = start - timedelta(days=days)

    orders = (
        await session.scalars(
            select(Order).where(Order.created_at >= prev_start.astimezone(timezone.utc)).options(selectinload(Order.items))
        )
    ).all()

    series = {(start + timedelta(days=i)).date(): {"orders": 0, "sum": 0} for i in range(days)}
    cur = {"orders": 0, "sum": 0}
    prev = {"orders": 0, "sum": 0}
    today_s = {"orders": 0, "sum": 0}
    top: dict[str, dict] = {}
    by_status = {k: 0 for k in ORDER_STATUSES}
    for o in orders:
        created = o.created_at if o.created_at.tzinfo else o.created_at.replace(tzinfo=timezone.utc)
        local = created.astimezone(TZ)
        ok = o.status != "cancelled"
        if local >= start:
            by_status[o.status] = by_status.get(o.status, 0) + 1
            if ok:
                cur["orders"] += 1
                cur["sum"] += o.total
                series[local.date()]["orders"] += 1
                series[local.date()]["sum"] += o.total
                for it in o.items:
                    t = top.setdefault(it.product_name, {"name": it.product_name, "qty": 0, "unit": it.unit, "sum": 0})
                    t["qty"] += it.qty
                    t["sum"] += it.total
            if ok and local >= today:
                today_s["orders"] += 1
                today_s["sum"] += o.total
        elif ok:
            prev["orders"] += 1
            prev["sum"] += o.total

    clients = await session.scalar(select(func.count(User.id)).where(User.is_registered.is_(True))) or 0
    new_clients = await session.scalar(
        select(func.count(User.id)).where(User.is_registered.is_(True), User.created_at >= start.astimezone(timezone.utc))
    ) or 0
    active = await session.scalar(select(func.count(Order.id)).where(Order.status.in_(ACTIVE))) or 0
    new_count = await session.scalar(select(func.count(Order.id)).where(Order.status == "new")) or 0

    return {
        "days": days,
        "today": today_s,
        "period": cur,
        "previous": prev,
        "avg_check": round(cur["sum"] / cur["orders"]) if cur["orders"] else 0,
        "active_orders": active,
        "new_orders": new_count,
        "clients": clients,
        "new_clients": new_clients,
        "series": [{"date": d.isoformat(), **v} for d, v in series.items()],
        "by_status": by_status,
        "top_products": sorted(top.values(), key=lambda x: -x["sum"])[:6],
    }


# ---------- Buyurtmalar ----------

def _orders_query(status: str | None, q: str | None):
    query = select(Order).join(User)
    if status == "active":
        query = query.where(Order.status.in_(ACTIVE))
    elif status:
        query = query.where(Order.status == status)
    if q:
        q = q.strip()
        conds = [User.full_name.ilike(f"%{q}%"), User.phone.ilike(f"%{q}%"), User.company_name.ilike(f"%{q}%")]
        if q.lstrip("#").isdigit():
            conds.append(Order.id == int(q.lstrip("#")))
        query = query.where(or_(*conds))
    return query


@router.get("/orders")
async def list_orders(
    status: str | None = None,
    q: str | None = None,
    page: int = 1,
    limit: int = 30,
    _: dict = Depends(get_admin),
    session: AsyncSession = Depends(get_session),
):
    limit = max(1, min(limit, 200))
    page = max(1, page)
    base = _orders_query(status, q)
    total = await session.scalar(select(func.count()).select_from(base.subquery())) or 0
    rows = (
        await session.scalars(
            base.options(selectinload(Order.items), selectinload(Order.user))
            .order_by(Order.id.desc()).offset((page - 1) * limit).limit(limit)
        )
    ).all()
    counts = dict((await session.execute(select(Order.status, func.count(Order.id)).group_by(Order.status))).all())
    counts["active"] = sum(counts.get(s, 0) for s in ACTIVE)
    return {"items": [order_dict(o, with_user=True) for o in rows], "total": total, "page": page, "limit": limit, "counts": counts}


@router.get("/orders.csv")
async def export_orders(
    status: str | None = None, q: str | None = None, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)
):
    rows = (
        await session.scalars(
            _orders_query(status, q).options(selectinload(Order.items), selectinload(Order.user)).order_by(Order.id.desc()).limit(5000)
        )
    ).all()
    buf = io.StringIO()
    buf.write("﻿")  # Excel uchun UTF-8 BOM
    w = csv.writer(buf, delimiter=";")
    w.writerow(["#", "Sana", "Holat", "Mijoz", "Telefon", "Kompaniya", "Mahsulotlar", "Summa", "Chegirma", "Yetkazish", "Jami", "To'lov", "Manzil", "Izoh"])
    for o in rows:
        u = o.user
        items = "; ".join(f"{i.product_name} {i.qty:g} {i.unit}" for i in o.items)
        w.writerow([
            o.id, (o.created_at if o.created_at.tzinfo else o.created_at.replace(tzinfo=timezone.utc)).astimezone(TZ).strftime("%d.%m.%Y %H:%M"), ORDER_STATUSES.get(o.status, o.status),
            u.full_name, u.phone, u.company_name or "", items, o.subtotal, o.discount, o.delivery_fee or 0, o.total,
            PAYMENT_METHODS.get(o.payment_method, o.payment_method),
            "Olib ketish" if o.delivery_type == "pickup" else (o.address or ""), o.comment or "",
        ])
    return StreamingResponse(
        iter([buf.getvalue()]), media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=buyurtmalar.csv"},
    )


async def _load_order(session: AsyncSession, order_id: int) -> Order:
    order = await session.scalar(
        select(Order).where(Order.id == order_id).options(selectinload(Order.items), selectinload(Order.user))
    )
    if not order:
        raise HTTPException(404, "Buyurtma topilmadi")
    return order


@router.get("/orders/{order_id}")
async def get_order(order_id: int, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    return order_dict(await _load_order(session, order_id), with_user=True)


class StatusIn(BaseModel):
    status: str


@router.post("/orders/{order_id}/status")
async def set_status(
    order_id: int, data: StatusIn, background: BackgroundTasks,
    _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session),
):
    if data.status not in ORDER_STATUSES:
        raise HTTPException(400, "Holat noto'g'ri")
    order = await _load_order(session, order_id)
    if order.status != data.status:
        order.status = data.status
        await session.commit()
        background.add_task(notify.status_changed, order.id)
    return order_dict(order, with_user=True)


class OrderPatch(BaseModel):
    delivery_fee: int | None = Field(default=None, ge=0, le=100_000_000)
    admin_note: str | None = Field(default=None, max_length=2000)


@router.patch("/orders/{order_id}")
async def patch_order(order_id: int, data: OrderPatch, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    order = await _load_order(session, order_id)
    if data.delivery_fee is not None:
        order.delivery_fee = data.delivery_fee
        order.total = order.subtotal - order.discount + data.delivery_fee
    if data.admin_note is not None:
        order.admin_note = data.admin_note.strip() or None
    await session.commit()
    return order_dict(order, with_user=True)


# ---------- Mahsulotlar ----------

class ProductIn(BaseModel):
    category_id: int
    name: str = Field(min_length=2, max_length=128)
    description: str = Field(default="", max_length=3000)
    image_url: str | None = Field(default=None, max_length=512)
    unit: str = "kg"
    price: int = Field(ge=0, le=1_000_000_000)
    min_qty: float = Field(default=1, ge=0)
    thickness_options: list[str] = Field(default_factory=list)
    width_options: list[str] = Field(default_factory=list)
    color_options: list[str] = Field(default_factory=list)
    code_options: list[str] = Field(default_factory=list)
    variant_prices: dict[str, int] = Field(default_factory=dict)
    wholesale_qty: float | None = Field(default=None, ge=0)
    wholesale_discount: int = Field(default=0, ge=0, le=90)
    is_popular: bool = False
    is_active: bool = True
    sort: int = 0


def _apply_product(p: Product, data: ProductIn):
    if data.unit not in UNITS:
        raise HTTPException(400, "O'lchov birligi noto'g'ri")
    for field, value in data.model_dump().items():
        if field.endswith("_options"):
            value = [x.strip()[:40] for x in value if x and x.strip()][:20]
        if field == "image_url":
            value = (value or "").strip() or None
        if field == "variant_prices":
            value = {str(k)[:60]: int(v) for k, v in (value or {}).items() if v and int(v) > 0 and "|" in str(k)}
        setattr(p, field, value)


@router.get("/products")
async def list_products(_: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    cats = (await session.scalars(select(Category).order_by(Category.sort, Category.id))).all()
    prods = (await session.scalars(select(Product).order_by(Product.sort, Product.id))).all()
    return {
        "categories": [{"id": c.id, "name": c.name, "icon": c.icon, "sort": c.sort} for c in cats],
        "products": [product_dict(p) for p in prods],
    }


@router.post("/products")
async def create_product(data: ProductIn, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    if not await session.get(Category, data.category_id):
        raise HTTPException(400, "Kategoriya topilmadi")
    p = Product()
    _apply_product(p, data)
    session.add(p)
    await session.commit()
    return product_dict(p)


@router.put("/products/{product_id}")
async def update_product(product_id: int, data: ProductIn, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    p = await session.get(Product, product_id)
    if not p:
        raise HTTPException(404, "Mahsulot topilmadi")
    if not await session.get(Category, data.category_id):
        raise HTTPException(400, "Kategoriya topilmadi")
    _apply_product(p, data)
    await session.commit()
    return product_dict(p)


@router.delete("/products/{product_id}")
async def delete_product(product_id: int, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    p = await session.get(Product, product_id)
    if not p:
        raise HTTPException(404, "Mahsulot topilmadi")
    used = await session.scalar(select(func.count(OrderItem.id)).where(OrderItem.product_id == product_id))
    if used:
        p.is_active = False  # buyurtmalar tarixi saqlansin
        await session.commit()
        return {"ok": True, "hidden": True}
    await session.delete(p)
    await session.commit()
    return {"ok": True, "deleted": True}


class UploadIn(BaseModel):
    data: str = Field(max_length=4_000_000)  # data:image/jpeg;base64,...


@router.post("/upload")
async def upload_image(data: UploadIn, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    try:
        header, b64 = data.data.split(",", 1)
        mime = header.split(";")[0].removeprefix("data:")
        raw = base64.b64decode(b64, validate=True)
    except Exception:  # noqa: BLE001
        raise HTTPException(400, "Rasm formati noto'g'ri")
    if mime not in ("image/jpeg", "image/png", "image/webp") or len(raw) > 2_500_000:
        raise HTTPException(400, "Faqat JPG/PNG/WEBP, 2.5 MB gacha")
    img = Image(mime=mime, data=raw)
    session.add(img)
    await session.commit()
    return {"url": f"/img/{img.id}"}


# ---------- Kategoriyalar ----------

class CategoryIn(BaseModel):
    name: str = Field(min_length=2, max_length=64)
    icon: str = Field(default="📦", max_length=8)
    sort: int = 0


@router.post("/categories")
async def create_category(data: CategoryIn, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    c = Category(name=data.name.strip(), icon=data.icon.strip() or "📦", sort=data.sort)
    session.add(c)
    await session.commit()
    return {"id": c.id, "name": c.name, "icon": c.icon, "sort": c.sort}


@router.put("/categories/{cat_id}")
async def update_category(cat_id: int, data: CategoryIn, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    c = await session.get(Category, cat_id)
    if not c:
        raise HTTPException(404, "Kategoriya topilmadi")
    c.name, c.icon, c.sort = data.name.strip(), data.icon.strip() or "📦", data.sort
    await session.commit()
    return {"id": c.id, "name": c.name, "icon": c.icon, "sort": c.sort}


@router.delete("/categories/{cat_id}")
async def delete_category(cat_id: int, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    c = await session.get(Category, cat_id)
    if not c:
        raise HTTPException(404, "Kategoriya topilmadi")
    if await session.scalar(select(func.count(Product.id)).where(Product.category_id == cat_id)):
        raise HTTPException(400, "Kategoriyada mahsulotlar bor. Avval ularni boshqa kategoriyaga o'tkazing.")
    await session.delete(c)
    await session.commit()
    return {"ok": True}


# ---------- Mijozlar ----------

@router.get("/customers")
async def list_customers(
    q: str | None = None, page: int = 1, limit: int = 30, status: str | None = None,
    _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session),
):
    limit = max(1, min(limit, 200))
    page = max(1, page)
    agg = (
        select(Order.user_id, func.count(Order.id).label("cnt"), func.coalesce(func.sum(Order.total), 0).label("spent"),
               func.max(Order.created_at).label("last"))
        .where(Order.status != "cancelled").group_by(Order.user_id).subquery()
    )
    base = select(User, agg.c.cnt, agg.c.spent, agg.c.last).outerjoin(agg, agg.c.user_id == User.id).where(User.is_registered.is_(True))
    if status == "pending":
        base = base.where(User.is_approved.is_(False), User.is_blocked.is_(False))
    if q:
        base = base.where(or_(User.full_name.ilike(f"%{q}%"), User.phone.ilike(f"%{q}%"), User.company_name.ilike(f"%{q}%")))
    total = await session.scalar(select(func.count()).select_from(base.subquery())) or 0
    rows = (await session.execute(base.order_by(User.id.desc()).offset((page - 1) * limit).limit(limit))).all()
    pending = await session.scalar(
        select(func.count(User.id)).where(User.is_registered.is_(True), User.is_approved.is_(False), User.is_blocked.is_(False))
    ) or 0
    return {
        "pending": pending,
        "items": [
            {**user_dict(u), "orders": cnt or 0, "spent": int(spent or 0), "last_order": iso(last)}
            for u, cnt, spent, last in rows
        ],
        "total": total, "page": page, "limit": limit,
    }


class CustomerPatch(BaseModel):
    is_blocked: bool | None = None
    is_approved: bool | None = None


@router.patch("/customers/{user_id}")
async def patch_customer(
    user_id: int, data: CustomerPatch, background: BackgroundTasks,
    _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session),
):
    u = await session.get(User, user_id)
    if not u:
        raise HTTPException(404, "Mijoz topilmadi")
    verdict = None
    if data.is_approved is not None and data.is_approved != u.is_approved:
        u.is_approved = data.is_approved
        verdict = data.is_approved
        if data.is_approved:
            u.is_blocked = False
    if data.is_blocked is not None:
        u.is_blocked = data.is_blocked
    await session.commit()
    if verdict is not None:
        background.add_task(notify.user_verdict, u.id, verdict)
    return user_dict(u)


# ---------- Xabar yuborish ----------

class BroadcastIn(BaseModel):
    text: str = Field(min_length=1, max_length=3500)
    with_button: bool = True


@router.post("/broadcast")
async def broadcast(data: BroadcastIn, background: BackgroundTasks, _: dict = Depends(get_admin), session: AsyncSession = Depends(get_session)):
    ids = (await session.scalars(select(User.tg_id).where(User.is_registered.is_(True), User.is_blocked.is_(False)))).all()
    background.add_task(notify.broadcast, list(ids), data.text, data.with_button)
    return {"queued": len(ids)}


# ---------- Sozlamalar va adminlar ----------

@router.get("/settings")
async def get_settings(_: dict = Depends(get_admin)):
    return {"settings": store.all_settings(), "admins": store.admins_list(), "payments": PAYMENT_METHODS}


@router.put("/settings")
async def put_settings(data: dict[str, str | None], _: dict = Depends(get_admin)):
    await store.update(data)
    return {"settings": store.all_settings()}


@router.delete("/admins/{tg_id}")
async def delete_admin(tg_id: int, _: dict = Depends(get_admin)):
    await store.remove_admin(tg_id)
    return {"admins": store.admins_list()}

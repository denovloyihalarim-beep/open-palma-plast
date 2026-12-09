"""Buyurtma yaratish — Mini App (API) va bot uchun umumiy mantiq."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from . import store
from .models import PAYMENT_METHODS, Order, OrderItem, Product, User
from .serializers import calc_line, unit_price

OPTION_FIELDS = [
    ("Kod", "code_options"),
    ("Qalinlik", "thickness_options"),
    ("Eni", "width_options"),
    ("Rang", "color_options"),
]


class OrderError(Exception):
    """Mijozga ko'rsatiladigan xato."""


def enabled_payments() -> list[str]:
    return [p for p in store.get("payments").split(",") if p in PAYMENT_METHODS] or ["cash"]


async def place_order(
    session: AsyncSession,
    user: User,
    items: list[dict],
    delivery_type: str = "delivery",
    address: str | None = None,
    lat: float | None = None,
    lon: float | None = None,
    payment_method: str = "cash",
    comment: str | None = None,
) -> Order:
    if store.get("shop_open") != "1":
        raise OrderError(store.get("closed_text") or "Hozircha buyurtma qabul qilinmayapti")
    if not items:
        raise OrderError("Savat bo'sh")
    if delivery_type not in ("delivery", "pickup"):
        raise OrderError("Yetkazib berish turi noto'g'ri")
    if payment_method not in enabled_payments():
        raise OrderError("To'lov turi noto'g'ri")
    if delivery_type == "delivery" and not (address or "").strip() and lat is None:
        raise OrderError("Manzilni kiriting yoki lokatsiya yuboring")

    ids = {int(i["product_id"]) for i in items}
    products = {
        p.id: p
        for p in (await session.scalars(select(Product).where(Product.id.in_(ids), Product.is_active.is_(True)))).all()
    }
    order = Order(
        user_id=user.id,
        delivery_type=delivery_type,
        address=(address or "").strip()[:255] or None,
        lat=lat,
        lon=lon,
        payment_method=payment_method,
        comment=(comment or "").strip()[:1000] or None,
    )
    subtotal = discount_total = 0
    for item in items:
        p = products.get(int(item["product_id"]))
        if not p:
            raise OrderError("Mahsulot topilmadi yoki sotuvda yo'q")
        qty = float(item["qty"])
        if qty <= 0 or qty > 1_000_000:
            raise OrderError("Miqdor noto'g'ri")
        if p.unit in ("rulon", "dona") and qty != int(qty):
            raise OrderError(f"«{p.name}» {p.unit} sonida, butun son bilan buyurtma qilinadi")
        if qty < (p.min_qty or 0):
            raise OrderError(f"«{p.name}» uchun minimal miqdor: {p.min_qty:g} {p.unit}")
        allowed = {label: getattr(p, field) or [] for label, field in OPTION_FIELDS}
        options = {k: v for k, v in (item.get("options") or {}).items() if k in allowed and v in allowed[k]}
        gross, disc, total = calc_line(p, qty, options)
        subtotal += gross
        discount_total += disc
        order.items.append(
            OrderItem(
                product_id=p.id, product_name=p.name, unit=p.unit, options=options, qty=qty,
                unit_price=unit_price(p, options), discount=disc, total=total,
            )
        )
    order.subtotal = subtotal
    order.discount = discount_total
    order.total = subtotal - discount_total
    min_sum = store.get_int("min_order_sum")
    if min_sum and order.total and order.total < min_sum:
        raise OrderError(f"Minimal buyurtma summasi: {min_sum:,} so'm".replace(",", " "))

    if delivery_type == "delivery" and order.address and not user.address:
        user.address = order.address
    session.add(order)
    await session.commit()
    await session.refresh(order, ["items", "user"])
    return order

"""Telegram orqali xabarnomalar: adminga yangi buyurtma, mijozga holat o'zgarishi."""
import logging
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import select
from sqlalchemy.orm import selectinload

import asyncio

from . import store
from .config import BRAND, WEBAPP_URL
from .db import Session
from .models import ORDER_STATUSES, PAYMENT_METHODS, STATUS_FLOW, Order

log = logging.getLogger(__name__)


def money(x: int | float) -> str:
    return f"{int(round(x)):,}".replace(",", " ") + " so'm"


def qty(x: float) -> str:
    return f"{x:g}"


def get_bot():
    from .bot import bot

    return bot


async def load_order(order_id: int) -> Order | None:
    async with Session() as s:
        return await s.scalar(
            select(Order).where(Order.id == order_id).options(selectinload(Order.items), selectinload(Order.user))
        )


def order_text(o: Order, for_admin: bool) -> str:
    lines = [f"<b>🧾 Buyurtma #{o.id}</b>", f"Holat: <b>{ORDER_STATUSES.get(o.status, o.status)}</b>", ""]
    if for_admin and o.user:
        u = o.user
        lines.append(f"👤 {escape(u.full_name or '-')}")
        if u.client_type == "company" and u.company_name:
            lines.append(f"🏢 {escape(u.company_name)}" + (f" (INN: {escape(u.inn)})" if u.inn else ""))
        lines.append(f"📞 {escape(u.phone or '-')}" + (f"  @{escape(u.username)}" if u.username else ""))
        lines.append("")
    for i, it in enumerate(o.items, 1):
        opts = ", ".join(f"{escape(v)}" for v in (it.options or {}).values())
        lines.append(f"{i}. <b>{escape(it.product_name)}</b>" + (f" ({opts})" if opts else ""))
        line = f"   {qty(it.qty)} {it.unit} × {money(it.unit_price)} = {money(it.total + it.discount)}"
        if it.discount:
            line += f"  <i>(−{money(it.discount)})</i>"
        lines.append(line)
    lines.append("")
    if o.discount:
        lines.append(f"Chegirma: −{money(o.discount)}")
    if o.delivery_fee:
        lines.append(f"Yetkazib berish: {money(o.delivery_fee)}")
    lines.append(f"💰 <b>Jami: {money(o.total)}</b>")
    lines.append(f"💳 To'lov: {PAYMENT_METHODS.get(o.payment_method, o.payment_method)}")
    if o.delivery_type == "pickup":
        lines.append("🏭 Olib ketish (sexdan)")
    else:
        lines.append(f"🚚 Yetkazish: {escape(o.address or 'lokatsiya bo‘yicha')}")
    if o.comment:
        lines.append(f"💬 {escape(o.comment)}")
    if for_admin and o.admin_note:
        lines.append(f"📝 <i>{escape(o.admin_note)}</i>")
    return "\n".join(lines)


def admin_keyboard(o: Order) -> InlineKeyboardMarkup | None:
    if o.status in ("done", "cancelled"):
        return None
    rows = []
    idx = STATUS_FLOW.index(o.status) if o.status in STATUS_FLOW else 0
    nxt = STATUS_FLOW[idx + 1 :]
    if o.delivery_type == "pickup":
        nxt = [s for s in nxt if s != "delivering"]
    for st in nxt[:2]:
        rows.append([InlineKeyboardButton(text=f"➡️ {ORDER_STATUSES[st]}", callback_data=f"st:{o.id}:{st}")])
    rows.append([InlineKeyboardButton(text=ORDER_STATUSES["cancelled"], callback_data=f"st:{o.id}:cancelled")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_targets() -> list[int]:
    chat = store.orders_chat_id()
    return [chat] if chat else sorted(store.admin_ids())


async def new_order(order_id: int):
    bot = get_bot()
    o = await load_order(order_id)
    if not bot or not o:
        return
    text = "🔔 <b>YANGI BUYURTMA</b>\n\n" + order_text(o, for_admin=True)
    for chat_id in admin_targets():
        try:
            await bot.send_message(chat_id, text, reply_markup=admin_keyboard(o))
            if o.lat is not None and o.lon is not None:
                await bot.send_location(chat_id, o.lat, o.lon)
        except Exception as e:  # noqa: BLE001
            log.warning("Adminga yuborilmadi %s: %s", chat_id, e)
    try:
        await bot.send_message(
            o.user.tg_id,
            "✅ Buyurtmangiz qabul qilindi! Tez orada operatorimiz siz bilan bog'lanadi.\n\n" + order_text(o, False),
        )
    except Exception as e:  # noqa: BLE001
        log.warning("Mijozga yuborilmadi: %s", e)


STATUS_MESSAGES = {
    "production": "🔵 Buyurtmangiz #{id} ishlab chiqarishga topshirildi.",
    "ready": "🟢 Buyurtmangiz #{id} tayyor!",
    "delivering": "🚚 Buyurtmangiz #{id} yo'lga chiqdi.",
    "done": "✅ Buyurtma #{id} yetkazildi. Open Palma Plast'ni tanlaganingiz uchun rahmat!",
    "cancelled": "❌ Buyurtma #{id} bekor qilindi. Savollar bo'lsa, biz bilan bog'laning.",
}


async def status_changed(order_id: int):
    bot = get_bot()
    o = await load_order(order_id)
    if not bot or not o:
        return
    msg = STATUS_MESSAGES.get(o.status)
    if o.status == "ready" and o.delivery_type == "pickup":
        msg = "🟢 Buyurtmangiz #{id} tayyor! Sexdan olib ketishingiz mumkin."
    if msg:
        try:
            await bot.send_message(o.user.tg_id, msg.format(id=o.id))
        except Exception as e:  # noqa: BLE001
            log.warning("Mijozga holat yuborilmadi: %s", e)


async def order_cancelled_by_client(order_id: int):
    bot = get_bot()
    o = await load_order(order_id)
    if not bot or not o:
        return
    for chat_id in admin_targets():
        try:
            await bot.send_message(chat_id, f"⚠️ Mijoz buyurtma <b>#{o.id}</b> ni bekor qildi.")
        except Exception as e:  # noqa: BLE001
            log.warning("Adminga yuborilmadi: %s", e)


async def broadcast(tg_ids: list[int], text: str, with_button: bool = True):
    bot = get_bot()
    if not bot:
        return
    kb = None
    if with_button and WEBAPP_URL.startswith("https://"):
        from aiogram.types import WebAppInfo

        kb = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="🛍 Do'konni ochish", web_app=WebAppInfo(url=WEBAPP_URL))]]
        )
    ok = 0
    for tg_id in tg_ids:
        try:
            await bot.send_message(tg_id, f"📢 <b>{BRAND}</b>\n\n{escape(text)}", reply_markup=kb)
            ok += 1
        except Exception:  # noqa: BLE001  (botni bloklagan bo'lishi mumkin)
            pass
        await asyncio.sleep(0.05)
    for chat_id in sorted(store.admin_ids()):
        try:
            await bot.send_message(chat_id, f"✅ Xabar yuborildi: {ok} / {len(tg_ids)}")
        except Exception:  # noqa: BLE001
            pass

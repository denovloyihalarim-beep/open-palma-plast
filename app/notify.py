"""Telegram xabarnomalar: guruhga buyurtmalar, yangi mijozlar, eslatmalar, kunlik hisobot."""
import asyncio
import logging
from datetime import datetime, timedelta, timezone
from html import escape

from aiogram.exceptions import TelegramMigrateToChat, TelegramRetryAfter
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from . import store
from .config import BRAND, WEBAPP_OPEN_URL, WEBAPP_URL
from .db import Session
from .models import ORDER_STATUSES, STATUS_FLOW, Order, User

log = logging.getLogger(__name__)
TZ = timezone(timedelta(hours=5))
ACTIVE = ["new", "production", "ready", "delivering"]


def money(x: int | float) -> str:
    return f"{int(round(x or 0)):,}".replace(",", " ") + " so'm"


def qty(x: float) -> str:
    return f"{x:g}"


def local(dt: datetime | None) -> datetime | None:
    if not dt:
        return None
    return (dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)).astimezone(TZ)


def get_bot():
    from .bot import bot

    return bot


async def send(chat_id: int, text: str, **kw):
    """Xavfsiz yuborish: guruh supergroupga aylansa yangi ID ni avtomatik saqlaydi."""
    bot = get_bot()
    if not bot:
        return None
    try:
        return await bot.send_message(chat_id, text, **kw)
    except TelegramMigrateToChat as e:
        if store.orders_chat_id() == chat_id:
            await store.update({"orders_chat_id": str(e.migrate_to_chat_id)})
            log.info("Guruh ID yangilandi: %s -> %s", chat_id, e.migrate_to_chat_id)
        return await bot.send_message(e.migrate_to_chat_id, text, **kw)
    except TelegramRetryAfter as e:
        await asyncio.sleep(e.retry_after)
        return await bot.send_message(chat_id, text, **kw)


async def to_staff(text: str, **kw):
    for chat_id in admin_targets():
        try:
            msg = await send(chat_id, text, **kw)
            yield chat_id, msg
        except Exception as e:  # noqa: BLE001
            log.warning("Xodimlarga yuborilmadi %s: %s", chat_id, e)


async def load_order(order_id: int) -> Order | None:
    async with Session() as s:
        return await s.scalar(
            select(Order).where(Order.id == order_id).options(selectinload(Order.items), selectinload(Order.user))
        )


def order_text(o: Order, for_admin: bool) -> str:
    lines = [f"<b>Buyurtma №{o.id}</b>", f"Holat: <b>{ORDER_STATUSES.get(o.status, o.status)}</b>"]
    if for_admin and o.assigned_name:
        lines.append(f"Mas'ul: <b>{escape(o.assigned_name)}</b>")
    lines.append("")
    if for_admin and o.user:
        u = o.user
        lines.append(f"<b>{escape(u.full_name or '-')}</b>")
        if u.company_name:
            lines.append(f"Do'kon: {escape(u.company_name)}" + (f" · STIR {escape(u.inn)}" if u.inn else ""))
        lines.append(f"{escape(u.phone or '-')}" + (f" · @{escape(u.username)}" if u.username else ""))
        lines.append("")
    for i, it in enumerate(o.items, 1):
        fmt = {"Kod": "kod {}", "Qalinlik": "qalinlik {}"}
        order_keys = ["Eni", "Qalinlik", "Kod"]
        o_ = it.options or {}
        opts = " · ".join(escape(fmt.get(k, "{}").format(o_[k])) for k in order_keys if o_.get(k))
        lines.append(f"{i}. <b>{escape(it.product_name)}</b>" + (f" · {opts}" if opts else ""))
        if it.unit_price:
            line = f"   {qty(it.qty)} {it.unit} × {money(it.unit_price)} = {money(it.total + it.discount)}"
        else:
            line = f"   {qty(it.qty)} {it.unit}"
        if it.discount:
            line += f"  <i>(−{money(it.discount)})</i>"
        lines.append(line)
    lines.append("")
    if o.discount:
        lines.append(f"Chegirma: −{money(o.discount)}")
    if o.delivery_fee:
        lines.append(f"Yetkazib berish: {money(o.delivery_fee)}")
    if any(not it.unit_price for it in o.items):
        lines.append(f"Jami: <b>{money(o.total)}</b> (qolgani kelishiladi)" if o.total else "Narx: <b>kelishiladi</b>")
    else:
        lines.append(f"Jami: <b>{money(o.total)}</b>")
    pay = {"cash": "naqd", "click": "Click", "payme": "Payme", "transfer": "pul o'tkazma"}
    lines.append(f"To'lov: {pay.get(o.payment_method, o.payment_method)}")
    if o.delivery_type == "pickup":
        lines.append("Qabul qilish: olib ketish (sexdan)")
    else:
        lines.append(f"Yetkazib berish: {escape(o.address or 'lokatsiya bo‘yicha')}")
    if o.comment:
        lines.append(f"Izoh: {escape(o.comment)}")
    if for_admin and o.admin_note:
        lines.append(f"Ichki izoh: <i>{escape(o.admin_note)}</i>")
    return "\n".join(lines)


def admin_keyboard(o: Order) -> InlineKeyboardMarkup | None:
    if o.status in ("done", "cancelled"):
        return None
    rows = []
    if not o.assigned_tg_id:
        rows.append([InlineKeyboardButton(text="✋ Qabul qildim", callback_data=f"take:{o.id}")])
    idx = STATUS_FLOW.index(o.status) if o.status in STATUS_FLOW else 0
    nxt = STATUS_FLOW[idx + 1:]
    if o.delivery_type == "pickup":
        nxt = [s for s in nxt if s != "delivering"]
    btns = [InlineKeyboardButton(text=f"→ {ORDER_STATUSES[st].split(' ', 1)[-1]}", callback_data=f"st:{o.id}:{st}") for st in nxt[:2]]
    if btns:
        rows.append(btns)
    rows.append([InlineKeyboardButton(text="Bekor qilish", callback_data=f"st:{o.id}:cancelled")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_targets() -> list[int]:
    chat = store.orders_chat_id()
    return [chat] if chat else sorted(store.admin_ids())


# ---------- Hodisalar ----------

async def new_order(order_id: int, notify_client: bool = True):
    o = await load_order(order_id)
    if not get_bot() or not o:
        return
    async with Session() as s:
        n = await s.scalar(select(func.count(Order.id)).where(Order.user_id == o.user_id, Order.status != "cancelled")) or 0
    tag = "birinchi buyurtma" if n <= 1 else f"{n}-buyurtma"
    text = f"🔔 <b>Yangi buyurtma</b> · {tag} · {local(o.created_at):%H:%M}\n\n" + order_text(o, for_admin=True)
    async for chat_id, _ in to_staff(text, reply_markup=admin_keyboard(o)):
        if o.lat is not None and o.lon is not None:
            try:
                await get_bot().send_location(chat_id, o.lat, o.lon)
            except Exception:  # noqa: BLE001
                pass
    if not notify_client:
        return
    try:
        await send(o.user.tg_id, "✓ Buyurtmangiz qabul qilindi. Menejerimiz tez orada siz bilan bog'lanadi.\n\n" + order_text(o, False))
    except Exception as e:  # noqa: BLE001
        log.warning("Mijozga yuborilmadi: %s", e)


async def new_user(user: User):
    if store.get("notify_new_users") != "1":
        return
    async with Session() as s:
        total = await s.scalar(select(func.count(User.id)).where(User.is_registered.is_(True))) or 0
    pending = not user.is_approved
    kind = "do'kon egasi" if user.client_type == "shop" else "oddiy mijoz"
    lines = [f"👤 <b>Yangi mijoz</b> · {kind}" + (" · tasdiqlash kutilmoqda" if pending else ""), ""]
    lines.append(f"<b>{escape(user.full_name or '-')}</b>")
    lines.append(f"{escape(user.phone or '-')}" + (f" · @{escape(user.username)}" if user.username else ""))
    if user.company_name:
        lines.append(f"Do'kon: {escape(user.company_name)}")
    if user.address:
        lines.append(f"Manzil: {escape(user.address)}")
    lines.append(f"\n<i>Jami mijozlar: {total}</i>")
    kb = None
    if pending:
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✓ Tasdiqlash", callback_data=f"ua:{user.id}"),
            InlineKeyboardButton(text="✕ Rad etish", callback_data=f"ur:{user.id}"),
        ]])
    async for _ in to_staff("\n".join(lines), reply_markup=kb):
        pass


async def user_verdict(user_id: int, approved: bool):
    """Mijozga tasdiqlash natijasini yuboradi."""
    if not get_bot():
        return
    async with Session() as s:
        user = await s.get(User, user_id)
    if not user:
        return
    from .shop import main_menu  # aylanma importdan qochish

    try:
        if approved:
            await send(
                user.tg_id,
                "✓ <b>Hisobingiz tasdiqlandi</b>\n\nEndi buyurtma berishingiz mumkin. Mahsulotlarni ko'rish uchun "
                "«Mahsulotlar» tugmasini bosing.",
                reply_markup=main_menu(),
            )
        else:
            await send(
                user.tg_id,
                "Afsuski, arizangiz tasdiqlanmadi.\n"
                f"Savollar bo'lsa: {escape(store.get('support_phone'))}",
            )
    except Exception as e:  # noqa: BLE001
        log.warning("Tasdiqlash xabari yuborilmadi: %s", e)


STATUS_MESSAGES = {
    "production": "Buyurtma №{id} ishlab chiqarishga topshirildi.",
    "ready": "Buyurtma №{id} tayyor. Yetkazib berish vaqtini tasdiqlash uchun siz bilan bog'lanamiz.",
    "delivering": "Buyurtma №{id} yo'lga chiqdi.",
    "done": "Buyurtma №{id} yetkazildi. Palma Plast 777 ni tanlaganingiz uchun rahmat.",
    "cancelled": "Buyurtma №{id} bekor qilindi. Savollar bo'lsa, biz bilan bog'laning.",
}


async def status_changed(order_id: int):
    o = await load_order(order_id)
    if not get_bot() or not o:
        return
    msg = STATUS_MESSAGES.get(o.status)
    if o.status == "ready" and o.delivery_type == "pickup":
        msg = "Buyurtma №{id} tayyor. Sexdan olib ketishingiz mumkin."
        if store.get("pickup_address"):
            msg += "\nManzil: " + escape(store.get("pickup_address"))
    if msg:
        try:
            await send(o.user.tg_id, msg.format(id=o.id))
        except Exception as e:  # noqa: BLE001
            log.warning("Mijozga holat yuborilmadi: %s", e)


async def order_cancelled_by_client(order_id: int):
    o = await load_order(order_id)
    if not get_bot() or not o:
        return
    async for _ in to_staff(f"⚠️ Mijoz <b>{escape(o.user.full_name or '')}</b> buyurtma <b>№{o.id}</b> ni bekor qildi."):
        pass


async def broadcast(tg_ids: list[int], text: str, with_button: bool = True):
    if not get_bot():
        return
    kb = None
    if with_button and WEBAPP_URL.startswith("https://"):
        from aiogram.types import WebAppInfo

        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Katalogni ochish", web_app=WebAppInfo(url=WEBAPP_OPEN_URL))]])
    ok = 0
    for tg_id in tg_ids:
        try:
            await send(tg_id, f"<b>{BRAND}</b>\n\n{escape(text)}", reply_markup=kb)
            ok += 1
        except Exception:  # noqa: BLE001
            pass
        await asyncio.sleep(0.05)
    async for _ in to_staff(f"📢 Xabar yuborildi: <b>{ok}</b> / {len(tg_ids)} mijozga"):
        pass


# ---------- Rejalashtirilgan vazifalar ----------

async def check_reminders():
    minutes = store.get_int("remind_minutes", 10)
    if minutes <= 0 or not get_bot():
        return
    border = datetime.now(timezone.utc) - timedelta(minutes=minutes)
    async with Session() as s:
        orders = (
            await s.scalars(
                select(Order).where(
                    Order.status == "new", Order.assigned_tg_id.is_(None), Order.reminded.is_(False), Order.created_at <= border
                ).options(selectinload(Order.items), selectinload(Order.user)).limit(20)
            )
        ).all()
        for o in orders:
            o.reminded = True
        await s.commit()
    for o in orders:
        text = (
            f"⏰ <b>Buyurtma №{o.id}</b> {minutes} daqiqadan beri qabul qilinmagan.\n"
            f"{escape(o.user.full_name or '')} · {escape(o.user.phone or '')}"
        )
        async for _ in to_staff(text, reply_markup=admin_keyboard(o)):
            pass


async def daily_report(force: bool = False) -> str:
    now = datetime.now(TZ)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    async with Session() as s:
        orders = (
            await s.scalars(
                select(Order).where(Order.created_at >= start.astimezone(timezone.utc)).options(selectinload(Order.items))
            )
        ).all()
        waiting = (await s.execute(select(Order.status, func.count(Order.id)).where(Order.status.in_(ACTIVE)).group_by(Order.status))).all()
        new_users = await s.scalar(
            select(func.count(User.id)).where(User.is_registered.is_(True), User.created_at >= start.astimezone(timezone.utc))
        ) or 0
    ok = [o for o in orders if o.status != "cancelled"]
    total = sum(o.total for o in ok)
    top: dict[str, list] = {}
    for o in ok:
        for it in o.items:
            t = top.setdefault(it.product_name, [0, it.unit, 0])
            t[0] += it.qty
            t[2] += it.total
    lines = [f"📊 <b>Kunlik hisobot — {now:%d.%m.%Y}</b>", ""]
    lines.append(f"🧾 Buyurtmalar: <b>{len(ok)}</b>" + (f" (bekor: {len(orders) - len(ok)})" if len(orders) != len(ok) else ""))
    lines.append(f"💰 Savdo: <b>{money(total)}</b>")
    if ok:
        lines.append(f"📈 O'rtacha chek: {money(total / len(ok))}")
    lines.append(f"👥 Yangi mijozlar: <b>{new_users}</b>")
    if top:
        lines.append("\n<b>Top mahsulotlar:</b>")
        for name, (q, unit, sm) in sorted(top.items(), key=lambda x: -x[1][2])[:3]:
            lines.append(f"• {escape(name)} — {qty(q)} {unit} ({money(sm)})")
    w = dict(waiting)
    if w:
        lines.append("\n<b>Jarayonda:</b>")
        for st in ACTIVE:
            if w.get(st):
                lines.append(f"{ORDER_STATUSES[st]}: {w[st]}")
    text = "\n".join(lines)
    async for _ in to_staff(text):
        pass
    return text


async def scheduler():
    """Har daqiqada: eslatmalar va kunlik hisobot vaqtini tekshiradi."""
    await asyncio.sleep(15)
    while True:
        try:
            await check_reminders()
            rt = store.get("report_time").strip()
            now = datetime.now(TZ)
            if rt and ":" in rt and store.get("last_report_date") != now.date().isoformat():
                h, m = (int(x) for x in rt.split(":", 1))
                if (now.hour, now.minute) >= (h, m):
                    await store.update({"last_report_date": now.date().isoformat()})
                    await daily_report()
        except Exception as e:  # noqa: BLE001
            log.exception("Scheduler xatosi: %s", e)
        await asyncio.sleep(60)

"""Bot ichidagi do'kon: mahsulotlar tugmalarda, buyurtma bosqichma-bosqich tugmalar bilan."""
import logging
from html import escape as _escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    WebAppInfo,
)
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from . import notify, store
from .config import WEBAPP_OPEN_URL, WEBAPP_URL
from .db import Session
from .models import ORDER_STATUSES, PAYMENT_METHODS, Category, Order, Product, User
from .orders import OPTION_FIELDS, OrderError, enabled_payments, place_order
from .serializers import calc_line, has_variant_prices, min_price, unit_price

log = logging.getLogger(__name__)


def escape(v) -> str:
    return _escape(str(v), quote=False)

router = Router()
private = F.chat.type == "private"
money, fq = notify.money, notify.qty

BTN_PRODUCTS = "📦 Mahsulotlar"
BTN_CART = "🛒 Savat"
BTN_ORDERS = "📋 Buyurtmalarim"
BTN_CONTACT = "📞 Aloqa"
BTN_CANCEL = "Bekor qilish"
STEP_PROMPT = {"Eni": "Razmerni tanlang", "Rang": "Rangni tanlang", "Qalinlik": "Qalinlikni tanlang", "Kod": "Kodni tanlang"}
STEP_ORDER = ["Eni", "Qalinlik", "Kod", "Rang"]  # avval razmer, keyin qalinlik


class Shop(StatesGroup):
    qty = State()
    address = State()
    comment = State()


# ---------- Klaviaturalar ----------

def main_menu() -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=BTN_PRODUCTS), KeyboardButton(text=BTN_CART)],
        [KeyboardButton(text=BTN_ORDERS), KeyboardButton(text=BTN_CONTACT)],
    ]
    if WEBAPP_URL.startswith("https://"):
        rows.append([KeyboardButton(text="🌐 Onlayn katalog", web_app=WebAppInfo(url=WEBAPP_OPEN_URL))])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, is_persistent=True)


def ikb(rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows]
    )


def chunk(items, n):
    return [items[i:i + n] for i in range(0, len(items), n)]


# ---------- Yordamchilar ----------

async def registered_user(tg_id: int) -> User | None:
    async with Session() as s:
        return await s.scalar(select(User).where(User.tg_id == tg_id))


async def ensure_user(target: Message | CallbackQuery) -> User | None:
    user = await registered_user(target.from_user.id)
    msg = target.message if isinstance(target, CallbackQuery) else target
    if not user or not user.is_registered:
        if isinstance(target, CallbackQuery):
            await target.answer()
        await msg.answer("Avval ro'yxatdan o'ting: /start")
        return None
    if user.is_blocked:
        if isinstance(target, CallbackQuery):
            await target.answer()
        await msg.answer("Kirish cheklangan. Administrator bilan bog'laning.")
        return None
    if not user.is_approved:
        if isinstance(target, CallbackQuery):
            await target.answer()
        await msg.answer(
            "<b>Hisobingiz tasdiqlanmoqda</b>\nMenejerimiz do'koningiz ma'lumotlarini tekshiryapti. "
            "Tasdiqlangach, shu yerda xabar beramiz."
        )
        return None
    return user


async def get_cart(state: FSMContext) -> list[dict]:
    return list((await state.get_data()).get("cart") or [])


async def set_cart(state: FSMContext, cart: list[dict]):
    await state.update_data(cart=cart)


ORDER = STEP_ORDER


def ordered(options: dict) -> dict:
    """Variantlarni bir xil tartibda saqlash: Kod, Qalinlik, Eni, Rang."""
    return {k: options[k] for k in ORDER if options.get(k)}


def opt_text(options: dict, skip_color: bool = False) -> str:
    fmt = {"Kod": "kod {}", "Qalinlik": "qalinlik {}"}
    return " · ".join(
        fmt.get(k, "{}").format(v)
        for k, v in ordered(options or {}).items()
        if not (skip_color and k == "Rang")
    )


def price_text(p: Product, options: dict | None = None) -> str:
    """Variant tanlangan bo'lsa — aniq narx, aks holda «... dan»."""
    if options is not None and has_variant_prices(p):
        steps_done = all(options.get(label) for label, _ in option_steps(p))
        if steps_done:
            up = unit_price(p, options)
            return f"<b>{money(up)}</b> / {p.unit}" if up else "operator bilan kelishiladi"
    if has_variant_prices(p):
        mp = min_price(p)
        return f"{money(mp)} dan / {p.unit} (razmer va qalinlikka qarab)"
    return f"<b>{money(p.price)}</b> / {p.unit}" if p.price else "operator bilan kelishiladi"


def option_steps(p: Product) -> list[tuple[str, list[str]]]:
    """Faqat bir nechta qiymati bor variantlar tanlanadi, bittasi avtomatik qo'yiladi."""
    fields = dict((label, f) for label, f in OPTION_FIELDS)
    return [
        (label, list(getattr(p, fields[label]) or []))
        for label in STEP_ORDER
        if len(getattr(p, fields[label]) or []) > 1
    ]


def fixed_options(p: Product) -> dict:
    return {label: getattr(p, f)[0] for label, f in OPTION_FIELDS if len(getattr(p, f) or []) == 1}


def qty_presets(p: Product) -> list[float]:
    base = [10, 25, 50, 100, 200, 500] if p.unit == "kg" else [1, 2, 5, 10, 20, 50]
    mn = p.min_qty or 0
    vals = sorted({v for v in base if v >= mn} | ({mn} if mn > 1 and mn not in base else set()))
    return vals[:6]


async def edit(call: CallbackQuery, text: str, kb: InlineKeyboardMarkup | None):
    try:
        if call.message.photo:
            await call.message.edit_caption(caption=text, reply_markup=kb)
        else:
            await call.message.edit_text(text, reply_markup=kb)
    except Exception as e:  # noqa: BLE001
        if "not modified" in str(e):
            return
        # eski xabarni tahrirlab bo'lmasa — yangisini yuboramiz
        await call.message.answer(text, reply_markup=kb)


async def drop(call: CallbackQuery):
    try:
        await call.message.delete()
    except Exception:  # noqa: BLE001
        pass


def abs_url(url: str | None) -> str | None:
    if not url:
        return None
    if url.startswith("http"):
        return url
    return f"{WEBAPP_URL}{url}" if WEBAPP_URL.startswith("https://") else None


# ---------- Katalog ----------

async def categories_view(state: FSMContext):
    async with Session() as s:
        cats = (await s.scalars(select(Category).order_by(Category.sort, Category.id))).all()
        active = set((await s.scalars(select(Product.category_id).where(Product.is_active.is_(True)))).all())
    cats = [c for c in cats if c.id in active]
    cart = await get_cart(state)
    rows = [[(f"{c.icon}  {c.name}", f"c:{c.id}")] for c in cats]
    if cart:
        rows.append([(f"🛒 Savat · {len(cart)}", "cart")])
    text = "<b>Mahsulotlar</b>\nPolietilen plyonka turini tanlang."
    if store.get("shop_open") != "1":
        text += f"\n\n<i>{escape(store.get('closed_text'))}</i>"
    return text, ikb(rows)


async def show_categories(message: Message, state: FSMContext):
    text, kb = await categories_view(state)
    await message.answer(text, reply_markup=kb)


async def send_home(message: Message, state: FSMContext, user: User):
    """/start dan keyin: asosiy menyu + mahsulot tugmalari."""
    first = (user.full_name or "").split()[0] if user.full_name else ""
    await message.answer(
        f"Assalomu alaykum{', ' + escape(first) if first else ''}.\n"
        "<b>Palma Plast 777</b> — polietilen plyonka ishlab chiqaruvchisi.",
        reply_markup=main_menu(),
    )
    await show_categories(message, state)


@router.message(private, F.text == BTN_PRODUCTS)
@router.message(private, Command("mahsulotlar"))
async def on_products(message: Message, state: FSMContext):
    if not await ensure_user(message):
        return
    await state.set_state(None)
    await show_categories(message, state)


@router.callback_query(F.data == "cats")
async def cb_cats(call: CallbackQuery, state: FSMContext):
    text, kb = await categories_view(state)
    if call.message.photo:
        await drop(call)
        await call.message.answer(text, reply_markup=kb)
    else:
        await edit(call, text, kb)
    await call.answer()


@router.callback_query(F.data.startswith("c:"))
async def cb_category(call: CallbackQuery, state: FSMContext):
    if not await ensure_user(call):
        return
    cat_id = int(call.data[2:])
    async with Session() as s:
        cat = await s.get(Category, cat_id)
        prods = (
            await s.scalars(
                select(Product).where(Product.category_id == cat_id, Product.is_active.is_(True))
                .order_by(Product.sort, Product.id)
            )
        ).all()
    if not cat or not prods:
        await call.answer("Bu bo'limda hozircha mahsulot yo'q", show_alert=True)
        return
    if len(prods) == 1:  # bitta mahsulot — to'g'ridan-to'g'ri razmer tanlashga
        p = prods[0]
        await call.answer()
        await next_step(call, state, p, {"pid": p.id, "opts": fixed_options(p), "step": 0}, first=True)
        return
    rows = [[(f"{p.name}" + ("" if not min_price(p) else f" · {money(min_price(p))} dan"), f"p:{p.id}")] for p in prods]
    rows.append([("← Orqaga", "cats")])
    text = f"<b>{escape(cat.name)}</b>\nMahsulotni tanlang."
    if call.message.photo:
        await drop(call)
        await call.message.answer(text, reply_markup=ikb(rows))
    else:
        await edit(call, text, ikb(rows))
    await call.answer()


# ---------- Mahsulot va variantlar ----------

def product_caption(p: Product, chosen: dict, prompt: str) -> str:
    lines = [f"<b>{escape(p.name)}</b>", f"Narx: {price_text(p, chosen)}"]
    lines.append(f"Sotuv birligi: {p.unit}")
    if p.min_qty and p.min_qty > 1:
        lines.append(f"Minimal buyurtma: {fq(p.min_qty)} {p.unit}")
    if p.wholesale_qty and p.wholesale_discount:
        lines.append(f"Ulgurji: {fq(p.wholesale_qty)} {p.unit} dan −{p.wholesale_discount}%")
    desc = (p.description or "").strip()
    if desc:
        lines += ["", escape(desc[:600])]
    picked = opt_text(chosen, skip_color=True)
    if picked:
        lines += ["", f"Tanlandi: <b>{escape(picked)}</b>"]
    lines += ["", prompt]
    return "\n".join(lines)[:1024]


async def next_step(call: CallbackQuery, state: FSMContext, p: Product, pending: dict, first: bool = False):
    steps = option_steps(p)
    step = pending["step"]
    if step < len(steps):
        label, values = steps[step]
        rows = chunk([(v, f"o:{i}") for i, v in enumerate(values)], 4 if len(values) > 4 else 3)
        rows.append([("← Orqaga", f"p:{p.id}" if step > 0 else "cats")])
        text = product_caption(p, pending["opts"], f"<b>{STEP_PROMPT.get(label, label + 'ni tanlang')}</b>")
    else:
        rows = chunk([(f"{fq(v)} {p.unit}", f"q:{fq(v)}") for v in qty_presets(p)], 3)
        rows.append([("Boshqa miqdor", "qx")])
        rows.append([("← Orqaga", "cats" if not option_steps(p) else f"p:{p.id}")])
        text = product_caption(p, pending["opts"], "<b>Miqdorni tanlang</b>")
    kb = ikb(rows)
    await state.update_data(pending=pending)
    if first:
        await drop(call)
        photo = abs_url(p.image_url)
        if photo:
            try:
                await call.message.answer_photo(photo, caption=text, reply_markup=kb)
                return
            except Exception as e:  # noqa: BLE001
                log.warning("Rasm yuborilmadi (%s): %s", photo, e)
        await call.message.answer(text, reply_markup=kb)
    else:
        await edit(call, text, kb)


@router.callback_query(F.data.startswith("p:"))
async def cb_product(call: CallbackQuery, state: FSMContext):
    async with Session() as s:
        p = await s.get(Product, int(call.data[2:]))
    if not p or not p.is_active:
        await call.answer("Mahsulot sotuvda yo'q", show_alert=True)
        return
    await call.answer()
    await next_step(call, state, p, {"pid": p.id, "opts": fixed_options(p), "step": 0}, first=not call.message.photo)


async def load_pending(call: CallbackQuery, state: FSMContext) -> tuple[Product, dict] | tuple[None, None]:
    pending = (await state.get_data()).get("pending")
    p = None
    if pending:
        async with Session() as s:
            p = await s.get(Product, pending["pid"])
    if not pending or not p or not p.is_active:
        await call.answer("Mahsulotni qaytadan tanlang", show_alert=True)
        return None, None
    return p, pending


@router.callback_query(F.data.startswith("o:"))
async def cb_option(call: CallbackQuery, state: FSMContext):
    p, pending = await load_pending(call, state)
    if not p:
        return
    steps = option_steps(p)
    if pending["step"] >= len(steps):
        await call.answer()
        return
    label, values = steps[pending["step"]]
    idx = int(call.data[2:])
    if idx >= len(values):
        await call.answer()
        return
    pending["opts"][label] = values[idx]
    pending["step"] += 1
    await call.answer(values[idx])
    await next_step(call, state, p, pending)


async def add_to_cart(state: FSMContext, p: Product, opts: dict, q: float) -> list[dict]:
    opts = ordered(opts)
    cart = await get_cart(state)
    for it in cart:
        if it["product_id"] == p.id and it["options"] == opts:
            it["qty"] = round(it["qty"] + q, 2)
            break
    else:
        cart.append({"product_id": p.id, "qty": q, "options": opts})
    await set_cart(state, cart)
    await state.update_data(pending=None)
    return cart


def added_text(p: Product, opts: dict, q: float, cart: list) -> tuple[str, InlineKeyboardMarkup]:
    _, _, total = calc_line(p, q, opts)
    details = " · ".join(x for x in [opt_text(opts, skip_color=True), f"{fq(q)} {p.unit}"] if x)
    line = f"✓ <b>Savatga qo'shildi</b>\n\n{escape(p.name)}\n{escape(details)}"
    if total:
        line += f"\nNarx: {money(unit_price(p, opts))} / {p.unit} · Summa: <b>{money(total)}</b>"
    kb = ikb([
        [(f"Buyurtma berish · {len(cart)}", "cart")],
        [("Yana mahsulot qo'shish", "cats")],
    ])
    return line, kb


@router.callback_query(F.data.startswith("q:"))
async def cb_qty(call: CallbackQuery, state: FSMContext):
    p, pending = await load_pending(call, state)
    if not p:
        return
    if pending["step"] < len(option_steps(p)):
        await call.answer("Avval variantni tanlang", show_alert=True)
        return
    q = float(call.data[2:])
    cart = await add_to_cart(state, p, pending["opts"], q)
    text, kb = added_text(p, pending["opts"], q, cart)
    await edit(call, text, kb)
    await call.answer("Savatga qo'shildi")


@router.callback_query(F.data == "qx")
async def cb_qty_custom(call: CallbackQuery, state: FSMContext):
    p, pending = await load_pending(call, state)
    if not p:
        return
    await state.set_state(Shop.qty)
    await call.answer()
    hint = f" (kamida {fq(p.min_qty)})" if p.min_qty else ""
    if p.unit == "rulon":
        await call.message.answer(f"Nechta rulon kerak? Sonini kiriting{hint}.\nMasalan: 12")
    else:
        unit = "kilogramm" if p.unit == "kg" else p.unit
        await call.message.answer(f"Miqdorni {unit}da kiriting{hint}.\nMasalan: 350")


@router.message(Shop.qty, F.text)
async def on_qty_text(message: Message, state: FSMContext):
    pending = (await state.get_data()).get("pending")
    if not pending:
        await state.set_state(None)
        await show_categories(message, state)
        return
    async with Session() as s:
        p = await s.get(Product, pending["pid"])
    try:
        q = round(float(message.text.replace(",", ".").replace(" ", "").lower().removesuffix(p.unit)), 2)
    except ValueError:
        await message.answer("Iltimos, faqat raqam kiriting. Masalan: 350")
        return
    if q <= 0 or q > 1_000_000:
        await message.answer("Miqdor noto'g'ri. Qaytadan kiriting.")
        return
    if p.unit in ("rulon", "dona") and q != int(q):
        await message.answer(f"{p.unit.capitalize()} soni butun bo'lishi kerak. Masalan: 12")
        return
    if p.min_qty and q < p.min_qty:
        await message.answer(f"Minimal miqdor — {fq(p.min_qty)} {p.unit}. Qaytadan kiriting.")
        return
    await state.set_state(None)
    cart = await add_to_cart(state, p, pending["opts"], q)
    text, kb = added_text(p, pending["opts"], q, cart)
    await message.answer(text, reply_markup=kb)


# ---------- Savat ----------

async def cart_view(state: FSMContext) -> tuple[str, InlineKeyboardMarkup]:
    cart = await get_cart(state)
    if not cart:
        return "<b>Savat</b>\nSavatingiz hozircha bo'sh.", ikb([[("Mahsulotlarni ko'rish", "cats")]])
    async with Session() as s:
        prods = {p.id: p for p in (await s.scalars(select(Product).where(Product.id.in_({i["product_id"] for i in cart})))).all()}
    lines = ["<b>Savat</b>", ""]
    total = 0
    neg = False
    rows = []
    valid = []
    for it in cart:
        p = prods.get(it["product_id"])
        if not p or not p.is_active:
            continue
        valid.append(it)
        n = len(valid)
        _, _, t = calc_line(p, it["qty"], it["options"])
        total += t
        neg = neg or not t
        details = " · ".join(x for x in [opt_text(it["options"], skip_color=True), f"{fq(it['qty'])} {p.unit}"] if x)
        lines.append(f"{n}. <b>{escape(p.name)}</b>")
        lines.append(f"     {escape(details)}" + (f" · {money(t)}" if t else ""))
        rows.append([(f"✕  {n}. {p.name[:22]} · {opt_text(it['options'], skip_color=True)}", f"rm:{n - 1}")])
    if len(valid) != len(cart):
        await set_cart(state, valid)
    lines.append("")
    if total:
        lines.append(f"Jami: <b>{money(total)}</b>" + (" (qolgan narxlar operator bilan kelishiladi)" if neg else ""))
    else:
        lines.append("<i>Narx operator tomonidan tasdiqlanadi.</i>")
    rows.append([("Buyurtma berish", "co")])
    rows.append([("Mahsulot qo'shish", "cats"), ("Tozalash", "clr")])
    return "\n".join(lines), ikb(rows)


@router.message(private, F.text == BTN_CART)
async def on_cart(message: Message, state: FSMContext):
    if not await ensure_user(message):
        return
    await state.set_state(None)
    text, kb = await cart_view(state)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "cart")
async def cb_cart(call: CallbackQuery, state: FSMContext):
    text, kb = await cart_view(state)
    if call.message.photo:
        await call.message.answer(text, reply_markup=kb)
    else:
        await edit(call, text, kb)
    await call.answer()


@router.callback_query(F.data.startswith("rm:"))
async def cb_remove(call: CallbackQuery, state: FSMContext):
    cart = await get_cart(state)
    i = int(call.data[3:])
    if 0 <= i < len(cart):
        cart.pop(i)
        await set_cart(state, cart)
    text, kb = await cart_view(state)
    await edit(call, text, kb)
    await call.answer("O'chirildi")


@router.callback_query(F.data == "clr")
async def cb_clear(call: CallbackQuery, state: FSMContext):
    await set_cart(state, [])
    text, kb = await cart_view(state)
    await edit(call, text, kb)
    await call.answer("Savat tozalandi")


# ---------- Rasmiylashtirish ----------

@router.callback_query(F.data == "co")
async def cb_checkout(call: CallbackQuery, state: FSMContext):
    if not await ensure_user(call):
        return
    if not await get_cart(state):
        await call.answer("Savat bo'sh", show_alert=True)
        return
    if store.get("shop_open") != "1":
        await call.answer(store.get("closed_text") or "Do'kon vaqtincha yopiq", show_alert=True)
        return
    await state.update_data(co={})
    await call.answer()
    await call.message.answer(
        "<b>Qabul qilish usuli</b>\nBuyurtmani qanday olasiz?",
        reply_markup=ikb([[("Yetkazib berish", "dt:delivery"), ("Olib ketish (sexdan)", "dt:pickup")]]),
    )


@router.callback_query(F.data.startswith("dt:"))
async def cb_delivery_type(call: CallbackQuery, state: FSMContext):
    dt = call.data[3:]
    data = await state.get_data()
    co = data.get("co") or {}
    co["delivery_type"] = dt
    await state.update_data(co=co)
    await call.answer()
    if dt == "pickup":
        addr = store.get("pickup_address")
        await edit(call, "Qabul qilish: <b>olib ketish</b>" + (f"\n{escape(addr)}" if addr else ""), None)
        await ask_payment(call.message, state)
        return
    await edit(call, "Qabul qilish: <b>yetkazib berish</b>", None)
    user = await registered_user(call.from_user.id)
    rows = [[KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)]]
    if user and user.address:
        rows.append([KeyboardButton(text=f"🏠 {user.address[:60]}")])
    rows.append([KeyboardButton(text=BTN_CANCEL)])
    await state.set_state(Shop.address)
    await call.message.answer(
        "<b>Yetkazib berish manzili</b>\nManzilni kiriting yoki lokatsiyani yuboring.\n<i>Masalan: Denov tumani, Navbahor ko'chasi 12</i>",
        reply_markup=ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=True),
    )


@router.message(Shop.address, F.text == BTN_CANCEL)
@router.message(Shop.comment, F.text == BTN_CANCEL)
async def on_checkout_cancel(message: Message, state: FSMContext):
    await state.set_state(None)
    await state.update_data(co=None)
    await message.answer("Rasmiylashtirish bekor qilindi. Savatdagi mahsulotlar saqlanib qoldi.", reply_markup=main_menu())


@router.message(Shop.address, F.location)
async def on_location(message: Message, state: FSMContext):
    co = (await state.get_data()).get("co") or {}
    co.update(lat=message.location.latitude, lon=message.location.longitude, address=co.get("address") or "Lokatsiya bo'yicha")
    await state.update_data(co=co)
    await state.set_state(None)
    await message.answer("Lokatsiya qabul qilindi.", reply_markup=main_menu())
    await ask_payment(message, state)


@router.message(Shop.address, F.text)
async def on_address(message: Message, state: FSMContext):
    text = message.text.strip()
    if text.startswith("🏠 "):
        user = await registered_user(message.from_user.id)
        text = (user.address if user else "") or text[2:].strip()
    if len(text) < 5 or text.startswith("/"):
        await message.answer("Manzilni to'liqroq kiriting (tuman, ko'cha, uy) yoki lokatsiyani yuboring.")
        return
    co = (await state.get_data()).get("co") or {}
    co["address"] = text[:255]
    await state.update_data(co=co)
    await state.set_state(None)
    await message.answer("Manzil qabul qilindi.", reply_markup=main_menu())
    await ask_payment(message, state)


async def ask_payment(message: Message, state: FSMContext):
    pays = enabled_payments()
    labels = {"cash": "Naqd", "click": "Click", "payme": "Payme", "transfer": "Pul o'tkazma"}
    rows = chunk([(labels.get(p, PAYMENT_METHODS[p]), f"pay:{p}") for p in pays], 2)
    await message.answer("<b>To'lov usuli</b>\nQulay usulni tanlang.", reply_markup=ikb(rows))


@router.callback_query(F.data.startswith("pay:"))
async def cb_payment(call: CallbackQuery, state: FSMContext):
    m = call.data[4:]
    if m not in enabled_payments():
        await call.answer("Bu to'lov usuli o'chirilgan", show_alert=True)
        return
    co = (await state.get_data()).get("co") or {}
    co["payment_method"] = m
    await state.update_data(co=co)
    await edit(call, f"To'lov: <b>{PAYMENT_METHODS[m]}</b>", None)
    await call.answer()
    await state.set_state(Shop.comment)
    await call.message.answer(
        "<b>Izoh</b> (ixtiyoriy)\nQo'shimcha ma'lumot bo'lsa, yozib qoldiring.\n<i>Masalan: yetkazib berish vaqti, mo'ljal</i>",
        reply_markup=ikb([[("Izohsiz davom etish", "cmt:skip")]]),
    )


@router.callback_query(F.data == "cmt:skip")
async def cb_skip_comment(call: CallbackQuery, state: FSMContext):
    await state.set_state(None)
    await edit(call, "Izoh: —", None)
    await call.answer()
    await show_confirm(call.message, state, call.from_user.id)


@router.message(Shop.comment, F.text)
async def on_comment(message: Message, state: FSMContext):
    co = (await state.get_data()).get("co") or {}
    co["comment"] = message.text.strip()[:1000]
    await state.update_data(co=co)
    await state.set_state(None)
    await show_confirm(message, state, message.from_user.id)


async def show_confirm(message: Message, state: FSMContext, tg_id: int):
    data = await state.get_data()
    co = data.get("co") or {}
    cart_text, _ = await cart_view(state)
    body = cart_text.replace("<b>Savat</b>", "<b>Buyurtmani tasdiqlang</b>", 1)
    pay_labels = {"cash": "naqd", "click": "Click", "payme": "Payme", "transfer": "pul o'tkazma"}
    lines = [body, ""]
    if co.get("delivery_type") == "pickup":
        lines.append("Qabul qilish: olib ketish (sexdan)")
    else:
        lines.append(f"Yetkazib berish: {escape(co.get('address') or '')}")
    lines.append(f"To'lov: {pay_labels.get(co.get('payment_method'), '-')}")
    if co.get("comment"):
        lines.append(f"Izoh: {escape(co['comment'])}")
    await message.answer(
        "\n".join(lines)[:4000],
        reply_markup=ikb([[("✓ Tasdiqlash", "conf:yes")], [("O'zgartirish", "cart"), ("Bekor qilish", "conf:no")]]),
    )


@router.callback_query(F.data.startswith("conf:"))
async def cb_confirm(call: CallbackQuery, state: FSMContext):
    if call.data == "conf:no":
        await state.update_data(co=None)
        await edit(call, "Buyurtma bekor qilindi. Savatdagi mahsulotlar saqlanib qoldi.", ikb([[("Savatni ochish", "cart")]]))
        await call.answer()
        return
    user = await ensure_user(call)
    if not user:
        return
    data = await state.get_data()
    co, cart = data.get("co") or {}, data.get("cart") or []
    if not cart or not co.get("delivery_type") or not co.get("payment_method"):
        await call.answer("Ma'lumotlar to'liq emas, qaytadan boshlang", show_alert=True)
        return
    try:
        async with Session() as s:
            user = await s.get(User, user.id)
            order = await place_order(
                s, user, cart, co["delivery_type"], co.get("address"), co.get("lat"), co.get("lon"),
                co["payment_method"], co.get("comment"),
            )
    except OrderError as e:
        await call.answer(str(e), show_alert=True)
        return
    await state.update_data(cart=[], co=None, pending=None)
    try:
        await call.message.edit_reply_markup(reply_markup=None)
    except Exception:  # noqa: BLE001
        pass
    await call.answer("Buyurtma qabul qilindi")
    await call.message.answer(
        f"✓ <b>Buyurtma №{order.id} qabul qilindi</b>\n\n"
        "Menejerimiz tez orada siz bilan bog'lanib, "
        + ("narx va yetkazib berish vaqtini tasdiqlaydi." if any(not i.unit_price for i in order.items)
           else "yetkazib berish vaqtini tasdiqlaydi.")
        + "\nBuyurtma holati o'zgarganda shu yerda xabar beramiz.",
        reply_markup=main_menu(),
    )
    try:
        await notify.new_order(order.id, notify_client=False)
    except Exception as e:  # noqa: BLE001
        log.warning("Guruhga yuborilmadi: %s", e)


# ---------- Buyurtmalar va aloqa ----------

@router.message(private, F.text == BTN_ORDERS)
async def on_orders(message: Message, state: FSMContext):
    user = await ensure_user(message)
    if not user:
        return
    await state.set_state(None)
    async with Session() as s:
        orders = (
            await s.scalars(
                select(Order).where(Order.user_id == user.id).options(selectinload(Order.items))
                .order_by(Order.id.desc()).limit(5)
            )
        ).all()
    if not orders:
        await message.answer("<b>Buyurtmalarim</b>\nSizda hali buyurtmalar yo'q.", reply_markup=ikb([[("Mahsulotlarni ko'rish", "cats")]]))
        return
    lines = ["<b>Buyurtmalarim</b>", ""]
    for o in orders:
        status = ORDER_STATUSES.get(o.status, o.status).split(" ", 1)[-1]
        lines.append(f"<b>№{o.id}</b> · {notify.local(o.created_at):%d.%m.%Y} · {status}")
        for it in o.items:
            details = " · ".join(x for x in [opt_text(it.options, skip_color=True), f"{fq(it.qty)} {it.unit}"] if x)
            lines.append(f"     {escape(it.product_name)} · {escape(details)}")
        lines.append(f"     Summa: {money(o.total) if o.total else 'operator bilan kelishiladi'}")
        lines.append("")
    await message.answer("\n".join(lines))


@router.message(private, F.text == BTN_CONTACT)
async def on_contact(message: Message, state: FSMContext):
    await state.set_state(None)
    lines = ["<b>Aloqa</b>", "", f"Telefon: {escape(store.get('support_phone'))}"]
    if store.get("support_username"):
        lines.append(f"Telegram: @{escape(store.get('support_username').lstrip('@'))}")
    if store.get("working_hours"):
        lines.append(f"Ish vaqti: {escape(store.get('working_hours'))}")
    if store.get("pickup_address"):
        lines.append(f"Manzil: {escape(store.get('pickup_address'))}")
    await message.answer("\n".join(lines))

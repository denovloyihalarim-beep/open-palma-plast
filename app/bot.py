"""Telegram bot: ro'yxatdan o'tish, Mini App'ni ochish, admin boshqaruvi."""
import logging
import re
from datetime import datetime, timezone
from html import escape

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BotCommand,
    BotCommandScopeAllPrivateChats,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    MenuButtonWebApp,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    WebAppInfo,
)
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from . import notify, store
from .auth import check_password
from .config import BOT_TOKEN, BRAND, WEBAPP_URL
from .db import Session
from .models import ORDER_STATUSES, Order, User

log = logging.getLogger(__name__)

bot: Bot | None = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML)) if BOT_TOKEN else None
dp = Dispatcher()
router = Router()
dp.include_router(router)

private = F.chat.type == "private"


class Reg(StatesGroup):
    phone = State()
    name = State()
    client_type = State()
    company = State()
    inn = State()


# ---------- Klaviaturalar ----------

def shop_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🛍 Do'konni ochish", web_app=WebAppInfo(url=WEBAPP_URL))]]
    )


def admin_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛍 Mini App (admin bo'limi)", web_app=WebAppInfo(url=WEBAPP_URL))],
            [InlineKeyboardButton(text="🖥 Web admin panel", url=f"{WEBAPP_URL}/admin")],
        ]
    )


phone_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)]],
    resize_keyboard=True,
    one_time_keyboard=True,
)

type_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="👤 Jismoniy shaxs", callback_data="type:person")],
        [InlineKeyboardButton(text="🏢 Tadbirkor / Kompaniya", callback_data="type:company")],
    ]
)

skip_kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⏭ O'tkazib yuborish", callback_data="inn:skip")]])


async def get_or_create_user(tg) -> User:
    async with Session() as s:
        user = await s.scalar(select(User).where(User.tg_id == tg.id))
        if not user:
            user = User(tg_id=tg.id, username=tg.username)
            s.add(user)
        else:
            user.username = tg.username
        await s.commit()
        return user


async def finish_registration(target: Message, state: FSMContext, user_tg_id: int):
    data = await state.get_data()
    async with Session() as s:
        user = await s.scalar(select(User).where(User.tg_id == user_tg_id))
        user.phone = data.get("phone")
        user.full_name = data.get("full_name")
        user.client_type = data.get("client_type", "person")
        user.company_name = data.get("company_name")
        user.inn = data.get("inn")
        user.is_registered = True
        await s.commit()
    await state.clear()
    await target.answer(
        "🎉 <b>Ro'yxatdan o'tdingiz!</b>\n\nEndi katalogni ko'rib, buyurtma berishingiz mumkin. Pastdagi tugmani bosing 👇",
        reply_markup=shop_kb(),
    )
    try:
        await notify.new_user(user)
    except Exception as e:  # noqa: BLE001
        log.warning("Yangi mijoz xabari yuborilmadi: %s", e)


# ---------- /start va ro'yxatdan o'tish ----------

@router.message(CommandStart(), private)
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = await get_or_create_user(message.from_user)
    if user.is_registered:
        await message.answer(
            f"👋 Xush kelibsiz, <b>{escape(user.full_name or '')}</b>!\n\n<b>{BRAND}</b> katalogini ochish uchun tugmani bosing 👇",
            reply_markup=shop_kb(),
        )
        return
    await message.answer(
        f"👋 <b>{BRAND}</b>ga xush kelibsiz!\n\n{escape(store.get('welcome_text'))}\n"
        "Buyurtma berish uchun qisqa ro'yxatdan o'ting (1 daqiqa)."
    )
    await message.answer("1️⃣ Telefon raqamingizni yuboring:", reply_markup=phone_kb)
    await state.set_state(Reg.phone)


@router.message(Reg.phone, F.contact)
async def reg_phone(message: Message, state: FSMContext):
    if message.contact.user_id != message.from_user.id:
        await message.answer("Iltimos, <b>o'zingizning</b> raqamingizni tugma orqali yuboring.", reply_markup=phone_kb)
        return
    phone = message.contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    await state.update_data(phone=phone)
    await message.answer("2️⃣ Ism va familiyangizni yozing:", reply_markup=ReplyKeyboardRemove())
    await state.set_state(Reg.name)


@router.message(Reg.phone)
async def reg_phone_invalid(message: Message):
    await message.answer("Pastdagi <b>📱 Raqamni yuborish</b> tugmasini bosing.", reply_markup=phone_kb)


@router.message(Reg.name, F.text)
async def reg_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 128 or name.startswith("/"):
        await message.answer("Ismni to'g'ri kiriting (masalan: Aziz Karimov).")
        return
    await state.update_data(full_name=name)
    await message.answer("3️⃣ Siz kimsiz?", reply_markup=type_kb)
    await state.set_state(Reg.client_type)


@router.callback_query(Reg.client_type, F.data.startswith("type:"))
async def reg_type(call: CallbackQuery, state: FSMContext):
    ctype = call.data.split(":")[1]
    await state.update_data(client_type=ctype)
    await call.message.edit_reply_markup(reply_markup=None)
    await call.answer()
    if ctype == "company":
        await call.message.answer("🏢 Kompaniya (firma) nomini yozing:")
        await state.set_state(Reg.company)
    else:
        await finish_registration(call.message, state, call.from_user.id)


@router.message(Reg.company, F.text)
async def reg_company(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 128:
        await message.answer("Kompaniya nomini to'g'ri kiriting.")
        return
    await state.update_data(company_name=name)
    await message.answer("🔢 INN (STIR) raqamini yozing:", reply_markup=skip_kb)
    await state.set_state(Reg.inn)


@router.callback_query(Reg.inn, F.data == "inn:skip")
async def reg_inn_skip(call: CallbackQuery, state: FSMContext):
    await call.message.edit_reply_markup(reply_markup=None)
    await call.answer()
    await finish_registration(call.message, state, call.from_user.id)


@router.message(Reg.inn, F.text)
async def reg_inn(message: Message, state: FSMContext):
    inn = re.sub(r"\D", "", message.text)
    if len(inn) not in (9, 14):
        await message.answer("INN 9 xonali bo'lishi kerak. Qayta kiriting yoki o'tkazib yuboring.", reply_markup=skip_kb)
        return
    await state.update_data(inn=inn)
    await finish_registration(message, state, message.from_user.id)


# ---------- Mijoz buyruqlari ----------

@router.message(Command("buyurtmalar"), private)
async def cmd_orders(message: Message):
    async with Session() as s:
        user = await s.scalar(select(User).where(User.tg_id == message.from_user.id))
        if not user or not user.is_registered:
            await message.answer("Avval ro'yxatdan o'ting: /start")
            return
        orders = (await s.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.id.desc()).limit(5))).all()
    if not orders:
        await message.answer("Sizda hali buyurtmalar yo'q.", reply_markup=shop_kb())
        return
    text = "<b>📋 Oxirgi buyurtmalaringiz:</b>\n\n" + "\n".join(
        f"#{o.id} — {ORDER_STATUSES.get(o.status)} — {notify.money(o.total)}" for o in orders
    )
    await message.answer(text, reply_markup=shop_kb())


@router.message(Command("aloqa"), private)
async def cmd_contact(message: Message):
    lines = [f"📞 Telefon: <b>{escape(store.get('support_phone'))}</b>"]
    if store.get("support_username"):
        lines.append(f"💬 Telegram: @{escape(store.get('support_username').lstrip('@'))}")
    if store.get("working_hours"):
        lines.append(f"🕘 Ish vaqti: {escape(store.get('working_hours'))}")
    if store.get("pickup_address"):
        lines.append(f"🏭 {escape(store.get('pickup_address'))}")
    await message.answer("\n".join(lines))


# ---------- Admin ----------

def can_manage(call: CallbackQuery) -> bool:
    """Admin yoki buyurtmalar guruhining a'zosi (guruh — faqat xodimlar uchun)."""
    chat_id = call.message.chat.id if call.message else None
    return store.is_admin(call.from_user.id) or (chat_id is not None and chat_id == store.orders_chat_id())


async def refresh_order_message(call: CallbackQuery, order: Order, note: str):
    try:
        await call.message.edit_text(
            notify.order_text(order, for_admin=True) + f"\n\n<i>{note}</i>",
            reply_markup=notify.admin_keyboard(order),
        )
    except Exception:  # noqa: BLE001
        pass


@router.callback_query(F.data.startswith("take:"))
async def take_order(call: CallbackQuery):
    if not can_manage(call):
        await call.answer("Faqat xodimlar uchun", show_alert=True)
        return
    order_id = int(call.data.split(":")[1])
    async with Session() as s:
        order = await s.scalar(
            select(Order).where(Order.id == order_id).options(selectinload(Order.items), selectinload(Order.user))
        )
        if not order:
            await call.answer("Buyurtma topilmadi", show_alert=True)
            return
        if order.assigned_tg_id and order.assigned_tg_id != call.from_user.id:
            await call.answer(f"Bu buyurtmani {order.assigned_name} allaqachon olgan", show_alert=True)
            return
        order.assigned_tg_id = call.from_user.id
        order.assigned_name = call.from_user.full_name
        order.taken_at = datetime.now(timezone.utc)
        await s.commit()
    await refresh_order_message(call, order, f"✋ {escape(call.from_user.full_name)} oldi — {datetime.now(notify.TZ):%H:%M}")
    await call.answer("Buyurtma sizga biriktirildi ✅")


@router.callback_query(F.data.startswith("st:"))
async def admin_status(call: CallbackQuery):
    if not can_manage(call):
        await call.answer("Faqat xodimlar uchun", show_alert=True)
        return
    _, order_id, status = call.data.split(":")
    if status not in ORDER_STATUSES:
        await call.answer()
        return
    async with Session() as s:
        order = await s.scalar(
            select(Order).where(Order.id == int(order_id)).options(selectinload(Order.items), selectinload(Order.user))
        )
        if not order:
            await call.answer("Buyurtma topilmadi", show_alert=True)
            return
        changed = order.status != status
        order.status = status
        if not order.assigned_tg_id:  # holatni o'zgartirgan xodim mas'ul bo'ladi
            order.assigned_tg_id = call.from_user.id
            order.assigned_name = call.from_user.full_name
            order.taken_at = datetime.now(timezone.utc)
        await s.commit()
    if changed:
        await notify.status_changed(order.id)
    await refresh_order_message(call, order, f"✏️ {escape(call.from_user.full_name)} — {ORDER_STATUSES[status]} ({datetime.now(notify.TZ):%H:%M})")
    await call.answer(ORDER_STATUSES[status])


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    uid = message.from_user.id
    arg = message.text.partition(" ")[2].strip()
    if not store.is_admin(uid):
        if arg and check_password(arg):
            await store.add_admin(uid, message.from_user.full_name, message.from_user.username)
            try:
                await message.delete()  # parol chatda qolmasin
            except Exception:  # noqa: BLE001
                pass
            await message.answer("✅ Siz admin bo'ldingiz! Yangi buyurtmalar endi sizga keladi.", reply_markup=admin_kb())
        elif arg:
            await message.answer("❌ Parol noto'g'ri.")
        return
    async with Session() as s:
        clients = await s.scalar(select(func.count(User.id)).where(User.is_registered.is_(True)))
        active = await s.scalar(select(func.count(Order.id)).where(Order.status.in_(["new", "production", "ready", "delivering"])))
        new = await s.scalar(select(func.count(Order.id)).where(Order.status == "new"))
    await message.answer(
        "<b>🛠 Admin panel</b>\n\n"
        f"👥 Mijozlar: <b>{clients}</b>\n"
        f"🟡 Yangi buyurtmalar: <b>{new}</b>\n"
        f"📦 Faol buyurtmalar: <b>{active}</b>\n\n"
        "• Buyurtmalarni guruhga yo'naltirish: botni guruhga qo'shing va guruhda <code>/guruh</code> yozing\n"
        "• Bugungi hisobot: <code>/hisobot</code>\n"
        "• Hammaga xabar: <code>/xabar matn</code>",
        reply_markup=admin_kb() if message.chat.type == "private" else None,
    )


@router.message(Command("hisobot"))
async def cmd_report(message: Message):
    if not store.is_admin(message.from_user.id) and message.chat.id != store.orders_chat_id():
        return
    text = await notify.daily_report()
    if message.chat.id not in notify.admin_targets():
        await message.answer(text)


@router.message(Command("guruh"))
async def cmd_group(message: Message):
    if not store.is_admin(message.from_user.id):
        return
    if message.chat.type == "private":
        await store.update({"orders_chat_id": ""})
        await message.answer("✅ Buyurtmalar endi adminlarga shaxsan yuboriladi.\nGuruhga yo'naltirish uchun guruhda /guruh yozing.")
        return
    await store.update({"orders_chat_id": str(message.chat.id)})
    await message.answer(f"✅ Yangi buyurtmalar endi shu guruhga ({escape(message.chat.title or '')}) tushadi.")


@router.message(Command("xabar"), private)
async def cmd_broadcast(message: Message):
    if not store.is_admin(message.from_user.id):
        return
    text = message.text.partition(" ")[2].strip()
    if not text:
        await message.answer("Foydalanish: <code>/xabar Yangi aksiya! 100 kg dan oshsa −10%</code>")
        return
    async with Session() as s:
        ids = (await s.scalars(select(User.tg_id).where(User.is_registered.is_(True), User.is_blocked.is_(False)))).all()
    await message.answer(f"📤 Yuborilmoqda: {len(ids)} ta mijoz...")
    await notify.broadcast(list(ids), text)


@router.message(Command("id"))
async def cmd_id(message: Message):
    await message.answer(f"Sizning ID: <code>{message.from_user.id}</code>\nChat ID: <code>{message.chat.id}</code>")


@router.message(private)
async def fallback(message: Message, state: FSMContext):
    if await state.get_state():
        await message.answer("Iltimos, so'ralgan ma'lumotni kiriting.")
        return
    await message.answer("Katalogni ochish uchun tugmani bosing 👇", reply_markup=shop_kb())


# ---------- Ishga tushirish ----------

async def setup_bot():
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Bosh menyu"),
            BotCommand(command="buyurtmalar", description="Mening buyurtmalarim"),
            BotCommand(command="aloqa", description="Biz bilan bog'lanish"),
        ],
        scope=BotCommandScopeAllPrivateChats(),
    )
    if WEBAPP_URL.startswith("https://"):
        await bot.set_chat_menu_button(menu_button=MenuButtonWebApp(text="🛍 Do'kon", web_app=WebAppInfo(url=WEBAPP_URL)))
    else:
        log.warning("WEBAPP_URL https:// bilan boshlanmaydi — Mini App tugmasi ishlamaydi")


async def run_polling():
    if not bot:
        log.warning("BOT_TOKEN berilmagan — bot ishga tushmadi (faqat API ishlaydi)")
        return
    try:
        await setup_bot()
    except Exception as e:  # noqa: BLE001
        log.error("Bot sozlamalarida xato: %s", e)
    await bot.delete_webhook(drop_pending_updates=False)
    await dp.start_polling(bot, handle_signals=False)

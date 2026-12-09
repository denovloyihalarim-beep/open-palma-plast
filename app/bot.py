"""Telegram bot: ro'yxatdan o'tish, Mini App'ni ochish, admin boshqaruvi."""
import logging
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
    MenuButtonCommands,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    WebAppInfo,
)
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from . import notify, shop, store
from .auth import check_password
from .config import BOT_TOKEN, WEBAPP_OPEN_URL, WEBAPP_URL
from .db import Session
from .models import ORDER_STATUSES, Order, User

log = logging.getLogger(__name__)

bot: Bot | None = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML)) if BOT_TOKEN else None
dp = Dispatcher()
router = Router()
dp.include_router(shop.router)  # do'kon tugmalari birinchi
dp.include_router(router)

private = F.chat.type == "private"


class Reg(StatesGroup):
    phone = State()
    name = State()
    shop_name = State()
    shop_address = State()


# ---------- Klaviaturalar ----------

def shop_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🛍 Do'konni ochish", web_app=WebAppInfo(url=WEBAPP_OPEN_URL))]]
    )


def admin_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛍 Mini App (admin bo'limi)", web_app=WebAppInfo(url=WEBAPP_OPEN_URL))],
            [InlineKeyboardButton(text="🖥 Web admin panel", url=f"{WEBAPP_URL}/admin")],
        ]
    )


phone_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)]],
    resize_keyboard=True,
    one_time_keyboard=True,
)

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
    need_approval = store.get("require_approval") == "1"
    async with Session() as s:
        user = await s.scalar(select(User).where(User.tg_id == user_tg_id))
        user.phone = data.get("phone")
        user.full_name = data.get("full_name")
        user.client_type = "shop"
        user.company_name = data.get("shop_name")
        user.address = data.get("shop_address")
        user.is_registered = True
        user.is_approved = not need_approval
        await s.commit()
    await state.clear()
    if need_approval:
        await target.answer(
            "✓ <b>Ariza qabul qilindi</b>\n\n"
            "Menejerimiz do'koningiz ma'lumotlarini tekshirib, tez orada tasdiqlaydi. "
            "Tasdiqlangach, shu yerda xabar beramiz va buyurtma berishingiz mumkin bo'ladi.",
            reply_markup=ReplyKeyboardRemove(),
        )
    else:
        await target.answer(
            "✓ <b>Ro'yxatdan o'tish yakunlandi</b>\nEndi mahsulotni tanlab, shu yerda buyurtma berishingiz mumkin.",
            reply_markup=shop.main_menu(),
        )
        await shop.show_categories(target, state)
    try:
        await notify.new_user(user)
    except Exception as e:  # noqa: BLE001
        log.warning("Yangi mijoz xabari yuborilmadi: %s", e)


# ---------- /start va ro'yxatdan o'tish ----------

PENDING_TEXT = (
    "<b>Hisobingiz tasdiqlanmoqda</b>\n\n"
    "Menejerimiz do'koningiz ma'lumotlarini tekshiryapti. Tasdiqlangach, shu yerda xabar beramiz."
)


@router.message(CommandStart(), private)
async def cmd_start(message: Message, state: FSMContext):
    user = await get_or_create_user(message.from_user)
    if user.is_registered:
        await state.set_state(None)  # savat saqlanib qoladi
        if user.is_blocked:
            await message.answer("Kirish cheklangan. Administrator bilan bog'laning.")
            return
        if not user.is_approved:
            await message.answer(PENDING_TEXT, reply_markup=ReplyKeyboardRemove())
            return
        await shop.send_home(message, state, user)
        return
    await state.clear()
    await message.answer(
        "<b>Palma Plast 777</b>\nPolietilen plyonka ishlab chiqaruvchisi\n\n"
        "Bot do'kon egalari uchun ulgurji buyurtma qabul qiladi. Mahsulotlar rulonda sotiladi.\n"
        "Ro'yxatdan o'tish bir daqiqa vaqt oladi."
    )
    await message.answer("<b>1/4</b> · Telefon raqamingizni yuboring.", reply_markup=phone_kb)
    await state.set_state(Reg.phone)


@router.message(Reg.phone, F.contact)
async def reg_phone(message: Message, state: FSMContext):
    if message.contact.user_id != message.from_user.id:
        await message.answer("Iltimos, o'zingizning raqamingizni tugma orqali yuboring.", reply_markup=phone_kb)
        return
    phone = message.contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    await state.update_data(phone=phone)
    await message.answer("<b>2/4</b> · Ism va familiyangizni kiriting.", reply_markup=ReplyKeyboardRemove())
    await state.set_state(Reg.name)


@router.message(Reg.phone)
async def reg_phone_invalid(message: Message):
    await message.answer("Pastdagi «Telefon raqamni yuborish» tugmasini bosing.", reply_markup=phone_kb)


@router.message(Reg.name, F.text)
async def reg_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 128 or name.startswith("/"):
        await message.answer("Ism va familiyani to'liq kiriting. Masalan: Aziz Karimov")
        return
    await state.update_data(full_name=name)
    await message.answer(
        "<b>3/4</b> · Do'koningiz nomini kiriting.\n<i>Masalan: «Baraka» xo'jalik mollari</i>"
    )
    await state.set_state(Reg.shop_name)


@router.message(Reg.shop_name, F.text)
async def reg_shop_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 128 or name.startswith("/"):
        await message.answer("Do'kon nomini to'liq kiriting.")
        return
    await state.update_data(shop_name=name)
    await message.answer(
        "<b>4/4</b> · Do'kon manzilini kiriting yoki lokatsiyani yuboring.\n"
        "<i>Masalan: Denov, Dehqon bozori, 12-do'kon</i>",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)]],
            resize_keyboard=True, one_time_keyboard=True,
        ),
    )
    await state.set_state(Reg.shop_address)


@router.message(Reg.shop_address, F.location)
async def reg_shop_location(message: Message, state: FSMContext):
    loc = message.location
    await state.update_data(shop_address=f"Lokatsiya: https://maps.google.com/?q={loc.latitude:.6f},{loc.longitude:.6f}")
    await finish_registration(message, state, message.from_user.id)


@router.message(Reg.shop_address, F.text)
async def reg_shop_address(message: Message, state: FSMContext):
    addr = message.text.strip()
    if len(addr) < 5 or addr.startswith("/"):
        await message.answer("Manzilni to'liqroq kiriting: shahar yoki tuman, bozor yoki ko'cha.")
        return
    await state.update_data(shop_address=addr[:255])
    await finish_registration(message, state, message.from_user.id)


# ---------- Mijoz buyruqlari ----------

@router.message(Command("buyurtmalar"), private)
async def cmd_orders(message: Message, state: FSMContext):
    await shop.on_orders(message, state)


@router.message(Command("aloqa"), private)
async def cmd_contact(message: Message, state: FSMContext):
    await shop.on_contact(message, state)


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
    await call.answer("Buyurtma sizga biriktirildi")


@router.callback_query(F.data.startswith("ua:") | F.data.startswith("ur:"))
async def approve_user(call: CallbackQuery):
    if not can_manage(call):
        await call.answer("Faqat xodimlar uchun", show_alert=True)
        return
    approve = call.data.startswith("ua:")
    user_id = int(call.data[3:])
    async with Session() as s:
        user = await s.get(User, user_id)
        if not user:
            await call.answer("Mijoz topilmadi", show_alert=True)
            return
        user.is_approved = approve
        user.is_blocked = not approve
        await s.commit()
    who = escape(call.from_user.full_name)
    verdict = "✓ Tasdiqlandi" if approve else "✕ Rad etildi"
    try:
        await call.message.edit_text(
            call.message.html_text + f"\n\n<b>{verdict}</b> · {who} · {datetime.now(notify.TZ):%H:%M}",
            reply_markup=None,
        )
    except Exception:  # noqa: BLE001
        pass
    await notify.user_verdict(user.id, approve)
    await call.answer(verdict)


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
    user = await shop.registered_user(message.from_user.id)
    if not user or not user.is_registered:
        await message.answer("Boshlash uchun /start bosing.")
        return
    await message.answer("Quyidagi menyudan tanlang 👇", reply_markup=shop.main_menu())


# ---------- Ishga tushirish ----------

async def setup_bot():
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Bosh menyu"),
            BotCommand(command="mahsulotlar", description="Mahsulotlar"),
            BotCommand(command="buyurtmalar", description="Mening buyurtmalarim"),
            BotCommand(command="aloqa", description="Biz bilan bog'lanish"),
        ],
        scope=BotCommandScopeAllPrivateChats(),
    )
    # Asosiy savdo bot ichida tugmalar orqali; menyu tugmasi buyruqlar ro'yxatini ochadi
    await bot.set_chat_menu_button(menu_button=MenuButtonCommands())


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

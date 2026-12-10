"""Admin paneldan o'zgartiriladigan sozlamalar va adminlar ro'yxati (xotirada keshlanadi)."""
from sqlalchemy import select

from .config import ADMIN_CHAT_ID, ADMIN_IDS, SUPPORT_PHONE, SUPPORT_USERNAME
from .db import Session
from .models import Admin, Setting

DEFAULTS: dict[str, str] = {
    "shop_open": "1",  # 1 — buyurtma qabul qilinadi, 0 — vaqtincha yopiq
    "closed_text": "Hozircha buyurtmalar qabul qilinmayapti. Tez orada qaytamiz!",
    "support_phone": SUPPORT_PHONE,
    "support_username": SUPPORT_USERNAME,
    "working_hours": "Du–Sha, 09:00–18:00",
    "pickup_address": "",  # admin paneldan kiritiladi
    "banner_title": "Zavod narxida polietilen plyonka",
    "banner_text": "Oq, ko'k va qora · 150 sm, 2 m, 6 m · ulgurji va chakana",
    "delivery_note": "Yetkazib berish narxi operator bilan kelishiladi",
    "min_order_sum": "0",
    "payments": "cash,click,payme,transfer",
    "orders_chat_id": str(ADMIN_CHAT_ID or ""),
    "notify_new_users": "1",
    "require_approval": "0",  # 1 — yangi mijozlar admin tasdig'idan keyin buyurtma beradi
    "approval_reset": "",  # yangi mijoz ro'yxatdan o'tsa guruhga xabar
    "remind_minutes": "10",  # yangi buyurtmani hech kim olmasa, necha daqiqadan keyin eslatish (0 — o'chiq)
    "report_time": "19:00",  # kunlik hisobot vaqti (Toshkent), bo'sh — o'chiq
    "last_report_date": "",
    "catalog_version": "",
    "welcome_text": "Palma Plast 777 — sifatli polietilen plyonka to'g'ridan-to'g'ri ishlab chiqaruvchidan.",
}

PUBLIC_KEYS = [
    "shop_open", "closed_text", "support_phone", "support_username", "working_hours", "pickup_address",
    "banner_title", "banner_text", "delivery_note", "min_order_sum", "payments",
]

_settings: dict[str, str] = dict(DEFAULTS)
_admins: dict[int, dict] = {}


async def load():
    async with Session() as s:
        for row in (await s.scalars(select(Setting))).all():
            _settings[row.key] = row.value
        _admins.clear()
        for a in (await s.scalars(select(Admin))).all():
            _admins[a.tg_id] = {"tg_id": a.tg_id, "name": a.name, "username": a.username}


def get(key: str) -> str:
    return _settings.get(key, DEFAULTS.get(key, ""))


def get_int(key: str, default: int = 0) -> int:
    try:
        return int(float(get(key) or default))
    except ValueError:
        return default


def all_settings() -> dict[str, str]:
    return {k: get(k) for k in DEFAULTS}


def public_settings() -> dict[str, str]:
    return {k: get(k) for k in PUBLIC_KEYS}


async def update(values: dict[str, str]):
    async with Session() as s:
        for k, v in values.items():
            if k not in DEFAULTS:
                continue
            v = "" if v is None else str(v).strip()
            row = await s.get(Setting, k)
            if row:
                row.value = v
            else:
                s.add(Setting(key=k, value=v))
            _settings[k] = v
        await s.commit()


def is_admin(tg_id: int) -> bool:
    return tg_id in ADMIN_IDS or tg_id in _admins


def admin_ids() -> set[int]:
    return set(ADMIN_IDS) | set(_admins)


def admins_list() -> list[dict]:
    out = [{"tg_id": i, "name": "(.env ADMIN_IDS)", "username": None, "fixed": True} for i in ADMIN_IDS]
    out += [{**a, "fixed": False} for a in _admins.values() if a["tg_id"] not in ADMIN_IDS]
    return out


async def add_admin(tg_id: int, name: str | None, username: str | None):
    async with Session() as s:
        row = await s.get(Admin, tg_id)
        if not row:
            s.add(Admin(tg_id=tg_id, name=name, username=username))
            await s.commit()
    _admins[tg_id] = {"tg_id": tg_id, "name": name, "username": username}


async def remove_admin(tg_id: int):
    async with Session() as s:
        row = await s.get(Admin, tg_id)
        if row:
            await s.delete(row)
            await s.commit()
    _admins.pop(tg_id, None)


def orders_chat_id() -> int | None:
    v = get("orders_chat_id").strip()
    return int(v) if v.lstrip("-").isdigit() else None

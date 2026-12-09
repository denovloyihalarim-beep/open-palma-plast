"""Autentifikatsiya: Telegram Mini App initData va web admin panel tokeni."""
import base64
import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl

from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from . import store
from .config import ADMIN_PASSWORD, BOT_TOKEN, DEV_MODE, SECRET_KEY
from .db import get_session
from .models import User

MAX_AGE = 24 * 3600  # initData 24 soatdan eski bo'lmasin
PANEL_TTL = 7 * 24 * 3600  # admin panel sessiyasi 7 kun


def validate_init_data(init_data: str, bot_token: str) -> dict | None:
    if not init_data or not bot_token:
        return None
    try:
        parsed = dict(parse_qsl(init_data, keep_blank_values=True, strict_parsing=True))
    except ValueError:
        return None
    received_hash = parsed.pop("hash", None)
    if not received_hash:
        return None
    data_check = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calc = hmac.new(secret, data_check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calc, received_hash):
        return None
    try:
        if time.time() - int(parsed.get("auth_date", "0")) > MAX_AGE:
            return None
        return json.loads(parsed["user"])
    except (KeyError, ValueError):
        return None


# ---------- Web panel tokeni ----------

def _sign(payload: str) -> str:
    return hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()


def make_panel_token() -> str:
    payload = base64.urlsafe_b64encode(json.dumps({"exp": int(time.time()) + PANEL_TTL}).encode()).decode()
    return f"{payload}.{_sign(payload)}"


def check_panel_token(token: str) -> bool:
    try:
        payload, sig = token.split(".", 1)
        if not hmac.compare_digest(_sign(payload), sig):
            return False
        return json.loads(base64.urlsafe_b64decode(payload))["exp"] > time.time()
    except Exception:  # noqa: BLE001
        return False


def check_password(pw: str) -> bool:
    return bool(ADMIN_PASSWORD) and hmac.compare_digest(pw.encode(), ADMIN_PASSWORD.encode())


# ---------- Dependency'lar ----------

async def get_tg_user(
    x_telegram_init_data: str | None = Header(default=None),
    x_dev_user: str | None = Header(default=None),
) -> dict:
    if DEV_MODE and x_dev_user and x_dev_user.isdigit():
        return {"id": int(x_dev_user), "first_name": "Dev"}
    tg_user = validate_init_data(x_telegram_init_data or "", BOT_TOKEN)
    if not tg_user:
        raise HTTPException(401, "Telegram orqali kiring")
    return tg_user


async def get_user(
    tg_user: dict = Depends(get_tg_user),
    session: AsyncSession = Depends(get_session),
) -> User:
    user = await session.scalar(select(User).where(User.tg_id == tg_user["id"]))
    if not user or not user.is_registered:
        raise HTTPException(403, "not_registered")
    if user.is_blocked:
        raise HTTPException(403, "blocked")
    if not user.is_approved:
        raise HTTPException(403, "pending")
    return user


def is_admin(tg_id: int) -> bool:
    return store.is_admin(tg_id)


async def get_admin(
    authorization: str | None = Header(default=None),
    x_telegram_init_data: str | None = Header(default=None),
    x_dev_user: str | None = Header(default=None),
) -> dict:
    """Admin: web panel tokeni (Bearer) YOKI Telegram'dagi admin."""
    if authorization and authorization.lower().startswith("bearer "):
        if check_panel_token(authorization[7:].strip()):
            return {"id": 0, "panel": True}
        raise HTTPException(401, "Sessiya tugadi, qayta kiring")
    tg_user = await get_tg_user(x_telegram_init_data, x_dev_user)
    if not is_admin(tg_user["id"]):
        raise HTTPException(403, "Faqat admin uchun")
    return tg_user

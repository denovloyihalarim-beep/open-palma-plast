"""Loyiha sozlamalari (.env yoki Railway Variables orqali)."""
import os

from dotenv import load_dotenv

load_dotenv()

BRAND = "Open Palma Plast"

# Telegram bot tokeni (@BotFather dan olinadi)
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

# Mini App manzili (https://...). Railway domeni, masalan: https://palma.up.railway.app
WEBAPP_URL = os.getenv("WEBAPP_URL", "").strip().rstrip("/")

# Adminlar Telegram ID lari, vergul bilan: 12345,67890
ADMIN_IDS = {
    int(x) for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x.strip().lstrip("-").isdigit()
}

# Yangi buyurtmalar tushadigan guruh/kanal ID si (masalan -1001234567890).
# Bo'sh bo'lsa, xabar har bir adminga shaxsan yuboriladi.
_admin_chat = os.getenv("ADMIN_CHAT_ID", "").strip()
ADMIN_CHAT_ID = int(_admin_chat) if _admin_chat.lstrip("-").isdigit() else None

# Ma'lumotlar bazasi. Railway PostgreSQL DATABASE_URL ni avtomatik beradi.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./palma.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+asyncpg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

# Faqat lokal sinov uchun: Telegram'siz brauzerda ochish (X-Dev-User sarlavhasi bilan).
# Productionda HECH QACHON yoqmang.
DEV_MODE = os.getenv("DEV_MODE", "0") == "1"

# Aloqa ma'lumotlari (Mini App'da ko'rsatiladi)
SUPPORT_PHONE = os.getenv("SUPPORT_PHONE", "+998 90 000 00 00")
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "")  # masalan: openpalma_admin

# Web admin panel (/admin) paroli. Bot orqali admin bo'lish ham shu parol bilan: /admin <parol>
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "").strip()

# Admin panel sessiyalarini imzolash kaliti (bo'sh bo'lsa BOT_TOKEN va paroldan hosil qilinadi)
SECRET_KEY = os.getenv("SECRET_KEY", "").strip() or ("palma:" + BOT_TOKEN + ":" + ADMIN_PASSWORD)

# Har deployda yangi versiya — Telegram Mini App keshini yangilash uchun
import time as _time  # noqa: E402

APP_VERSION = (os.getenv("RAILWAY_DEPLOYMENT_ID", "") or str(int(_time.time())))[:8]
WEBAPP_OPEN_URL = f"{WEBAPP_URL}/?v={APP_VERSION}" if WEBAPP_URL else ""

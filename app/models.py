from datetime import datetime, timezone

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def now():
    return datetime.now(timezone.utc)


ORDER_STATUSES = {
    "new": "🟡 Qabul qilindi",
    "production": "🔵 Ishlab chiqarilmoqda",
    "ready": "🟢 Tayyor",
    "delivering": "🟣 Yo'lda",
    "done": "✅ Yetkazildi",
    "cancelled": "🔴 Bekor qilindi",
}
STATUS_FLOW = ["new", "production", "ready", "delivering", "done"]

PAYMENT_METHODS = {
    "cash": "💵 Naqd",
    "click": "Click",
    "payme": "Payme",
    "transfer": "🏦 Pul o'tkazma",
}

UNITS = {"kg": "kg", "rulon": "rulon", "dona": "dona", "metr": "metr"}


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    username: Mapped[str | None] = mapped_column(String(64))
    full_name: Mapped[str | None] = mapped_column(String(128))
    phone: Mapped[str | None] = mapped_column(String(32))
    client_type: Mapped[str] = mapped_column(String(16), default="person")  # person | company
    company_name: Mapped[str | None] = mapped_column(String(128))
    inn: Mapped[str | None] = mapped_column(String(16))
    address: Mapped[str | None] = mapped_column(String(255))
    is_registered: Mapped[bool] = mapped_column(Boolean, default=False)
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False)
    # Faqat tasdiqlangan do'konlar buyurtma bera oladi (mavjud mijozlar avtomatik tasdiqlangan)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

    orders: Mapped[list["Order"]] = relationship(back_populates="user")


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64))
    icon: Mapped[str] = mapped_column(String(8), default="📦")
    sort: Mapped[int] = mapped_column(Integer, default=0)

    products: Mapped[list["Product"]] = relationship(back_populates="category")


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    name: Mapped[str] = mapped_column(String(128))
    description: Mapped[str] = mapped_column(Text, default="")
    image_url: Mapped[str | None] = mapped_column(String(512))
    unit: Mapped[str] = mapped_column(String(16), default="kg")
    price: Mapped[int] = mapped_column(Integer)  # so'm, 1 birlik uchun
    min_qty: Mapped[float] = mapped_column(Float, default=1)
    thickness_options: Mapped[list] = mapped_column(JSON, default=list)  # ["20 mkm", "30 mkm"]
    width_options: Mapped[list] = mapped_column(JSON, default=list)  # ["50 sm", "100 sm"]
    color_options: Mapped[list] = mapped_column(JSON, default=list)  # ["Shaffof", "Qora"]
    code_options: Mapped[list] = mapped_column(JSON, default=list)  # ["01", "03", ...] — mahsulot kodi/turi
    # Razmer va qalinlikka qarab narx: {"6 m|05": 520000}. Bo'lmasa — umumiy `price`.
    variant_prices: Mapped[dict] = mapped_column(JSON, default=dict)
    wholesale_qty: Mapped[float | None] = mapped_column(Float)  # shu miqdordan boshlab chegirma
    wholesale_discount: Mapped[int] = mapped_column(Integer, default=0)  # foiz
    is_popular: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort: Mapped[int] = mapped_column(Integer, default=0)

    category: Mapped[Category] = relationship(back_populates="products")


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="new", index=True)
    delivery_type: Mapped[str] = mapped_column(String(16), default="delivery")  # delivery | pickup
    address: Mapped[str | None] = mapped_column(String(255))
    lat: Mapped[float | None] = mapped_column(Float)
    lon: Mapped[float | None] = mapped_column(Float)
    payment_method: Mapped[str] = mapped_column(String(16), default="cash")
    comment: Mapped[str | None] = mapped_column(Text)
    subtotal: Mapped[int] = mapped_column(Integer, default=0)
    discount: Mapped[int] = mapped_column(Integer, default=0)
    delivery_fee: Mapped[int] = mapped_column(Integer, default=0)
    total: Mapped[int] = mapped_column(Integer, default=0)
    admin_note: Mapped[str | None] = mapped_column(Text)
    assigned_tg_id: Mapped[int | None] = mapped_column(BigInteger)  # "Men oldim" bosgan xodim
    assigned_name: Mapped[str | None] = mapped_column(String(128))
    taken_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reminded: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)

    user: Mapped[User] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))
    product_name: Mapped[str] = mapped_column(String(128))
    unit: Mapped[str] = mapped_column(String(16))
    options: Mapped[dict] = mapped_column(JSON, default=dict)
    qty: Mapped[float] = mapped_column(Float)
    unit_price: Mapped[int] = mapped_column(Integer)
    discount: Mapped[int] = mapped_column(Integer, default=0)
    total: Mapped[int] = mapped_column(Integer)

    order: Mapped[Order] = relationship(back_populates="items")


class Image(Base):
    """Rasmlar bazada saqlanadi — Railway qayta deploy qilganda yo'qolmaydi."""

    __tablename__ = "images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mime: Mapped[str] = mapped_column(String(32), default="image/jpeg")
    data: Mapped[bytes] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Setting(Base):
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")


class Admin(Base):
    """Bot orqali (/admin parol) qo'shilgan adminlar."""

    __tablename__ = "admins"

    tg_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str | None] = mapped_column(String(128))
    username: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

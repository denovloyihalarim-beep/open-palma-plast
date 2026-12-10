"""Katalog: Palma Plast 777 polietilen plyonkalari.
Narx 0 — "narx kelishiladi" (operator aytadi). Narxlarni admin paneldan kiriting."""
import logging

from sqlalchemy import func, select

from . import store
from .db import Session
from .models import Category, Product, Setting

log = logging.getLogger("palma")

CATALOG_VERSION = "5"

# Qalinlik kodlari (sex ro'yxati bo'yicha). Qora plyonkada 02 ham bor.
THICKNESS = ["01", "03", "04", "05", "06", "07", "08", "09"]
THICKNESS_QORA = ["01", "02", "03", "04", "05", "06", "07", "08", "09"]


def thickness_for(color: str) -> list[str]:
    return THICKNESS_QORA if color == "Qora" else THICKNESS

COLORS = {
    "oq": {
        "category": ("Oq plyonka", "⚪"),
        "name": "Oq polietilen plyonka",
        "color": "Oq",
        "image": "/assets/plyonka-oq.jpg",
        "desc": (
            "Palma Plast 777 oq (shaffof) polietilen plyonkasi — yorug'likni yaxshi o'tkazadi, "
            "mustahkam va elastik. Issiqxona va parniklar, qurilish ishlari, mebel va mahsulotlarni "
            "chang-namlikdan himoyalash hamda qadoqlash uchun mos.\n\n"
            "• Material: polietilen (PE), birlamchi xomashyo\n"
            "• Rulonda, zavod qadoqida\n"
            "• Razmerlar: {sizes}\n• Qalinlik: 01–09"
        ),
    },
    "kok": {
        "category": ("Ko'k plyonka", "🔵"),
        "name": "Ko'k polietilen plyonka",
        "color": "Ko'k",
        "image": "/assets/plyonka-kok.jpg",
        "desc": (
            "Palma Plast 777 ko'k polietilen plyonkasi — yomg'ir, qor va changdan ishonchli himoya. "
            "Tom va ayvonlarni yopish, qurilish materiallari va yuklarni o'rash, dala va omborlarda "
            "mahsulotni saqlash uchun ideal.\n\n"
            "• Material: polietilen (PE)\n"
            "• Suv o'tkazmaydi, yirtilishga chidamli\n"
            "• Razmerlar: {sizes}\n• Qalinlik: 01–09"
        ),
    },
    "qora": {
        "category": ("Qora plyonka", "⚫"),
        "name": "Qora polietilen plyonka",
        "color": "Qora",
        "image": "/assets/plyonka-qora.jpg",
        "desc": (
            "Palma Plast 777 qora polietilen plyonkasi — yorug'lik o'tkazmaydi. Mulcha sifatida "
            "begona o'tlarga qarshi, tuproq namligini saqlash, poydevor va devorlar gidroizolyatsiyasi "
            "hamda qurilish ishlari uchun.\n\n"
            "• Material: polietilen (PE)\n"
            "• Quyosh nuriga chidamli, suv o'tkazmaydi\n"
            "• Razmerlar: {sizes}\n• Qalinlik: 01–09"
        ),
    },
}

# (rang, razmerlar) — har rang bitta mahsulot, mijoz razmerni tanlaydi
ITEMS = [
    ("oq", ["150 sm", "2 m", "6 m"]),
    ("kok", ["150 sm", "2 m", "6 m"]),
    ("qora", ["2 m"]),
]


async def _create_catalog(s):
    cats = {}
    for i, key in enumerate(["oq", "kok", "qora"]):
        name, icon = COLORS[key]["category"]
        existing = await s.scalar(select(Category).where(Category.name == name))
        cats[key] = existing or Category(name=name, icon=icon, sort=i)
        cats[key].sort = i
        s.add(cats[key])
    await s.flush()
    for i, (key, widths) in enumerate(ITEMS):
        c = COLORS[key]
        s.add(Product(
            category_id=cats[key].id,
            name=c["name"],
            description=c["desc"].format(sizes=", ".join(widths)),
            image_url=c["image"],
            unit="rulon",
            price=0,
            min_qty=1,
            code_options=[],
            width_options=list(widths),
            color_options=[c["color"]],
            thickness_options=thickness_for(c["color"]),
            wholesale_qty=None,
            wholesale_discount=0,
            is_popular=True,
            is_active=True,
            sort=i,
        ))


async def seed():
    """Bo'sh bazaga katalog; eski namunaviy katalogni bir marta yangisiga almashtiradi."""
    async with Session() as s:
        row = await s.get(Setting, "catalog_version")
        if row and row.value == CATALOG_VERSION:
            return
        if row and row.value == "4":
            # v4 -> v5: qalinlik (01–09) qo'shildi
            for p in (await s.scalars(select(Product).where(Product.is_active.is_(True)))).all():
                color = (p.color_options or [""])[0]
                p.thickness_options = thickness_for(color)
                p.code_options = []
                if p.description and "Qalinlik" not in p.description:
                    p.description = p.description.rstrip() + "\n• Qalinlik: 01–09"
            await s.commit()
            await store.update({"catalog_version": CATALOG_VERSION})
            log.info("Mahsulotlarga qalinlik qo'shildi")
            return
        if row and row.value == "3":
            # v3 -> v4: mahsulotlar endi faqat rulonda sotiladi (mahsulotlar o'zgarmaydi)
            for p in (await s.scalars(select(Product).where(Product.is_active.is_(True)))).all():
                p.unit = "rulon"
                p.min_qty = 1
                if p.wholesale_qty and p.wholesale_qty > 50:
                    p.wholesale_qty = None
                    p.wholesale_discount = 0
                p.thickness_options = thickness_for((p.color_options or [""])[0])
            await s.commit()
            await store.update({"catalog_version": CATALOG_VERSION})
            log.info("Sotuv birligi rulonga o'tkazildi")
            return
        has_products = await s.scalar(select(func.count(Product.id)))
        if has_products:
            # eski namunaviy mahsulotlar yashiriladi (buyurtmalar tarixi saqlanadi)
            for p in (await s.scalars(select(Product))).all():
                p.is_active = False
            log.info("Oldingi katalog yashirildi (buyurtmalar tarixi saqlanadi)")
        await _create_catalog(s)
        await s.commit()
    await store.update({"catalog_version": CATALOG_VERSION})
    log.info("Palma Plast 777 katalogi yuklandi")


async def open_registration():
    """Bir martalik: tasdiqlashni o'chiradi va kutib qolgan mijozlarni tasdiqlab, ularga xabar yuboradi."""
    if store.get("approval_reset") == "1":
        return []
    from .models import User

    async with Session() as s:
        pending = (
            await s.scalars(select(User).where(User.is_registered.is_(True), User.is_approved.is_(False), User.is_blocked.is_(False)))
        ).all()
        for u in pending:
            u.is_approved = True
        await s.commit()
        ids = [u.id for u in pending]
    await store.update({"require_approval": "0", "approval_reset": "1"})
    log.info("Ro'yxatdan o'tish ochildi, tasdiqlangan mijozlar: %d", len(ids))
    return ids

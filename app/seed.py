"""Katalog: Palma Plast 777 polietilen plyonkalari.
Narx 0 — "narx kelishiladi" (operator aytadi). Narxlarni admin paneldan kiriting."""
import logging

from sqlalchemy import func, select

from . import store
from .db import Session
from .models import Category, Product, Setting

log = logging.getLogger("palma")

CATALOG_VERSION = "2"
CODES = ["01", "03", "04", "05", "06", "07", "08", "09"]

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
            "• Kodni tanlang — operator qalinlik va narxni aniqlashtiradi"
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
            "• Kodni tanlang — operator qalinlik va narxni aniqlashtiradi"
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
            "• Kodni tanlang — operator qalinlik va narxni aniqlashtiradi"
        ),
    },
}

# (rang, eni, kodlar) — mavjud assortiment
ITEMS = [
    ("oq", "150 sm", CODES),
    ("oq", "2 m", CODES),
    ("oq", "6 m", CODES),
    ("kok", "150 sm", CODES),
    ("kok", "2 m", CODES),
    ("kok", "6 m", CODES),
    ("qora", "2 m", ["01", "02", "03", "04", "05", "06", "07", "08", "09"]),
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
    for i, (key, width, codes) in enumerate(ITEMS):
        c = COLORS[key]
        s.add(Product(
            category_id=cats[key].id,
            name=f"{c['name']} — {width}",
            description=c["desc"],
            image_url=c["image"],
            unit="kg",
            price=0,
            min_qty=1,
            code_options=list(codes),
            width_options=[width],
            color_options=[c["color"]],
            thickness_options=[],
            wholesale_qty=None,
            wholesale_discount=0,
            is_popular=width == "2 m",
            is_active=True,
            sort=i,
        ))


async def seed():
    """Bo'sh bazaga katalog; eski namunaviy katalogni bir marta yangisiga almashtiradi."""
    async with Session() as s:
        row = await s.get(Setting, "catalog_version")
        if row and row.value == CATALOG_VERSION:
            return
        has_products = await s.scalar(select(func.count(Product.id)))
        if has_products:
            # eski namunaviy mahsulotlar yashiriladi (buyurtmalar tarixi saqlanadi)
            for p in (await s.scalars(select(Product))).all():
                p.is_active = False
            log.info("Eski namunaviy katalog yashirildi")
        await _create_catalog(s)
        await s.commit()
    await store.update({"catalog_version": CATALOG_VERSION})
    log.info("Palma Plast 777 katalogi yuklandi")

"""Bo'sh bazaga boshlang'ich kategoriya va mahsulotlarni qo'shadi.
Narxlar namunaviy — admin paneldan o'zingiznikiga almashtiring."""
from sqlalchemy import func, select

from .db import Session
from .models import Category, Product

CATEGORIES = [
    ("Paketlar", "🛍", [
        dict(name="Mayka paket", description="Do'kon va bozorlar uchun mustahkam mayka paket. Ko'p qatlamli, yirtilmaydi.",
             unit="kg", price=24000, min_qty=10, thickness_options=["15 mkm", "20 mkm", "30 mkm"],
             width_options=["24×42 sm", "30×55 sm", "38×65 sm"], color_options=["Oq", "Qora", "Ko'k", "Sariq"],
             wholesale_qty=100, wholesale_discount=5, is_popular=True),
        dict(name="Fasovka paket", description="Oziq-ovqat mahsulotlarini qadoqlash uchun shaffof fasovka paketi.",
             unit="kg", price=26000, min_qty=10, thickness_options=["8 mkm", "10 mkm", "12 mkm"],
             width_options=["18×35 sm", "25×40 sm", "30×50 sm"], color_options=["Shaffof"],
             wholesale_qty=100, wholesale_discount=5),
        dict(name="Musor paketi (rulon)", description="Uy va ofis uchun mustahkam musor paketlari, rulonda.",
             unit="rulon", price=9000, min_qty=20, thickness_options=["20 mkm", "35 mkm"],
             width_options=["35 L", "60 L", "120 L"], color_options=["Qora", "Ko'k"],
             wholesale_qty=200, wholesale_discount=7),
    ]),
    ("Stretch plyonka", "🎞", [
        dict(name="Stretch plyonka (qo'lda)", description="Yuklarni o'rash va paletlash uchun yuqori cho'ziluvchan stretch plyonka.",
             unit="rulon", price=85000, min_qty=1, thickness_options=["17 mkm", "20 mkm", "23 mkm"],
             width_options=["50 sm"], color_options=["Shaffof", "Qora"],
             wholesale_qty=30, wholesale_discount=6, is_popular=True),
        dict(name="Stretch plyonka (mashina)", description="Avtomatik o'rash mashinalari uchun 300% gacha cho'ziladigan plyonka.",
             unit="kg", price=21000, min_qty=50, thickness_options=["17 mkm", "20 mkm", "23 mkm"],
             width_options=["50 sm"], color_options=["Shaffof"], wholesale_qty=500, wholesale_discount=5),
    ]),
    ("Issiqxona plyonkasi", "🌱", [
        dict(name="Issiqxona plyonkasi (UV)", description="Quyosh nuriga chidamli, 2–3 mavsumga yetadigan UV-stabilizatorli plyonka.",
             unit="kg", price=23000, min_qty=25, thickness_options=["100 mkm", "120 mkm", "150 mkm", "200 mkm"],
             width_options=["3 m", "6 m", "12 m"], color_options=["Shaffof"],
             wholesale_qty=300, wholesale_discount=6, is_popular=True),
        dict(name="Mulcha plyonka", description="Begona o'tlarga qarshi va namlikni saqlash uchun qora mulcha plyonka.",
             unit="kg", price=22000, min_qty=25, thickness_options=["30 mkm", "50 mkm"],
             width_options=["1.2 m", "1.4 m"], color_options=["Qora", "Qora-oq"], wholesale_qty=300, wholesale_discount=5),
    ]),
    ("Texnik plyonka", "🧱", [
        dict(name="Qurilish plyonkasi", description="Gidroizolyatsiya va qurilish ishlari uchun qalin texnik plyonka.",
             unit="kg", price=17000, min_qty=25, thickness_options=["100 mkm", "150 mkm", "200 mkm"],
             width_options=["3 m", "6 m"], color_options=["Qora", "Shaffof"], wholesale_qty=300, wholesale_discount=5),
    ]),
    ("Logotipli paket", "✨", [
        dict(name="Logotipli mayka paket", description="Brendingiz logotipi bilan bosilgan paket (1–4 rang). "
             "Buyurtmadan so'ng dizayner siz bilan bog'lanadi. Narx — 1 kg uchun, pechat bilan.",
             unit="kg", price=34000, min_qty=100, thickness_options=["20 mkm", "30 mkm", "40 mkm"],
             width_options=["30×55 sm", "38×65 sm", "45×75 sm"], color_options=["Oq", "Qora", "Rangli"],
             wholesale_qty=500, wholesale_discount=8, is_popular=True),
    ]),
]


async def seed():
    async with Session() as s:
        if await s.scalar(select(func.count(Category.id))):
            return
        for sort, (name, icon, products) in enumerate(CATEGORIES):
            cat = Category(name=name, icon=icon, sort=sort)
            s.add(cat)
            await s.flush()
            for i, p in enumerate(products):
                s.add(Product(category_id=cat.id, sort=i, **p))
        await s.commit()

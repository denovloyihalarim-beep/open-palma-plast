# Open Palma Plast — Telegram bot + Mini App

Mijozlar botga kirib ro'yxatdan o'tadi va Mini App (do'kon) orqali plyonka va paketlarga buyurtma beradi.
Admin buyurtmalarni Telegram guruhida yoki Mini App'dagi Admin panelda boshqaradi.

## Imkoniyatlar

**Bot ichida buyurtma (asosiy usul)**
- `/start` → menyu: 🛍 Mahsulotlar · 🛒 Savat · 📋 Buyurtmalarim · 📞 Aloqa
- Mahsulot turi → mahsulot (rasm va tavsif bilan) → kod → miqdor (tayyor tugmalar yoki qo'lda) → savat
- Rasmiylashtirish: yetkazish/olib ketish → manzil yoki lokatsiya → to'lov → izoh → tasdiqlash
- Buyurtma darhol guruhga tushadi

**Mini App (qo'shimcha, "🌐 Onlayn do'kon" tugmasi)**
- Ro'yxatdan o'tish: telefon (kontakt tugmasi), ism, jismoniy shaxs yoki kompaniya (nomi va INN)
- Katalog: kategoriyalar, qidiruv, "Ommabop" bo'limi
- Mahsulot: qalinlik, o'lcham va rang tanlash, miqdor, minimal buyurtma, ulgurji chegirma (progress bilan)
- Savat, rasmiylashtirish: yetkazish yoki olib ketish, manzil va lokatsiya, to'lov turi, izoh
- Buyurtmalar: holat bosqichlari, bekor qilish ("Qabul qilindi" holatida), "Qayta buyurtma"
- Profil va aloqa
- Har bir holat o'zgarishida botdan xabar keladi

**Web admin panel (`/admin`, parol bilan)**
- Dashboard: davr savdosi, buyurtmalar, o'rtacha chek (oldingi davrga nisbatan %), kunlik savdo grafigi, holatlar, top mahsulotlar
- Buyurtmalar: filtrlar, qidiruv (ism, telefon, #raqam), sahifalash, Excel (CSV) eksport, batafsil oyna: holat o'zgartirish, yetkazish narxi, ichki izoh
- Mahsulotlar: rasm yuklash (bazada saqlanadi), variantlar (qalinlik, o'lcham, rang), ulgurji chegirma, sotuvda yoki yashirin
- Kategoriyalar, mijozlar (xarid summasi, bloklash), hammaga xabar yuborish
- Sozlamalar: do'konni yopish/ochish, minimal summa, banner, aloqa, ish vaqti, to'lov usullari, buyurtmalar guruhi, adminlar

**Telegram orqali admin**
- `/admin <parol>` — o'zingizni admin qilish (parol xabari avtomatik o'chiriladi)
- Yangi buyurtma adminlarga yoki guruhga keladi, holatni tugma bilan o'zgartirasiz
- `/guruh` — guruhda yozilsa, buyurtmalar shu guruhga tushadi
- `/xabar matn` — barcha mijozlarga xabar, `/id` — ID ni bilish

**Xavfsizlik**
- Har bir so'rov Telegram `initData` imzosi bilan tekshiriladi (soxta so'rov o'tmaydi)
- Narxlar serverda hisoblanadi (mijoz narxni o'zgartira olmaydi)
- Admin API faqat `ADMIN_IDS` dagilar uchun

## Tuzilma

```
app/
  main.py     — FastAPI: API + Mini App fayllari + bot (bitta servis)
  bot.py      — aiogram 3: ro'yxatdan o'tish, admin tugmalari, /xabar
  api.py      — Mini App REST API
  auth.py     — Telegram initData tekshiruvi
  models.py   — jadvallar (User, Category, Product, Order, OrderItem)
  notify.py   — xabarnomalar
  seed.py     — boshlang'ich mahsulotlar (namunaviy narxlar)
webapp/       — Mini App (HTML/CSS/JS, build kerak emas)
```

## Railway'ga joylash (10 daqiqa)

1. **@BotFather** → `/newbot` → nom: *Open Palma Plast* → tokenni oling.
2. Loyihani GitHub'ga yuklang (yangi repo, masalan `open-palma-plast`).
3. Railway → **New Project → Deploy from GitHub repo** → shu repo.
4. Shu loyihaga **+ New → Database → PostgreSQL** qo'shing.
   Servis **Variables** bo'limida `DATABASE_URL` = `${{Postgres.DATABASE_URL}}` qiling.
5. **Settings → Networking → Generate Domain** — domenni oling (masalan `https://open-palma-plast.up.railway.app`).
6. **Variables** ga qo'shing:
   - `BOT_TOKEN` — BotFather tokeni
   - `WEBAPP_URL` — 5-qadamdagi domen
   - `ADMIN_PASSWORD` — web panel va `/admin` buyrug'i uchun parol
   - `ADMIN_IDS` — (ixtiyoriy) Telegram ID lar; bo'lmasa botda `/admin <parol>` yozasiz
   - `SUPPORT_PHONE`, `SUPPORT_USERNAME`
7. Redeploy. Botga `/start` yozing — tayyor!
8. (Ixtiyoriy) BotFather → `/mybots` → Bot Settings → **Configure Mini App** → URL = `WEBAPP_URL`.
   Shunda bot profilida ham "Open" tugmasi chiqadi.

> Muhim: replikalar soni 1 bo'lsin (bot polling rejimida ishlaydi).

## Lokal ishga tushirish

```bash
pip install -r requirements.txt
cp .env.example .env      # BOT_TOKEN va boshqalarni yozing
uvicorn app.main:app --reload --port 8000
```

- Dizaynni Telegram'siz ko'rish: `http://localhost:8000/?demo=1` (namuna ma'lumotlar bilan)
- Haqiqiy API bilan sinash: `.env` da `DEV_MODE=1`, keyin `http://localhost:8000/?dev=<telegram_id>`
  (bu foydalanuvchi avval botda ro'yxatdan o'tgan bo'lishi kerak). **Productionda DEV_MODE=0!**

## Keyingi bosqichlar
- Click / Payme orqali onlayn to'lov
- Ruscha til
- Mijozlar qarzdorligi va ombor hisobi

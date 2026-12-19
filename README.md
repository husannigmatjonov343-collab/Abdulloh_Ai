# 🔷 ABDULLOH AI — Vercel'ga joylash qo'llanmasi (webhook)

O'zbek tilidagi sun'iy intellekt Telegram boti: AI suhbat, admin panel, statistika, rassilka, ban tizimi va adminga murojaat.
Bot **webhook** rejimida ishlaydi va Vercel'da bepul joylashadi. Ma'lumotlar **PostgreSQL (Neon)** bazasida saqlanadi.

---

## 📁 Loyiha tuzilmasi

```
abdulloh_ai/
├── app.py              # Vercel kirish nuqtasi (webhook server)
├── bot.py              # Kompyuterda sinash uchun (polling)
├── runtime.py          # Bot, dispatcher, baza va AI ni yaratish
├── config.py           # Sozlamalarni o'qish
├── database.py         # PostgreSQL baza
├── storage.py          # Bot holatlarini bazada saqlash
├── ai.py               # AI xizmati + formatlash
├── texts.py            # Barcha matnlar
├── keyboards.py        # Tugmalar
├── middlewares.py      # Foydalanuvchini ro'yxatga olish + ban
├── filters.py, states.py
├── handlers/           # common.py, user.py, admin.py
├── assets/banner.png   # /start dagi banner
├── requirements.txt
├── .env.example
├── .gitignore, .vercelignore
```

---

## 1-qadam. Kerakli narsalar

| Nima | Qayerdan |
|---|---|
| `BOT_TOKEN` | @BotFather → `/mybots` → bot → **API Token** |
| `ADMIN_IDS` | @userinfobot dan olingan ID raqamingiz |
| `AI_API_KEY` | console.groq.com → **API Keys** |
| `WEBHOOK_SECRET` | O'zingiz o'ylab topasiz: lotin harflari, raqamlar, `_` va `-`, kamida 8 belgi. Masalan `Abdulloh_Ai_2026_xYz91` |
| `DATABASE_URL` | Neon bazasi (2-qadam) |

## 2-qadam. Fayllarni GitHub'ga yuklash

1. GitHub'dagi `Abdulloh_Ai` repo'sidan eski fayllarni (`abdulloh_nexus_vercel.zip` va boshqalarni) o'chiring.
2. **Add file → Upload files** ni bosing va shu papkadagi **hamma narsani** sudrab tashlang.
3. ⚠️ **`.env` faylini yuklamang!**
4. **Commit changes** tugmasini bosing.

## 3-qadam. Vercel loyihasini yaratish

1. **vercel.com** → **Add New… → Project** → `Abdulloh_Ai` repo'sini **Import** qiling.
2. **Framework Preset** avtomatik **FastAPI** bo'ladi. O'zgartirmang.
3. **Environment Variables** bo'limiga quyidagilarni birma-bir qo'shing:

```
BOT_TOKEN        = 7123456789:AAH...
ADMIN_IDS        = 8625586984
WEBHOOK_SECRET   = Abdulloh_Ai_2026_xYz91
AI_API_KEY       = gsk_...
AI_BASE_URL      = https://api.groq.com/openai/v1
AI_MODEL         = openai/gpt-oss-120b
```

4. Hozircha **Deploy** ni bosmang, avval bazani ulang (4-qadam). Agar bosib yuborgan bo'lsangiz ham qo'rqmang: bazani ulagach **Redeploy** qilasiz.

## 4-qadam. Neon bazasini ulash (bepul)

**Eng oson yo'l — Vercel ichidan:**
1. Vercel'da loyihangizni oching → yuqorida **Storage** → **Create Database**
2. **Neon** ni tanlang → **Continue**. Region sifatida Yevropaga yaqinini tanlang (masalan Frankfurt).
3. Loyihangizga ulang (**Connect**). `DATABASE_URL` Environment Variables bo'limiga avtomatik qo'shiladi.

**Muqobil yo'l — neon.tech saytidan:**
neon.tech → loyiha yarating → **Connect** → **Pooled connection** ni yoqing → havolani nusxalang → Vercel'da `DATABASE_URL` nomi bilan qo'shing.

Jadvallarni yaratish shart emas: bot birinchi ishga tushganda ularni o'zi yaratadi.

## 5-qadam. Deploy

**Deployments** bo'limi → **Deploy** (yoki oxirgi deploy yonidagi **⋯ → Redeploy**).
Tugagach, loyiha manzilini olasiz, masalan: `https://abdulloh-ai.vercel.app`

Tekshirish uchun shu manzilni brauzerda oching. Quyidagi yozuv chiqishi kerak:
```json
{"status":"ok","bot":"ABDULLOH AI","mode":"webhook"}
```

## 6-qadam. Webhookni ulash (bir marta)

Brauzerda oching (o'z manzilingiz va maxfiy so'zingizni yozing):
```
https://abdulloh-ai.vercel.app/setup?key=Abdulloh_Ai_2026_xYz91
```
Javob `"ok": true` va `✅ Webhook ulandi!` bo'lsa, Telegram'da botga **/start** yuboring. Tayyor! 🎉

> Vercel domeningiz o'zgarsa yoki botni kompyuterda `python bot.py` bilan ishga tushirsangiz, `/setup` manzilini qayta oching.

---

## 🎛 Imkoniyatlar

**Foydalanuvchi uchun:** banner rasmli kutib olish, AI suhbat (kontekstni eslab qoladi), profil, adminga yozish, suhbatni tozalash, yordam.

**Admin uchun** (`/admin`): statistika, rassilka, oxirgi foydalanuvchilar, ban/unban, murojaatga javob berish, CSV eksport, yangi foydalanuvchi haqida bildirishnoma.

**Rassilka haqida:** Vercel funksiyasi vaqt bilan cheklangan, shuning uchun bot har safar taxminan 40 soniya xabar yuboradi (~1000 foydalanuvchi). Foydalanuvchilar ko'p bo'lsa, admin **▶️ Davom ettirish** tugmasini oladi. Bot qayerda to'xtaganini eslab qoladi va hech kimni ikki marta yoki o'tkazib yubormaydi.

---

## 💻 Kompyuterda sinash (ixtiyoriy)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # ichini to'ldiring (DATABASE_URL — Neon havolasi)
python bot.py
```
⚠️ `python bot.py` Vercel webhookini o'chiradi. Sinab bo'lgach, `/setup?key=...` manzilini qayta oching.

---

## 🛠 Muammolar

| Belgi | Yechim |
|---|---|
| `/setup` → `403` | `key=` dagi so'z Vercel'dagi `WEBHOOK_SECRET` bilan aynan bir xil emas |
| `/setup` → `500` | Vercel → loyiha → **Logs** ni oching. Ko'pincha `DATABASE_URL` yoki `BOT_TOKEN` xato bo'ladi |
| `BOT_TOKEN topilmadi` / `DATABASE_URL topilmadi` | Environment Variables qo'shilgandan keyin **Redeploy** qilinmagan |
| Bot javob bermayapti | `https://api.telegram.org/bot<TOKEN>/getWebhookInfo` ni brauzerda oching. `last_error_message` xatoni ko'rsatadi |
| AI javobi kelmaydi / «vaqt tugadi» | Vercel → **Settings → Functions → Max Duration** ni 60 soniya yoki undan ko'p qiling |
| AI «xatolik yuz berdi» | `AI_MODEL` nomini Groq konsolidagi **Models** ro'yxatidan tekshiring |
| `PYTHON_ENTRYPOINT_NOT_FOUND` | `app.py` repo'ning ildizida (papka ichida emas) turganini tekshiring |

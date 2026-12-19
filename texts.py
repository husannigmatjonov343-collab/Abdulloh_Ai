"""Botning barcha matnlari (o'zbek tilida). Matnni shu yerdan o'zgartirasiz."""

BOT_NAME = "ABDULLOH AI"

# --- Tugmalar ---------------------------------------------------------------
BTN_AI = "🤖 AI bilan suhbat"
BTN_PROFILE = "👤 Profilim"
BTN_ABOUT = "💎 Bot haqida"
BTN_CONTACT = "✉️ Adminga yozish"
BTN_CLEAR = "🧹 Suhbatni tozalash"
BTN_HELP = "❓ Yordam"
BTN_ADMIN = "🛠 Admin panel"
BTN_CANCEL = "❌ Bekor qilish"

MENU_BUTTONS = {BTN_AI, BTN_PROFILE, BTN_ABOUT, BTN_CONTACT, BTN_CLEAR, BTN_HELP, BTN_ADMIN, BTN_CANCEL}

LINE = "━━━━━━━━━━━━━━━━━━"

# --- Foydalanuvchi ----------------------------------------------------------
WELCOME = (
    "<b>🔷 {bot} ga xush kelibsiz, {name}!</b>\n"
    f"{LINE}\n"
    "Men — sun'iy intellektga asoslangan shaxsiy yordamchingizman.\n\n"
    "◾️ Savollaringizga aniq javob beraman\n"
    "◾️ Matn, post va xat yozib beraman\n"
    "◾️ Tarjima qilaman va g'oyalar taklif qilaman\n"
    "◾️ Kod yozish va o'rganishda yordam beraman\n"
    f"{LINE}\n"
    "<i>Boshlash uchun savolingizni yozing yoki pastdagi menyudan foydalaning 👇</i>"
)

AI_INTRO = (
    "<b>🤖 AI suhbat rejimi</b>\n"
    f"{LINE}\n"
    "Savolingizni oddiy xabar qilib yozing — men javob beraman.\n\n"
    "💡 <i>Misol: «Instagram uchun qahvaxona haqida post yozib ber»</i>\n\n"
    "Suhbat kontekstini eslab qolaman. Yangi mavzu boshlash uchun "
    f"«{BTN_CLEAR}» tugmasini bosing."
)

PROFILE = (
    "<b>👤 Profilingiz</b>\n"
    f"{LINE}\n"
    "🆔 ID: <code>{id}</code>\n"
    "📛 Ism: <b>{name}</b>\n"
    "🔗 Username: {username}\n"
    "📅 Qo'shilgan sana: {joined}\n"
    "🤖 AI so'rovlar: <b>{requests}</b> ta"
)

ABOUT = (
    "<b>💎 {bot} haqida</b>\n"
    f"{LINE}\n"
    "{bot} — zamonaviy sun'iy intellekt yordamchisi. U o'zbek tilida "
    "muloqot qiladi va kundalik ishlaringizni tezlashtiradi.\n\n"
    "⚡️ Tezkor javoblar\n"
    "🧠 Suhbat kontekstini eslab qolish\n"
    "🔒 Ma'lumotlaringiz uchinchi shaxslarga berilmaydi\n\n"
    "<i>Taklif va savollar uchun «{contact}» tugmasidan foydalaning.</i>"
)

HELP = (
    "<b>❓ Yordam</b>\n"
    f"{LINE}\n"
    "/start — botni qayta ishga tushirish\n"
    "/profile — profilingiz\n"
    "/clear — AI suhbat tarixini tozalash\n"
    "/help — shu yordam oynasi\n\n"
    "Savol berish uchun shunchaki xabar yozing ✍️"
)

CLEARED = "🧹 Suhbat tarixi tozalandi. Yangi mavzuni boshlashingiz mumkin!"
CONTACT_ASK = (
    "<b>✉️ Adminga xabar</b>\n"
    f"{LINE}\n"
    "Xabaringizni yozing (matn, rasm, video yoki ovozli xabar bo'lishi mumkin).\n"
    "Admin tez orada javob beradi."
)
CONTACT_SENT = "✅ Xabaringiz adminga yuborildi. Javobni shu yerda olasiz."
CONTACT_NO_ADMIN = "😔 Hozircha admin belgilanmagan. Keyinroq urinib ko'ring."
CANCELLED = "❌ Bekor qilindi. Asosiy menyu 👇"
NON_TEXT = "📝 Hozircha faqat matnli savollarni tushunaman. Savolingizni yozib yuboring."
THINKING = "⏳ <i>O'ylayapman...</i>"
BUSY = "⏳ Oldingi savolingizga javob tayyorlanmoqda, biroz kuting."
TOO_LONG = "✂️ Xabar juda uzun. Iltimos, 4000 belgidan qisqaroq yozing."
AI_DISABLED = (
    "⚙️ AI xizmati hali sozlanmagan.\n"
    "Admin <code>.env</code> faylida <code>AI_API_KEY</code> ni ko'rsatishi kerak."
)
BANNED = "🚫 Siz botdan foydalanishdan cheklangansiz."
ADMIN_REPLY_HEADER = "<b>📩 Admin javobi:</b>"

# --- Admin ------------------------------------------------------------------
ADMIN_PANEL = (
    "<b>🛠 ADMIN PANEL</b>\n"
    f"{LINE}\n"
    "👥 Jami foydalanuvchilar: <b>{total}</b>\n"
    "🆕 Bugun qo'shildi: <b>{today_new}</b>\n"
    "🔥 Bugun faol: <b>{today_active}</b>\n"
    f"{LINE}\n"
    "Kerakli bo'limni tanlang 👇"
)

STATS = (
    "<b>📊 STATISTIKA</b>\n"
    f"{LINE}\n"
    "<b>Foydalanuvchilar</b>\n"
    "👥 Jami: <b>{total}</b>\n"
    "🟢 Faol (botni bloklamagan): <b>{active}</b>\n"
    "🔥 Bugun faol bo'lgan: <b>{today_active}</b>\n\n"
    "<b>O'sish</b>\n"
    "🆕 Bugun: <b>+{today_new}</b>\n"
    "📅 Oxirgi 7 kun: <b>+{week_new}</b>\n"
    "🗓 Oxirgi 30 kun: <b>+{month_new}</b>\n\n"
    "<b>AI</b>\n"
    "🤖 Jami so'rovlar: <b>{ai_total}</b>\n"
    "⚡️ Bugungi so'rovlar: <b>{ai_today}</b>\n\n"
    "<b>Cheklovlar</b>\n"
    "🚫 Ban qilingan: <b>{banned}</b>\n"
    "⛔️ Botni bloklagan: <b>{blocked}</b>\n"
    f"{LINE}\n"
    "🕒 <i>Yangilandi: {time}</i>"
)

NEW_USER_NOTIFY = (
    "🆕 <b>Yangi foydalanuvchi</b>\n"
    "👤 {name}\n"
    "🔗 {username}\n"
    "🆔 <code>{id}</code>\n"
    "👥 Jami: <b>{total}</b>"
)

BROADCAST_ASK = (
    "<b>📢 Xabar yuborish</b>\n"
    f"{LINE}\n"
    "Barcha foydalanuvchilarga yuboriladigan xabarni yuboring.\n"
    "Matn, rasm, video, fayl — istalgan turdagi xabar bo'lishi mumkin."
)
BROADCAST_PREVIEW = "👆 Xabar shu ko'rinishda <b>{count}</b> ta foydalanuvchiga yuboriladi. Tasdiqlaysizmi?"
BROADCAST_STARTED = "🚀 Yuborish boshlandi... ({count} ta foydalanuvchi)"
BROADCAST_DONE = (
    "<b>✅ Yuborish yakunlandi</b>\n"
    f"{LINE}\n"
    "📨 Yuborildi: <b>{ok}</b>\n"
    "⛔️ Bloklagan: <b>{blocked}</b>\n"
    "⚠️ Xatolik: <b>{failed}</b>\n"
    "👥 Jami: <b>{total}</b>"
)
BROADCAST_PROGRESS = (
    "⏸ <b>{done}</b> / <b>{total}</b> ta foydalanuvchiga yuborildi.\n"
    "Qolganlariga yuborish uchun tugmani bosing 👇"
)

BAN_ASK = "🚫 Ban qilinadigan foydalanuvchi ID raqamini yuboring:"
UNBAN_ASK = "✅ Blokdan chiqariladigan foydalanuvchi ID raqamini yuboring:"
BAD_ID = "⚠️ ID faqat raqamlardan iborat bo'lishi kerak. Qaytadan yuboring:"
USER_NOT_FOUND = "🔍 Bu ID bilan foydalanuvchi bazada topilmadi."
CANT_BAN_ADMIN = "⚠️ Adminni ban qilib bo'lmaydi."
BANNED_OK = "🚫 <code>{id}</code> ban qilindi."
UNBANNED_OK = "✅ <code>{id}</code> blokdan chiqarildi."

REPLY_ASK = "↩️ <code>{id}</code> ga javobingizni yozing:"
REPLY_SENT = "✅ Javob foydalanuvchiga yuborildi."
REPLY_FAILED = "⚠️ Yuborib bo'lmadi: foydalanuvchi botni bloklagan bo'lishi mumkin."
CONTACT_TO_ADMIN = (
    "📨 <b>Yangi murojaat</b>\n"
    "👤 {name}\n"
    "🔗 {username}\n"
    "🆔 <code>{id}</code>"
)

"""Barcha tugmalar (reply va inline klaviaturalar)."""
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

import texts as t


def main_menu(admin: bool = False) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=t.BTN_AI)],
        [KeyboardButton(text=t.BTN_PROFILE), KeyboardButton(text=t.BTN_ABOUT)],
        [KeyboardButton(text=t.BTN_CONTACT), KeyboardButton(text=t.BTN_CLEAR)],
        [KeyboardButton(text=t.BTN_HELP)],
    ]
    if admin:
        rows.append([KeyboardButton(text=t.BTN_ADMIN)])
    return ReplyKeyboardMarkup(
        keyboard=rows,
        resize_keyboard=True,
        input_field_placeholder="Savolingizni yozing...",
    )


def cancel_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t.BTN_CANCEL)]],
        resize_keyboard=True,
    )


def admin_panel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 Statistika", callback_data="adm:stats"),
            InlineKeyboardButton(text="📢 Xabar yuborish", callback_data="adm:broadcast"),
        ],
        [
            InlineKeyboardButton(text="👥 Oxirgi foydalanuvchilar", callback_data="adm:users"),
        ],
        [
            InlineKeyboardButton(text="🚫 Ban qilish", callback_data="adm:ban"),
            InlineKeyboardButton(text="✅ Bandan chiqarish", callback_data="adm:unban"),
        ],
        [
            InlineKeyboardButton(text="📁 Bazani yuklab olish (CSV)", callback_data="adm:export"),
        ],
    ])


def back_to_panel(refresh: str | None = None) -> InlineKeyboardMarkup:
    row = []
    if refresh:
        row.append(InlineKeyboardButton(text="🔄 Yangilash", callback_data=refresh))
    row.append(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adm:back"))
    return InlineKeyboardMarkup(inline_keyboard=[row])


def broadcast_confirm() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Yuborish", callback_data="bc:send"),
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data="bc:cancel"),
    ]])


def reply_to_user(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="↩️ Javob berish", callback_data=f"reply:{user_id}"),
        InlineKeyboardButton(text="🚫 Ban", callback_data=f"quickban:{user_id}"),
    ]])


def broadcast_continue_kb(bc_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="▶️ Davom ettirish", callback_data=f"bc:cont:{bc_id}"),
    ]])

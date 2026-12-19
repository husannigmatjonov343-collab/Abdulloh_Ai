"""Admin panel: statistika, xabar yuborish, ban, foydalanuvchilar, eksport."""
import asyncio
import csv
import html
import io
import logging
import time
from datetime import datetime

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message

import texts as t
from config import config, is_admin
from database import Database
from filters import IsAdmin
from keyboards import (
    admin_panel,
    back_to_panel,
    broadcast_confirm,
    broadcast_continue_kb,
    cancel_kb,
    main_menu,
)
from states import AdminStates

router = Router(name="admin")
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())
log = logging.getLogger(__name__)

# Bitta so'rovda rassilkaga ajratiladigan vaqt (Vercel maxDuration 60 s dan kam bo'lishi kerak)
BROADCAST_TIME_BUDGET = 40


async def _panel_text(db: Database) -> str:
    s = await db.stats()
    return t.ADMIN_PANEL.format(**s)


async def _safe_edit(call: CallbackQuery, text: str, markup) -> None:
    try:
        await call.message.edit_text(text, reply_markup=markup)
    except TelegramBadRequest:
        # Matn o'zgarmagan yoki xabar rasm bo'lsa — yangi xabar yuboramiz
        await call.message.answer(text, reply_markup=markup)


# --- Panelni ochish ----------------------------------------------------------
@router.message(Command("admin"))
@router.message(F.text == t.BTN_ADMIN)
async def open_panel(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    await message.answer(await _panel_text(db), reply_markup=admin_panel())


@router.callback_query(F.data == "adm:back")
async def back(call: CallbackQuery, state: FSMContext, db: Database) -> None:
    await state.clear()
    await _safe_edit(call, await _panel_text(db), admin_panel())
    await call.answer()


# --- Statistika --------------------------------------------------------------
@router.callback_query(F.data == "adm:stats")
async def stats(call: CallbackQuery, db: Database) -> None:
    s = await db.stats()
    text = t.STATS.format(**s, time=datetime.now(db.tz).strftime("%d.%m.%Y %H:%M:%S"))
    await _safe_edit(call, text, back_to_panel(refresh="adm:stats"))
    await call.answer("🔄 Yangilandi")


# --- Oxirgi foydalanuvchilar --------------------------------------------------
@router.callback_query(F.data == "adm:users")
async def recent_users(call: CallbackQuery, db: Database) -> None:
    rows = await db.recent_users(15)
    if not rows:
        text = "👥 Hozircha foydalanuvchilar yo'q."
    else:
        lines = [f"<b>👥 OXIRGI {len(rows)} FOYDALANUVCHI</b>", t.LINE]
        for i, r in enumerate(rows, 1):
            mark = "🚫" if r["is_banned"] else ("⛔️" if r["is_blocked"] else "🟢")
            uname = f" @{r['username']}" if r["username"] else ""
            lines.append(
                f"{i}. {mark} <b>{html.escape(r['full_name'] or '—')}</b>{uname}\n"
                f"    🆔 <code>{r['id']}</code> · 📅 {db.to_local(r['joined_at'])} · 🤖 {r['ai_requests']}"
            )
        lines += [t.LINE, "🟢 faol · ⛔️ botni bloklagan · 🚫 ban"]
        text = "\n".join(lines)
    await _safe_edit(call, text, back_to_panel(refresh="adm:users"))
    await call.answer()


# --- CSV eksport ---------------------------------------------------------------
@router.callback_query(F.data == "adm:export")
async def export_csv(call: CallbackQuery, db: Database) -> None:
    rows = await db.all_users()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "username", "full_name", "joined_at", "last_active",
                     "ai_requests", "is_banned", "is_blocked"])
    for r in rows:
        writer.writerow([r["id"], r["username"] or "", r["full_name"] or "",
                         db.to_local(r["joined_at"]), db.to_local(r["last_active"]),
                         r["ai_requests"], r["is_banned"], r["is_blocked"]])
    data = buf.getvalue().encode("utf-8-sig")  # Excel o'zbekcha harflarni to'g'ri ochishi uchun
    name = f"abdulloh_ai_users_{datetime.now(db.tz):%Y%m%d_%H%M}.csv"
    await call.message.answer_document(
        BufferedInputFile(data, filename=name),
        caption=f"📁 Foydalanuvchilar bazasi — <b>{len(rows)}</b> ta",
    )
    await call.answer()


# --- Xabar yuborish (rassilka) -----------------------------------------------
@router.callback_query(F.data == "adm:broadcast")
async def broadcast_start(call: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.broadcast_message)
    await call.message.answer(t.BROADCAST_ASK, reply_markup=cancel_kb())
    await call.answer()


@router.message(AdminStates.broadcast_message)
async def broadcast_preview(message: Message, state: FSMContext, db: Database) -> None:
    count = await db.count_broadcast_targets()
    await state.update_data(chat_id=message.chat.id, message_id=message.message_id)
    await state.set_state(AdminStates.broadcast_confirm)
    await message.copy_to(message.chat.id)
    await message.answer(t.BROADCAST_PREVIEW.format(count=count), reply_markup=broadcast_confirm())


@router.callback_query(AdminStates.broadcast_confirm, F.data == "bc:cancel")
async def broadcast_cancel(call: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await call.message.edit_text(t.CANCELLED)
    await call.message.answer("🏠", reply_markup=main_menu(True))
    await call.answer()


@router.callback_query(AdminStates.broadcast_confirm, F.data == "bc:send")
async def broadcast_send(call: CallbackQuery, state: FSMContext, bot: Bot, db: Database) -> None:
    data = await state.get_data()
    await state.clear()
    total = await db.count_broadcast_targets()
    bc_id = await db.create_broadcast(call.from_user.id, data["chat_id"], data["message_id"], total)
    await call.message.edit_text(t.BROADCAST_STARTED.format(count=total))
    await call.answer()
    await _run_broadcast(bot, db, bc_id)


@router.callback_query(F.data.startswith("bc:cont:"))
async def broadcast_continue(call: CallbackQuery, bot: Bot, db: Database) -> None:
    bc_id = int(call.data.rsplit(":", 1)[1])
    bc = await db.get_broadcast(bc_id)
    if not bc or bc["status"] != "running":
        await call.answer("Bu rassilka allaqachon yakunlangan.", show_alert=True)
        return
    await call.message.edit_reply_markup(reply_markup=None)
    await call.answer("▶️ Davom ettirilmoqda...")
    await _run_broadcast(bot, db, bc_id)


async def _send_one(bot: Bot, db: Database, uid: int, from_chat: int, msg_id: int) -> str:
    for _ in range(3):
        try:
            await bot.copy_message(uid, from_chat, msg_id)
            return "ok"
        except TelegramRetryAfter as e:
            await asyncio.sleep(min(e.retry_after, 10))
        except TelegramForbiddenError:
            await db.set_blocked(uid, True)
            return "blocked"
        except TelegramBadRequest:
            return "failed"
        except Exception:
            log.exception("Rassilka xatosi (%s)", uid)
            return "failed"
    return "failed"


async def _run_broadcast(bot: Bot, db: Database, bc_id: int) -> None:
    """Vercel funksiyasi vaqt bilan cheklangani uchun xabarlar bo'lak-bo'lak yuboriladi.

    Har chaqiruv taxminan BROADCAST_TIME_BUDGET soniya ishlaydi va qayerda to'xtaganini
    bazaga yozadi. Foydalanuvchilar ko'p bo'lsa, admin «Davom ettirish» tugmasini bosadi.
    """
    bc = await db.get_broadcast(bc_id)
    last_id, ok, blocked, failed = bc["last_user_id"], bc["ok"], bc["blocked"], bc["failed"]
    started = time.monotonic()
    finished = False

    while time.monotonic() - started < BROADCAST_TIME_BUDGET:
        batch = await db.broadcast_targets_after(last_id, 50)
        if not batch:
            finished = True
            break
        for uid in batch:
            if time.monotonic() - started >= BROADCAST_TIME_BUDGET:
                break
            result = await _send_one(bot, db, uid, bc["from_chat"], bc["message_id"])
            if result == "ok":
                ok += 1
            elif result == "blocked":
                blocked += 1
            else:
                failed += 1
            last_id = uid
            await asyncio.sleep(0.04)  # ~25 xabar/soniya — Telegram limitidan past
        else:
            continue
        break

    status = "done" if finished else "running"
    await db.save_broadcast(bc_id, last_id, ok, blocked, failed, status)

    if finished:
        await bot.send_message(bc["admin_id"], t.BROADCAST_DONE.format(
            ok=ok, blocked=blocked, failed=failed, total=bc["total"]
        ), reply_markup=main_menu(True))
    else:
        await bot.send_message(
            bc["admin_id"],
            t.BROADCAST_PROGRESS.format(done=ok + blocked + failed, total=bc["total"]),
            reply_markup=broadcast_continue_kb(bc_id),
        )


# --- Ban / Unban ---------------------------------------------------------------
@router.callback_query(F.data.in_({"adm:ban", "adm:unban"}))
async def ban_start(call: CallbackQuery, state: FSMContext) -> None:
    banning = call.data == "adm:ban"
    await state.set_state(AdminStates.ban_id if banning else AdminStates.unban_id)
    await call.message.answer(t.BAN_ASK if banning else t.UNBAN_ASK, reply_markup=cancel_kb())
    await call.answer()


async def _apply_ban(message: Message, db: Database, user_id: int, banned: bool) -> None:
    if banned and is_admin(user_id):
        await message.answer(t.CANT_BAN_ADMIN, reply_markup=main_menu(True))
        return
    if not await db.set_banned(user_id, banned):
        await message.answer(t.USER_NOT_FOUND, reply_markup=main_menu(True))
        return
    msg = t.BANNED_OK if banned else t.UNBANNED_OK
    await message.answer(msg.format(id=user_id), reply_markup=main_menu(True))


@router.message(AdminStates.ban_id)
@router.message(AdminStates.unban_id)
async def ban_finish(message: Message, state: FSMContext, db: Database) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer(t.BAD_ID)
        return
    banned = await state.get_state() == AdminStates.ban_id.state
    await state.clear()
    await _apply_ban(message, db, int(raw), banned)


@router.callback_query(F.data.startswith("quickban:"))
async def quick_ban(call: CallbackQuery, db: Database) -> None:
    user_id = int(call.data.split(":", 1)[1])
    if is_admin(user_id):
        await call.answer(t.CANT_BAN_ADMIN, show_alert=True)
        return
    await db.set_banned(user_id, True)
    await call.answer(f"🚫 {user_id} ban qilindi", show_alert=True)


# --- Murojaatga javob berish -------------------------------------------------
@router.callback_query(F.data.startswith("reply:"))
async def reply_start(call: CallbackQuery, state: FSMContext) -> None:
    user_id = int(call.data.split(":", 1)[1])
    await state.set_state(AdminStates.reply_message)
    await state.update_data(reply_to=user_id)
    await call.message.answer(t.REPLY_ASK.format(id=user_id), reply_markup=cancel_kb())
    await call.answer()


@router.message(AdminStates.reply_message)
async def reply_send(message: Message, state: FSMContext, bot: Bot) -> None:
    user_id = (await state.get_data())["reply_to"]
    await state.clear()
    try:
        await bot.send_message(user_id, t.ADMIN_REPLY_HEADER)
        await message.copy_to(user_id)
        await message.answer(t.REPLY_SENT, reply_markup=main_menu(True))
    except (TelegramForbiddenError, TelegramBadRequest):
        await message.answer(t.REPLY_FAILED, reply_markup=main_menu(True))

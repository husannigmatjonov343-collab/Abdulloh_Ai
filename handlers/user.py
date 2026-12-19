"""Oddiy foydalanuvchi handlerlari: /start, menyu, AI suhbat, adminga yozish."""
import html
import logging

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.filters import KICKED, MEMBER, ChatMemberUpdatedFilter, Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import ChatMemberUpdated, FSInputFile, Message
from aiogram.utils.chat_action import ChatActionSender

import texts as t
from ai import AIError, AIService, md_to_html, split_text
from config import BASE_DIR, config, is_admin
from database import Database
from keyboards import cancel_kb, main_menu, reply_to_user
from states import ContactAdmin

router = Router(name="user")
log = logging.getLogger(__name__)

BANNER = BASE_DIR / "assets" / "banner.png"
BANNER_KEY = "banner_file_id"           # rasm bir marta yuklanadi, keyin file_id bazadan olinadi
_in_progress: set[int] = set()          # bir vaqtda bitta AI so'rov


def _username(username: str | None) -> str:
    return f"@{username}" if username else "—"


# --- /start ------------------------------------------------------------------
@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, bot: Bot, db: Database,
                    is_new_user: bool = False) -> None:
    await state.clear()
    user = message.from_user
    caption = t.WELCOME.format(bot=t.BOT_NAME, name=html.escape(user.first_name or "do'stim"))
    kb = main_menu(is_admin(user.id))

    file_id = await db.kv_get(BANNER_KEY)
    photo = file_id or (FSInputFile(BANNER) if BANNER.exists() else None)
    if photo:
        try:
            sent = await message.answer_photo(photo, caption=caption, reply_markup=kb)
            if not file_id:
                await db.kv_set(BANNER_KEY, sent.photo[-1].file_id)
        except TelegramBadRequest:
            await db.kv_set(BANNER_KEY, None)
            await message.answer(caption, reply_markup=kb)
    else:
        await message.answer(caption, reply_markup=kb)

    if is_new_user and config.admin_ids:
        stats = await db.stats()
        text = t.NEW_USER_NOTIFY.format(
            name=html.escape(user.full_name), username=_username(user.username),
            id=user.id, total=stats["total"],
        )
        for admin_id in config.admin_ids:
            try:
                await bot.send_message(admin_id, text)
            except (TelegramForbiddenError, TelegramBadRequest):
                pass


# --- Menyu tugmalari -----------------------------------------------------------
@router.message(F.text == t.BTN_AI)
async def ai_intro(message: Message) -> None:
    await message.answer(t.AI_INTRO)


@router.message(F.text == t.BTN_PROFILE)
@router.message(Command("profile"))
async def profile(message: Message, db: Database) -> None:
    row = await db.get_user(message.from_user.id)
    await message.answer(t.PROFILE.format(
        id=row["id"],
        name=html.escape(row["full_name"] or "—"),
        username=_username(row["username"]),
        joined=db.to_local(row["joined_at"]),
        requests=row["ai_requests"],
    ))


@router.message(F.text == t.BTN_ABOUT)
async def about(message: Message) -> None:
    await message.answer(t.ABOUT.format(bot=t.BOT_NAME, contact=t.BTN_CONTACT))


@router.message(F.text == t.BTN_HELP)
@router.message(Command("help"))
async def help_cmd(message: Message) -> None:
    await message.answer(t.HELP)


@router.message(F.text == t.BTN_CLEAR)
@router.message(Command("clear"))
async def clear(message: Message, db: Database) -> None:
    await db.clear_history(message.from_user.id)
    await message.answer(t.CLEARED)


# --- Adminga yozish ------------------------------------------------------------
@router.message(F.text == t.BTN_CONTACT)
async def contact_start(message: Message, state: FSMContext) -> None:
    if not config.admin_ids:
        await message.answer(t.CONTACT_NO_ADMIN)
        return
    await state.set_state(ContactAdmin.waiting_message)
    await message.answer(t.CONTACT_ASK, reply_markup=cancel_kb())


@router.message(ContactAdmin.waiting_message)
async def contact_send(message: Message, state: FSMContext, bot: Bot) -> None:
    user = message.from_user
    header = t.CONTACT_TO_ADMIN.format(
        name=html.escape(user.full_name), username=_username(user.username), id=user.id
    )
    delivered = False
    for admin_id in config.admin_ids:
        try:
            await bot.send_message(admin_id, header)
            await message.copy_to(admin_id, reply_markup=reply_to_user(user.id))
            delivered = True
        except (TelegramForbiddenError, TelegramBadRequest) as e:
            log.warning("Adminga yuborilmadi %s: %s", admin_id, e)
    await state.clear()
    await message.answer(
        t.CONTACT_SENT if delivered else t.CONTACT_NO_ADMIN,
        reply_markup=main_menu(is_admin(user.id)),
    )


# --- Bot bloklanganini kuzatish -----------------------------------------------
@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=KICKED))
async def user_blocked_bot(event: ChatMemberUpdated, db: Database) -> None:
    await db.set_blocked(event.from_user.id, True)


@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=MEMBER))
async def user_unblocked_bot(event: ChatMemberUpdated, db: Database) -> None:
    await db.set_blocked(event.from_user.id, False)


# --- AI suhbat (oxirgi handler bo'lishi shart) --------------------------------
async def _send_answer(message: Message, answer: str) -> None:
    for chunk in split_text(answer):
        try:
            await message.answer(md_to_html(chunk))
        except TelegramBadRequest:
            await message.answer(chunk, parse_mode=None)


@router.message(StateFilter(None), F.text, ~F.text.startswith("/"))
async def ai_chat(message: Message, bot: Bot, db: Database, ai: AIService) -> None:
    uid = message.from_user.id
    question = message.text.strip()

    if question in t.MENU_BUTTONS:  # masalan, admin bo'lmagan foydalanuvchi eski menyuni bossa
        await message.answer("🏠 Asosiy menyu", reply_markup=main_menu(is_admin(uid)))
        return
    if not ai.enabled:
        await message.answer(t.AI_DISABLED)
        return
    if len(question) > 4000:
        await message.answer(t.TOO_LONG)
        return
    if uid in _in_progress:
        await message.answer(t.BUSY)
        return

    _in_progress.add(uid)
    wait_msg = await message.answer(t.THINKING)
    try:
        async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
            history = await db.get_history(uid, config.history_limit)
            answer = await ai.ask(history, question)
        await db.add_message(uid, "user", question)
        await db.add_message(uid, "assistant", answer)
        await _send_answer(message, answer)
    except AIError as e:
        await message.answer(str(e))
    except Exception:
        log.exception("AI so'rovida kutilmagan xato")
        await message.answer("⚠️ Kutilmagan xatolik yuz berdi. Qaytadan urinib ko'ring.")
    finally:
        _in_progress.discard(uid)
        try:
            await wait_msg.delete()
        except TelegramBadRequest:
            pass


@router.message(StateFilter(None), F.text.startswith("/"))
async def unknown_command(message: Message) -> None:
    await message.answer("🤷‍♂️ Bunday buyruq yo'q. /help ni bosing.")


@router.message(StateFilter(None))
async def non_text(message: Message) -> None:
    await message.answer(t.NON_TEXT)

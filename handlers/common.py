"""Har qanday holatda ishlaydigan umumiy handlerlar."""
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

import texts as t
from config import is_admin
from keyboards import main_menu

router = Router(name="common")


@router.message(F.text == t.BTN_CANCEL)
@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(t.CANCELLED, reply_markup=main_menu(is_admin(message.from_user.id)))

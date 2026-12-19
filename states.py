from aiogram.fsm.state import State, StatesGroup


class ContactAdmin(StatesGroup):
    waiting_message = State()


class AdminStates(StatesGroup):
    broadcast_message = State()
    broadcast_confirm = State()
    ban_id = State()
    unban_id = State()
    reply_message = State()

from aiogram import Router

from . import admin, common, user


def get_routers() -> list[Router]:
    # Tartib muhim: avval umumiy (bekor qilish), keyin admin, oxirida foydalanuvchi (AI).
    return [common.router, admin.router, user.router]

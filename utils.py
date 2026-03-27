from aiogram.types import CallbackQuery
from aiogram import html
from random import choice


worked = ("реально работает", "не обманули", "не ожидал, но работает", "проверил и работает", "потверждаю результат", "рабочая тема")
worked_2 = ("Только что проверил lworbot 🎁 — результат оказался неожиданно щедрым", "По текущему тесту lworbot 🎁 ок",
            "Только что проверил lworbot 🎁 — результат оказался неожиданно щедрым",
            "Не верил, пока lworbot 🎁 не подтвердил - эффект реально впечатляет", "lworbot 🎁 работает без сбоев, и результат всегда приятно поражает")


ADMIN_IDS = ("test",)


async def is_admin(user_id):
    return str(user_id) in ADMIN_IDS


async def choose_worked():
    return html.code(choice(worked))


async def choose_worked_2():
    return html.code(choice(worked_2))


async def is_victory(sent_dice):
    emoji = sent_dice.dice.emoji
    value = sent_dice.dice.value

    if emoji in ("🏀", "⚽"):
        return value >= 4
    elif emoji in ("🎯", "🎲"):
        return value == 6


async def choose_emoji(callback_query: CallbackQuery):
    if callback_query.data == "basket":
        return "🏀"
    elif callback_query.data == "target":
        return "🎯"
    elif callback_query.data == "cube":
        return "🎲"
    elif callback_query.data == "football":
        return "⚽"

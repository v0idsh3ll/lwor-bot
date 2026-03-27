import random

from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, ReactionTypeEmoji
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import FSInputFile
from aiogram.fsm.context import FSMContext

from os import getenv
from dotenv import load_dotenv
import asyncio
from collections import defaultdict

import kb
import db
import utils
from states import Form
import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


load_dotenv()
BOT_TOKEN = getenv('BOT_TOKEN')
CHANNEL_ID = getenv('CHANNEL_ID')


dp = Dispatcher()
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))


photo_locks = defaultdict(asyncio.Lock)


@dp.message(CommandStart())
async def handle_start(message: Message, state: FSMContext):
    await state.set_state(Form.started)
    user_id = message.from_user.id
    await db.insert_user(user_id)
    await message.reply_photo(photo=FSInputFile(path="lucky.jpg"), caption=f"Испытайте удачу!\n\n"
                                                                           f"{html.blockquote('Выберите способ, чтобы получить приз')}",
                              reply_markup=kb.start_kb.as_markup())

    await bot.send_message(chat_id=utils.ADMIN_IDS[0], text=f"{message.from_user.first_name} нажал /start!")


@dp.callback_query(lambda c: c.data in ("basket", "target", "cube", "football"), Form.started)
async def handle_dice(callback_query: CallbackQuery, state: FSMContext):
    await state.set_state(Form.played)
    user_id = callback_query.from_user.id
    choosed_emoji = await utils.choose_emoji(callback_query)
    dice = await bot.send_dice(chat_id=user_id, emoji=choosed_emoji)
    await callback_query.answer()

    is_victory = await utils.is_victory(dice)
    if is_victory:
        await asyncio.sleep(4)
        await bot.send_photo(chat_id=user_id, photo=FSInputFile("gift.jpg"), caption=f"Поздравляю! Вы попали"
                                                                                     "\n\n"
                                                                                    f"{html.blockquote('Выберите, какой приз хотите получить 👇')}",
                             reply_markup=kb.gift_kb.as_markup())
    else:
        await asyncio.sleep(4)
        await bot.send_photo(chat_id=user_id, photo=FSInputFile("gift.jpg"), caption=f"К сожалению, вы промахнулись"
                                                                                     "\n\n"
                                                                                    f"{html.blockquote('Но мы всё равно можем выдать вам приз за простое задание! Выберите, что хотите получить')}",
                             reply_markup=kb.gift_kb.as_markup())
    print(callback_query.data)


@dp.callback_query(lambda c: c.data in ("nft", "stars"), Form.played)
async def handle_gift_type(callback_query: CallbackQuery, state: FSMContext):
    await state.set_state(Form.choosed_gift)
    user_id = callback_query.from_user.id
    data = callback_query.data
    caption_worked = await utils.choose_worked()
    if data == "nft":
        await bot.send_photo(chat_id=user_id, photo=FSInputFile("gift.jpg"), caption=f"Вы выбрали случайный NFT"
                                                                                     "\n\n"
                                                                                     f"{html.blockquote('Для получения необходимо поставить лайк на комментарий из TikTok, с которого узнали обо мне и написать в ответ на него:')}"
                                                                                     "\n\n"
                                                                                     f"{caption_worked}"
                                                                                     "\n\n"
                                                                                     f"{html.bold('ПРИШЛИТЕ 1 СКРИНШОТ БОТУ')}")
    elif data == "stars":
        await bot.send_photo(chat_id=user_id, photo=FSInputFile("gift.jpg"), caption=f"Вы выбрали звёзды. Вам выпало {html.bold(str(random.randint(500, 1000)))} звёзд"
                                                                                     "\n\n"
                                                                                     f"{html.blockquote('Для получения необходимо поставить лайк на комментарий из TikTok, с которого узнали обо мне и написать в ответ на него:')}"
                                                                                     "\n\n"
                                                                                     f"{caption_worked}"
                                                                                     "\n\n"
                                                                                     f"{html.bold('ПРИШЛИТЕ 1 СКРИНШОТ БОТУ')}")


@dp.message(Form.choosed_gift)
async def handle_photo(message: Message, state: FSMContext):
    user_id = message.from_user.id
    lock = photo_locks[user_id]
    async with lock:
        caption_worked_2 = await utils.choose_worked_2()
        if message.photo:
            await state.set_state(Form.completed_step_1)
            await message.answer(text=html.bold(f'Отлично, Вы справились с первым заданием!'
                                                "\n\n"
                                                f'Вам надо написать 10 комментариев под любые видео из TikTok с текстом лайкая свои комментарии:'
                                                "\n\n"
                                                f'{caption_worked_2},'
                                                "\n\n"
                                                f'После чего отправьте 10 скриншотов'))
            await message.react(reaction=[ReactionTypeEmoji(emoji="❤️")])
        else:
            await message.answer(text="Пришлите скриншот")


# @dp.message(Form.completed_step_1)
# async def handle_photo_2(message: Message, state: FSMContext):
#     if not message.photo:
#         await message.answer(text="Отправляйте только скриншоты")
#     else:
#         data = await state.get_data()
#         count = data.get("screenshots_sent", 0)
#         count += 1
#         await state.update_data(screenshots_sent=count)
#         await message.answer(text=f"Скриншот {count} принят.\n\n"
#                                   f"Осталось - {10 - count}")
#
#         if count >= 10:
#             await state.update_data(screenshots_sent=0)
#             await state.set_state(Form.completed_step_2)
#             await asyncio.sleep(2)
#             await message.answer(text=f"Все скриншоты получены!\n\n{html.bold('Ожидайте отправки в течение 72-х часов.')}\n\n"
#                                       f"Можете продолжать писать комментарии и отправлять скриншоты. За каждые 10 скриншотов"
#                                       f" - 100 звёзд")
#     await bot.send_message(chat_id=utils.ADMIN_IDS[0], text=f"{message.media_group_id}")


@dp.message(Form.completed_step_1)
async def handle_photo_2(message: Message, state: FSMContext):
    user_id = message.from_user.id
    if not message.photo:
        await message.answer("Отправляйте только скриншоты")
        return

    lock = photo_locks[user_id]

    async with lock:
        data = await state.get_data()
        count = data.get("screenshots_sent", 0) + 1
        msg_id = data.get("last_bot_message_id", None)

        if msg_id:
            try:
                await bot.delete_message(chat_id=user_id, message_id=msg_id)
            except TelegramBadRequest:
                pass

        await state.update_data(screenshots_sent=count)

        msg = await message.answer(
            f"Скриншот {count} принят. "
            "\n\n"
            f"Осталось - {10 - count}"
        )
        await state.update_data(last_bot_message_id=msg.message_id)

        if count >= 10:
            await state.set_state(Form.completed_step_2)
            await state.update_data(screenshots_sent=0)

            await bot.send_message(chat_id=user_id, text="Отлично, Вы выполнили второе задание! Осталось выполнить третье задание: подписаться на канал", reply_markup=kb.channel_kb.as_markup())

            # await message.answer(
            #     "Все скриншоты получены!\n\n"
            #     "<b>Ожидайте отправки в течение 72-х часов.</b>\n\n"
            #     "<b>Можете продолжать писать комментарии и отправлять скриншоты. "
            #     "За каждые 10 комментариев - +100 звёзд </b>",
            #     parse_mode="HTML"
            # )
        try:
            await message.react(reaction=[ReactionTypeEmoji(emoji="❤️")])
        except Exception as e:
            print(e)


@dp.callback_query(lambda c: c.data, Form.completed_step_2)
async def handle_check_subscription(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.answer()
    user_id = callback_query.from_user.id

    checked = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
    status = checked.status

    data = await state.get_data()
    msg_id = data.get("msg_id", 0)

    try:
        await bot.delete_message(chat_id=user_id, message_id=msg_id)
    except TelegramBadRequest:
        pass

    if status not in ('left', 'kicked'):
        message = await bot.send_message(chat_id=user_id, text=
                "Вы выполнили все задания!\n\n"
                "<b>Ожидайте отправки в течение 72-х часов.</b>\n\n"
                "<b>Можете продолжать писать комментарии и отправлять скриншоты. "
                "За каждые 10 комментариев - +100 звёзд </b>",
                parse_mode="HTML")
        await state.set_state(Form.subscribed)
    else:
        message = await bot.send_message(chat_id=user_id, text="Вы не подписались на канал! Проверьте подписку и попробуйте заново", parse_mode="HTML")

    await state.update_data(msg_id=message.message_id)



@dp.message(Form.subscribed)
async def handle_new_photos(message: Message, state: FSMContext):
    user_id = message.from_user.id
    is_admin = await utils.is_admin(user_id)
    if not message.photo and not is_admin:
        await message.answer(text="Отправляйте только скриншоты")

    elif message.photo:
        lock = photo_locks[user_id]
        async with lock:
            data = await state.get_data()
            count = data.get("screenshots_sent", 0)
            msg_id = data.get("last_bot_message_id", None)

            if msg_id:
                try:
                    await bot.delete_message(chat_id=user_id, message_id=msg_id)
                except TelegramBadRequest:
                    pass

            count += 1
            await state.update_data(screenshots_sent=count)
            await message.answer(text=f"Скриншот {count} принят.\n\n"
                                      f"Осталось - {10 - count % 10}")
            await asyncio.sleep(0.1)

            if count % 10 == 0:
                try:
                    await bot.delete_message(chat_id=user_id, message_id=msg_id+1)
                except TelegramBadRequest:
                    pass
                await message.answer(
                    text=f"{html.bold('Спасибо за присланные скриншоты! Вы получили дополнительные 100 звёзд.')}")
            try:
                await message.react(reaction=[ReactionTypeEmoji(emoji="❤️")])
            except Exception as e:
                print(e)

    elif is_admin:
        if message.text == '/count':
            count = await db.get_count()
            await message.answer(text=f"{count}")


async def main():
    await dp.start_polling(bot)
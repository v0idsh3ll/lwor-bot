from aiogram.utils.keyboard import InlineKeyboardBuilder

start_kb = InlineKeyboardBuilder()
start_kb.button(text="🏀 Бросок в кольцо", callback_data="basket")
start_kb.button(text="🎯 Бросок в цель", callback_data="target")
start_kb.button(text="🎲 Бросок кубика", callback_data="cube")
start_kb.button(text="⚽ Удар мяча", callback_data="football")
start_kb.adjust(2)

gift_kb = InlineKeyboardBuilder()
gift_kb.button(text="🎁 NFT", callback_data='nft')
gift_kb.button(text="⭐ ЗВЁЗДЫ", callback_data='stars')
gift_kb.adjust(2)

channel_kb = InlineKeyboardBuilder()
channel_kb.button(text="Подписаться на канал", url='https://t.me/+ZlHSbvEZn5diN2Vk')
channel_kb.button(text="✅ Проверить", callback_data="check_subscription")
channel_kb.adjust(1)
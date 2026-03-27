import handlers, db

import asyncio

async def main():
    await db.init_db()
    from handlers import dp, bot
    await dp.start_polling(bot)

asyncio.run(main())
import aiosqlite

db = None

async def init_db():
    global db
    db = await aiosqlite.connect("bot.db")
    await db.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY);")
    await db.commit()


async def insert_user(user_id):
    await db.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?);", (user_id,))
    await db.commit()


async def get_count():
    async with await db.execute("SELECT COUNT(*) FROM users;") as cur:
        row = await cur.fetchone()
        if row:
            return row[0]
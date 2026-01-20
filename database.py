import aiosqlite
import datetime

DB_NAME = "bot.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                daily_photo_count INTEGER DEFAULT 0,
                last_photo_date TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                role TEXT,
                content TEXT,
                timestamp TEXT,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        """)
        await db.commit()

async def get_user_data(user_id: int, username: str):
    async with aiosqlite.connect(DB_NAME) as db:  # ← Исправлено: aiosqlite, а не aiosite
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                return dict(zip([c[0] for c in cursor.description], row))
            else:
                await db.execute(
                    "INSERT INTO users (user_id, username, daily_photo_count, last_photo_date) VALUES (?, ?, 0, ?)",
                    (user_id, username, datetime.date.today().isoformat())
                )
                await db.commit()
                return {
                    "user_id": user_id,
                    "username": username,
                    "daily_photo_count": 0,
                    "last_photo_date": datetime.date.today().isoformat()
                }

async def update_photo_count(user_id: int):
    today = datetime.date.today().isoformat()
    async with aiosqlite.connect(DB_NAME) as db:  # ← Исправлено
        async with db.execute("SELECT daily_photo_count, last_photo_date FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            if row is None:
                # Если пользователя нет — создаём
                await db.execute(
                    "INSERT INTO users (user_id, username, daily_photo_count, last_photo_date) VALUES (?, ?, 1, ?)",
                    (user_id, "unknown", today)
                )
                await db.commit()
                return True
            count, last_date = row
            if last_date != today:
                count = 0
            count += 1
            await db.execute(
                "UPDATE users SET daily_photo_count = ?, last_photo_date = ? WHERE user_id = ?",
                (count, today, user_id)
            )
            await db.commit()
            return count <= 3  # True — можно ещё фото

async def add_message_to_history(user_id: int, role: str, content: str):
    async with aiosqlite.connect(DB_NAME) as db:  # ← Исправлено
        await db.execute(
            "INSERT INTO chat_history (user_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            (user_id, role, content, datetime.datetime.now().isoformat())
        )
        # Оставляем только последние 10 сообщений
        await db.execute("""
            DELETE FROM chat_history WHERE id NOT IN (
                SELECT id FROM chat_history WHERE user_id = ? ORDER BY id DESC LIMIT 10
            )
        """, (user_id,))
        await db.commit()

async def get_chat_history(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:  # ← Исправлено
        async with db.execute("SELECT role, content FROM chat_history WHERE user_id = ? ORDER BY id", (user_id,)) as cursor:
            rows = await cursor.fetchall()
            return [{"role": role, "content": content} for role, content in rows]
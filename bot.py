import asyncio
import asyncpg
import gspread
from openpyxl import Workbook
from google.oauth2.service_account import Credentials

from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    FSInputFile
)
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.client.default import DefaultBotProperties


TOKEN = "API_TOKEN"
CHANNEL_ID = -100 #Channel id
DB_URL = "" #postgres url, example: postgres://user:password@host:port/database
ADMINS = [] #admin ids, example: [123456789, 987654321]

scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(
    "tgbot.json",
    scopes=scope
)

gs_client = gspread.authorize(creds)
sheet = gs_client.open("Telegrambot").sheet1

bot = Bot(
    TOKEN,
    default=DefaultBotProperties(parse_mode="HTML")
)

dp = Dispatcher()
pool = None


class Form(StatesGroup):
    name = State()
    phone = State()
    direction = State()
    tech = State()
    portfolio = State()


async def init_db():
    global pool
    pool = await asyncpg.create_pool(DB_URL)

    async with pool.acquire() as conn:
        await conn.execute("""
        CREATE TABLE IF NOT EXISTS applications(
            id SERIAL PRIMARY KEY,
            telegram_id BIGINT UNIQUE,
            name TEXT,
            phone TEXT,
            direction TEXT,
            tech TEXT,
            portfolio TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        )
        """)

        await conn.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id SERIAL PRIMARY KEY,
            telegram_id BIGINT UNIQUE,
            created_at TIMESTAMP DEFAULT NOW()
        )
        """)


async def save_user(tg_id):
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO users (telegram_id)
            VALUES ($1)
            ON CONFLICT (telegram_id) DO NOTHING
        """, tg_id)


async def save_app(data):
    async with pool.acquire() as conn:
        await conn.execute("""
        INSERT INTO applications
        (telegram_id,name,phone,direction,tech,portfolio)
        VALUES($1,$2,$3,$4,$5,$6)
        ON CONFLICT (telegram_id) DO NOTHING
        """,
        data["telegram_id"],
        data["name"],
        data["phone"],
        data["direction"],
        data["tech"],
        data["portfolio"]
        )


async def save_to_sheet(data):
    row = [
        data["name"],
        data["phone"],
        data["direction"],
        data["tech"],
        data["portfolio"],
        str(data["telegram_id"])
    ]
    sheet.append_row(row)


async def get_stats():
    async with pool.acquire() as conn:
        users = await conn.fetchval("SELECT COUNT(*) FROM users")
        apps = await conn.fetchval("SELECT COUNT(*) FROM applications")
        return users, apps


async def get_last():
    async with pool.acquire() as conn:
        return await conn.fetch("""
            SELECT id,name,phone,direction,tech
            FROM applications
            ORDER BY created_at DESC
            LIMIT 5
        """)


async def get_all():
    async with pool.acquire() as conn:
        return await conn.fetch("""
            SELECT name,phone,direction,tech,portfolio,created_at
            FROM applications
            ORDER BY created_at DESC
        """)


async def delete_app(app_id):
    async with pool.acquire() as conn:
        await conn.execute(
            "DELETE FROM applications WHERE id=$1",
            app_id
        )


@dp.message(CommandStart())
async def start(message: Message):
    await save_user(message.from_user.id)

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🚀 Ariza topshirish")]],
        resize_keyboard=True
    )

    await message.answer(
        "👋 Assalomu alaykum\nAriza topshirish uchun tugmani bosing.",
        reply_markup=kb
    )


@dp.message(F.text == "🚀 Ariza topshirish")
async def start_form(message: Message, state: FSMContext):
    await message.answer(
        "👤 Ism familiya kiriting",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Form.name)


@dp.message(Form.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📞 Telefon yuborish", request_contact=True)]],
        resize_keyboard=True
    )

    await message.answer("📱 Telefon yuboring", reply_markup=kb)
    await state.set_state(Form.phone)


@dp.message(Form.phone, F.contact)
async def get_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.contact.phone_number)

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Frontend"), KeyboardButton(text="Backend")],
            [KeyboardButton(text="Full Stack"), KeyboardButton(text="Mobile")],
            [KeyboardButton(text="UI/UX")]
        ],
        resize_keyboard=True
    )

    await message.answer("💻 Yo‘nalish tanlang", reply_markup=kb)
    await state.set_state(Form.direction)


@dp.message(Form.direction)
async def get_dir(message: Message, state: FSMContext):
    await state.update_data(direction=message.text)

    await message.answer(
        "🧠 Texnologiyalarni yozing",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(Form.tech)


@dp.message(Form.tech)
async def get_tech(message: Message, state: FSMContext):
    await state.update_data(tech=message.text)
    await message.answer("🔗 Portfolio link")
    await state.set_state(Form.portfolio)


@dp.message(Form.portfolio)
async def finish(message: Message, state: FSMContext):
    data = await state.update_data(
        portfolio=message.text,
        telegram_id=message.from_user.id
    )

    await save_app(data)
    await save_to_sheet(data)

    username = message.from_user.username
    if username:
        tg_user = f"@{username}"
    else:
        tg_user = f"<a href='tg://user?id={message.from_user.id}'>Profil</a>"

    text = f"""
<b>📢 YANGI ARIZA</b>

👤 {data['name']}
📞 {data['phone']}
💻 {data['direction']}
🧠 {data['tech']}
🔗 {data['portfolio']}
👨‍💻 {tg_user}
"""

    await bot.send_message(CHANNEL_ID, text)

    await message.answer("✅ Ariza yuborildi")
    await state.clear()


@dp.message(Command("admin"))
async def admin(message: Message):
    if message.from_user.id not in ADMINS:
        return

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Statistika")],
            [KeyboardButton(text="📋 Oxirgi arizalar")],
            [KeyboardButton(text="📤 Excel export")]
        ],
        resize_keyboard=True
    )

    await message.answer("⚙️ Admin panel", reply_markup=kb)


@dp.message(F.text == "📊 Statistika")
async def stats_panel(message: Message):
    if message.from_user.id not in ADMINS:
        return

    users, apps = await get_stats()

    await message.answer(
        f"📊 Bot statistikasi\n\n👥 Foydalanuvchilar: {users}\n📋 Arizalar: {apps}"
    )


@dp.message(F.text == "📋 Oxirgi arizalar")
async def last_panel(message: Message):
    if message.from_user.id not in ADMINS:
        return

    rows = await get_last()

    for r in rows:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🗑 O‘chirish", callback_data=f"del_{r['id']}")]
            ]
        )

        await message.answer(
            f"👤 {r['name']}\n📞 {r['phone']}\n💻 {r['direction']}",
            reply_markup=kb
        )


@dp.callback_query(F.data.startswith("del_"))
async def del_handler(call):
    if call.from_user.id not in ADMINS:
        return

    app_id = int(call.data.split("_")[1])
    await delete_app(app_id)

    await call.message.edit_text("✅ O‘chirildi")


@dp.message(F.text == "📤 Excel export")
async def excel(message: Message):
    if message.from_user.id not in ADMINS:
        return

    rows = await get_all()

    wb = Workbook()
    ws = wb.active
    ws.append(["Name", "Phone", "Direction", "Tech", "Portfolio", "Created"])

    for r in rows:
        ws.append([
            r["name"],
            r["phone"],
            r["direction"],
            r["tech"],
            r["portfolio"],
            str(r["created_at"])
        ])

    file = "applications.xlsx"
    wb.save(file)

    doc = FSInputFile(file)
    await message.answer_document(doc)


async def main():
    await init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
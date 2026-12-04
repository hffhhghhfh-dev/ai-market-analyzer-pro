import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

logging.basicConfig(
level=logging.INFO,
format="%(asctime)s - %(levelname)s - %(message)s"
)

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN) if TOKEN else None
dp = Dispatcher()

keyboard = ReplyKeyboardMarkup(
keyboard=[
[
KeyboardButton(text="📊 Анализ рынка"),
KeyboardButton(text="📈 Индикаторы")
],
[
KeyboardButton(text="🌍 Forex"),
KeyboardButton(text="₿ Crypto")
],
[
KeyboardButton(text="⚙️ Таймфреймы"),
KeyboardButton(text="ℹ️ Помощь")
]
],
resize_keyboard=True
)

@dp.message(CommandStart())
async def start(message: Message):
await message.answer(
"🚀 AI MARKET ANALYZER PRO\n\n"
"Добро пожаловать!\n\n"
"Я анализирую финансовые рынки с помощью "
"50+ технических индикаторов.\n\n"
"📊 Доступные таймфреймы:\n"
"M1 | M3 | M5 | M10 | M15 | M30\n\n"
"Выберите действие:",
reply_markup=keyboard
)

@dp.message(Command("help"))
async def help_command(message: Message):
await message.answer(
"ℹ️ AI MARKET ANALYZER PRO\n\n"
"Бот предназначен для технического анализа Forex "
"и криптовалют.\n\n"
"Используйте меню для выбора анализа."
)

@dp.message(lambda message: message.text == "📊 Анализ рынка")
async def market_analysis(message: Message):
await message.answer(
"📊 Анализ рынка\n\n"
"Модуль анализа подключается на следующем этапе.\n"
"Скоро здесь появятся реальные рыночные данные."
)

@dp.message(lambda message: message.text == "📈 Индикаторы")
async def indicators(message: Message):
await message.answer(
"📈 Технические индикаторы\n\n"
"Планируется анализ более 50 индикаторов."
)

@dp.message(lambda message: message.text == "🌍 Forex")
async def forex(message: Message):
await message.answer(
"🌍 FOREX\n\n"
"Выбран рынок Forex."
)

@dp.message(lambda message: message.text == "₿ Crypto")
async def crypto(message: Message):
await message.answer(
"₿ CRYPTO\n\n"
"Выбран рынок криптовалют."
)

@dp.message(lambda message: message.text == "⚙️ Таймфреймы")
async def timeframes(message: Message):
await message.answer(
"⚙️ Доступные таймфреймы:\n\n"
"1️⃣ M1\n"
"2️⃣ M3\n"
"3️⃣ M5\n"
"4️⃣ M10\n"
"5️⃣ M15\n"
"6️⃣ M30"
)

@dp.message(lambda message: message.text == "ℹ️ Помощь")
async def help_button(message: Message):
await help_command(message)

async def main():
if not TOKEN:
raise RuntimeError("BOT_TOKEN не установлен!")

await bot.delete_webhook(drop_pending_updates=True)

logging.info("AI MARKET ANALYZER PRO запущен!")

await dp.start_polling(bot)

if name == "main":
asyncio.run(main())￼Enter

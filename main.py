import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

from core.signal_engine import SignalEngine

=====================================

CONFIGURATION

=====================================

logging.basicConfig(
level=logging.INFO,
format="%(asctime)s - %(levelname)s - %(message)s"
)

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
raise RuntimeError("BOT_TOKEN не установлен!")

bot = Bot(token=TOKEN)
dp = Dispatcher()

engine = SignalEngine()

Настройки пользователей

user_settings = {}

=====================================

KEYBOARD

=====================================

keyboard = ReplyKeyboardMarkup(
keyboard=[
[
KeyboardButton(text="📊 Анализ рынка"),
KeyboardButton(text="💰 Выбрать пару")
],
[
KeyboardButton(text="⏱ Таймфреймы"),
KeyboardButton(text="📈 Индикаторы")
],
[
KeyboardButton(text="🌍 Forex"),
KeyboardButton(text="₿ Crypto")
],
[
KeyboardButton(text="ℹ️ Помощь")
]
],
resize_keyboard=True
)

=====================================

FORMAT SIGNAL

=====================================

def format_signal(result):

signal = result.get("signal", "NEUTRAL")

if signal == "BUY":
    emoji = "🟢"
    direction = "ПОКУПКА (BUY)"

elif signal == "SELL":
    emoji = "🔴"
    direction = "ПРОДАЖА (SELL)"

else:
    emoji = "🟡"
    direction = "НЕЙТРАЛЬНО"

text = (
    f"{emoji} <b>{direction}</b>\n"
    f"━━━━━━━━━━━━━━━━━━\n"
    f"💱 Пара: {result.get('symbol', 'N/A')}\n"
    f"⏱ Таймфрейм: {result.get('timeframe', 'N/A')}\n"
    f"📊 Тренд: {result.get('trend', 'N/A')}\n"
    f"💵 Цена: {result.get('price', 'N/A')}\n"
    f"📈 RSI: {result.get('rsi', 'N/A')}\n"
    f"📉 ADX: {result.get('adx', 'N/A')}\n"
    f"⚡ Сила сигнала: {result.get('strength', 0)}%\n"
    f"━━━━━━━━━━━━━━━━━━\n"
)

reasons = result.get("reasons", [])

if reasons:
    text += "\n<b>Причины анализа:</b>\n"

    for reason in reasons[:6]:
        text += f"• {reason}\n"

text += (
    "\n<i>Сила сигнала показывает согласованность "
    "индикаторов, а не вероятность выигрыша.</i>"
)

return text

=====================================

START

=====================================

@dp.message(CommandStart())
async def start(message: Message):

user_settings[message.from_user.id] = {
    "symbol": "BTC/USDT",
    "timeframes": ["M1", "M5", "M15"]
}

await message.answer(
    "🚀 <b>AI MARKET ANALYZER PRO</b>\n\n"
    "Добро пожаловать!\n\n"
    "📊 Реальные котировки Binance\n"
    "📈 50+ технических показателей\n"
    "🧠 Анализ тренда и объёма\n"
    "⚡ Мультитаймфреймовый анализ\n\n"
    "Выберите действие:",
    reply_markup=keyboard
)

=====================================

HELP

=====================================

@dp.message(Command("help"))
@dp.message(lambda message: message.text == "ℹ️ Помощь")
async def help_command(message: Message):

await message.answer(
    "ℹ️ <b>ПОМОЩЬ</b>\n\n"
    "📊 Анализ рынка — получить анализ.\n"
    "💰 Выбрать пару — выбрать криптовалюту.\n"
    "⏱ Таймфреймы — выбрать интервалы.\n"
    "📈 Индикаторы — список показателей.\n\n"
    "Команда /start — главное меню."
)

=====================================

SELECT CRYPTO

=====================================

@dp.message(lambda message: message.text == "💰 Выбрать пару")
async def select_pair(message: Message):

pair_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="BTC/USDT"),
            KeyboardButton(text="ETH/USDT")
        ],
        [
            KeyboardButton(text="BNB/USDT"),
            KeyboardButton(text="SOL/USDT")
        ],
        [
            KeyboardButton(text="⬅️ Главное меню")
        ]
    ],
    resize_keyboard=True
)

await message.answer(
    "💰 Выберите торговую пару:",
    reply_markup=pair_keyboard
)

@dp.message(
lambda message: message.text in [
"BTC/USDT",
"ETH/USDT",
"BNB/USDT",
"SOL/USDT"
]
)
async def set_pair(message: Message):

user_id = message.from_user.id

if user_id not in user_settings:
    user_settings[user_id] = {
        "symbol": "BTC/USDT",
        "timeframes": ["M1", "M5", "M15"]
    }

user_settings[user_id]["symbol"] = message.text

await message.answer(
    f"✅ Выбрана пара: {message.text}\n\n"
    "Теперь нажмите «📊 Анализ рынка»."
)

=====================================

TIMEFRAMES

=====================================

@dp.message(lambda message: message.text == "⏱ Таймфреймы")
async def timeframe_menu(message: Message):

await message.answer(
    "⏱ <b>Доступные таймфреймы:</b>\n\n"
    "M1 — 1 минута\n"
    "M3 — 3 минуты\n"
    "M5 — 5 минут\n"
    "M10 — 10 минут\n"
    "M15 — 15 минут\n"
    "M30 — 30 минут\n\n"
    "Сейчас для общего анализа используются "
    "M1, M5 и M15."
)

=====================================

INDICATORS

=====================================

@dp.message(lambda message: message.text == "📈 Индикаторы")
async def indicators_menu(message: Message):

await message.answer(
    "📈 <b>ТЕХНИЧЕСКИЕ ИНДИКАТОРЫ</b>\n\n"
    "• RSI\n"
    "• MACD\n"
    "• EMA / SMA\n"
    "• Bollinger Bands\n"
    "• Stochastic\n"
    "• ATR\n"
    "• ADX\n"
    "• CCI\n"
    "• Williams %R\n"
    "• OBV\n"
    "• CMF\n"
    "• MFI\n"
    "• VWAP\n"
    "• Ichimoku\n"
    "• Parabolic SAR\n"
    "• Aroon\n"
    "• Donchian Channels\n"
    "• Keltner Channels\n\n"
    "И другие технические показатели."
)

=====================================

MARKET ANALYSIS

=====================================

@dp.message(lambda message: message.text == "📊 Анализ рынка")
async def market_analysis(message: Message):

user_id = message.from_user.id

if user_id not in user_settings:
    user_settings[user_id] = {
        "symbol": "BTC/USDT",
        "timeframes": ["M1", "M5", "M15"]
    }

settings = user_settings[user_id]

symbol = settings["symbol"]
timeframes = settings["timeframes"]

status = await message.answer(
    "⏳ Получаю реальные котировки Binance...\n"
    "Проверяю индикаторы и анализирую рынок."
)

try:

    result = await engine.analyze_multiple_timeframes(
        symbol=symbol,
        timeframes=timeframes
    )

    if result.get("signal") == "ERROR":
        await status.edit_text(
            "❌ Ошибка анализа:\n"
            f"{result.get('message', 'Неизвестная ошибка')}"
        )
        return

    signal = result.get("signal", "NEUTRAL")

    if signal == "BUY":
        emoji = "🟢"
        direction = "BUY"

    elif signal == "SELL":
        emoji = "🔴"
        direction = "SELL"

    else:
        emoji = "🟡"
        direction = "NEUTRAL"

    text = (
        "🚀 <b>AI MARKET ANALYZER PRO</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"💱 Пара: {symbol}\n"
        f"{emoji} Итоговое направление: <b>{direction}</b>\n"
        f"📊 Согласованность: {result.get('agreement', 0)}%\n"
        "━━━━━━━━━━━━━━━━━━\n"
    )

    for timeframe, data in result.get(
        "timeframes", {}
    ).items():

        if data.get("signal") == "ERROR":
            text += (
                f"\n⚠️ <b>{timeframe}</b>\n"
                f"Ошибка: {data.get('message')}\n"
            )
            continue

        text += (
            f"\n⏱ <b>{timeframe}</b>\n"
            f"Направление: {data.get('signal')}\n"
            f"Тренд: {data.get('trend')}\n"
            f"Сила: {data.get('strength')}%\n"
            f"Цена: {data.get('price')}\n"
            f"RSI: {data.get('rsi')}\n"
            f"ADX: {data.get('adx')}\n"
        )

    text += (
        "\n━━━━━━━━━━━━━━━━━━\n"
        "⚠️ Аналитическая информация, "
        "не гарантия прибыльной сделки.\n"
        "Источник данных: Binance."
    )

    await status.edit_text(text)

except Exception as error:

    logging.exception("Market analysis failed")

    await status.edit_text(
        "❌ Не удалось выполнить анализ.\n"
        f"Причина: {str(error)[:500]}"
    )

=====================================

FOREX

=====================================

@dp.message(lambda message: message.text == "🌍 Forex")
async def forex_menu(message: Message):

await message.answer(
    "🌍 FOREX\n\n"
    "Источник Forex-котировок пока не подключён.\n"
    "Сейчас реальные данные доступны через Binance "
    "для криптовалют."
)

=====================================

CRYPTO

=====================================

@dp.message(lambda message: message.text == "₿ Crypto")
async def crypto_menu(message: Message):

await message.answer(
    "₿ CRYPTO\n\n"
    "Поддерживаемые пары:\n"
    "BTC/USDT\n"
    "ETH/USDT\n"
    "BNB/USDT\n"
    "SOL/USDT\n\n"
    "Выберите «💰 Выбрать пару»."
)

=====================================

BACK TO MENU

=====================================

@dp.message(lambda message: message.text == "⬅️ Главное меню")
async def back_to_menu(message: Message):

await message.answer(
    "Главное меню:",
    reply_markup=keyboard
)

=====================================

MAIN

=====================================

async def main():

logging.info("AI MARKET ANALYZER PRO starting...")

try:
    await dp.start_polling(bot)

finally:
    await engine.close()
    await bot.session.close()

if name == "main":
asyncio.run(main())

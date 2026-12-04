import asyncio
import logging
import os

from aiohttp import web

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)
from aiogram.webhook.aiohttp_server import (
    SimpleRequestHandler,
    setup_application
)

from core.signal_engine import SignalEngine


# ==============================
# CONFIGURATION
# ==============================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

TOKEN = os.getenv("BOT_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
PORT = int(os.getenv("PORT", "10000"))
BASE_URL = os.getenv("RENDER_EXTERNAL_URL")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN не установлен!")

if not BASE_URL:
    raise RuntimeError("RENDER_EXTERNAL_URL не установлен!")

if not WEBHOOK_SECRET:
    raise RuntimeError("WEBHOOK_SECRET не установлен!")

WEBHOOK_PATH = f"/webhook/{WEBHOOK_SECRET}"
WEBHOOK_URL = BASE_URL.rstrip("/") + WEBHOOK_PATH

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

dp = Dispatcher()
engine = SignalEngine()

user_settings = {}

CRYPTO_PAIRS = [
    "BTC/USDT",
    "ETH/USDT",
    "BNB/USDT",
    "SOL/USDT"
]

FOREX_PAIRS = [
    "EUR/GBP",
    "EUR/JPY",
    "GBP/JPY",
    "AUD/JPY",
    "EUR/CHF",
    "GBP/CHF",
    "EUR/USD",
    "GBP/USD",
    "USD/JPY",
    "USD/CHF",
    "USD/CAD",
    "AUD/USD",
    "NZD/USD"
]

TIMEFRAMES = ["M1", "M3", "M5", "M10", "M15", "M30"]


# ==============================
# KEYBOARD
# ==============================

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


def get_settings(user_id):
    if user_id not in user_settings:
        user_settings[user_id] = {
            "symbol": "BTC/USDT",
            "market": "crypto",
            "timeframes": ["M1", "M5", "M15"]
        }

    return user_settings[user_id]


# ==============================
# START
# ==============================

@dp.message(CommandStart())
async def start(message: Message):
    get_settings(message.from_user.id)

    await message.answer(
        "🚀 <b>AI MARKET ANALYZER PRO</b>\n\n"
        "Добро пожаловать!\n\n"
        "📊 Технический анализ рынка\n"
        "📈 Более 50 технических показателей\n"
        "🧠 Анализ тренда и объёма\n"
        "⚡ Анализ нескольких таймфреймов\n\n"
        "Выберите действие:",
        reply_markup=keyboard
    )


# ==============================
# HELP
# ==============================

@dp.message(Command("help"))
@dp.message(lambda m: m.text == "ℹ️ Помощь")
async def help_command(message: Message):
    await message.answer(
        "ℹ️ <b>ПОМОЩЬ</b>\n\n"
        "📊 Анализ рынка — анализ выбранной пары.\n"
        "💰 Выбрать пару — выбор инструмента.\n"
        "⏱ Таймфреймы — доступные интервалы.\n"
        "📈 Индикаторы — список показателей.\n"
        "🌍 Forex — валютные пары.\n"
        "₿ Crypto — криптовалюты."
    )


# ==============================
# CRYPTO MENU
# ==============================

@dp.message(lambda m: m.text == "₿ Crypto")
async def crypto_menu(message: Message):
    buttons = [
        [KeyboardButton(text=p)]
        for p in CRYPTO_PAIRS
    ]

    buttons.append([
        KeyboardButton(text="⬅️ Главное меню")
    ])

    await message.answer(
        "₿ <b>ВЫБЕРИТЕ КРИПТОВАЛЮТУ</b>",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=buttons,
            resize_keyboard=True
        )
    )


# ==============================
# FOREX MENU
# ==============================

@dp.message(lambda m: m.text == "🌍 Forex")
async def forex_menu(message: Message):
    buttons = [
        [KeyboardButton(text=p)]
        for p in FOREX_PAIRS
    ]

    buttons.append([
        KeyboardButton(text="⬅️ Главное меню")
    ])

    await message.answer(
        "🌍 <b>FOREX — 13 ВАЛЮТНЫХ ПАР</b>\n\n"
        "Выберите нужную пару:",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=buttons,
            resize_keyboard=True
        )
    )


# ==============================
# SELECT PAIR
# ==============================

@dp.message(
    lambda m: m.text in CRYPTO_PAIRS + FOREX_PAIRS
)
async def select_pair(message: Message):
    settings = get_settings(message.from_user.id)

    settings["symbol"] = message.text
    settings["market"] = (
        "forex" if message.text in FOREX_PAIRS else "crypto"
    )

    await message.answer(
        f"✅ Выбрана пара: <b>{message.text}</b>\n\n"
        "Нажмите «📊 Анализ рынка»."
    )


# ==============================
# TIMEFRAMES
# ==============================

@dp.message(lambda m: m.text == "⏱ Таймфреймы")
async def timeframe_menu(message: Message):
    settings = get_settings(message.from_user.id)

    buttons = [
        [
            KeyboardButton(text=tf)
            for tf in TIMEFRAMES[i:i + 2]
        ]
        for i in range(0, len(TIMEFRAMES), 2)
    ]

    buttons.append([
        KeyboardButton(text="⬅️ Главное меню")
    ])

    await message.answer(
        "⏱ <b>ВЫБЕРИТЕ ТАЙМФРЕЙМ</b>\n\n"
        "Доступно: M1, M3, M5, M10, M15, M30.\n"
        "Можно выбрать несколько интервалов.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=buttons,
            resize_keyboard=True
        )
    )


@dp.message(lambda m: m.text in TIMEFRAMES)
async def select_timeframe(message: Message):
    settings = get_settings(message.from_user.id)
    timeframe = message.text

    if timeframe in settings["timeframes"]:
        settings["timeframes"].remove(timeframe)
        action = "удалён"
    else:
        settings["timeframes"].append(timeframe)
        action = "добавлен"

    await message.answer(
        f"✅ Таймфрейм {timeframe} {action}.\n"
        f"Выбраны: {', '.join(settings['timeframes'])}"
    )


# ==============================
# INDICATORS
# ==============================

@dp.message(lambda m: m.text == "📈 Индикаторы")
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
        "• Keltner Channels"
    )


# ==============================
# MARKET ANALYSIS
# ==============================

@dp.message(lambda m: m.text == "📊 Анализ рынка")
async def market_analysis(message: Message):
    settings = get_settings(message.from_user.id)

    symbol = settings["symbol"]
    timeframes = settings["timeframes"]

    if not timeframes:
        await message.answer("Сначала выберите таймфреймы.")
        return

    if settings["market"] == "forex":
        await message.answer(
            "⚠️ Источник Forex-котировок ещё не подключён.\n"
            "Forex-анализ пока недоступен. "
            "Для него нужен отдельный поставщик данных."
        )
        return

    status = await message.answer(
        "⏳ Получаю котировки Binance...\n"
        "Провожу технический анализ."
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
        elif signal == "SELL":
            emoji = "🔴"
        else:
            emoji = "🟡"

        text = (
            "🚀 <b>AI MARKET ANALYZER PRO</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"💱 Пара: {symbol}\n"
            f"{emoji} Направление: <b>{signal}</b>\n"
            f"📊 Согласованность: {result.get('agreement', 0)}%\n"
            "━━━━━━━━━━━━━━━━━━\n"
        )

        for timeframe, data in result.get("timeframes", {}).items():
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
            "⚠️ Сила сигнала не является вероятностью выигрыша.\n"
            "Источник: Binance."
        )

        await status.edit_text(text)

    except Exception as error:
        logging.exception("Analysis error")
        await status.edit_text(
            "❌ Ошибка анализа:\n"
            f"{str(error)[:500]}"
        )


# ==============================
# BACK TO MENU
# ==============================

@dp.message(lambda m: m.text == "⬅️ Главное меню")
async def back_to_menu(message: Message):
    await message.answer(
        "Главное меню:",
        reply_markup=keyboard
    )


# ==============================
# WEBHOOK STARTUP
# ==============================

async def on_startup(bot: Bot):
    await bot.set_webhook(
        url=WEBHOOK_URL,
        secret_token=WEBHOOK_SECRET,
        allowed_updates=dp.resolve_used_update_types()
    )

    logging.info("Webhook установлен: %s", WEBHOOK_URL)


async def on_shutdown(bot: Bot):
    logging.info("Завершение работы бота")

    try:
        await engine.close()
    except Exception:
        logging.exception("Ошибка закрытия SignalEngine")


# ==============================
# WEB APPLICATION
# ==============================

def create_app():
    app = web.Application()

    webhook_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
        secret_token=WEBHOOK_SECRET
    )

    webhook_handler.register(
        app,
        path=WEBHOOK_PATH
    )

    setup_application(
        app,
        dp,
        bot=bot
    )

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    async def health(request):
        return web.json_response({
            "success": True,
            "status": "online",
            "service": "AI MARKET ANALYZER PRO"
        })

    app.router.add_get("/", health)
    app.router.add_get("/health", health)

    return app


if __name__ == "__main__":
    logging.info("AI MARKET ANALYZER PRO starting...")

    web.run_app(
        create_app(),
        host="0.0.0.0",
        port=PORT
    )

import asyncio
import logging
import html

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
Message,
CallbackQuery,
Update,
InlineKeyboardMarkup,
InlineKeyboardButton
)

from core.config import (
BOT_TOKEN,
PORT,
RENDER_EXTERNAL_URL,
WEBHOOK_SECRET,
CRYPTO_PAIRS,
FOREX_PAIRS,
TIMEFRAMES,
DEFAULT_TIMEFRAMES,
validate_config
)

from core.signal_engine import SignalEngine

logging.basicConfig(
level=logging.INFO,
format="%(asctime)s | %(levelname)s | %(message)s"
)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
engine = SignalEngine()

def main_keyboard():
return InlineKeyboardMarkup(inline_keyboard=[
[
InlineKeyboardButton(
text="₿ Криптовалюты",
callback_data="market:crypto"
)
],
[
InlineKeyboardButton(
text="💱 Forex",
callback_data="market:forex"
)
]
])

def pairs_keyboard(market):
pairs = CRYPTO_PAIRS if market == "crypto" else FOREX_PAIRS

buttons = []
row = []

for index, pair in enumerate(pairs):
    row.append(
        InlineKeyboardButton(
            text=pair,
            callback_data=f"pair:{market}:{index}"
        )
    )

    if len(row) == 2:
        buttons.append(row)
        row = []

if row:
    buttons.append(row)

buttons.append([
    InlineKeyboardButton(
        text="⬅️ Назад",
        callback_data="back:main"
    )
])

return InlineKeyboardMarkup(inline_keyboard=buttons)

def timeframe_keyboard(market, index):
return InlineKeyboardMarkup(inline_keyboard=[
[
InlineKeyboardButton(
text="M1",
callback_data=f"analyze:{market}:{index}:M1"
),
InlineKeyboardButton(
text="M3",
callback_data=f"analyze:{market}:{index}:M3"
)
],
[
InlineKeyboardButton(
text="M5",
callback_data=f"analyze:{market}:{index}:M5"
),
InlineKeyboardButton(
text="M10",
callback_data=f"analyze:{market}:{index}:M10"
)
],
[
InlineKeyboardButton(
text="M15",
callback_data=f"analyze:{market}:{index}:M15"
),
InlineKeyboardButton(
text="M30",
callback_data=f"analyze:{market}:{index}:M30"
)
],
[
InlineKeyboardButton(
text="📊 Анализ нескольких таймфреймов",
callback_data=f"multi:{market}:{index}"
)
],
[
InlineKeyboardButton(
text="⬅️ Назад",
callback_data=f"market:{market}"
)
]
])

def format_result(result):
signal = result.get("signal", "NEUTRAL")

labels = {
    "BUY": "🟢 ПОКУПКА (BUY)",
    "SELL": "🔴 ПРОДАЖА (SELL)",
    "NEUTRAL": "🟡 НЕЙТРАЛЬНО",
    "ERROR": "⚠️ ОШИБКА АНАЛИЗА"
}

lines = [
    f"<b>{html.escape(str(result.get('symbol', '')))}</b>",
    f"Таймфрейм: {html.escape(str(result.get('timeframe', '')))}",
    "",
    f"<b>Сигнал: {labels.get(signal, signal)}</b>"
]

if signal == "ERROR":
    lines.append(
        html.escape(str(result.get("message", "Неизвестная ошибка")))
    )
    return "\n".join(lines)

lines.extend([
    f"Сила сигнала: {result.get('strength', 0)}",
    f"Тренд: {html.escape(str(result.get('trend', 'Не определён')))}",
    f"Цена: {result.get('price', '—')}",
    f"RSI: {result.get('rsi', '—')}",
    f"ADX: {result.get('adx', '—')}",
    f"Голоса BUY: {result.get('buy_votes', 0)}",
    f"Голоса SELL: {result.get('sell_votes', 0)}"
])

reasons = result.get("reasons", [])

if reasons:
    lines.append("\n<b>Причины:</b>")
    for reason in reasons[:5]:
        lines.append(f"• {html.escape(str(reason))}")

return "\n".join(lines)

@dp.message(CommandStart())
async def start_handler(message: Message):
await message.answer(
"🤖 <b>AI MARKET ANALYZER PRO</b>\n\n"
"Выберите рынок для технического анализа:",
reply_markup=main_keyboard(),
parse_mode="HTML"
)

@dp.callback_query(F.data == "back:main")
async def back_main(callback: CallbackQuery):
await callback.message.edit_text(
"Выберите рынок:",
reply_markup=main_keyboard()
)
await callback.answer()

@dp.callback_query(F.data.startswith("market:"))
async def market_handler(callback: CallbackQuery):
market = callback.data.split(":")[1]

title = "₿ Криптовалюты" if market == "crypto" else "💱 Forex"

await callback.message.edit_text(
    f"{title}\n\nВыберите торговую пару:",
    reply_markup=pairs_keyboard(market)
)

await callback.answer()

@dp.callback_query(F.data.startswith("pair:"))
async def pair_handler(callback: CallbackQuery):
_, market, index_text = callback.data.split(":")
index = int(index_text)

pairs = CRYPTO_PAIRS if market == "crypto" else FOREX_PAIRS

if index < 0 or index >= len(pairs):
    await callback.answer("Неверная пара", show_alert=True)
    return

pair = pairs[index]

await callback.message.edit_text(
    f"📊 Пара: <b>{html.escape(pair)}</b>\n\n"
    "Выберите таймфрейм:",
    reply_markup=timeframe_keyboard(market, index),
    parse_mode="HTML"
)

await callback.answer()

@dp.callback_query(F.data.startswith("analyze:"))
async def analyze_handler(callback: CallbackQuery):
_, market, index_text, timeframe = callback.data.split(":")
index = int(index_text)

pairs = CRYPTO_PAIRS if market == "crypto" else FOREX_PAIRS

if index < 0 or index >= len(pairs) or timeframe not in TIMEFRAMES:
    await callback.answer("Неверные параметры", show_alert=True)
    return

pair = pairs[index]

await callback.answer("Анализирую рынок...")

await callback.message.edit_text(
    f"⏳ Анализирую {html.escape(pair)} ({timeframe})..."
)

result = await engine.analyze(
    symbol=pair,
    timeframe=timeframe,
    market=market
)

await callback.message.edit_text(
    format_result(result),
    reply_markup=timeframe_keyboard(market, index),
    parse_mode="HTML"
)

@dp.callback_query(F.data.startswith("multi:"))
async def multi_handler(callback: CallbackQuery):
_, market, index_text = callback.data.split(":")
index = int(index_text)

pairs = CRYPTO_PAIRS if market == "crypto" else FOREX_PAIRS

if index < 0 or index >= len(pairs):
    await callback.answer("Неверная пара", show_alert=True)
    return

pair = pairs[index]

await callback.answer("Запускаю комплексный анализ...")

await callback.message.edit_text(
    f"⏳ Анализирую {html.escape(pair)} на нескольких таймфреймах..."
)

result = await engine.analyze_multiple_timeframes(
    symbol=pair,
    timeframes=DEFAULT_TIMEFRAMES,
    market=market
)

signal = result.get("signal", "ERROR")

labels = {
    "BUY": "🟢 ПОКУПКА (BUY)",
    "SELL": "🔴 ПРОДАЖА (SELL)",
    "NEUTRAL": "🟡 НЕЙТРАЛЬНО",
    "ERROR": "⚠️ НЕТ ДАННЫХ"
}

lines = [
    f"<b>{html.escape(pair)}</b>",
    "",
    f"<b>Общий сигнал: {labels.get(signal, signal)}</b>",
    f"Согласие таймфреймов: {result.get('agreement', 0)}%",
    f"BUY: {result.get('buy_votes', 0)}",
    f"SELL: {result.get('sell_votes', 0)}",
    f"NEUTRAL: {result.get('neutral_votes', 0)}",
    "",
    "<b>Результаты:</b>"
]

for timeframe, item in result.get("timeframes", {}).items():
    item_signal = item.get("signal", "ERROR")
    lines.append(
        f"• {timeframe}: {labels.get(item_signal, item_signal)}"
    )

lines.extend([
    "",
    "<i>Согласие таймфреймов не является вероятностью выигрыша.</i>"
])

await callback.message.edit_text(
    "\n".join(lines),
    reply_markup=timeframe_keyboard(market, index),
    parse_mode="HTML"
)

async def webhook_handler(request):
if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
raise web.HTTPUnauthorized()

try:
    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    await dp.feed_update(bot, update)
except Exception:
    logging.exception("Ошибка обработки Telegram update")
    raise web.HTTPBadRequest()

return web.Response(text="OK")

async def on_startup(app):
webhook_url = f"{RENDER_EXTERNAL_URL.rstrip('/')}/webhook"

await bot.set_webhook(
    url=webhook_url,
    secret_token=WEBHOOK_SECRET
)

logging.info("Webhook установлен: %s", webhook_url)

async def on_shutdown(app):
try:
await bot.delete_webhook()
except Exception:
logging.exception("Не удалось удалить webhook")

try:
    await engine.close()
except Exception:
    logging.exception("Ошибка закрытия SignalEngine")

await bot.session.close()

def create_app():
app = web.Application()
app.router.add_post("/webhook", webhook_handler)
app.router.add_get("/", lambda request: web.Response(
text="AI MARKET ANALYZER PRO is online"
))

app.on_startup.append(on_startup)
app.on_shutdown.append(on_shutdown)

return app

if name == "main":
validate_config()

web.run_app(
    create_app(),
    host="0.0.0.0",
    port=PORT
)

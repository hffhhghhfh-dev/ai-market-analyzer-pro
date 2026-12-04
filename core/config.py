import os

# ==============================
# TELEGRAM
# ==============================

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# ==============================
# RENDER
# ==============================

PORT = int(os.getenv("PORT", "10000"))

RENDER_EXTERNAL_URL = os.getenv(
    "RENDER_EXTERNAL_URL",
    ""
)

WEBHOOK_SECRET = os.getenv(
    "WEBHOOK_SECRET",
    ""
)

# ==============================
# FOREX API
# ==============================

TWELVE_DATA_API_KEY = os.getenv(
    "TWELVE_DATA_API_KEY",
    ""
)

# ==============================
# CRYPTO
# ==============================

CRYPTO_EXCHANGE = "binance"

CRYPTO_PAIRS = [
    "BTC/USDT",
    "ETH/USDT",
    "BNB/USDT",
    "SOL/USDT",
]

# ==============================
# FOREX
# ==============================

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
    "NZD/USD",
]

# ==============================
# TIMEFRAMES
# ==============================

TIMEFRAMES = {
    "M1": "1min",
    "M3": "3min",
    "M5": "5min",
    "M10": "10min",
    "M15": "15min",
    "M30": "30min",
}

DEFAULT_TIMEFRAMES = [
    "M1",
    "M5",
    "M15",
]

# ==============================
# ANALYSIS
# ==============================

CANDLE_LIMIT = 250

MIN_CANDLES = 100

INDICATOR_COUNT = 50

# ==============================
# VALIDATION
# ==============================

def validate_config():
    if not BOT_TOKEN:
        raise RuntimeError(
            "Не установлена переменная BOT_TOKEN"
        )

    if not RENDER_EXTERNAL_URL:
        raise RuntimeError(
            "Не установлена переменная RENDER_EXTERNAL_URL"
        )

    if not WEBHOOK_SECRET:
        raise RuntimeError(
            "Не установлена переменная WEBHOOK_SECRET"
        )

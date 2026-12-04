import logging
from datetime import datetime, timezone

import aiohttp
import pandas as pd

from core.config import (
TWELVE_DATA_API_KEY,
FOREX_PAIRS,
TIMEFRAMES,
CANDLE_LIMIT,
MIN_CANDLES
)

class ForexDataProvider:
BASE_URL = "https://api.twelvedata.com/time_series"

def __init__(self):
    self.session = None

async def initialize(self):
    if self.session is None or self.session.closed:
        timeout = aiohttp.ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(timeout=timeout)

async def fetch_ohlcv(self, symbol, timeframe="M1", limit=None):
    if not TWELVE_DATA_API_KEY:
        raise RuntimeError(
            "Не настроен TWELVE_DATA_API_KEY в Render"
        )

    if symbol not in FOREX_PAIRS:
        raise ValueError(f"Forex-пара {symbol} не разрешена")

    if timeframe not in TIMEFRAMES:
        raise ValueError(
            f"Неподдерживаемый таймфрейм: {timeframe}"
        )

    await self.initialize()

    limit = limit or CANDLE_LIMIT
    interval = TIMEFRAMES[timeframe]

    params = {
        "symbol": symbol,
        "interval": interval,
        "outputsize": min(limit + 10, 5000),
        "timezone": "UTC",
        "apikey": TWELVE_DATA_API_KEY
    }

    async with self.session.get(
        self.BASE_URL,
        params=params
    ) as response:

        if response.status != 200:
            raise RuntimeError(
                f"Twelve Data HTTP ошибка: {response.status}"
            )

        data = await response.json()

    if "values" not in data:
        message = data.get(
            "message",
            data.get("code", "Неизвестная ошибка Twelve Data")
        )
        raise RuntimeError(str(message))

    df = pd.DataFrame(data["values"])

    if df.empty:
        raise RuntimeError("Twelve Data не вернул свечи")

    df["datetime"] = pd.to_datetime(
        df["datetime"],
        utc=True,
        errors="coerce"
    )

    for column in ["open", "high", "low", "close"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    if "volume" not in df.columns:
        df["volume"] = 0
    else:
        df["volume"] = pd.to_numeric(
            df["volume"],
            errors="coerce"
        ).fillna(0)

    df = df.dropna(
        subset=["datetime", "open", "high", "low", "close"]
    )

    df = df.sort_values("datetime")
    df = df.drop_duplicates(
        subset=["datetime"],
        keep="last"
    )

    # Оставляем только полностью закрытые свечи.
    interval_minutes = int(
        interval.replace("min", "")
    )

    now = pd.Timestamp(datetime.now(timezone.utc))

    candle_close_times = (
        df["datetime"]
        + pd.Timedelta(minutes=interval_minutes)
    )

    df = df[candle_close_times <= now]

    df = df.tail(limit)

    if len(df) < MIN_CANDLES:
        raise RuntimeError(
            f"Недостаточно Forex-свечей: {len(df)}. "
            f"Требуется минимум {MIN_CANDLES}."
        )

    return df.reset_index(drop=True)

async def close(self):
    if self.session is not None and not self.session.closed:
        await self.session.close()
        self.session = None

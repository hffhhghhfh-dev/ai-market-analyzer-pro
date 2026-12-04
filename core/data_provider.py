import logging

import ccxt.async_support as ccxt
import pandas as pd

from core.config import CRYPTO_EXCHANGE, CANDLE_LIMIT, MIN_CANDLES

class MarketDataProvider:
def init(self):
self.exchange = None

async def initialize(self):
    if self.exchange is not None:
        return

    exchange_class = getattr(ccxt, CRYPTO_EXCHANGE)

    self.exchange = exchange_class({
        "enableRateLimit": True,
        "timeout": 20000,
        "options": {
            "defaultType": "spot"
        }
    })

    await self.exchange.load_markets()
    logging.info("Binance подключён")

async def fetch_ohlcv(self, symbol, timeframe="M1", limit=None):
    await self.initialize()

    limit = limit or CANDLE_LIMIT

    timeframe_map = {
        "M1": "1m",
        "M3": "3m",
        "M5": "5m",
        "M15": "15m",
        "M30": "30m"
    }

    if symbol not in self.exchange.markets:
        raise ValueError(f"Пара {symbol} не найдена на Binance")

    if timeframe == "M10":
        raw_timeframe = "5m"
        raw_limit = min(limit * 2 + 10, 1000)
    elif timeframe in timeframe_map:
        raw_timeframe = timeframe_map[timeframe]
        raw_limit = min(limit + 5, 1000)
    else:
        raise ValueError(f"Неподдерживаемый таймфрейм: {timeframe}")

    raw = await self.exchange.fetch_ohlcv(
        symbol,
        timeframe=raw_timeframe,
        limit=raw_limit
    )

    if not raw:
        raise RuntimeError("Binance не вернул данные")

    df = pd.DataFrame(
        raw,
        columns=[
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]
    )

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        unit="ms",
        utc=True
    )

    df = df.set_index("timestamp")
    df = df[~df.index.duplicated(keep="last")]

    for column in ["open", "high", "low", "close", "volume"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.dropna()

    # Убираем последнюю незакрытую свечу.
    if len(df) > 1:
        df = df.iloc[:-1]

    # Binance не предоставляет M10 напрямую.
    # Формируем M10 из двух свечей M5.
    if timeframe == "M10":
        df = df.resample(
            "10min",
            label="left",
            closed="left"
        ).agg({
            "open": "first",
            "high": "max",
            "low": "min",
            "close": "last",
            "volume": "sum"
        })

        df = df.dropna()

        if len(df) > 1:
            df = df.iloc[:-1]

    df = df.tail(limit)

    if len(df) < MIN_CANDLES:
        raise RuntimeError(
            f"Недостаточно свечей: получено {len(df)}, "
            f"нужно минимум {MIN_CANDLES}"
        )

    df = df.reset_index()

    return df

async def test_connection(self):
    await self.initialize()
    ticker = await self.exchange.fetch_ticker("BTC/USDT")
    return ticker

async def close(self):
    if self.exchange is not None:
        await self.exchange.close()
        self.exchange = None

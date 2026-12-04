import asyncio
import logging

import ccxt.async_support as ccxt
import pandas as pd

from core.config import (
    CRYPTO_EXCHANGE,
    CANDLE_LIMIT,
    TIMEFRAMES
)


class MarketDataProvider:

    def __init__(self):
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

    async def fetch_ohlcv(
        self,
        symbol,
        timeframe="M1",
        limit=None
    ):
        await self.initialize()

        if timeframe not in TIMEFRAMES:
            raise ValueError(
                f"Неизвестный таймфрейм: {timeframe}"
            )

        limit = limit or CANDLE_LIMIT

        if not self.exchange.markets.get(symbol):
            raise ValueError(
                f"Пара {symbol} не найдена на Binance"
            )

        exchange_timeframe = TIMEFRAMES[timeframe]

        if timeframe == "M10":
            raw = await self.exchange.fetch_ohlcv(
                symbol,
                timeframe="5m",
                limit=limit + 5
            )
        else:
            raw = await self.exchange.fetch_ohlcv(
                symbol,
                timeframe=exchange_timeframe,
                limit=limit
            )

        if not raw:
            raise ValueError("Binance не вернул котировки")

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

        if timeframe == "M10":
            df = df.resample("10min").agg({
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
                "volume": "sum"
            }).dropna()

        df = df.iloc[:-1]

        if len(df) < 100:
            raise ValueError(
                "Недостаточно свечей для анализа"
            )

        return df.tail(limit)

    async def test_connection(self):
        try:
            await self.initialize()
            await self.exchange.fetch_time()
            return True
        except Exception:
            logging.exception("Ошибка подключения Binance")
            return False

    async def close(self):
        if self.exchange is not None:
            await self.exchange.close()
            self.exchange = None

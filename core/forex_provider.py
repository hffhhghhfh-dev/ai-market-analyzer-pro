import logging

import aiohttp
import pandas as pd

from core.config import (
    TWELVE_DATA_API_KEY,
    FOREX_PAIRS,
    TIMEFRAMES,
    CANDLE_LIMIT
)


class ForexDataProvider:

    BASE_URL = "https://api.twelvedata.com/time_series"

    def __init__(self):
        self.session = None

    async def initialize(self):
        if not TWELVE_DATA_API_KEY:
            raise RuntimeError(
                "Не установлен TWELVE_DATA_API_KEY"
            )

        if self.session is None or self.session.closed:
            timeout = aiohttp.ClientTimeout(total=30)

            self.session = aiohttp.ClientSession(
                timeout=timeout
            )

    async def fetch_ohlcv(
        self,
        symbol,
        timeframe="M1",
        limit=None
    ):
        await self.initialize()

        if symbol not in FOREX_PAIRS:
            raise ValueError(
                f"Forex-пара {symbol} не разрешена"
            )

        if timeframe not in TIMEFRAMES:
            raise ValueError(
                f"Неизвестный таймфрейм: {timeframe}"
            )

        interval = TIMEFRAMES[timeframe]
        limit = limit or CANDLE_LIMIT

        params = {
            "symbol": symbol,
            "interval": interval,
            "outputsize": limit,
            "apikey": TWELVE_DATA_API_KEY,
            "format": "JSON"
        }

        async with self.session.get(
            self.BASE_URL,
            params=params
        ) as response:

            data = await response.json()

            if response.status != 200:
                raise RuntimeError(
                    f"Twelve Data HTTP {response.status}: {data}"
                )

        if "values" not in data:
            message = data.get(
                "message",
                data.get("status", "Нет данных")
            )

            raise RuntimeError(
                f"Twelve Data: {message}"
            )

        df = pd.DataFrame(data["values"])

        required = [
            "datetime",
            "open",
            "high",
            "low",
            "close"
        ]

        for column in required:
            if column not in df.columns:
                raise RuntimeError(
                    f"Отсутствует колонка {column}"
                )

        df["datetime"] = pd.to_datetime(
            df["datetime"],
            utc=True
        )

        for column in ["open", "high", "low", "close"]:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        if "volume" in df.columns:
            df["volume"] = pd.to_numeric(
                df["volume"],
                errors="coerce"
            ).fillna(0)
        else:
            df["volume"] = 0

        df = df.dropna(
            subset=["datetime", "open", "high", "low", "close"]
        )

        df = df.sort_values("datetime")

        df = df.drop_duplicates(
            subset=["datetime"]
        )

        df = df.set_index("datetime")

        # Исключаем последнюю, потенциально незакрытую свечу.
        if len(df) > 1:
            df = df.iloc[:-1]

        if len(df) < 100:
            raise RuntimeError(
                f"Недостаточно Forex-свечей: {len(df)}"
            )

        return df.tail(limit)

    async def test_connection(self):
        try:
            await self.fetch_ohlcv(
                "EUR/USD",
                "M1",
                120
            )

            return True

        except Exception:
            logging.exception(
                "Ошибка подключения Twelve Data"
            )

            return False

    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()
            self.session = None

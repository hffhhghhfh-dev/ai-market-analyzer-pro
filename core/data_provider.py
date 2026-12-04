import asyncio
import logging

import ccxt.async_support as ccxt
import pandas as pd

logger = logging.getLogger(name)

class MarketDataProvider:

TIMEFRAMES = {
    "M1": "1m",
    "M3": "3m",
    "M5": "5m",
    "M10": "10m",
    "M15": "15m",
    "M30": "30m"
}

RESAMPLE_BASE = {
    "10m": "5m"
}

def __init__(self):
    self.exchange = ccxt.binance({
        "enableRateLimit": True,
        "timeout": 20000,
        "options": {
            "defaultType": "spot"
        }
    })

async def initialize(self):
    """Загружает информацию о рынках."""
    await self.exchange.load_markets()
    logger.info("Binance market data provider initialized")

async def close(self):
    """Закрывает соединение."""
    await self.exchange.close()

async def get_ohlcv(
    self,
    symbol="BTC/USDT",
    timeframe="M1",
    limit=250
):
    """
    Получает реальные свечи Binance.

    Возвращает DataFrame:
    timestamp, open, high, low, close, volume
    """

    if timeframe not in self.TIMEFRAMES:
        raise ValueError(
            f"Неподдерживаемый таймфрейм: {timeframe}"
        )

    if not isinstance(limit, int) or limit < 2 or limit > 1000:
        raise ValueError("limit должен быть от 2 до 1000")

    if not self.exchange.markets:
        await self.initialize()

    if symbol not in self.exchange.markets:
        raise ValueError(
            f"Торговая пара {symbol} не найдена на Binance"
        )

    target_timeframe = self.TIMEFRAMES[timeframe]

    supported = self.exchange.timeframes or {}

    if target_timeframe in supported:
        candles = await self.exchange.fetch_ohlcv(
            symbol,
            timeframe=target_timeframe,
            limit=limit + 1
        )

        df = self._to_dataframe(candles)

    else:
        base_timeframe = self.RESAMPLE_BASE.get(
            target_timeframe
        )

        if base_timeframe is None:
            raise ValueError(
                f"Binance не поддерживает {target_timeframe}"
            )

        multiplier = (
            self._minutes(target_timeframe)
            // self._minutes(base_timeframe)
        )

        candles = await self.exchange.fetch_ohlcv(
            symbol,
            timeframe=base_timeframe,
            limit=limit * multiplier + multiplier
        )

        df = self._to_dataframe(candles)

        df = self._resample(
            df,
            target_timeframe
        )

    if df.empty:
        raise RuntimeError("Биржа не вернула рыночные данные")

    # Последняя свеча может быть ещё не закрыта.
    df = df.iloc[:-1].tail(limit).reset_index(drop=True)

    if len(df) < 60:
        raise RuntimeError(
            f"Недостаточно закрытых свечей: {len(df)}"
        )

    return df

@staticmethod
def _to_dataframe(candles):
    columns = [
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    return pd.DataFrame(
        candles,
        columns=columns
    )

@staticmethod
def _minutes(timeframe):
    return int(timeframe.replace("m", ""))

@staticmethod
def _resample(df, timeframe):
    """Формирует свечи из более мелкого интервала."""

    if df.empty:
        return df

    df = df.copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        unit="ms",
        utc=True
    )

    df = df.set_index("timestamp")

    minutes = int(timeframe.replace("m", ""))

    result = df.resample(
        f"{minutes}min",
        origin="start_day",
        label="left",
        closed="left"
    ).agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum"
    })

    result = result.dropna()

    result = result.reset_index()

    result["timestamp"] = (
        result["timestamp"].astype("int64") // 10**6
    )

    return result

async def test_connection():
"""Проверка подключения и получения котировок."""

provider = MarketDataProvider()

try:
    await provider.initialize()

    df = await provider.get_ohlcv(
        symbol="BTC/USDT",
        timeframe="M1",
        limit=100
    )

    print("Подключение успешно!")
    print(df.tail())

except Exception as error:
    logger.exception("Ошибка получения котировок: %s", error)

finally:
    await provider.close()

if name == "main":
asyncio.run(test_connection())￼Enter asyncio
import logging

import ccxt.async_support as ccxt
import pandas as pd

logger = logging.getLogger(name)

class MarketDataProvider:

TIMEFRAMES = {
    "M1": "1m",
    "M3": "3m",
    "M5": "5m",
    "M10": "10m",
    "M15": "15m",
    "M30": "30m"
}

RESAMPLE_BASE = {
    "10m": "5m"
}

def __init__(self):
    self.exchange = ccxt.binance({
        "enableRateLimit": True,
        "timeout": 20000,
        "options": {
            "defaultType": "spot"
        }
    })

async def initialize(self):
    """Загружает информацию о рынках."""
    await self.exchange.load_markets()
    logger.info("Binance market data provider initialized")

async def close(self):
    """Закрывает соединение."""
    await self.exchange.close()

async def get_ohlcv(
    self,
    symbol="BTC/USDT",
    timeframe="M1",
    limit=250
):
    """
    Получает реальные свечи Binance.

    Возвращает DataFrame:
    timestamp, open, high, low, close, volume
    """

    if timeframe not in self.TIMEFRAMES:
        raise ValueError(
            f"Неподдерживаемый таймфрейм: {timeframe}"
        )

    if not isinstance(limit, int) or limit < 2 or limit > 1000:
        raise ValueError("limit должен быть от 2 до 1000")

    if not self.exchange.markets:
        await self.initialize()

    if symbol not in self.exchange.markets:
        raise ValueError(
            f"Торговая пара {symbol} не найдена на Binance"
        )

    target_timeframe = self.TIMEFRAMES[timeframe]

    supported = self.exchange.timeframes or {}

    if target_timeframe in supported:
        candles = await self.exchange.fetch_ohlcv(
            symbol,
            timeframe=target_timeframe,
            limit=limit + 1
        )

        df = self._to_dataframe(candles)

    else:
        base_timeframe = self.RESAMPLE_BASE.get(
            target_timeframe
        )

        if base_timeframe is None:
            raise ValueError(
                f"Binance не поддерживает {target_timeframe}"
            )

        multiplier = (
            self._minutes(target_timeframe)
            // self._minutes(base_timeframe)
        )

        candles = await self.exchange.fetch_ohlcv(
            symbol,
            timeframe=base_timeframe,
            limit=limit * multiplier + multiplier
        )

        df = self._to_dataframe(candles)

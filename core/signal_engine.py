import logging
import asyncio

from core.data_provider import MarketDataProvider
from core.indicators import add_indicators
from core.analyzer import analyze_market

logger = logging.getLogger(name)

class SignalEngine:

def __init__(self):
    self.provider = MarketDataProvider()
    self.initialized = False

async def initialize(self):
    if not self.initialized:
        await self.provider.initialize()
        self.initialized = True

async def close(self):
    if self.initialized:
        await self.provider.close()
        self.initialized = False

async def analyze(
    self,
    symbol="BTC/USDT",
    timeframe="M1"
):
    """
    Получает котировки, рассчитывает индикаторы
    и формирует аналитический сигнал.
    """

    try:
        await self.initialize()

        df = await self.provider.get_ohlcv(
            symbol=symbol,
            timeframe=timeframe,
            limit=250
        )

        # Расчёт технических индикаторов.
        df = add_indicators(df)

        # Анализ рынка.
        result = analyze_market(df)

        result["symbol"] = symbol
        result["timeframe"] = timeframe
        result["candles"] = len(df)
        result["source"] = "Binance"

        return result

    except Exception as error:
        logger.exception("Ошибка анализа рынка")

        return {
            "signal": "ERROR",
            "strength": 0,
            "symbol": symbol,
            "timeframe": timeframe,
            "message": str(error)
        }

async def analyze_multiple_timeframes(
    self,
    symbol="BTC/USDT",
    timeframes=None
):
    """
    Сравнивает сигналы на нескольких таймфреймах.
    """

    if timeframes is None:
        timeframes = ["M1", "M5", "M15"]

    results = {}

    try:
        await self.initialize()

        for timeframe in timeframes:

            result = await self.analyze(
                symbol=symbol,
                timeframe=timeframe
            )

            results[timeframe] = result

        valid_results = [
            result
            for result in results.values()
            if result.get("signal") in ["BUY", "SELL"]
        ]

        buy_count = sum(
            1 for result in valid_results
            if result["signal"] == "BUY"
        )

        sell_count = sum(
            1 for result in valid_results
            if result["signal"] == "SELL"
        )

        if buy_count > sell_count:
            final_signal = "BUY"

        elif sell_count > buy_count:
            final_signal = "SELL"

        else:
            final_signal = "NEUTRAL"

        agreement = 0

        if valid_results:
            agreement = round(
                max(buy_count, sell_count)
                / len(valid_results) * 100,
                2
            )

        return {
            "symbol": symbol,
            "signal": final_signal,
            "agreement": agreement,
            "buy_count": buy_count,
            "sell_count": sell_count,
            "timeframes": results,
            "message": (
                "Мультитаймфреймовый анализ завершён. "
                "Согласованность сигналов не является "
                "вероятностью прибыльной сделки."
            )
        }

    except Exception as error:
        logger.exception("Ошибка мультитаймфреймового анализа")

        return {
            "symbol": symbol,
            "signal": "ERROR",
            "message": str(error),
            "timeframes": results
        }

async def test_signal_engine():

engine = SignalEngine()

try:
    result = await engine.analyze_multiple_timeframes(
        symbol="BTC/USDT",
        timeframes=["M1", "M5", "M15"]
    )

    print("\n========== AI MARKET ANALYZER PRO ==========")

    print("Пара:", result.get("symbol"))
    print("Сигнал:", result.get("signal"))
    print("Согласованность:", result.get("agreement"), "%")

    for timeframe, data in result.get(
        "timeframes", {}
    ).items():

        print("\nТаймфрейм:", timeframe)
        print("Сигнал:", data.get("signal"))
        print("Сила:", data.get("strength"))
        print("Тренд:", data.get("trend"))
        print("Цена:", data.get("price"))

    print("\n============================================")

finally:
    await engine.close()

if name == "main":
asyncio.run(test_signal_engine())

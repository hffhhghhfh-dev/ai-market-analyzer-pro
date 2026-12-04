from core.data_provider import MarketDataProvider
from core.forex_provider import ForexDataProvider
from core.indicators import add_indicators
from core.analyzer import analyze_market

class SignalEngine:
def init(self):
self.crypto_provider = MarketDataProvider()
self.forex_provider = ForexDataProvider()

async def analyze(self, symbol, timeframe, market="crypto"):
    if market == "forex":
        provider = self.forex_provider
        source = "Twelve Data"
    else:
        provider = self.crypto_provider
        source = "Binance"

    try:
        df = await provider.fetch_ohlcv(
            symbol=symbol,
            timeframe=timeframe
        )

        df = add_indicators(df)
        result = analyze_market(df)

        result["symbol"] = symbol
        result["timeframe"] = timeframe
        result["market"] = market
        result["source"] = source

        return result

    except Exception as error:
        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "market": market,
            "signal": "ERROR",
            "message": str(error)
        }

async def analyze_multiple_timeframes(
    self,
    symbol,
    timeframes,
    market="crypto"
):
    results = {}

    for timeframe in timeframes:
        results[timeframe] = await self.analyze(
            symbol=symbol,
            timeframe=timeframe,
            market=market
        )

    valid_results = [
        result for result in results.values()
        if result.get("signal") in ("BUY", "SELL", "NEUTRAL")
    ]

    buy_votes = sum(
        1 for result in valid_results
        if result["signal"] == "BUY"
    )

    sell_votes = sum(
        1 for result in valid_results
        if result["signal"] == "SELL"
    )

    neutral_votes = sum(
        1 for result in valid_results
        if result["signal"] == "NEUTRAL"
    )

    total = len(valid_results)

    if total == 0:
        overall_signal = "ERROR"
        agreement = 0
    else:
        if buy_votes > total / 2:
            overall_signal = "BUY"
        elif sell_votes > total / 2:
            overall_signal = "SELL"
        else:
            overall_signal = "NEUTRAL"

        agreement = round(
            max(buy_votes, sell_votes, neutral_votes)
            / total * 100,
            1
        )

    return {
        "symbol": symbol,
        "market": market,
        "signal": overall_signal,
        "agreement": agreement,
        "buy_votes": buy_votes,
        "sell_votes": sell_votes,
        "neutral_votes": neutral_votes,
        "total_timeframes": total,
        "timeframes": results
    }

async def close(self):
    await self.crypto_provider.close()
    await self.forex_provider.close()

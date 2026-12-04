import pandas as pd
import numpy as np

def safe_value(row, name, default=None):
"""Безопасно получает числовое значение индикатора."""
value = row.get(name, default)

try:
    value = float(value)

    if not np.isfinite(value):
        return default

    return value

except (TypeError, ValueError):
    return default

def analyze_market(df: pd.DataFrame) -> dict:
"""
Анализирует рынок на основе технических индикаторов.

Возвращает:
BUY, SELL или NEUTRAL,
силу сигнала, тренд и дополнительные показатели.
"""

if df is None or len(df) < 60:
    return {
        "signal": "NEUTRAL",
        "strength": 0,
        "trend": "UNKNOWN",
        "message": "Недостаточно рыночных данных."
    }

df = df.copy()

required = ["open", "high", "low", "close", "volume"]

for column in required:
    if column not in df.columns:
        return {
            "signal": "NEUTRAL",
            "strength": 0,
            "trend": "UNKNOWN",
            "message": f"Отсутствует колонка {column}."
        }

row = df.iloc[-1]
previous = df.iloc[-2]

buy_score = 0
sell_score = 0
total_weight = 0

reasons = []

def vote(condition_buy, condition_sell, weight, description):
    nonlocal buy_score, sell_score, total_weight

    total_weight += weight

    if condition_buy:
        buy_score += weight
        reasons.append(f"BUY: {description}")

    elif condition_sell:
        sell_score += weight
        reasons.append(f"SELL: {description}")

# =====================================
# 1. TREND ANALYSIS
# =====================================

ema9 = safe_value(row, "EMA_9")
ema21 = safe_value(row, "EMA_21")
ema50 = safe_value(row, "EMA_50")
ema200 = safe_value(row, "EMA_200")

close = safe_value(row, "close")

if ema9 is not None and ema21 is not None:
    vote(
        ema9 > ema21,
        ema9 < ema21,
        3,
        "EMA 9 / EMA 21"
    )

if ema21 is not None and ema50 is not None:
    vote(
        ema21 > ema50,
        ema21 < ema50,
        2,
        "EMA 21 / EMA 50"
    )

if ema50 is not None and ema200 is not None:
    vote(
        ema50 > ema200,
        ema50 < ema200,
        3,
        "EMA 50 / EMA 200"
    )

if close is not None and ema50 is not None:
    vote(
        close > ema50,
        close < ema50,
        2,
        "Цена относительно EMA 50"
    )

# =====================================
# 2. RSI ANALYSIS
# =====================================

rsi = safe_value(row, "RSI_14")

if rsi is not None:
    vote(
        50 < rsi < 70,
        30 < rsi < 50,
        2,
        f"RSI 14 = {rsi:.2f}"
    )

    if rsi >= 70:
        reasons.append("RSI: зона перекупленности")

    elif rsi <= 30:
        reasons.append("RSI: зона перепроданности")

# =====================================
# 3. MACD
# =====================================

macd = safe_value(row, "MACD")
macd_signal = safe_value(row, "MACD_SIGNAL")
macd_hist = safe_value(row, "MACD_HIST")

if macd is not None and macd_signal is not None:
    vote(
        macd > macd_signal,
        macd < macd_signal,
        3,
        "MACD"
    )

if macd_hist is not None:
    previous_hist = safe_value(previous, "MACD_HIST")

    if previous_hist is not None:
        vote(
            macd_hist > 0 and macd_hist > previous_hist,
            macd_hist < 0 and macd_hist < previous_hist,
            1,
            "MACD Histogram"
        )

# =====================================
# 4. BOLLINGER BANDS
# =====================================

bb_upper = safe_value(row, "BB_UPPER")
bb_lower = safe_value(row, "BB_LOWER")
bb_middle = safe_value(row, "BB_MIDDLE")

if close is not None and bb_middle is not None:
    vote(
        close > bb_middle,
        close < bb_middle,
        1,
        "Bollinger Middle"
    )

# =====================================
# 5. STOCHASTIC
# =====================================

stoch_k = safe_value(row, "STOCH_K")
stoch_d = safe_value(row, "STOCH_D")

if stoch_k is not None and stoch_d is not None:
    vote(
        stoch_k > stoch_d and stoch_k < 80,
        stoch_k < stoch_d and stoch_k > 20,
        2,
        "Stochastic"
    )

# =====================================
# 6. ADX AND DIRECTIONAL MOVEMENT
# =====================================

adx = safe_value(row, "ADX")
plus_di = safe_value(row, "PLUS_DI")
minus_di = safe_value(row, "MINUS_DI")

if (
    adx is not None
    and plus_di is not None
    and minus_di is not None
    and adx >= 20
):
    vote(
        plus_di > minus_di,
        minus_di > plus_di,
        2,
        f"ADX = {adx:.2f}"
    )

# =====================================
# 7. CCI
# =====================================

cci = safe_value(row, "CCI")

if cci is not None:
    vote(
        cci > 0,
        cci < 0,
        1,
        f"CCI = {cci:.2f}"
    )

# =====================================
# 8. WILLIAMS %R
# =====================================

williams = safe_value(row, "WILLIAMS_R")

if williams is not None:
    vote(
        williams > -50,
        williams < -50,
        1,
        "Williams %R"
    )

# =====================================
# 9. MOMENTUM
# =====================================

momentum = safe_value(row, "MOMENTUM_10")

if momentum is not None:
    vote(
        momentum > 0,
        momentum < 0,
        2,
        "Momentum"
    )

roc = safe_value(row, "ROC_10")

if roc is not None:
    vote(
        roc > 0,
        roc < 0,
        1,
        "Rate of Change"
    )

# =====================================
# 10. VOLUME ANALYSIS
# =====================================

obv = safe_value(row, "OBV")
previous_obv = safe_value(previous, "OBV")

if obv is not None and previous_obv is not None:
    vote(
        obv > previous_obv,
        obv < previous_obv,
        1,
        "On Balance Volume"
    )

cmf = safe_value(row, "CMF")

if cmf is not None:
    vote(
        cmf > 0,
        cmf < 0,
        1,
        "Chaikin Money Flow"
    )

mfi = safe_value(row, "MFI")

if mfi is not None:
    vote(
        50 < mfi < 80,
        20 < mfi < 50,
        1,
        "Money Flow Index"
    )

# =====================================
# 11. VWAP
# =====================================

vwap = safe_value(row, "VWAP")

if close is not None and vwap is not None:
    vote(
        close > vwap,
        close < vwap,
        2,
        "VWAP"
    )

# =====================================
# 12. ICHIMOKU
# =====================================

ichimoku_a = safe_value(row, "ICHIMOKU_SPAN_A")
ichimoku_b = safe_value(row, "ICHIMOKU_SPAN_B")

if ichimoku_a is not None and ichimoku_b is not None:
    vote(
        close > max(ichimoku_a, ichimoku_b),
        close < min(ichimoku_a, ichimoku_b),
        2,
        "Ichimoku Cloud"
    )

# =====================================
# 13. PARABOLIC SAR
# =====================================

sar = safe_value(row, "SAR")

if sar is not None:
    vote(
        close > sar,
        close < sar,
        1,
        "Parabolic SAR"
    )

# =====================================
# 14. AROON
# =====================================

aroon_up = safe_value(row, "AROON_UP")
aroon_down = safe_value(row, "AROON_DOWN")

if aroon_up is not None and aroon_down is not None:
    vote(
        aroon_up > aroon_down,
        aroon_down > aroon_up,
        1,
        "Aroon"
    )

# =====================================
# 15. FINAL SIGNAL
# =====================================

if total_weight == 0:
    return {
        "signal": "NEUTRAL",
        "strength": 0,
        "trend": "UNKNOWN",
        "message": "Недостаточно индикаторов для анализа."
    }

buy_percent = round(
    buy_score / total_weight * 100,
    2
)

sell_percent = round(
    sell_score / total_weight * 100,
    2
)

difference = abs(buy_percent - sell_percent)

if buy_percent >= 60 and difference >= 15:
    signal = "BUY"

elif sell_percent >= 60 and difference >= 15:
    signal = "SELL"

else:
    signal = "NEUTRAL"

# =====================================
# 16. TREND CLASSIFICATION
# =====================================

if (
    ema9 is not None
    and ema21 is not None
    and ema50 is not None
    and ema9 > ema21 > ema50
):
    trend = "STRONG_UPTREND"

elif (
    ema9 is not None
    and ema21 is not None
    and ema50 is not None
    and ema9 < ema21 < ema50
):
    trend = "STRONG_DOWNTREND"

elif buy_percent > sell_percent:
    trend = "BULLISH"

elif sell_percent > buy_percent:
    trend = "BEARISH"

else:
    trend = "SIDEWAYS"

# =====================================
# 17. VOLATILITY
# =====================================

atr = safe_value(row, "ATR_14")

if close and atr is not None and close != 0:
    volatility_percent = round(
        atr / close * 100,
        4
    )
else:
    volatility_percent = None

# =====================================
# 18. RESULT
# =====================================

return {
    "signal": signal,
    "strength": round(max(buy_percent, sell_percent), 2),
    "buy_score": buy_percent,
    "sell_score": sell_percent,
    "trend": trend,
    "price": close,
    "rsi": rsi,
    "adx": adx,
    "atr": atr,
    "volatility_percent": volatility_percent,
    "reasons": reasons,
    "indicators_count": len(reasons),
    "message": (
        "Анализ завершён. "
        "Сила сигнала — это согласованность индикаторов, "
        "а не гарантированная вероятность выигрыша."
    )
}

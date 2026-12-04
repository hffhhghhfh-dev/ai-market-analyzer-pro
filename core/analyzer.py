import numpy as np

def safe_value(value, default=0):
try:
result = float(value)
return result if np.isfinite(result) else default
except (TypeError, ValueError):
return default

def analyze_market(df):
if df is None or len(df) < 100:
raise ValueError("Недостаточно данных для анализа")

last = df.iloc[-1]
previous = df.iloc[-2]

price = safe_value(last["close"])

buy_votes = 0
sell_votes = 0
reasons = []

def vote(condition, buy_reason, sell_reason):
    nonlocal buy_votes, sell_votes

    if condition == "BUY":
        buy_votes += 1
        reasons.append("🟢 " + buy_reason)
    elif condition == "SELL":
        sell_votes += 1
        reasons.append("🔴 " + sell_reason)

# RSI
rsi = safe_value(last.get("rsi", 50), 50)

if rsi < 30:
    vote("BUY", "RSI показывает перепроданность", "")
elif rsi > 70:
    vote("SELL", "", "RSI показывает перекупленность")

# MACD
macd = safe_value(last.get("macd"))
macd_signal = safe_value(last.get("macd_signal"))
previous_macd = safe_value(previous.get("macd"))
previous_signal = safe_value(previous.get("macd_signal"))

if macd > macd_signal and previous_macd <= previous_signal:
    vote("BUY", "Бычье пересечение MACD", "")
elif macd < macd_signal and previous_macd >= previous_signal:
    vote("SELL", "", "Медвежье пересечение MACD")

# Moving averages
ema20 = safe_value(last.get("ema_20"), price)
ema50 = safe_value(last.get("ema_50"), price)
sma20 = safe_value(last.get("sma_20"), price)
sma50 = safe_value(last.get("sma_50"), price)

if price > ema20 > ema50:
    vote("BUY", "Цена выше EMA20 и EMA50", "")
elif price < ema20 < ema50:
    vote("SELL", "", "Цена ниже EMA20 и EMA50")

if sma20 > sma50:
    vote("BUY", "Бычий порядок SMA20/SMA50", "")
elif sma20 < sma50:
    vote("SELL", "", "Медвежий порядок SMA20/SMA50")

# Bollinger Bands
bb_upper = safe_value(last.get("bb_upper"), price)
bb_lower = safe_value(last.get("bb_lower"), price)

if price < bb_lower:
    vote("BUY", "Цена ниже нижней полосы Боллинджера", "")
elif price > bb_upper:
    vote("SELL", "", "Цена выше верхней полосы Боллинджера")

# Stochastic
stoch_k = safe_value(last.get("stoch_k"), 50)
stoch_d = safe_value(last.get("stoch_d"), 50)

if stoch_k < 20 and stoch_k > stoch_d:
    vote("BUY", "Бычий сигнал Stochastic", "")
elif stoch_k > 80 and stoch_k < stoch_d:
    vote("SELL", "", "Медвежий сигнал Stochastic")

# ADX and directional indicators
adx = safe_value(last.get("adx"))
plus_di = safe_value(last.get("plus_di"))
minus_di = safe_value(last.get("minus_di"))

if adx > 20:
    if plus_di > minus_di:
        vote("BUY", "ADX подтверждает восходящее движение", "")
    elif minus_di > plus_di:
        vote("SELL", "", "ADX подтверждает нисходящее движение")

# CCI
cci = safe_value(last.get("cci"))

if cci < -100:
    vote("BUY", "CCI показывает перепроданность", "")
elif cci > 100:
    vote("SELL", "", "CCI показывает перекупленность")

# Williams %R
williams = safe_value(last.get("williams_r"), -50)

if williams < -80:
    vote("BUY", "Williams %R показывает перепроданность", "")
elif williams > -20:
    vote("SELL", "", "Williams %R показывает перекупленность")

# Momentum
momentum = safe_value(last.get("momentum"))

if momentum > 0:
    vote("BUY", "Положительный Momentum", "")
elif momentum < 0:
    vote("SELL", "", "Отрицательный Momentum")

# Volume
volume_ratio = safe_value(last.get("volume_ratio"))

if volume_ratio > 1.5:
    if price > safe_value(previous["close"]):
        vote("BUY", "Повышенный объём при росте цены", "")
    elif price < safe_value(previous["close"]):
        vote("SELL", "", "Повышенный объём при падении цены")

# CMF
cmf = safe_value(last.get("cmf"))

if cmf > 0.1:
    vote("BUY", "Положительный денежный поток CMF", "")
elif cmf < -0.1:
    vote("SELL", "", "Отрицательный денежный поток CMF")

# MFI
mfi = safe_value(last.get("mfi"), 50)

if mfi < 20:
    vote("BUY", "MFI показывает перепроданность", "")
elif mfi > 80:
    vote("SELL", "", "MFI показывает перекупленность")

# VWAP
vwap = safe_value(last.get("vwap"), price)

if price > vwap:
    vote("BUY", "Цена выше VWAP", "")
elif price < vwap:
    vote("SELL", "", "Цена ниже VWAP")

# Aroon
aroon_up = safe_value(last.get("aroon_up"))
aroon_down = safe_value(last.get("aroon_down"))

if aroon_up > 70 and aroon_down < 30:
    vote("BUY", "Aroon подтверждает восходящий тренд", "")
elif aroon_down > 70 and aroon_up < 30:
    vote("SELL", "", "Aroon подтверждает нисходящий тренд")

# Ichimoku
tenkan = safe_value(last.get("ichimoku_tenkan"), price)
kijun = safe_value(last.get("ichimoku_kijun"), price)

if price > tenkan > kijun:
    vote("BUY", "Бычий сигнал Ichimoku", "")
elif price < tenkan < kijun:
    vote("SELL", "", "Медвежий сигнал Ichimoku")

# Parabolic SAR
psar = safe_value(last.get("psar"), price)

if price > psar:
    vote("BUY", "Цена выше Parabolic SAR", "")
elif price < psar:
    vote("SELL", "", "Цена ниже Parabolic SAR")

# Donchian
donchian_middle = safe_value(
    last.get("donchian_middle"),
    price
)

if price > donchian_middle:
    vote("BUY", "Цена выше середины канала Donchian", "")
elif price < donchian_middle:
    vote("SELL", "", "Цена ниже середины канала Donchian")

total_votes = buy_votes + sell_votes

if total_votes == 0:
    signal = "NEUTRAL"
    strength = 0
    trend = "Боковое движение"
else:
    strength = round(
        max(buy_votes, sell_votes) / total_votes * 100,
        1
    )

    if buy_votes > sell_votes:
        signal = "BUY"
        trend = "Восходящий"
    elif sell_votes > buy_votes:
        signal = "SELL"
        trend = "Нисходящий"
    else:
        signal = "NEUTRAL"
        trend = "Неопределённый"

return {
    "signal": signal,
    "strength": strength,
    "trend": trend,
    "price": round(price, 8),
    "rsi": round(rsi, 2),
    "adx": round(adx, 2),
    "buy_votes": buy_votes,
    "sell_votes": sell_votes,
    "indicators_count": 50,
    "reasons": reasons[:10]
}

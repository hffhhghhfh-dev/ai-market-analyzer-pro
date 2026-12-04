import numpy as np
import pandas as pd

def add_indicators(df):
df = df.copy()

required = ["open", "high", "low", "close", "volume"]

for column in required:
    if column not in df.columns:
        raise ValueError(f"Отсутствует колонка {column}")

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

df = df.dropna(subset=["open", "high", "low", "close"])

if len(df) < 100:
    raise ValueError("Недостаточно свечей для анализа")

close = df["close"]
high = df["high"]
low = df["low"]
open_price = df["open"]
volume = df["volume"].fillna(0)

# 1. MOVING AVERAGES

for period in [5, 8, 9, 10, 13, 20, 21, 25, 30, 50, 100, 200]:
    df[f"sma_{period}"] = close.rolling(period).mean()
    df[f"ema_{period}"] = close.ewm(
        span=period,
        adjust=False
    ).mean()

# 2. RSI

delta = close.diff()

gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)

avg_gain = gain.ewm(
    alpha=1 / 14,
    min_periods=14,
    adjust=False
).mean()

avg_loss = loss.ewm(
    alpha=1 / 14,
    min_periods=14,
    adjust=False
).mean()

rs = avg_gain / avg_loss.replace(0, np.nan)

df["rsi"] = 100 - (100 / (1 + rs))
df["rsi"] = df["rsi"].fillna(50)

# 3. MACD

ema12 = close.ewm(span=12, adjust=False).mean()
ema26 = close.ewm(span=26, adjust=False).mean()

df["macd"] = ema12 - ema26
df["macd_signal"] = df["macd"].ewm(
    span=9,
    adjust=False
).mean()

df["macd_histogram"] = (
    df["macd"] - df["macd_signal"]
)

# 4. BOLLINGER BANDS

middle = close.rolling(20).mean()
deviation = close.rolling(20).std()

df["bb_middle"] = middle
df["bb_upper"] = middle + 2 * deviation
df["bb_lower"] = middle - 2 * deviation

df["bb_width"] = (
    (df["bb_upper"] - df["bb_lower"])
    / middle.replace(0, np.nan)
) * 100

df["bb_percent"] = (
    (close - df["bb_lower"])
    / (df["bb_upper"] - df["bb_lower"]).replace(0, np.nan)
)

# 5. STOCHASTIC

lowest14 = low.rolling(14).min()
highest14 = high.rolling(14).max()

df["stoch_k"] = (
    (close - lowest14)
    / (highest14 - lowest14).replace(0, np.nan)
) * 100

df["stoch_d"] = df["stoch_k"].rolling(3).mean()

# 6. ATR

previous_close = close.shift(1)

tr = pd.concat([
    high - low,
    (high - previous_close).abs(),
    (low - previous_close).abs()
], axis=1).max(axis=1)

df["true_range"] = tr
df["atr"] = tr.ewm(
    alpha=1 / 14,
    adjust=False
).mean()

df["atr_percent"] = (
    df["atr"] / close.replace(0, np.nan)
) * 100

# 7. ADX AND DIRECTIONAL INDICATORS

up_move = high.diff()
down_move = -low.diff()

plus_dm = pd.Series(
    np.where(
        (up_move > down_move) & (up_move > 0),
        up_move,
        0
    ),
    index=df.index
)

minus_dm = pd.Series(
    np.where(
        (down_move > up_move) & (down_move > 0),
        down_move,
        0
    ),
    index=df.index
)

atr14 = tr.ewm(
    alpha=1 / 14,
    adjust=False
).mean()

df["plus_di"] = (
    100 * plus_dm.ewm(
        alpha=1 / 14,
        adjust=False
    ).mean() / atr14.replace(0, np.nan)
)

df["minus_di"] = (
    100 * minus_dm.ewm(
        alpha=1 / 14,
        adjust=False
    ).mean() / atr14.replace(0, np.nan)
)

dx = (
    (df["plus_di"] - df["minus_di"]).abs()
    / (df["plus_di"] + df["minus_di"]).replace(0, np.nan)
) * 100

df["adx"] = dx.ewm(
    alpha=1 / 14,
    adjust=False
).mean()

# 8. CCI

typical_price = (high + low + close) / 3
tp_mean = typical_price.rolling(20).mean()

mean_deviation = typical_price.rolling(20).apply(
    lambda x: np.mean(np.abs(x - np.mean(x))),
    raw=True
)

df["cci"] = (
    (typical_price - tp_mean)
    / (0.015 * mean_deviation.replace(0, np.nan))
)

# 9. WILLIAMS %R

highest14 = high.rolling(14).max()
lowest14 = low.rolling(14).min()

df["williams_r"] = (
    (highest14 - close)
    / (highest14 - lowest14).replace(0, np.nan)
) * -100

# 10. MOMENTUM AND ROC

for period in [5, 10, 14, 20]:
    df[f"momentum_{period}"] = close - close.shift(period)

    df[f"roc_{period}"] = (
        close / close.shift(period).replace(0, np.nan) - 1
    ) * 100

df["momentum"] = df["momentum_10"]
df["roc"] = df["roc_10"]

# 11. VOLUME INDICATORS

for period in [5, 10, 20, 50]:
    df[f"volume_sma_{period}"] = volume.rolling(period).mean()

df["volume_sma"] = df["volume_sma_20"]

df["volume_ratio"] = (
    volume / df["volume_sma_20"].replace(0, np.nan)
)

direction = np.sign(close.diff()).fillna(0)

df["obv"] = (direction * volume).cumsum()

money_flow_multiplier = (
    ((close - low) - (high - close))
    / (high - low).replace(0, np.nan)
).fillna(0)

money_flow_volume = money_flow_multiplier * volume

df["cmf"] = (
    money_flow_volume.rolling(20).sum()
    / volume.rolling(20).sum().replace(0, np.nan)
)

# 12. MONEY FLOW INDEX

raw_money_flow = typical_price * volume

positive_flow = raw_money_flow.where(
    typical_price.diff() > 0,
    0
)

negative_flow = raw_money_flow.where(
    typical_price.diff() < 0,
    0
)

positive_sum = positive_flow.rolling(14).sum()
negative_sum = negative_flow.rolling(14).sum()

money_ratio = (
    positive_sum / negative_sum.replace(0, np.nan)
)

df["mfi"] = 100 - (100 / (1 + money_ratio))
df["mfi"] = df["mfi"].fillna(50)

# 13. VWAP

cumulative_volume = volume.cumsum()

df["vwap"] = (
    typical_price * volume
).cumsum() / cumulative_volume.replace(0, np.nan)

# 14. AROON

def aroon_up(values):
    return (
        np.argmax(values) / (len(values) - 1)
    ) * 100

def aroon_down(values):
    return (
        np.argmin(values) / (len(values) - 1)
    ) * 100

df["aroon_up"] = high.rolling(25).apply(
    aroon_up,
    raw=True
)

df["aroon_down"] = low.rolling(25).apply(
    aroon_down,
    raw=True
)

df["aroon_oscillator"] = (
    df["aroon_up"] - df["aroon_down"]
)

# 15. ICHIMOKU

tenkan_high = high.rolling(9).max()
tenkan_low = low.rolling(9).min()

df["ichimoku_tenkan"] = (
    tenkan_high + tenkan_low
) / 2

kijun_high = high.rolling(26).max()
kijun_low = low.rolling(26).min()

df["ichimoku_kijun"] = (
    kijun_high + kijun_low
) / 2

df["ichimoku_senkou_a"] = (
    df["ichimoku_tenkan"] + df["ichimoku_kijun"]
) / 2

span_b_high = high.rolling(52).max()
span_b_low = low.rolling(52).min()

df["ichimoku_senkou_b"] = (
    span_b_high + span_b_low
) / 2

df["ichimoku_chikou"] = close.shift(-26)

# 16. DONCHIAN CHANNEL

df["donchian_upper"] = high.rolling(20).max()
df["donchian_lower"] = low.rolling(20).min()

df["donchian_middle"] = (
    df["donchian_upper"] + df["donchian_lower"]
) / 2

# 17. KELTNER CHANNEL

ema20 = close.ewm(
    span=20,
    adjust=False
).mean()

df["keltner_middle"] = ema20
df["keltner_upper"] = ema20 + 2 * df["atr"]
df["keltner_lower"] = ema20 - 2 * df["atr"]

# 18. PARABOLIC SAR (APPROXIMATION)

sar = pd.Series(index=df.index, dtype=float)

trend_up = True
extreme_point = high.iloc[0]
sar_value = low.iloc[0]
acceleration = 0.02
maximum_acceleration = 0.2

for i in range(1, len(df)):
    previous_sar = sar_value

    if trend_up:
        sar_value = (
            previous_sar
            + acceleration * (extreme_point - previous_sar)
        )

        sar_value = min(
            sar_value,
            low.iloc[i - 1],
            low.iloc[max(0, i - 2)]
        )

        if low.iloc[i] < sar_value:
            trend_up = False
            sar_value = extreme_point
            extreme_point = low.iloc[i]
            acceleration = 0.02
        elif high.iloc[i] > extreme_point:
            extreme_point = high.iloc[i]
            acceleration = min(
                acceleration + 0.02,
                maximum_acceleration
            )

    else:
        sar_value = (
            previous_sar
            + acceleration * (extreme_point - previous_sar)
        )

        sar_value = max(
            sar_value,
            high.iloc[i - 1],
            high.iloc[max(0, i - 2)]
        )

        if high.iloc[i] > sar_value:
            trend_up = True
            sar_value = extreme_point
            extreme_point = high.iloc[i]
            acceleration = 0.02
        elif low.iloc[i] < extreme_point:
            extreme_point = low.iloc[i]
            acceleration = min(
                acceleration + 0.02,
                maximum_acceleration
            )

    sar.iloc[i] = sar_value

df["psar"] = sar

# 19. CANDLE ANALYSIS

candle_range = (high - low).replace(0, np.nan)

df["candle_body"] = close - open_price
df["candle_body_percent"] = (
    (close - open_price) / open_price.replace(0, np.nan)
) * 100

df["upper_shadow"] = (
    high - pd.concat([open_price, close], axis=1).max(axis=1)
)

df["lower_shadow"] = (
    pd.concat([open_price, close], axis=1).min(axis=1) - low
)

df["body_ratio"] = (
    df["candle_body"].abs() / candle_range
)

df["upper_shadow_ratio"] = (
    df["upper_shadow"] / candle_range
)

df["lower_shadow_ratio"] = (
    df["lower_shadow"] / candle_range
)

df["bullish_candle"] = (
    close > open_price
).astype(int)

df["bearish_candle"] = (
    close < open_price
).astype(int)

df["doji"] = (
    df["body_ratio"] < 0.1
).astype(int)

# 20. VOLATILITY

for period in [5, 10, 14, 20, 30]:
    df[f"volatility_{period}"] = (
        close.pct_change().rolling(period).std() * 100
    )

df["volatility"] = df["volatility_20"]

# 21. PRICE STRUCTURE

df["high_20"] = high.rolling(20).max()
df["low_20"] = low.rolling(20).min()

df["distance_from_high"] = (
    (close - df["high_20"])
    / df["high_20"].replace(0, np.nan)
) * 100

df["distance_from_low"] = (
    (close - df["low_20"])
    / df["low_20"].replace(0, np.nan)
) * 100

# 22. TREND STRENGTH

df["ema_trend"] = np.where(
    df["ema_20"] > df["ema_50"],
    1,
    -1
)

df["sma_trend"] = np.where(
    df["sma_20"] > df["sma_50"],
    1,
    -1
)

# Final cleanup

df = df.replace(
    [np.inf, -np.inf],
    np.nan
)

df = df.ffill()

return df

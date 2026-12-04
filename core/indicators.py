import numpy as np
import pandas as pd

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
"""
Добавляет более 50 технических индикаторов к OHLCV данным.

Обязательные колонки:
open, high, low, close, volume
"""

df = df.copy()

required = ["open", "high", "low", "close", "volume"]

for column in required:
    if column not in df.columns:
        raise ValueError(f"Отсутствует колонка: {column}")

    df[column] = pd.to_numeric(df[column], errors="coerce")

close = df["close"]
high = df["high"]
low = df["low"]
volume = df["volume"]

# =====================================
# 1. SMA — Simple Moving Average
# =====================================

for period in [5, 10, 20, 30, 50, 100, 200]:
    df[f"SMA_{period}"] = close.rolling(period).mean()

# =====================================
# 2. EMA — Exponential Moving Average
# =====================================

for period in [5, 9, 12, 20, 21, 26, 50, 100, 200]:
    df[f"EMA_{period}"] = close.ewm(
        span=period,
        adjust=False
    ).mean()

# =====================================
# 3. RSI
# =====================================

delta = close.diff()

gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)

for period in [7, 14, 21]:
    avg_gain = gain.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    df[f"RSI_{period}"] = 100 - (100 / (1 + rs))

# =====================================
# 4. MACD
# =====================================

ema12 = close.ewm(span=12, adjust=False).mean()
ema26 = close.ewm(span=26, adjust=False).mean()

df["MACD"] = ema12 - ema26
df["MACD_SIGNAL"] = df["MACD"].ewm(
    span=9,
    adjust=False
).mean()

df["MACD_HIST"] = (
    df["MACD"] - df["MACD_SIGNAL"]
)

# =====================================
# 5. Bollinger Bands
# =====================================

bb_mid = close.rolling(20).mean()
bb_std = close.rolling(20).std()

df["BB_UPPER"] = bb_mid + (2 * bb_std)
df["BB_MIDDLE"] = bb_mid
df["BB_LOWER"] = bb_mid - (2 * bb_std)

df["BB_WIDTH"] = (
    (df["BB_UPPER"] - df["BB_LOWER"])
    / bb_mid.replace(0, np.nan)
)

df["BB_PERCENT"] = (
    (close - df["BB_LOWER"])
    / (df["BB_UPPER"] - df["BB_LOWER"]).replace(0, np.nan)
)

# =====================================
# 6. Stochastic Oscillator
# =====================================

lowest_low = low.rolling(14).min()
highest_high = high.rolling(14).max()

df["STOCH_K"] = (
    100 * (close - lowest_low)
    / (highest_high - lowest_low).replace(0, np.nan)
)

df["STOCH_D"] = df["STOCH_K"].rolling(3).mean()

# =====================================
# 7. ATR — Average True Range
# =====================================

previous_close = close.shift(1)

tr = pd.concat(
    [
        high - low,
        (high - previous_close).abs(),
        (low - previous_close).abs()
    ],
    axis=1
).max(axis=1)

df["TR"] = tr
df["ATR_14"] = tr.ewm(
    alpha=1 / 14,
    adjust=False
).mean()

df["ATR_7"] = tr.ewm(
    alpha=1 / 7,
    adjust=False
).mean()

# =====================================
# 8. ADX — Average Directional Index
# =====================================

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

atr14 = df["ATR_14"]

plus_di = 100 * (
    plus_dm.ewm(alpha=1 / 14, adjust=False).mean()
    / atr14.replace(0, np.nan)
)

minus_di = 100 * (
    minus_dm.ewm(alpha=1 / 14, adjust=False).mean()
    / atr14.replace(0, np.nan)
)

dx = (
    100 * (plus_di - minus_di).abs()
    / (plus_di + minus_di).replace(0, np.nan)
)

df["PLUS_DI"] = plus_di
df["MINUS_DI"] = minus_di
df["ADX"] = dx.ewm(alpha=1 / 14, adjust=False).mean()

# =====================================
# 9. CCI
# =====================================

typical_price = (high + low + close) / 3

tp_mean = typical_price.rolling(20).mean()

mean_deviation = typical_price.rolling(20).apply(
    lambda x: np.mean(np.abs(x - np.mean(x))),
    raw=True
)

df["CCI"] = (
    (typical_price - tp_mean)
    / (0.015 * mean_deviation.replace(0, np.nan))
)

# =====================================
# 10. Williams %R
# =====================================

highest_14 = high.rolling(14).max()
lowest_14 = low.rolling(14).min()

df["WILLIAMS_R"] = (
    -100 * (highest_14 - close)
    / (highest_14 - lowest_14).replace(0, np.nan)
)

# =====================================
# 11. Momentum and ROC
# =====================================

for period in [5, 10, 14, 20]:
    df[f"MOMENTUM_{period}"] = close - close.shift(period)

    df[f"ROC_{period}"] = (
        (close / close.shift(period) - 1) * 100
    )

# =====================================
# 12. Volume Indicators
# =====================================

direction = np.sign(close.diff()).fillna(0)

df["OBV"] = (direction * volume).cumsum()

money_flow_multiplier = (
    ((close - low) - (high - close))
    / (high - low).replace(0, np.nan)
)

money_flow_volume = money_flow_multiplier * volume

df["CMF"] = (
    money_flow_volume.rolling(20).sum()
    / volume.rolling(20).sum().replace(0, np.nan)
)

typical_price = (high + low + close) / 3
raw_money_flow = typical_price * volume

positive_flow = raw_money_flow.where(
    typical_price > typical_price.shift(1),
    0
)

negative_flow = raw_money_flow.where(
    typical_price < typical_price.shift(1),
    0
)

positive_sum = positive_flow.rolling(14).sum()
negative_sum = negative_flow.rolling(14).sum()

money_ratio = (
    positive_sum / negative_sum.replace(0, np.nan)
)

df["MFI"] = 100 - (100 / (1 + money_ratio))

# =====================================
# 13. VWAP
# =====================================

cumulative_volume = volume.cumsum()

df["VWAP"] = (
    (typical_price * volume).cumsum()
    / cumulative_volume.replace(0, np.nan)
)

# =====================================
# 14. Aroon
# =====================================

def aroon_up(values):
    return 100 * (
        np.argmax(values) + 1
    ) / len(values)

def aroon_down(values):
    return 100 * (
        np.argmin(values) + 1
    ) / len(values)

df["AROON_UP"] = high.rolling(25).apply(
    aroon_up,
    raw=True
)

df["AROON_DOWN"] = low.rolling(25).apply(
    aroon_down,
    raw=True
)

# =====================================
# 15. Ichimoku
# =====================================

conversion = (
    high.rolling(9).max()
    + low.rolling(9).min()
) / 2

base = (
    high.rolling(26).max()
    + low.rolling(26).min()
) / 2

df["ICHIMOKU_CONVERSION"] = conversion
df["ICHIMOKU_BASE"] = base

df["ICHIMOKU_SPAN_A"] = (
    (conversion + base) / 2
)

df["ICHIMOKU_SPAN_B"] = (
    high.rolling(52).max()
    + low.rolling(52).min()
) / 2

# =====================================
# 16. Donchian Channels
# =====================================

df["DONCHIAN_UPPER"] = high.rolling(20).max()
df["DONCHIAN_LOWER"] = low.rolling(20).min()

df["DONCHIAN_MIDDLE"] = (
    df["DONCHIAN_UPPER"]
    + df["DONCHIAN_LOWER"]
) / 2

# =====================================
# 17. Keltner Channels
# =====================================

keltner_mid = close.ewm(
    span=20,
    adjust=False
).mean()

df["KELTNER_MIDDLE"] = keltner_mid
df["KELTNER_UPPER"] = (
    keltner_mid + 2 * df["ATR_14"]
)

df["KELTNER_LOWER"] = (
    keltner_mid - 2 * df["ATR_14"]
)

# =====================================
# 18. Parabolic SAR
# =====================================

sar = pd.Series(np.nan, index=df.index)

if len(df) >= 2:
    trend_up = True
    acceleration = 0.02
    acceleration_max = 0.20
    extreme_point = high.iloc[0]
    sar_value = low.iloc[0]

    for i in range(1, len(df)):
        previous_sar = sar_value

        sar_value = (
            previous_sar
            + acceleration * (extreme_point - previous_sar)
        )

        if trend_up:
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
            else:
                if high.iloc[i] > extreme_point:
                    extreme_point = high.iloc[i]
                    acceleration = min(
                        acceleration + 0.02,
                        acceleration_max
                    )
        else:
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
            else:
                if low.iloc[i] < extreme_point:
                    extreme_point = low.iloc[i]
                    acceleration = min(
                        acceleration + 0.02,
                        acceleration_max
                    )

        sar.iloc[i] = sar_value

df["SAR"] = sar

# =====================================
# 19. Additional Trend Indicators
# =====================================

df["PRICE_CHANGE"] = close.pct_change() * 100

df["CANDLE_BODY"] = (
    df["close"] - df["open"]
).abs()

df["CANDLE_RANGE"] = high - low

df["UPPER_WICK"] = (
    high - df[["open", "close"]].max(axis=1)
)

df["LOWER_WICK"] = (
    df[["open", "close"]].min(axis=1) - low
)

df["VOLUME_SMA_20"] = volume.rolling(20).mean()

df["VOLUME_RATIO"] = (
    volume
    / df["VOLUME_SMA_20"].replace(0, np.nan)
)

# Убираем бесконечные значения.
df.replace(
    [np.inf, -np.inf],
    np.nan,
    inplace=True
)

return df

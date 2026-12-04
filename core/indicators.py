import numpy as np
import pandas as pd


def add_indicators(df):
    df = df.copy()

    required = ["open", "high", "low", "close", "volume"]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"Отсутствует колонка: {col}")

    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"]

    # Moving averages
    for period in [5, 9, 10, 12, 20, 21, 26, 30, 50, 100, 200]:
        df[f"SMA_{period}"] = close.rolling(period).mean()
        df[f"EMA_{period}"] = close.ewm(
            span=period, adjust=False
        ).mean()

    # RSI
    for period in [7, 14, 21]:
        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(
            alpha=1 / period,
            adjust=False,
            min_periods=period
        ).mean()

        avg_loss = loss.ewm(
            alpha=1 / period,
            adjust=False,
            min_periods=period
        ).mean()

        rs = avg_gain / avg_loss.replace(0, np.nan)
        df[f"RSI_{period}"] = 100 - (100 / (1 + rs))

    # MACD
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()

    df["MACD"] = ema12 - ema26
    df["MACD_SIGNAL"] = df["MACD"].ewm(
        span=9, adjust=False
    ).mean()
    df["MACD_HIST"] = df["MACD"] - df["MACD_SIGNAL"]

    # Bollinger Bands
    middle = close.rolling(20).mean()
    std = close.rolling(20).std()

    df["BB_MIDDLE"] = middle
    df["BB_UPPER"] = middle + 2 * std
    df["BB_LOWER"] = middle - 2 * std
    df["BB_WIDTH"] = (
        (df["BB_UPPER"] - df["BB_LOWER"]) /
        middle.replace(0, np.nan)
    )

    # Stochastic
    lowest = low.rolling(14).min()
    highest = high.rolling(14).max()

    df["STOCH_K"] = (
        100 * (close - lowest) /
        (highest - lowest).replace(0, np.nan)
    )
    df["STOCH_D"] = df["STOCH_K"].rolling(3).mean()

    # True Range and ATR
    previous_close = close.shift(1)

    tr = pd.concat([
        high - low,
        (high - previous_close).abs(),
        (low - previous_close).abs()
    ], axis=1).max(axis=1)

    df["TR"] = tr

    for period in [7, 14, 21]:
        df[f"ATR_{period}"] = tr.ewm(
            alpha=1 / period,
            adjust=False,
            min_periods=period
        ).mean()

    # ADX and directional movement
    plus_dm = high.diff()
    minus_dm = -low.diff()

    plus_dm = plus_dm.where(
        (plus_dm > minus_dm) & (plus_dm > 0), 0
    )

    minus_dm = minus_dm.where(
        (minus_dm > plus_dm) & (minus_dm > 0), 0
    )

    atr14 = df["ATR_14"]

    plus_di = 100 * plus_dm.ewm(
        alpha=1 / 14, adjust=False
    ).mean() / atr14.replace(0, np.nan)

    minus_di = 100 * minus_dm.ewm(
        alpha=1 / 14, adjust=False
    ).mean() / atr14.replace(0, np.nan)

    dx = 100 * (
        (plus_di - minus_di).abs() /
        (plus_di + minus_di).replace(0, np.nan)
    )

    df["PLUS_DI"] = plus_di
    df["MINUS_DI"] = minus_di
    df["ADX"] = dx.ewm(
        alpha=1 / 14, adjust=False
    ).mean()

    # CCI
    typical = (high + low + close) / 3
    typical_mean = typical.rolling(20).mean()
    mean_deviation = typical.rolling(20).apply(
        lambda x: np.mean(np.abs(x - np.mean(x))),
        raw=True
    )

    df["CCI"] = (
        (typical - typical_mean) /
        (0.015 * mean_deviation.replace(0, np.nan))
    )

    # Williams %R
    high14 = high.rolling(14).max()
    low14 = low.rolling(14).min()

    df["WILLIAMS_R"] = (
        -100 * (high14 - close) /
        (high14 - low14).replace(0, np.nan)
    )

    # Momentum and ROC
    for period in [5, 10, 20]:
        df[f"MOM_{period}"] = close - close.shift(period)
        df[f"ROC_{period}"] = (
            close.pct_change(period) * 100
        )

    # Volume indicators
    for period in [10, 20, 50]:
        df[f"VOLUME_SMA_{period}"] = volume.rolling(
            period
        ).mean()

    df["OBV"] = (
        np.sign(close.diff()).fillna(0) * volume
    ).cumsum()

    money_flow_multiplier = (
        ((close - low) - (high - close)) /
        (high - low).replace(0, np.nan)
    )

    money_flow_volume = (
        money_flow_multiplier * volume
    )

    df["CMF"] = (
        money_flow_volume.rolling(20).sum() /
        volume.rolling(20).sum().replace(0, np.nan)
    )

    # MFI
    raw_money_flow = typical * volume
    direction = typical.diff()

    positive_flow = raw_money_flow.where(direction > 0, 0)
    negative_flow = raw_money_flow.where(direction < 0, 0)

    positive_sum = positive_flow.rolling(14).sum()
    negative_sum = negative_flow.rolling(14).sum()

    money_ratio = (
        positive_sum /
        negative_sum.replace(0, np.nan)
    )

    df["MFI"] = 100 - (100 / (1 + money_ratio))

    # VWAP
    cumulative_volume = volume.cumsum()

    df["VWAP"] = (
        (typical * volume).cumsum() /
        cumulative_volume.replace(0, np.nan)
    )

    # Aroon
    def aroon_up(x):
        return 100 * (np.argmax(x) + 1) / len(x)

    def aroon_down(x):
        return 100 * (np.argmin(x) + 1) / len(x)

    df["AROON_UP"] = high.rolling(25).apply(
        aroon_up, raw=True
    )

    df["AROON_DOWN"] = low.rolling(25).apply(
        aroon_down, raw=True
    )

    # Ichimoku
    df["TENKAN"] = (
        high.rolling(9).max() +
        low.rolling(9).min()
    ) / 2

    df["KIJUN"] = (
        high.rolling(26).max() +
        low.rolling(26).min()
    ) / 2

    df["SENKOU_A"] = (
        (df["TENKAN"] + df["KIJUN"]) / 2
    )

    df["SENKOU_B"] = (
        high.rolling(52).max() +
        low.rolling(52).min()
    ) / 2

    # Donchian Channels
    df["DONCHIAN_UPPER"] = high.rolling(20).max()
    df["DONCHIAN_LOWER"] = low.rolling(20).min()

    # Keltner Channels
    df["KELTNER_MIDDLE"] = close.ewm(
        span=20, adjust=False
    ).mean()

    df["KELTNER_UPPER"] = (
        df["KELTNER_MIDDLE"] + 2 * df["ATR_14"]
    )

    df["KELTNER_LOWER"] = (
        df["KELTNER_MIDDLE"] - 2 * df["ATR_14"]
    )

    # Parabolic SAR approximation
    df["SAR"] = np.nan
    df.iloc[0, df.columns.get_loc("SAR")] = low.iloc[0]

    sar = low.iloc[0]
    extreme = high.iloc[0]
    acceleration = 0.02
    uptrend = True

    for i in range(1, len(df)):
        previous_sar = sar

        if uptrend:
            sar = previous_sar + acceleration * (
                extreme - previous_sar
            )

            sar = min(sar, low.iloc[i - 1])

            if i >= 2:
                sar = min(sar, low.iloc[i - 2])

            if low.iloc[i] < sar:
                uptrend = False
                sar = extreme
                extreme = low.iloc[i]
                acceleration = 0.02
            else:
                if high.iloc[i] > extreme:
                    extreme = high.iloc[i]
                    acceleration = min(
                        acceleration + 0.02, 0.20
                    )

        else:
            sar = previous_sar + acceleration * (
                extreme - previous_sar
            )

            sar = max(sar, high.iloc[i - 1])

            if i >= 2:
                sar = max(sar, high.iloc[i - 2])

            if high.iloc[i] > sar:
                uptrend = True
                sar = extreme
                extreme = high.iloc[i]
                acceleration = 0.02
            else:
                if low.iloc[i] < extreme:
                    extreme = low.iloc[i]
                    acceleration = min(
                        acceleration + 0.02, 0.20
                    )

        df.iloc[i, df.columns.get_loc("SAR")] = sar

    # Candle analysis
    df["CANDLE_BODY"] = (close - df["open"]).abs()
    df["CANDLE_RANGE"] = high - low

    df["UPPER_WICK"] = (
        high - pd.concat(
            [df["open"], close], axis=1
        ).max(axis=1)
    )

    df["LOWER_WICK"] = (
        pd.concat(
            [df["open"], close], axis=1
        ).min(axis=1) - low
    )

    df["CANDLE_DIRECTION"] = np.where(
        close > df["open"], 1,
        np.where(close < df["open"], -1, 0)
    )

    # Volatility
    df["VOLATILITY"] = close.pct_change().rolling(
        20
    ).std() * 100

    return df.replace([np.inf, -np.inf], np.nan)

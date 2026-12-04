import numpy as np


def safe_value(row, name, default=None):
    value = row.get(name, default)

    if value is None:
        return default

    try:
        if not np.isfinite(float(value)):
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def analyze_market(df):
    if df is None or len(df) < 60:
        raise ValueError("Недостаточно данных для анализа")

    row = df.iloc[-1]
    previous = df.iloc[-2]

    price = safe_value(row, "close")

    if price is None:
        raise ValueError("Не удалось получить цену")

    buy = 0
    sell = 0
    reasons = []
    indicators_count = 0

    def vote(condition_buy, condition_sell, name, weight=1):
        nonlocal buy, sell, indicators_count

        indicators_count += 1

        if condition_buy:
            buy += weight
            reasons.append(f"🟢 {name}: бычий сигнал")

        elif condition_sell:
            sell += weight
            reasons.append(f"🔴 {name}: медвежий сигнал")

    # EMA trend
    ema20 = safe_value(row, "EMA_20")
    ema50 = safe_value(row, "EMA_50")
    ema200 = safe_value(row, "EMA_200")

    if ema20 is not None and ema50 is not None:
        vote(
            ema20 > ema50,
            ema20 < ema50,
            "EMA 20/50",
            2
        )

    if ema50 is not None and ema200 is not None:
        vote(
            ema50 > ema200,
            ema50 < ema200,
            "EMA 50/200",
            2
        )

    # SMA
    sma20 = safe_value(row, "SMA_20")
    sma50 = safe_value(row, "SMA_50")

    if sma20 is not None and sma50 is not None:
        vote(
            sma20 > sma50,
            sma20 < sma50,
            "SMA 20/50"
        )

    # RSI
    rsi = safe_value(row, "RSI_14")

    if rsi is not None:
        vote(
            rsi < 30,
            rsi > 70,
            "RSI"
        )

    # MACD
    macd = safe_value(row, "MACD")
    macd_signal = safe_value(row, "MACD_SIGNAL")

    if macd is not None and macd_signal is not None:
        vote(
            macd > macd_signal,
            macd < macd_signal,
            "MACD",
            2
        )

    # Bollinger Bands
    bb_upper = safe_value(row, "BB_UPPER")
    bb_lower = safe_value(row, "BB_LOWER")

    if bb_upper is not None and bb_lower is not None:
        vote(
            price < bb_lower,
            price > bb_upper,
            "Bollinger Bands"
        )

    # Stochastic
    stoch = safe_value(row, "STOCH_K")

    if stoch is not None:
        vote(
            stoch < 20,
            stoch > 80,
            "Stochastic"
        )

    # ADX and DI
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
            "ADX / DI",
            2
        )

    # CCI
    cci = safe_value(row, "CCI")

    if cci is not None:
        vote(
            cci < -100,
            cci > 100,
            "CCI"
        )

    # Williams %R
    williams = safe_value(row, "WILLIAMS_R")

    if williams is not None:
        vote(
            williams < -80,
            williams > -20,
            "Williams %R"
        )

    # Momentum
    momentum = safe_value(row, "MOM_10")

    if momentum is not None:
        vote(
            momentum > 0,
            momentum < 0,
            "Momentum"
        )

    # ROC
    roc = safe_value(row, "ROC_10")

    if roc is not None:
        vote(
            roc > 0,
            roc < 0,
            "ROC"
        )

    # OBV
    obv = safe_value(row, "OBV")
    previous_obv = safe_value(previous, "OBV")

    if obv is not None and previous_obv is not None:
        vote(
            obv > previous_obv,
            obv < previous_obv,
            "OBV"
        )

    # CMF
    cmf = safe_value(row, "CMF")

    if cmf is not None:
        vote(
            cmf > 0.05,
            cmf < -0.05,
            "CMF"
        )

    # MFI
    mfi = safe_value(row, "MFI")

    if mfi is not None:
        vote(
            mfi < 20,
            mfi > 80,
            "MFI"
        )

    # VWAP
    vwap = safe_value(row, "VWAP")

    if vwap is not None:
        vote(
            price > vwap,
            price < vwap,
            "VWAP"
        )

    # Aroon
    aroon_up = safe_value(row, "AROON_UP")
    aroon_down = safe_value(row, "AROON_DOWN")

    if aroon_up is not None and aroon_down is not None:
        vote(
            aroon_up > aroon_down,
            aroon_down > aroon_up,
            "Aroon"
        )

    # Ichimoku
    tenkan = safe_value(row, "TENKAN")
    kijun = safe_value(row, "KIJUN")

    if tenkan is not None and kijun is not None:
        vote(
            tenkan > kijun,
            tenkan < kijun,
            "Ichimoku"
        )

    # Parabolic SAR
    sar = safe_value(row, "SAR")

    if sar is not None:
        vote(
            price > sar,
            price < sar,
            "Parabolic SAR"
        )

    # Donchian
    donchian_upper = safe_value(row, "DONCHIAN_UPPER")
    donchian_lower = safe_value(row, "DONCHIAN_LOWER")

    if donchian_upper is not None and donchian_lower is not None:
        vote(
            price >= donchian_upper,
            price <= donchian_lower,
            "Donchian"
        )

    # Trend
    if ema20 is not None and ema50 is not None:
        if ema20 > ema50:
            trend = "ВОСХОДЯЩИЙ"
        elif ema20 < ema50:
            trend = "НИСХОДЯЩИЙ"
        else:
            trend = "БОКОВОЙ"
    else:
        trend = "НЕ ОПРЕДЕЛЁН"

    total = buy + sell

    if total == 0:
        signal = "NEUTRAL"
        strength = 0
    elif buy > sell:
        signal = "BUY"
        strength = round(100 * buy / total)
    elif sell > buy:
        signal = "SELL"
        strength = round(100 * sell / total)
    else:
        signal = "NEUTRAL"
        strength = 50

    return {
        "signal": signal,
        "strength": strength,
        "trend": trend,
        "price": round(price, 8),
        "rsi": round(rsi, 2) if rsi is not None else None,
        "adx": round(adx, 2) if adx is not None else None,
        "buy_votes": buy,
        "sell_votes": sell,
        "indicators_count": indicators_count,
        "reasons": reasons
    }

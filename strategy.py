from dataclasses import dataclass
from typing import List, Dict, Optional


@dataclass
class Signal:
    symbol: str
    exchange: str
    action: str
    quantity: int
    stop_loss: float
    take_profit: float


def moving_average(values: List[float], window: int) -> Optional[float]:
    if len(values) < window:
        return None
    return sum(values[-window:]) / window


def sample_quantitative_signal(
    symbol: str,
    exchange: str,
    candles: List[Dict],
    quantity: int,
    stop_loss_pct: float,
    take_profit_pct: float,
) -> Optional[Signal]:
    closes = [float(candle[4]) for candle in candles if len(candle) >= 5]
    if len(closes) < 20:
        return None

    fast_ma = moving_average(closes, 5)
    slow_ma = moving_average(closes, 15)
    latest_price = closes[-1]

    if fast_ma is None or slow_ma is None:
        return None

    if fast_ma > slow_ma and closes[-2] <= moving_average(closes[:-1], 15):
        return Signal(
            symbol=symbol,
            exchange=exchange,
            action="BUY",
            quantity=quantity,
            stop_loss=latest_price * (1 - stop_loss_pct),
            take_profit=latest_price * (1 + take_profit_pct),
        )

    if fast_ma < slow_ma and closes[-2] >= moving_average(closes[:-1], 15):
        return Signal(
            symbol=symbol,
            exchange=exchange,
            action="SELL",
            quantity=quantity,
            stop_loss=latest_price * (1 + stop_loss_pct),
            take_profit=latest_price * (1 - take_profit_pct),
        )

    return None

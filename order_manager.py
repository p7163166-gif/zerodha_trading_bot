import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from kite_service import KiteService
from strategy import Signal
from config import Settings

logger = logging.getLogger(__name__)


@dataclass
class Position:
    symbol: str
    exchange: str
    transaction_type: str
    quantity: int
    entry_price: float
    stop_loss: float
    take_profit: float
    opened_at: datetime
    status: str = "OPEN"
    exit_price: Optional[float] = None
    closed_at: Optional[datetime] = None

    def unrealized_pnl(self, current_price: float) -> float:
        direction = 1 if self.transaction_type == "BUY" else -1
        return direction * (current_price - self.entry_price) * self.quantity

    def should_exit(self, current_price: float) -> bool:
        if self.transaction_type == "BUY":
            return current_price <= self.stop_loss or current_price >= self.take_profit
        return current_price >= self.stop_loss or current_price <= self.take_profit


@dataclass
class OrderManager:
    settings: Settings
    positions: Dict[str, Position] = field(default_factory=dict)
    logs: List[str] = field(default_factory=list)

    def add_log(self, message: str) -> None:
        self.logs.append(message)
        logger.info(message)

    def get_open_position(self, symbol: str) -> Optional[Position]:
        return self.positions.get(symbol)

    def close_position(self, position: Position, exit_price: float) -> None:
        position.status = "CLOSED"
        position.exit_price = exit_price
        position.closed_at = datetime.now()
        self.add_log(
            f"Closed {position.transaction_type} {position.symbol} qty={position.quantity} "
            f"at {exit_price:.2f} P&L={position.unrealized_pnl(exit_price):.2f}"
        )
        self.positions.pop(position.symbol, None)

    def open_position(self, signal: Signal, entry_price: float) -> None:
        position = Position(
            symbol=signal.symbol,
            exchange=signal.exchange,
            transaction_type=signal.action,
            quantity=signal.quantity,
            entry_price=entry_price,
            stop_loss=signal.stop_loss,
            take_profit=signal.take_profit,
            opened_at=datetime.now(),
        )
        self.positions[signal.symbol] = position
        self.add_log(
            f"Opened {signal.action} {signal.symbol} qty={signal.quantity} "
            f"entry={entry_price:.2f} stop_loss={signal.stop_loss:.2f} take_profit={signal.take_profit:.2f}"
        )

    def execute_signal(self, signal: Signal, kite_service: KiteService) -> None:
        open_position = self.get_open_position(signal.symbol)
        if open_position:
            self.add_log(f"Position already open for {signal.symbol}, skipping signal {signal.action}")
            return

        order_response = kite_service.place_order(
            tradingsymbol=signal.symbol,
            exchange=signal.exchange,
            transaction_type=signal.action,
            quantity=signal.quantity,
        )

        entry_price = kite_service.get_last_price(signal.exchange, signal.symbol)
        self.open_position(signal, entry_price)
        self.add_log(f"Order response: {order_response}")

    def monitor_positions(self, kite_service: KiteService) -> None:
        for position in list(self.positions.values()):
            current_price = kite_service.get_last_price(position.exchange, position.symbol)
            if position.should_exit(current_price):
                self.close_position(position, current_price)

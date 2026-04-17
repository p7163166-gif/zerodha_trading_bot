import logging
import os
import time

from config import Settings
from kite_service import KiteService
from order_manager import OrderManager
from strategy import sample_quantitative_signal
from dashboard import render_console


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler()],
    )


def calculate_order_quantity(settings: Settings, price: float) -> int:
    cash_risk = settings.risk_per_trade
    if cash_risk <= 0 or settings.max_position_size <= 0:
        return settings.max_position_size

    target_qty = int(settings.max_position_size)
    return max(1, target_qty)


def main():
    settings = Settings.load()
    configure_logging(settings.log_level)
    logger = logging.getLogger(__name__)

    logger.info("Starting Zerodha Kite trading bot")
    kite_service = KiteService(settings)
    order_manager = OrderManager(settings=settings)

    if settings.trading_instrument_token:
        instrument_token = int(settings.trading_instrument_token)
    else:
        instrument_token = kite_service.resolve_instrument_token(
            settings.trading_exchange, settings.trading_symbol
        )

    while True:
        try:
            candles = kite_service.get_historical(instrument_token, interval="5minute", days=1)
            current_price = kite_service.get_last_price(settings.trading_exchange, settings.trading_symbol)
            quantity = calculate_order_quantity(settings, current_price)
            signal = sample_quantitative_signal(
                settings.trading_symbol,
                settings.trading_exchange,
                candles,
                quantity,
                settings.stop_loss_percent,
                settings.take_profit_percent,
            )

            if signal is not None:
                order_manager.execute_signal(signal, kite_service)
            order_manager.monitor_positions(kite_service)
            render_console(order_manager)
        except Exception as err:
            logger.exception("Error in trading loop: %s", err)

        time.sleep(settings.run_interval_seconds)


if __name__ == "__main__":
    main()

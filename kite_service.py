import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional

from kiteconnect import KiteConnect

from config import Settings

logger = logging.getLogger(__name__)


class KiteService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = KiteConnect(api_key=settings.kite_api_key)
        self.client.set_access_token(settings.kite_access_token)

    def resolve_instrument_token(self, exchange: str, tradingsymbol: str) -> int:
        quote_key = f"{exchange}:{tradingsymbol}"
        quote_data = self.client.quote(quote_key)
        data = quote_data.get(quote_key, {})
        token = data.get("instrument_token")
        if token is None:
            raise ValueError(f"Unable to resolve instrument token for {quote_key}")
        return int(token)

    def get_historical(self, instrument_token: int, interval: str = "5minute", days: int = 1) -> List[List]:
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        logger.debug("Fetching historical candles for %s token %s", self.settings.trading_symbol, instrument_token)
        return self.client.historical_data(
            instrument_token,
            from_date.strftime("%Y-%m-%d %H:%M:%S"),
            to_date.strftime("%Y-%m-%d %H:%M:%S"),
            interval,
        )

    def place_order(
        self,
        tradingsymbol: str,
        exchange: str,
        transaction_type: str,
        quantity: int,
        price: float = 0.0,
        order_type: str = "MARKET",
        product: str = "MIS",
    ) -> Dict:
        logger.info(
            "Placing order %s %s %s qty=%s", transaction_type, tradingsymbol, exchange, quantity
        )
        return self.client.place_order(
            tradingsymbol=tradingsymbol,
            exchange=exchange,
            transaction_type=transaction_type,
            quantity=quantity,
            order_type=order_type,
            product=product,
        )

    def get_quote(self, exchange: str, tradingsymbol: str) -> Dict:
        quote_key = f"{exchange}:{tradingsymbol}"
        return self.client.quote(quote_key).get(quote_key, {})

    def get_last_price(self, exchange: str, tradingsymbol: str) -> float:
        quote = self.get_quote(exchange, tradingsymbol)
        last_price = quote.get("last_price")
        if last_price is None:
            raise ValueError(f"Quote missing last_price for {exchange}:{tradingsymbol}")
        return float(last_price)

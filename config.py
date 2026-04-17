import os
from dataclasses import dataclass


def _env(name: str, default=None, required=False):
    value = os.getenv(name, default)
    if required and not value:
        raise EnvironmentError(f"Environment variable {name} is required but not set")
    return value


@dataclass(frozen=True)
class Settings:
    kite_api_key: str
    kite_api_secret: str
    kite_access_token: str
    kite_user_id: str
    trading_symbol: str
    trading_exchange: str
    trading_instrument_token: str
    risk_per_trade: float
    max_position_size: int
    stop_loss_percent: float
    take_profit_percent: float
    run_interval_seconds: int
    gcp_project: str
    gcp_region: str
    log_level: str

    @classmethod
    def load(cls):
        return cls(
            kite_api_key=_env("KITE_API_KEY", required=True),
            kite_api_secret=_env("KITE_API_SECRET", required=True),
            kite_access_token=_env("KITE_ACCESS_TOKEN", required=True),
            kite_user_id=_env("KITE_USER_ID", required=True),
            trading_symbol=_env("TRADING_SYMBOL", required=True),
            trading_exchange=_env("TRADING_EXCHANGE", "NSE"),
            trading_instrument_token=_env("TRADING_INSTRUMENT_TOKEN", ""),
            risk_per_trade=float(_env("RISK_PER_TRADE", "0.01")),
            max_position_size=int(_env("MAX_POSITION_SIZE", "100")),
            stop_loss_percent=float(_env("STOP_LOSS_PERCENT", "0.01")),
            take_profit_percent=float(_env("TAKE_PROFIT_PERCENT", "0.02")),
            run_interval_seconds=int(_env("RUN_INTERVAL_SECONDS", "300")),
            gcp_project=_env("GCP_PROJECT", required=True),
            gcp_region=_env("GCP_REGION", "us-central1"),
            log_level=_env("LOG_LEVEL", "INFO"),
        )

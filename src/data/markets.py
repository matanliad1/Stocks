from dataclasses import dataclass


@dataclass(frozen=True)
class MarketConfig:
    name: str
    timezone: str
    currency: str


US_MARKET = MarketConfig(name="US", timezone="America/New_York", currency="USD")
IL_MARKET = MarketConfig(name="IL", timezone="Asia/Jerusalem", currency="ILS")

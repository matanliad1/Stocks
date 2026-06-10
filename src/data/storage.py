from __future__ import annotations

import json
from pathlib import Path


DATA_DIR = Path("data")
PORTFOLIO_FILE = DATA_DIR / "portfolio.json"


def ensure_storage() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    if not PORTFOLIO_FILE.exists():
        PORTFOLIO_FILE.write_text(json.dumps([], indent=2), encoding="utf-8")


def load_portfolio() -> list[dict]:
    ensure_storage()
    return json.loads(PORTFOLIO_FILE.read_text(encoding="utf-8"))


def save_portfolio(items: list[dict]) -> None:
    ensure_storage()
    PORTFOLIO_FILE.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


def get_portfolio_symbols() -> list[str]:
    return sorted({item.get("symbol", "").upper() for item in load_portfolio() if item.get("symbol")})

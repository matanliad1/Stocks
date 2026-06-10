from __future__ import annotations

from io import BytesIO
import xml.etree.ElementTree as ET

import pandas as pd
import requests
import yfinance as yf


def search_symbols(query: str) -> list[dict]:
    if not query:
        return []
    ticker = yf.Ticker(query)
    try:
        info = ticker.get_info()
    except Exception:
        info = {}
    symbol = (info.get("symbol") or query).upper()
    name = info.get("shortName") or info.get("longName") or symbol
    return [{"symbol": symbol, "displaySymbol": symbol, "description": name}]


def get_quote(symbol: str) -> dict:
    ticker = yf.Ticker(symbol)
    info = ticker.get_info()
    website = info.get("website") or ""
    logo_url = info.get("logo_url") or ""
    if not logo_url and website:
        domain = website.replace("https://", "").replace("http://", "").split("/")[0]
        logo_url = f"https://logo.clearbit.com/{domain}"
    return {
        "symbol": symbol.upper(),
        "name": info.get("shortName") or info.get("longName") or symbol.upper(),
        "currency": info.get("currency", "USD"),
        "exchange": info.get("exchange", ""),
        "website": website,
        "logo_url": logo_url,
        "price": info.get("currentPrice") or info.get("regularMarketPrice"),
        "market_cap": info.get("marketCap"),
        "change_percent": info.get("regularMarketChangePercent"),
        "change": info.get("regularMarketChange"),
        "pre_market_change_percent": info.get("preMarketChangePercent"),
        "post_market_change_percent": info.get("postMarketChangePercent"),
    }


def get_history(symbol: str, period: str = "1y") -> pd.DataFrame:
    data = yf.download(symbol, period=period, progress=False, auto_adjust=False)
    if data is None or data.empty:
        return pd.DataFrame()
    return data


def get_market_news(category: str = "general", limit: int = 20) -> list[dict]:
    rss_url = "https://feeds.finance.yahoo.com/rss/2.0/headline?s=^GSPC&region=US&lang=en-US"
    try:
        response = requests.get(rss_url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        root = ET.parse(BytesIO(response.content)).getroot()
        items = []
        for item in root.findall(".//item")[:limit]:
            items.append(
                {
                    "headline": item.findtext("title", default=""),
                    "summary": item.findtext("description", default=""),
                    "url": item.findtext("link", default=""),
                    "site_image": f"https://www.google.com/s2/favicons?domain={item.findtext('link', default='').split('/')[2] if item.findtext('link', default='').startswith('http') and '/' in item.findtext('link', default='') else 'finance.yahoo.com'}&sz=64",
                }
            )
        if items:
            return items
    except Exception:
        pass
    return [
        {
            "headline": "News feed temporarily unavailable",
            "summary": "Yahoo Finance RSS rate-limited the request. Try again later.",
            "url": "",
        }
    ]


def get_hebrew_market_news(limit: int = 20) -> list[dict]:
    rss_url = "https://news.google.com/rss/search?q=מניות+OR+בורסה+OR+כלכלה&hl=he&gl=IL&ceid=IL:he"
    try:
        response = requests.get(rss_url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        root = ET.parse(BytesIO(response.content)).getroot()
        items = []
        for item in root.findall(".//item")[:limit]:
            items.append(
                {
                    "headline": item.findtext("title", default=""),
                    "summary": item.findtext("description", default=""),
                    "url": item.findtext("link", default=""),
                    "site_image": "https://www.google.com/s2/favicons?domain=news.google.com&sz=64",
                }
            )
        if items:
            return items
    except Exception:
        pass
    return []


def get_earnings_calendar(symbol: str | None = None, limit: int = 50) -> list[dict]:
    if not symbol:
        return []
    ticker = yf.Ticker(symbol)
    try:
        dates = ticker.get_earnings_dates(limit=limit)
    except Exception:
        return []
    if dates is None or dates.empty:
        return []
    rows = []
    for _, row in dates.reset_index().iterrows():
        rows.append(row.to_dict())
    return rows[:limit]


def get_analyst_recommendations(symbol: str, limit: int = 20) -> list[dict]:
    ticker = yf.Ticker(symbol)
    try:
        rec = ticker.recommendations
    except Exception:
        return []
    if rec is None or rec.empty:
        return []
    rows = rec.reset_index().tail(limit)
    return rows.to_dict(orient="records")

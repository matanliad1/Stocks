import streamlit as st
import pandas as pd
from src.data.providers import get_earnings_calendar, get_history, get_quote, search_symbols
from src.data.storage import get_portfolio_symbols, load_portfolio, save_portfolio
from src.utils.formatting import format_currency


US_TOP_STOCK_UNIVERSE = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "BRK-B", "TSLA", "AVGO", "LLY",
    "JPM", "V", "XOM", "WMT", "UNH",
]

IL_TOP_STOCK_UNIVERSE = [
    "TEVA", "NICE", "LUMI.TA", "POLI.TA", "DSCT.TA",
    "PHOE.TA", "AZRG.TA", "FIBI.TA", "ESLT.TA", "ICL.TA",
    "MZTF.TA", "ENLT.TA", "TSEM", "CGG", "OPCE.TA",
]

IL_NAMES_HE = {
    "TEVA": "טבע",
    "NICE": "נייס",
    "LUMI.TA": "בנק לאומי",
    "POLI.TA": "בנק הפועלים",
    "DSCT.TA": "בנק דיסקונט",
    "PHOE.TA": "פניקס",
    "AZRG.TA": "אזריאלי",
    "FIBI.TA": "הבנק הבינלאומי",
    "ESLT.TA": "אלביט מערכות",
    "ICL.TA": "כיל",
    "MZTF.TA": "מזרחי טפחות",
    "ENLT.TA": "אנלייט",
    "TSEM": "טאואר",
    "CGG": "סי.ג'י.ג'י",
    "OPCE.TA": "אופקו",
}

GRAPH_PERIODS = [
    ("1 יום", "1d"),
    ("5 ימים", "5d"),
    ("1 שבוע", "1wk"),
    ("1 חודש", "1mo"),
    ("1 שנה", "1y"),
    ("מקסימום", "max"),
]


def format_percent(value: object) -> str:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "N/A"
    return f"{v:.2f}%"


def format_number(value: object) -> str:
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return "N/A"


def render_static_line_chart(df: pd.DataFrame) -> None:
    if df.empty or "date" not in df.columns or "close" not in df.columns:
        st.info("אין נתונים לגרף.")
        return
    chart_df = df.copy()
    chart_df["date"] = pd.to_datetime(chart_df["date"], errors="coerce")
    chart_df = chart_df.dropna(subset=["date", "close"])
    if chart_df.empty:
        st.info("אין נתונים לגרף.")
        return
    values = chart_df["close"].tolist()
    width, height, pad = 1100, 380, 44
    min_v, max_v = min(values), max(values)
    span = max(max_v - min_v, 1e-9)
    step = (width - pad * 2) / max(len(values) - 1, 1)
    points = []
    for i, v in enumerate(values):
        x = pad + i * step
        y = height - pad - ((v - min_v) / span) * (height - pad * 2)
        points.append(f"{x:.1f},{y:.1f}")
    color = "#16a34a" if values[-1] >= values[0] else "#dc2626"
    svg = f'''
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="380">
      <rect width="100%" height="100%" fill="white"/>
      <line x1="{pad}" y1="{height-pad}" x2="{width-pad}" y2="{height-pad}" stroke="#d1d5db" stroke-width="1"/>
      <line x1="{pad}" y1="{pad}" x2="{pad}" y2="{height-pad}" stroke="#d1d5db" stroke-width="1"/>
      <line x1="{pad}" y1="{pad + (height - pad * 2) * 0.25:.1f}" x2="{width-pad}" y2="{pad + (height - pad * 2) * 0.25:.1f}" stroke="#e5e7eb" stroke-width="1" stroke-dasharray="4 4"/>
      <line x1="{pad}" y1="{pad + (height - pad * 2) * 0.5:.1f}" x2="{width-pad}" y2="{pad + (height - pad * 2) * 0.5:.1f}" stroke="#e5e7eb" stroke-width="1" stroke-dasharray="4 4"/>
      <line x1="{pad}" y1="{pad + (height - pad * 2) * 0.75:.1f}" x2="{width-pad}" y2="{pad + (height - pad * 2) * 0.75:.1f}" stroke="#e5e7eb" stroke-width="1" stroke-dasharray="4 4"/>
      <polyline fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="{' '.join(points)}"/>
      <text x="{width - pad}" y="{pad}" text-anchor="end" font-size="16" fill="#6b7280">{values[-1]:.2f}</text>
    </svg>
    '''
    st.markdown(svg, unsafe_allow_html=True)


def change_color(value: object) -> str:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "#6b7280"
    if v > 0:
        return "#15803d"
    if v < 0:
        return "#b91c1c"
    return "#6b7280"


def market_session_change_color(pre: object, post: object) -> str:
    pre_v = None
    post_v = None
    try:
        pre_v = float(pre)
    except (TypeError, ValueError):
        pass
    try:
        post_v = float(post)
    except (TypeError, ValueError):
        pass
    value = pre_v if pre_v is not None else post_v
    if value is None:
        return "#9ca3af"
    return change_color(value)


def render_stock_cards(rows: list[dict], title: str, limit: int) -> None:
    st.subheader(title)
    selected = rows[:limit]
    if not selected:
        st.info("לא נמצאו נתונים.")
        return
    for row in selected:
        ch = change_color(row.get('change_percent'))
        st.markdown(
            f"""
            <div style='border:1px solid var(--border-color);border-left:5px solid {ch};border-radius:18px;padding:14px 16px;margin-bottom:10px;background:var(--secondary-background-color);box-shadow:0 1px 2px rgba(0,0,0,0.04);'>
              <div style='font-size:18px;font-weight:700;margin-bottom:4px;color:var(--text-color);'>{row.get('symbol', '')}</div>
              <div style='font-size:14px;color:var(--secondary-text-color);margin-bottom:12px;'>{row.get('name', '')}</div>
              <div style='display:flex;flex-wrap:wrap;gap:10px;'>
                <div style='padding:8px 10px;border-radius:12px;background:var(--secondary-background-color);border:1px solid var(--border-color);color:var(--text-color);'>מחיר: {format_currency(float(row.get('price') or 0), row.get('currency', 'USD'))}</div>
                <div style='padding:8px 10px;border-radius:12px;background:var(--secondary-background-color);border:1px solid var(--border-color);color:var(--text-color);'>שווי שוק: {format_number(row.get('market_cap'))}</div>
                <div style='padding:8px 10px;border-radius:12px;background:{ch};border:1px solid {ch};color:white;'>שינוי %: {format_percent(row.get('change_percent'))}</div>
                <div style='padding:8px 10px;border-radius:12px;background:{market_session_change_color(row.get("pre_market_change_percent"), row.get("post_market_change_percent"))};border:1px solid {market_session_change_color(row.get("pre_market_change_percent"), row.get("post_market_change_percent"))};color:white;'>Pre/After: {format_percent(row.get("pre_market_change_percent") if row.get("pre_market_change_percent") is not None else row.get("post_market_change_percent"))}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


@st.cache_data(ttl=15)
def cached_quote(symbol: str, refresh_token: int) -> dict:
    return get_quote(symbol)


@st.cache_data(ttl=15)
def cached_history(symbol: str, period: str, refresh_token: int) -> pd.DataFrame:
    return get_history(symbol, period=period)


@st.cache_data(ttl=30)
def cached_news(refresh_token: int) -> list[dict]:
    return get_market_news()


@st.cache_data(ttl=30)
def cached_earnings(symbol: str, refresh_token: int) -> list[dict]:
    return get_earnings_calendar(symbol, limit=5)


def render_home() -> None:
    st.set_page_config(page_title="Stocks Tracker", layout="wide")

    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
        div[data-testid="stDataFrame"] {border-radius: 14px; overflow: hidden;}
        :root {
            --text-color: #111827;
            --secondary-text-color: #4b5563;
            --secondary-background-color: #f8fafc;
            --border-color: #e5e7eb;
        }
        @media (prefers-color-scheme: dark) {
            :root {
                --text-color: #f9fafb;
                --secondary-text-color: #d1d5db;
                --secondary-background-color: #111827;
                --border-color: #374151;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("Matan stocks")
    st.write("אפליקציית מניות בסיסית ב-Streamlit")
    if "refresh_token" not in st.session_state:
        st.session_state.refresh_token = 0
    if st.button("רענן נתונים"):
        st.cache_data.clear()
        st.session_state.refresh_token += 1
    refresh_token = st.session_state.refresh_token

    with st.spinner("טוען מניות גדולות..."):
        us_rows = []
        for symbol in US_TOP_STOCK_UNIVERSE:
            try:
                q = cached_quote(symbol, refresh_token)
                us_rows.append(q)
            except Exception:
                continue
        us_rows = sorted([r for r in us_rows if r.get("market_cap")], key=lambda x: x["market_cap"], reverse=True)

        il_rows = []
        for symbol in IL_TOP_STOCK_UNIVERSE:
            try:
                q = cached_quote(symbol, refresh_token)
                il_rows.append(q)
            except Exception:
                continue
        for r in il_rows:
            r["name"] = IL_NAMES_HE.get(r.get("symbol", ""), r.get("name", ""))
        il_rows = sorted([r for r in il_rows if r.get("market_cap")], key=lambda x: x["market_cap"], reverse=True)

    if us_rows or il_rows:
        col_a, col_b = st.columns(2)
        with col_a:
            render_stock_cards(us_rows, "10 biggest stocks", 12)
        with col_b:
            render_stock_cards(il_rows, "5 biggest israeli stocks", 8)

    search = st.text_input("חיפוש מניה", value="AAPL").strip().upper()
    period_label = st.selectbox("טווח גרף", [label for label, _ in GRAPH_PERIODS], index=4)
    period = dict(GRAPH_PERIODS)[period_label]

    matches = search_symbols(search) if search else []
    if matches:
        options = {f'{m.get("displaySymbol", m.get("symbol"))} - {m.get("description", "")}'.strip(" -"): m.get("symbol") for m in matches}
        symbol = st.selectbox("תוצאה", list(options.keys()))
        symbol = options[symbol]
    else:
        symbol = search

    if symbol:
        quote = cached_quote(symbol, refresh_token)
        history = cached_history(symbol, period, refresh_token)

        detail_cols = st.columns(4)
        detail_cols[0].markdown(f"**שם:** {quote['name']}")
        detail_cols[1].markdown(f"**מחיר:** {format_currency(float(quote['price'] or 0), quote['currency'])}")
        detail_cols[2].markdown(f"**שינוי %:** {format_percent(quote.get('change_percent'))}")
        session_change = quote.get("pre_market_change_percent") if quote.get("pre_market_change_percent") is not None else quote.get("post_market_change_percent")
        session_color = market_session_change_color(quote.get("pre_market_change_percent"), quote.get("post_market_change_percent"))
        detail_cols[3].markdown(
            f"<div style='padding:10px 12px;border-radius:12px;background:{session_color};color:white;'><b>Pre/After</b>: {format_percent(session_change)}</div>",
            unsafe_allow_html=True,
        )

        if not history.empty:
            close = history["Close"] if "Close" in history.columns else history.xs("Close", axis=1, level=-1)
            if isinstance(close, pd.DataFrame):
                close = close.iloc[:, 0]
            chart_df = close.reset_index()
            chart_df.columns = ["date", "close"]
            render_static_line_chart(chart_df)
            st.dataframe(history.tail(20), use_container_width=True)
        else:
            st.warning("לא נמצאו נתונים היסטוריים למניה הזו.")

        st.subheader("תיק השקעות")
        portfolio = load_portfolio()
        with st.form("add_to_portfolio"):
            qty = st.number_input("כמות", min_value=1, value=1, step=1)
            buy_price = st.number_input("מחיר קנייה", min_value=0.0, value=float(quote["price"] or 0), step=0.1)
            submitted = st.form_submit_button("הוסף לתיק")
            if submitted:
                portfolio.append({"symbol": symbol, "quantity": int(qty), "buy_price": float(buy_price)})
                save_portfolio(portfolio)
                st.success("נוסף לתיק")

        if portfolio:
            st.dataframe(portfolio, use_container_width=True)

        symbols = get_portfolio_symbols()
        if symbols:
            st.subheader("דוחות קרובים למניות בתיק")
            all_reports = []
            for s in symbols:
                for report in cached_earnings(s, refresh_token):
                    all_reports.append({"symbol": s, **report})
            if all_reports:
                st.dataframe(all_reports, use_container_width=True)
    else:
        st.info("הכנס סימבול כדי להתחיל, למשל AAPL, MSFT או TSLA.")

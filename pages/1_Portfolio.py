import streamlit as st
from src.data.providers import get_earnings_calendar
from src.data.storage import get_portfolio_symbols, load_portfolio


st.title("Portfolio")
portfolio = load_portfolio()
if portfolio:
    st.dataframe(portfolio, use_container_width=True)
    symbols = get_portfolio_symbols()
    if symbols:
        st.subheader("Upcoming reports for holdings")
        rows = []
        for symbol in symbols:
            for report in get_earnings_calendar(symbol, limit=5):
                rows.append({"symbol": symbol, **report})
        if rows:
            st.dataframe(rows, use_container_width=True)
        else:
            st.info("לא נמצאו דוחות קרובים עבור האחזקות.")
else:
    st.info("אין עדיין אחזקות בתיק.")

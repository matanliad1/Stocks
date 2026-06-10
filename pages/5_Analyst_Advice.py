import streamlit as st

from src.data.providers import get_analyst_recommendations


st.title("המלצות אנליסטים")

symbol = st.text_input("סימבול", value="AAPL").strip().upper()

if symbol:
    rows = get_analyst_recommendations(symbol)
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("לא נמצאו המלצות אנליסטים למניה הזו.")

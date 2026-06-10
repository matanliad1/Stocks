import streamlit as st
import pandas as pd

from src.data.providers import get_earnings_calendar


st.title("Upcoming Financial Reports")


@st.cache_data(ttl=600)
def cached_reports() -> list[dict]:
    return get_earnings_calendar(limit=100)


reports = cached_reports()

if reports:
    df = pd.DataFrame(reports)
    date_col = next((c for c in df.columns if "date" in c.lower()), None)
    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce").dt.strftime("%Y-%m-%d %H:%M")
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("לא נמצאו דוחות קרובים כרגע.")

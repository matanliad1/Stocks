import streamlit as st

from src.data.providers import get_hebrew_market_news, get_market_news


st.title("חדשות גדולות")


@st.cache_data(ttl=600)
def cached_news() -> list[dict]:
    return get_market_news()


@st.cache_data(ttl=600)
def cached_hebrew_news() -> list[dict]:
    return get_hebrew_market_news()


news = cached_news()
hebrew_news = cached_hebrew_news()

col_en, col_he = st.columns(2)
with col_en:
    st.subheader("English News")
    if news:
        for item in news[:5]:
            c1, c2 = st.columns([1, 6])
            with c1:
                if item.get("site_image"):
                    st.image(item.get("site_image"), width=56)
            with c2:
                st.write(item.get("headline", ""))
                if item.get("url"):
                    st.link_button("Read", item.get("url", ""))
            st.divider()
    else:
        st.info("No news found.")

with col_he:
    st.subheader("חדשות בעברית")
    if hebrew_news:
        for item in hebrew_news[:5]:
            c1, c2 = st.columns([1, 6])
            with c1:
                if item.get("site_image"):
                    st.image(item.get("site_image"), width=56)
            with c2:
                st.write(item.get("headline", ""))
                if item.get("url"):
                    st.link_button("לכתבה", item.get("url", ""))
            st.divider()
    else:
        st.info("לא נמצאו חדשות בעברית.")


# -*- coding: utf-8 -*-
"""
Streamlit app: Naver News Search
- Follows the structure shown in the screenshots
- Requires a config.py file with NAVER_CLIENT_ID and NAVER_CLIENT_SECRET
Run:
    streamlit run streamlit_app.py
"""
import os
import urllib.parse
import requests
import streamlit as st
from bs4 import BeautifulSoup

# Prefer config.py; fall back to environment variables
try:
    from config import NAVER_CLIENT_ID, NAVER_CLIENT_SECRET  # type: ignore
except Exception:
    NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID", "")
    NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET", "")

NAVER_NEWS_ENDPOINT = "https://openapi.naver.com/v1/search/news.json"

def strip_html_tags(text: str) -> str:
    """Remove HTML tags from a string using BeautifulSoup."""
    if not text:
        return ""
    soup = BeautifulSoup(text, "html.parser")
    return soup.get_text()

def get_news(query: str, display: int = 10, start: int = 1, sort: str = "sim"):
    """Call Naver News Search API and return JSON or None on failure."""
    if not query:
        return None

    params = {
        "query": query,
        "display": max(1, min(int(display), 100)),  # Naver limit 100
        "start": max(1, int(start)),
        "sort": sort,
    }
    url = f"{NAVER_NEWS_ENDPOINT}?{urllib.parse.urlencode(params)}"
    headers = {
        "X-Naver-Client-Id": NAVER_CLIENT_ID,
        "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
    }
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code == 200:
            return resp.json()
        else:
            st.error(f"API 호출 실패: HTTP {resp.status_code} - {resp.text}")
            return None
    except requests.RequestException as e:
        st.error(f"요청 중 오류: {e}")
        return None

def main():
    st.set_page_config(page_title="네이버 뉴스 검색", page_icon="📰", layout="centered")
    st.title("네이버 뉴스 검색")

    # Small credential notice (hidden if set)
    if not (NAVER_CLIENT_ID and NAVER_CLIENT_SECRET):
        with st.expander("⚙️ API 자격 증명 설정 방법", expanded=False):
            st.markdown(
                """
                * `config.py` 파일에 `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET`를 저장하거나  
                  환경변수 `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET`를 설정하세요.
                """
            )

    query = st.text_input("검색어를 입력하세요", placeholder="예: 12월 날씨")
    col1, col2, col3 = st.columns(3)
    with col1:
        display = st.number_input("표시 개수", min_value=1, max_value=100, value=10, step=1)
    with col2:
        sort = st.selectbox("정렬", options=[("정확도", "sim"), ("날짜순", "date")], index=0, format_func=lambda x: x[0])[1]
    with col3:
        start = st.number_input("시작 위치", min_value=1, value=1, step=1)

    if st.button("검색"):
        news_data = get_news(query, display=display, start=start, sort=sort)
        if not news_data or "items" not in news_data or not news_data["items"]:
            st.write("검색 결과가 없습니다.")
            return

        st.write("검색 결과:")
        for item in news_data["items"]:
            title = strip_html_tags(item.get("title", ""))
            desc = strip_html_tags(item.get("description", ""))
            link = item.get("link") or item.get("originallink")
            # Render title as a clickable link (HTML allowed)
            st.write(f"""<a href="{link}" target="_blank" rel="noopener noreferrer">{title}</a><br>{desc}""", unsafe_allow_html=True)

if __name__ == "__main__":
    main()

import streamlit as st

# 페이지 정의
index_page = st.Page("./pages/index.py", title="메디큐(MediQ)", icon="💊")
chat_page = st.Page("./pages/chat.py", title="AI Chat", icon="💬")

# 네비게이션 메뉴 설정
navigation = st.navigation([index_page, chat_page])
navigation.run()
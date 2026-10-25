import streamlit as st
from src.agent_builder import create_edrug_agent, run_agent
from dotenv import load_dotenv
import asyncio
load_dotenv()

st.title("💬 AI Chat")
st.info("궁금하신 의약품 정보나 증상·효능 등을 입력해주세요.")
# 대화 기록 저장소 
if "messages" not in st.session_state:
    st.session_state.messages = []

# 이벤트 루프 생성 
# 스트림릿은 버튼 클릭이나 동작 시 rerun 되기 때문에 이벤트 루프를 세션에 저장해서 계속 사용할 수 있도록 함
if "event_loop" not in st.session_state:
    # asyncio 이벤트 루프 새로 생성해서 세션 상태에 저장
    st.session_state.event_loop = asyncio.new_event_loop()

if "agent" not in st.session_state:
    loop = st.session_state.event_loop
    # 에이전트 생성 및 세션 저장
    st.session_state.agent = loop.run_until_complete(create_edrug_agent())

# 에이전트, 이벤트 루프 가져오기 
agent = st.session_state.agent
loop = st.session_state.event_loop

# 사용자 입력
THREAD_ID = "drug_agent1"
prompt = st.chat_input("궁금하신 의약품 정보나 아픈 증상을 입력해주세요.")

if prompt and agent:
    # 사용자 메시지 저장
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.spinner("답변을 생성중입니다..."):
        response = loop.run_until_complete(run_agent(agent, prompt, THREAD_ID))
    
    st.session_state.messages.append({"role": "assistant", "content": response})

# 이전 대화 내용 출력
for message in st.session_state.messages:
    speaker = "user" if message["role"] == "user" else "assistant"
    with st.chat_message(speaker):
        st.markdown(message["content"])
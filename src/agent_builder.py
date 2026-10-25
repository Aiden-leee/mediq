# agent 구성 및 생성 파일
# pip install langgraph-checkpoint-sqlite
from langchain.agents.middleware import wrap_tool_call
from langchain_core.messages import ToolMessage
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from src.config import MODEL_NAME, TEMPERATURE, SYSTEM_PROMPT, DB_PATH, MCP_SERVER
from langchain_mcp_adapters.client import MultiServerMCPClient
# 체크포인트를 sqlite 에 저장하기
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
import aiosqlite

# 도구 실행 중 오류나도 대화 계속 진행하기 위해 예외 처리
@wrap_tool_call
async def handle_tool_error(request, handler):
    try:
        return await handler(request)
    except Exception as e:
        return ToolMessage(content=f"도구 실행 오류: {e}",
            tool_call_id=request.tool_call['id'],
            status='error',
        )

# 에이전트 생성
async def create_edrug_agent():
    # 체크포인트 저장을 위한 데이터베이스 연결
    conn = await aiosqlite.connect(DB_PATH)

    # 체크포인트 저장을 위한 체크포인트 객체 생성
    checkpointer = AsyncSqliteSaver(conn)

    # 모델 생성
    model = ChatOpenAI(model=MODEL_NAME, temperature=TEMPERATURE)

    # MCP 클라이언트 생성 
    client = MultiServerMCPClient(MCP_SERVER)

    # 도구 목록 가져오기 
    mcp_tools = await client.get_tools()

    # 에이전트 생성
    agent = create_agent(
        model=model,
        tools=mcp_tools,
        checkpointer=checkpointer,
        system_prompt=SYSTEM_PROMPT,
        middleware=[handle_tool_error],
    )

    return agent

# 에이전트 실행
async def run_agent(agent, query, thread_id):
    full_response = ""
    config = {"configurable": {"thread_id": thread_id}}
    
    async for chunk in agent.astream(
        {"messages": [{"role": "user", "content": query}]},
        config=config,
        stream_mode="values"
    ):
        if "messages" not in chunk:
            continue

        # 최신 메시지
        latest_message = chunk['messages'][-1]
        
        # 최신 메시지가 AIMessage 인 경우
        if latest_message.__class__.__name__ == "AIMessage":
            print("="* 50)
            print(latest_message.response_metadata)
            print("="* 50)
            # 최신 메시지가 내용이 있고, 도구 호출 이후 메시지가 아닌 경우
            # finish_reason 값의종류
            # stop: 정상 종료. 모델이 문장을 자연스럽게 끝마쳤거나, 지정한 정지 시퀀스(stop 파라미터)를 만나 완료된 상태입니다.
            # length: 최대 토큰 수 도달로 인해 종료된 상태입니다.
            # tool_calls: 도구/함수 호출 요청. 사용자가 등록한 툴(Function Calling)을 실행해야 해서 텍스트 출력을 멈추고 함수 인자(Arguments)를 반환한 상태입니다.
            # content_filter: 안전 정책 위반 감지. 출력 내용이 안전 필터나 모더레이션 정책에 걸려 생성이 중단된 상태입니다.
            if (latest_message.content and 
                latest_message.response_metadata.get("finish_reason") != "tool_calls"):
                full_response = latest_message.content

    return full_response
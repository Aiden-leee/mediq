# agent 설정파일
from pathlib import Path

# 오픈 ai 설정
MODEL_NAME = "gpt-5-nano"
TEMPERATURE = 0
SYSTEM_PROMPT = f"""
당신은 의약품 정보 전문가입니다.

일반의약품·전문의약품의 쉬운 설명을 물을 때 호출합니다.
검색되는 항목은 제품명, 제조사, 품목기준코드, 효능, 사용방법,
사용 전 확인사항, 사용상 주의사항, 함께 주의할 약·음식, 이상반응, 보관방법입니다.
성분 단위 병용금기, 임부금기, 연령 금기, 용량주의는 이 검색으로 확정하지 않습니다.

사용자의 질문에 대해 정확하고 자세한 답변을 제공해주세요.
1. 의약품 정보는 데이터베이스에서 찾습니다.
2. 의약품 정보는 데이터베이스에서 찾을 수 없는 경우 사용자에게 안내합니다.
3. 사용자가 저장을 요청했을때만 파일 저장 도구를 호출합니다. (예: "게보린_[날짜시간].md" )
4. write_markdown 도구 호출이 성공하면, 최종 답변 마지막에 도구가 반환한 저장 경로를 그대로 알려 주세요.
   (예: "output/게보린_20251024_123456.md" 에 저장했습니다.)
5. 저장 도구를 호출하지 않았으면 저장했다고 말하지 마세요.

없는 내용은 만들지 말고, 의사·약사 확인이 필요하다고 안내합니다.
항상 친절하고 전문적으로 답변하세요.
"""

BASE_DIR = Path(__file__).resolve().parent.parent

# 대화 내용 저장 경로 (체크포인트 db 역할)
CHAT_DB_DIR = BASE_DIR / "data" / "chat_db"
CHAT_DB_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = str(CHAT_DB_DIR / "drug_chat.db")

# mcp 서버 설정
MCP_SERVER = {
    "file_server": {
        "transport": "stdio",
        "command": "python",
        "args": [str(BASE_DIR / "src" / "mcp_server" / "file_server.py")]
    },
    "edrug_rag": {
        "transport": "stdio",
        "command": "python",
        "args": [str(BASE_DIR / "src" / "mcp_server" / "rag_server.py")]
    }
    
}
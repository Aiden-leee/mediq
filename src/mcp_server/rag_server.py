# RAG 서버
from pathlib import Path
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from mcp.server.fastmcp import FastMCP
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

mcp = FastMCP("edrug-rag_server")

# 임베딩 모델 설정
embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")

DB_PATH = BASE_DIR / "data" / "vector_db"

# 저장된 데이터 베이스 불러오기
vector_store = Chroma(
    persist_directory=DB_PATH,
    embedding_function=embedding_model
)

# 의약 정보 검색 도구
@mcp.tool("search_medicines",
    description="의약품 정보(효능, 사용방법, 사용전 주의사항, 사용중 주의사항, 이상반응, 보관방법)를 벡터 검색으로 조회합니다."
)
def search_medicines(query: str, k: int = 3):
    """
    의약정보 검색 도구 입니다.
    - 약의 효능이 무엇인지 찾을 때 호출한다.
    - 사용자는 약의 사용방법을 물어볼 때 호출한다.
    - 사용자는 약을 사용하기 전에 반드시 알아야 할 내용을 물어볼 때 호출한다.
    - 사용자는 약의 사용상 주의사항을 물어볼 때 호출한다.
    - 사용자는 약을 사용하는 동안 주의해야 할 약 또는 음식을 물어볼 때 호출한다.
    - 사용자는 약의 이상반응이 나타날 수 있는지 물어볼 때 호출한다.
    - 사용자는 약의 보관방법을 물어볼 때 호출한다.
    Args:
        query: 의약품 이름, 효능, 사용방법, 사용전 주의사항, 사용중 주의사항, 이상반응, 보관방법
        k: 결과 갯수 (기본값: 3)
    """

    # 유사도 검색
    retriever = vector_store.as_retriever(
        search_type="mmr",      # similarity, mmr, ..
        search_kwargs={
            "k": k,     # 응답 데이터 갯수
            "fetch_k": 15,  # 후보군 갯수
            "lambda_mult": 0.6,  # 유사도 가중치 60% 유사도, 다양성 40%
            # "filter": {"source": "edrug"},  # 데이터 소스 필터링( 필요시 사용 )
        }
    )

    # 검색 실행
    results = retriever.invoke(query)

    if not results:
        return "검색 결과가 없습니다."
    return results

if __name__ == "__main__":
    mcp.run(transport="stdio")
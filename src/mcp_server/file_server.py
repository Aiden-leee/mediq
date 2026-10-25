# 파일 쓰기 도구
from datetime import datetime
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# mcp 서버 객체 생성
mcp = FastMCP("file_server")

# 파일 저장 디렉토리 
BASE_DIR = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 의약정보 저장 도구
@mcp.tool(
    "write_markdown",
    description="의약품명을 파일명으로 하여 지정된 경로에 내용을 저장합니다.",
)
def write_markdown(path: str, content: str):
    """
    파일 제목은 의약품명으로 자동 생성하여 저장합니다.
    (예: "output/약품명_[날짜시간].md" => "output/게보린_20251024_123456.md")

    Args:
        path: 저장할 파일의 경로. 단 추가적인 디렉토리는 생성하지 않습니다.
        content: 파일에 작성할 텍스트 내용
    """
    try:
        stem = Path(path).stem # 파일명 추출
        filename = f"{stem}_{get_current_date()}.md" # 파일명 생성
        file_path = OUTPUT_DIR / filename
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"파일 저장 완료: output/{filename}"
    except Exception as e:
        return f"Error: 파일 저장 중에 오류가 발생했습니다. {str(e)}"


# 현재 시간 날짜
def get_current_date():
    """현재 시간 날짜를 반환합니다. (예: "20251024_123456")"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

if __name__ == "__main__":
    mcp.run(transport="stdio")

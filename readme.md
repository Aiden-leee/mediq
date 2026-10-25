# 💊 메디큐(MediQ)

Streamlit UI + LangGraph 에이전트 + MCP(stdio) RAG/파일 도구 + OpenAI 로 구성된 **의약품 정보 챗봇**입니다.

```python
💬 의약품 정보(효능, 사용방법, 사용전 주의사항, 사용중 주의사항, 이상반응, 보관방법) 검색
```

<p align="center">
  <img src="https://github.com/user-attachments/assets/35b002a0-30b4-4602-82aa-0628d1d07657" width="48%" />
  <img src="https://github.com/user-attachments/assets/12d4adc2-b41a-4e90-9465-33ec3fc648f8" width="48%" />
</p>


---

## 1. 서비스 구성 요약

| 구성요소                        | 역할                                                   |
| --------------------------- | ---------------------------------------------------- |
| `app.py`                    | Streamlit 멀티 페이지 진입점                                 |
| `pages/chat.py`             | 채팅 UI, 에이전트 세션 유지                                    |
| `src/agent_builder.py`      | 에이전트 생성 + 에이전트 실행 + 모델생성 + MCP Client + SQLite 체크포인트 |
| `src/mcp_server/rag_server.py` | Chroma 벡터 검색                                         |
| `src/mcp_server/file_server.py` | `output/` 에 마크다운 저장                                  |
| `data/chat_db/drug_chat.db` | LangGraph 대화 체크포인트 DB                                |
| `data/vector_db/`           | e약은요 RAG 인덱스                                         |

## 2. 환경 변수

| 변수               | 필수  | 설명                          |
| ---------------- | --- | --------------------------- |
| `OPENAI_API_KEY` | 예   | 채팅·임베딩 API                  |
| `SERVICE_KEY`    | 아니오 | 공공데이터포털 API 키 (데이터 갱신·수집 시) |

- `OPENAI_API_KEY`: OPENAI 키
- `SERVICE_KEY` — 공공데이터 API로 **데이터 재수집·벡터 재구축**할 때만 필요

## **3. 모델**

- 채팅: `src/config.py` → `gpt-5-nano`
- 임베딩: `text-embedding-3-small` (RAG·`src/rag/create_vector_db.py`)

---

## 4. 사용 라이브러리

- `streamlit`,`langchain`, `langchain-openai`, `langchain-chroma`, `langchain-mcp-adapters`, `langgraph`, `langgraph-checkpoint-sqlite, aiosqlite`, `mcp`, `chromadb`, `tqdm`, `langchain-text-splitters`, `langchain-community`

## 5. Python 버전

- 3.14.7
- 클라우드/Docker는 **3.11 또는 3.12** 이미지를 권장. (패키지·휠 호환)

## 6. MCP 명령

`src/config.py`에서 MCP 실행 명령이 `"command": "python"`.  
배포 운영시에는 컨테이너·venv에서는 아래 중 하나로 맞추는 것을 권장.

- Docker: `ENV PATH="/app/.venv/bin:$PATH"` 후 `python` 유지
- 또는 `"command": "/app/.venv/bin/python"` 처럼 **절대 경로** 지정

## 7. 법·안전

- UI에 이미 있는 **「참고용·의·약사 상담」** 고지를 유지
- 공공데이터 **e약은요** 출처 표기 유지 (`pages/index.py`)
- OpenAI 사용량·비용 상한 알림 설정 ($4.8 도달 시 알림)

---

## 8. 데이터·벡터 갱신

1. e약은요 원문 갱신: `data/collectors/edrug/edrug.ipynb` 또는 수집 스크립트 → `data/collectors/edrug/edrug.md`
2. 벡터 재구축:

```bash
source .venv/bin/activate
python src/rag/create_vector_db.py
```

---

## 9. 파일 쓰기 (`write_markdown`)

에이전트가 `output/` 에 임의 파일명으로 저장 가능합니다.

```python
제목은 의약품명으로 자동 생성하여 저장합니다.
(예: "output/게보린_20251024_123456.md")
```

`output/게보린_20251024.md` 생성 확인

---

## 10. Test

1. 메인 페이지 로드 (`/`)
2. AI Chat에서: `「타이레놀」 효능을 알려주세요` → RAG 검색·답변 확인
3. `방금 내용을 저장해줘` → `output/게보린_20251024_123456.md` 생성

---
## 11. 화면 영상 미리보기
### 메인 화면
https://github.com/user-attachments/assets/f692c958-9088-40ef-a43a-f1e5d996db14

## 채팅 화면
https://github.com/user-attachments/assets/4b4878e7-3b34-4f0e-a83d-581fd28d5587

### 내용 저장 화면
https://github.com/user-attachments/assets/de1b3f9f-f691-4f75-9d90-a7d9fe79ead2


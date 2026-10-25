# pip install tqdm 진행률 표시 라이브러리
# 벡터 데이터베이스 생성
from math import ceil
from tqdm import tqdm
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
load_dotenv()
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

print(BASE_DIR)

# 문서 로드
edrug_loader = TextLoader(BASE_DIR / "data/collectors/edrug/edrug.md", encoding="utf-8")
edrug_docs = edrug_loader.load()
# print(edrug_docs[0].page_content[:3000])
# 디렉토리에서 여러 문서 로드
# 추후 서비스 검증 시 병용금기 약물정보도 추가할 예정 
"""
taboo_loader = DirectoryLoader(
    BASE_DIR / "data/collectors/taboo/md/",
    glob="*.md",
    loader_cls=TextLoader,
    loader_kwargs={"encoding": "utf-8"}
)
taboo_docs = taboo_loader.load()
# 로드된 문서 개수 확인
print(f"로드된 taboo 문서 개수: {len(taboo_docs)}")
# print(taboo_docs[0].page_content[:3000])
"""
# 메타 데이터 추가
for doc in edrug_docs:
    doc.metadata["source"] = "edrug"
    doc.metadata['category'] = '의약품상세정보'

"""
for doc in taboo_docs:
    doc.metadata["source"] = "taboo"
    doc.metadata['category'] = '병용금기 약물정보'

# taboo_chunks = text_splitter.split_documents(taboo_docs)
# print(f"분할된 taboo 문서 개수: {len(taboo_chunks)}")
"""
# 청킹 
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", " ", ""]
)

# 문서 분할
edrug_chunks = text_splitter.split_documents(edrug_docs)
print(f"분할된 edrug 문서 개수: {len(edrug_chunks)}")


# 분할 청크 합치기
all_splits = edrug_chunks

# print(f"청크 내용 일부: {all_splits[0].page_content[:1000]}")
# print(f"청크 taboo 메타데이터: {taboo_chunks[0].metadata}")
print(f"청크 edrug 메타데이터: {edrug_chunks[0].metadata}")

# 임베딩 모델
embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")

# 벡터 저장소 경로
persist_directory = BASE_DIR / "data" / "vector_db"

# 벡터 저장소 초기화 
vector_store = Chroma(
    # documents=all_splits,
    embedding_function=embedding_model,
    persist_directory=persist_directory
)

# 한 번에 처리할 청크 크기 정하기
batch_size = 500
num_batches = ceil(len(all_splits) / batch_size)

print(f"총 {len(all_splits)}개의 청크를 {num_batches}번으로 나누어 임베딩을 시작합니다...")

for i in tqdm(range(num_batches), desc="벡터 DB 저장 진행률"):
    start_idx = i * batch_size
    end_idx = min((i+1) * batch_size, len(all_splits))
    batch_docs = edrug_chunks[start_idx:end_idx]

    # 임베딩 처리 후 벡터 저장소에 추가
    vector_store.add_documents(batch_docs)

print(f"벡터 저장소 생성 완료: {persist_directory}")

# 총 1250개의 청크를 3번으로 나누어 임베딩을 시작합니다...
# 벡터 DB 저장 진행률: 100%|██████████| 3/3 [00:15<00:00,  5.12s/it]
# 벡터 저장소 생성 완료: data/vector_db
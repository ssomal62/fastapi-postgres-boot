"""
21-23단계: SQLAlchemy 데이터 접근 로직

이 모듈은 SQLAlchemy를 사용하여 데이터베이스와 상호작용하는 리포지토리 클래스를 구현합니다.
문서의 저장, 조회, 검색을 위한 SQLAlchemy 쿼리를 실행합니다.

작성해야 할 내용:
1. insert_document() 함수 (21단계): 문서 저장
2. get_document() 함수 (22단계): 문서 조회
3. search_documents() 함수 (23단계): 문서 검색

필요한 import:
- sqlalchemy.orm.Session
- app.domain.entities에서 Document 모델과 Pydantic 스키마들
- typing 모듈 (필요한 경우)

단계별 구현:
- 21단계: 문서 저장 함수 작성
- 22단계: 문서 조회 함수 작성
- 23단계: 문서 검색 함수 작성
- 24-26단계: UseCase에서 이 함수들을 사용

예시 구조:
def insert_document(db: Session, doc: DocumentCreate) -> Document:
    # 문서 저장 및 Document 객체 반환
    pass

def get_document(db: Session, doc_id: int) -> Optional[Document]:
    # 문서 조회
    pass

def search_documents(db: Session, query: str, lang: str, top_k: int) -> List[Document]:
    # 풀텍스트 검색
    pass

이제 위 내용을 바탕으로 SQLAlchemy를 사용한 데이터 접근 함수들을 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
# 힌트: Session, or_, Document, DocumentCreate, Optional, List가 필요합니다
from typing import Optional, List
from sqlalchemy import or_, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.entities import DocumentCreate, Document

# 21단계: insert_document 함수 작성
# SQLAlchemy를 사용하여 문서를 저장하는 함수를 작성하세요
# 
# 구현해야 할 내용:
# 1. DocumentCreate 객체를 받아서 Document 모델 인스턴스 생성
# 2. db.add()로 세션에 추가
# 3. db.commit()으로 데이터베이스에 저장
# 4. db.refresh()로 자동 생성된 ID 등 갱
# 5. Document 객체 반환
#
# 함수 시그니처: def insert_document(db: Session, doc: DocumentCreate) -> Document:

async def insert_document(db: AsyncSession, doc: DocumentCreate) -> Document:
    # DocumentCreate에서 필요한 필드만 추출하여 Document 객체 생성
    # content_tsv는 PostgreSQL에서 자동 생성되므로 제외
    db_doc = Document(
        title=doc.title,
        content=doc.content,
        lang=doc.lang,
        tags=doc.tags if doc.tags else []  # 빈 리스트가 아닌 경우에만 설정
    )
    db.add(db_doc)
    await db.commit()
    await db.refresh(db_doc)
    return db_doc

# 22단계: get_document 함수 작성
# SQLAlchemy를 사용하여 문서를 조회하는 함수를 작성하세요
#
# 구현해야 할 내용:
# 1. db.query(Document)로 Document 테이블 쿼리 시작
# 2. filter()로 WHERE 조건 설정 (id == doc_id)
# 3. first()로 첫 번째 결과 반환 (없으면 None)
# 4. Optional[Document] 타입으로 반환
#
# 함수 시그니처: def get_document(db: Session, doc_id: int) -> Optional[Document]:

async def get_document(db: AsyncSession, doc_id: int) -> Optional[Document]:
    stmt = select(Document).where(Document.id == doc_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

"""
<스칼라> : 리스트/배열/객체가 아닌 단일 값 (ex => 42, "hello", 3.14)
.scalar() => 첫 컬럼 값 하나만 반환 (없으면 None, 여러 행이면 첫 행만)
.scalars() => 첫 컬럼 값들의 리스트
.scalar_one() => 결과가 정확히 1개이어야 함. (0개나 여러 개면 에러)
.scalar_one_or_none() => 0개면 None, 1개면 반환, 여러개면 에러
"""


# 23단계: search_documents 함수 작성
# SQLAlchemy를 사용하여 문서를 검색하는 함수를 작성하세요
#
# 구현해야 할 내용:
# 1. db.query(Document)로 Document 테이블 쿼리 시작
# 2. filter()로 여러 조건 설정:
#    - lang == lang (언어 필터)
#    - content_tsv @@ to_tsquery() (풀텍스트 검색)
# 3. order_by()로 생성시간 역순 정렬
# 4. limit()로 결과 개수 제한
# 5. all()로 모든 결과 반환
#
# 함수 시그니처: def search_documents(db: Session, query: str, lang: str, top_k: int) -> List[Document]:

async def search_documents(db: AsyncSession, query: str,  lang: str, top_k: int) -> List[Document]:
    try:
        print(f"Searching for query: '{query}' in language: '{lang}' with limit: {top_k}")
        
        # 안전한 검색을 위한 특수문자 제거
        safe_query = query.replace("'", "''").replace("\\", "\\\\")
        
        # 제목과 내용 모두에서 검색 (OR 조건)
        stmt = (
            select(Document)
            .where(
                Document.lang == lang,
                or_(
                    Document.title.ilike(f"%{safe_query}%"),
                    Document.content.ilike(f"%{safe_query}%")
                )
            ) 
            .order_by(Document.created_at.desc())
            .limit(top_k)
        )
        
        print(f"Executing SQL: {stmt}")
        result = await db.execute(stmt)
        documents = list(result.scalars().all())
        print(f"Found {len(documents)} documents")
        return documents
        
    except Exception as e:
        print(f"Search error: {e}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        # 에러 발생 시 빈 리스트 반환
        return []

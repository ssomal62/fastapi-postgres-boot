"""
25단계: 문서 조회 비즈니스 로직

이 모듈은 문서 조회에 대한 비즈니스 로직을 구현합니다.
리포지토리 계층을 사용하여 문서를 조회하고 도메인 규칙을 적용합니다.

작성해야 할 내용:
1. GetDocumentUseCase 클래스 (25단계): 문서 조회 비즈니스 로직

필요한 import:
- app.domain.entities에서 Document 모델
- app.infrastructure.repositories.documents_pg에서 get_document 함수
- typing 모듈 (필요한 경우)

단계별 구현:
- 25단계: GetDocumentUseCase 클래스 작성
- 28단계: docs.py 라우터에서 이 UseCase 사용

예시 구조:
class GetDocumentUseCase:
    def __init__(self):
        pass
    
    def execute(self, doc_id: int) -> Optional[Document]:
        # 비즈니스 로직 실행
        pass

이제 위 내용을 바탕으로 GetDocumentUseCase 클래스를 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.entities import Document, DocumentResponse
from app.infrastructure.repositories.documents_pg import get_document

# 25단계: GetDocumentUseCase 클래스 작성
# 문서 조회를 위한 비즈니스 로직을 구현하는 클래스를 작성하세요

class GetDocumentUseCase:
   async def execute(self, db: AsyncSession, doc_id: int) -> Optional[DocumentResponse]:  # 오타 수정
        if doc_id <= 0:
            raise ValueError("doc_id must be positive integer")

        doc: Optional[Document] = await get_document(db, doc_id)

        if doc is None:
            return None
        return DocumentResponse.model_validate(doc)
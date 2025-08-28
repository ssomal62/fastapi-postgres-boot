"""
26단계: 문서 검색 비즈니스 로직

이 모듈은 문서 검색에 대한 비즈니스 로직을 구현합니다.
리포지토리 계층을 사용하여 풀텍스트 검색을 실행하고 도메인 규칙을 적용합니다.

작성해야 할 내용:
1. SearchDocumentsUseCase 클래스 (26단계): 문서 검색 비즈니스 로직

필요한 import:
- app.domain.entities에서 Document 모델
- app.infrastructure.repositories.documents_pg에서 search_documents 함수
- typing 모듈 (필요한 경우)

단계별 구현:
- 26단계: SearchDocumentsUseCase 클래스 작성
- 29단계: search.py 라우터에서 이 UseCase 사용

예시 구조:
class SearchDocumentsUseCase:
    def __init__(self):
        pass
    
    def execute(self, query: str, lang: str, top_k: int) -> List[Document]:
        # 비즈니스 로직 실행
        pass

이제 위 내용을 바탕으로 SearchDocumentsUseCase 클래스를 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from types import ClassMethodDescriptorType
from typing import list
from sqlalchemy.orm import Session
from app.domain.entities import Document, DocumentResponse, DocumentSearchRequest
from app.infrastructure.repositories.documents_pg import search_documents

ALLOWED_LANGS = {"english", "spanish", "french", "german", "portuguese", "italian", "russian", "chinese", "japanese", "korean"}
DEFAULT_TOP_K = 10
MAX_TOP_K = 100
MIN_TOP_K = 1

# 26단계: SearchDocumentsUseCase 클래스 작성
# 문서 검색을 위한 비즈니스 로직을 구현하는 클래스를 작성하세요

class SearchDocumentUseCase:
    def execute(self, db: Session, payload: DocumentSearchRequest) -> list[DocumentResponse]:
        query = self._normalize_query(payload.query)
        lang = self._normalize_lang(payload.lang or "english")
        top_k = self._normalize_top_k(payload.top_k)

        if not query:
            raise ValueError("query must not be empty")
        if self.ALLOWED_LANGS and lang not in self.ALLOWED_LANGS:
            raise ValueError(f"unsupported language: {lang}")

        docs: list[Document] = search_documents(db, query, lang, top_k)

        return [DocumentResponse.model_validate(d) for d in docs]

    
    @staticmethod
    def _normalize_query(q: str) -> str:
        return " ".join((q or "").strip().split())

    @classmethod
    def _normalize_lang(cls, lang: str) -> str:
        return (lang or "english").strip().lower()

    @classmethod
    def _normalize_top_k(cls, k:int | None) -> int:
        if k is None:
            return cls.DEFAULT_TOP_K
        if k < cls.MIN_TOP_K:
            return cls.DEFAULT_TOP_K
        if k > cls.MAX_TOP_K:
            return cls.MAX_TOP_K
        return k

    """
    @staticmethod
     self/cls 안받음. 입력값만으로 동작하는 순수 유틸 함수에 적합

     왜 _nomallize_query만 스테틱?
     => 공백 정리만 하는 완전히 독립적인 순수 함수라서 클래스 상태가 필요 없음

    @classmethod
     첫 인자로 cls 받음. 클래스/상수 설정을 읽거나 서브 클래스별 정책을 사용/오버라이드 할 때 적합?..
     => 클래스 정책 상수를 씀
    """


    




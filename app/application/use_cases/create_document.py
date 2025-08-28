"""
24단계: 문서 생성 비즈니스 로직

이 모듈은 문서 생성에 대한 비즈니스 로직을 구현합니다.
리포지토리 계층을 사용하여 문서를 저장하고 도메인 규칙을 적용합니다.

작성해야 할 내용:
1. CreateDocumentUseCase 클래스 (24단계): 문서 생성 비즈니스 로직

필요한 import:
- app.domain.entities에서 Document 모델
- app.infrastructure.repositories.documents_pg에서 insert_document 함수
- typing 모듈 (필요한 경우)

단계별 구현:
- 24단계: CreateDocumentUseCase 클래스 작성
- 27단계: docs.py 라우터에서 이 UseCase 사용

예시 구조:
class CreateDocumentUseCase:
    def __init__(self):
        pass
    
    def execute(self, title: str, content: str, lang: str) -> Document:
        # 비즈니스 로직 실행
        pass

이제 위 내용을 바탕으로 CreateDocumentUseCase 클래스를 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.entities import DocumentCreate, Document, DocumentResponse
from app.infrastructure.repositories.documents_pg import insert_document
from pydantic import ValidationError

# 24단계: CreateDocumentUseCase 클래스 작성
# 문서 생성을 위한 비즈니스 로직을 구현하는 클래스를 작성하세요

ALLOWED_LANGS = {"english", "spanish", "french", "german", "portuguese", "italian", "russian", "chinese", "japanese", "korean"}

class CreateDocumentUseCase:
    async def execute(self, db: AsyncSession, payload: DocumentCreate) -> DocumentResponse:
    
        # 1) 전처리
        title = payload.title.strip()
        content = payload.content.strip()
        lang = (payload.lang or "english").strip().lower()  # "englisth" -> "english" 오타 수정
        tags = payload.tags or []

        # 2) 비즈니스 검증
        if not title:
            raise ValueError("title must not be empty")
        if not content:
            raise ValueError("content must not be empty")
        if len(title) > 200:
            raise ValueError("title is too long (max 200)")
        if ALLOWED_LANGS and lang not in ALLOWED_LANGS:
            raise ValueError(f"upsupported language: {lang}")

        # 3) 정규화된 DTO 재구성 (Pydantic 검증도 한번 더 태움)

        try:
            normalized_payload = DocumentCreate(
                title=title,
                content=content,
                lang=lang,
                tags=tags
            )
        except ValidationError as e:
            # 스키마 레벨 검증 실패 시
            raise ValueError(e.errors())

        # 4) 저장 (Repository)
        created: Document = await insert_document(db, normalized_payload)

        # 5) 응답 DTO로 반환
        return DocumentResponse.model_validate(created)

        """
        DTO => UseCase => Repository => DTO 흐름으로 계층 책임이 분리
        전처리/비즈검증을 UseCase에서 처리하고, Repository에서는 순수한 데이터 저장 작업만 수행
        Pydantic DTO 반환으로 API계약을 안정적으로 유지
        나중에 중복 검사, 감사 로그, 이벤트 발행 등을 이 레이어에서 쉽게 추가 가능
        """


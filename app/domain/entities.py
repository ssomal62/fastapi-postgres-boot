"""
19단계: 도메인 모델 (SQLAlchemy + Pydantic)

이 모듈은 애플리케이션의 핵심 도메인 모델을 정의합니다.
SQLAlchemy로 데이터베이스 모델을, Pydantic으로 API 스키마를 정의합니다.

작성해야 할 내용:
1. Document SQLAlchemy 모델 (19단계): 데이터베이스 테이블 구조
2. DocumentCreate Pydantic 모델: 문서 생성용 스키마
3. DocumentResponse Pydantic 모델: 문서 응답용 스키마

필요한 import:
- sqlalchemy.Column, Integer, String, Text, DateTime, ARRAY
- sqlalchemy.ext.declarative.declarative_base
- pydantic.BaseModel, Field
- typing 모듈 (필요한 경우)
- datetime 모듈 (타임스탬프용)

단계별 구현:
- 19단계: SQLAlchemy 모델과 Pydantic 스키마 작성
- 20단계: schema.sql로 DB 테이블 생성 (이미 완성)
- 21-23단계: SQLAlchemy 세션을 사용한 리포지토리 구현
"""

# 여기에 필요한 import 문을 작성하세요
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from fastapi import Query

from sqlalchemy import String, Text, func, DateTime, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.dialects.postgresql import ARRAY
from dataclasses import dataclass

# SQLAlchemy Base 클래스 (2.x 스타일)
class Base(DeclarativeBase):
    pass

# 19단계: Document SQLAlchemy 모델 작성
# 데이터베이스 테이블 구조를 정의하는 SQLAlchemy 모델을 작성하세요

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    lang: Mapped[str] = mapped_column(String(50), nullable=False, server_default="english")

    # 가변 기본값 안전 : default=list
    # ARRAY(String)는 Postgre 전용 타입

    tags: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False, default=list)

    # content_tsv는 PostgreSQL에서 GENERATED ALWAYS AS로 자동 생성되므로 제거

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


# Pydantic 스키마들 (v2 스타일)
class DocumentBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    lang: str = Field(default="english")
    tags: list[str] = Field(default_factory=list)

class DocumentCreate(DocumentBase):
    pass

class DocumentResponse(DocumentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    # v2 방식: ORM 객체를 바로 검증/직렬화
    model_config = ConfigDict(from_attributes=True)

class DocumentSearchRequest(BaseModel):
    query: str = Query(..., description="검색할 텍스트")
    lang: str = Query(default="english", description="검색할 언어")
    top_k: int = Query(default=10, ge=1, le=100, description="반환할 최대 문서 수")

    """
    DocumentResponse : 자바에서 DTO 같은 역할
    * API 응답 전용 객체
    * 클라이언트와의 데이터 교환
    * 필요한 정보만 노출 (민감 정보 제거 가능)

    id와 datetime 밖에 없는 이유
    => DocumentBase를 상속 받았기 때문

    id를 DocumentResponse가 아닌 DocumentBase에 넣은 이유
    => DocumentBase는 리퀘스트, 리스폰스 공용 필드 묶음
    """



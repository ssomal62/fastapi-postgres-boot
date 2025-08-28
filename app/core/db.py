"""
9-11단계: 데이터베이스 연결 관리 모듈

이 모듈은 PostgreSQL과의 연결을 관리하고 연결 상태를 확인합니다.
SQLAlchemy 비동기 엔진을 사용하여 데이터베이스 연결을 관리합니다.

작성해야 할 내용:
1. get_async_engine() 함수 (9단계): DB 비동기 엔진 관리
2. get_async_session_factory() 함수 (10단계): DB 비동기 세션 팩토리 관리
3. check_db_connection() 함수 (11단계): DB 연결 상태 확인

필요한 import:
- sqlalchemy.ext.asyncio.AsyncEngine, create_async_engine, async_sessionmaker
- sqlalchemy.orm.AsyncSession
- typing 모듈 (필요한 경우)

단계별 구현:
- 9단계: 비동기 엔진 관리 함수 작성
- 10단계: 비동기 세션 팩토리 관리 함수 작성
- 11단계: 연결 상태 확인 함수 작성
- 15-18단계: 헬스체크에서 이 함수들을 사용 (health.py에서 구현)
"""

# 여기에 필요한 import 문을 작성하세요
from typing import Optional
from app.core.config import get_settings
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, async_sessionmaker, AsyncSession

# 전역 비동기 엔진과 세션 팩토리 변수
_async_engine: Optional[AsyncEngine] = None
_async_session_factory = None

# 9단계: get_async_engine 함수 작성
# DB 비동기 엔진을 관리하는 함수를 작성하세요

async def get_async_engine() -> AsyncEngine:
    global _async_engine
    if _async_engine is None:
        settings = get_settings()
        # psycopg URL을 SQLAlchemy 비동기 URL로 변환
        async_url = settings.postgres_url.replace('postgresql://', 'postgresql+asyncpg://')
        print(f"Creating async engine with URL: {async_url}")
        _async_engine = create_async_engine(
            async_url, 
            echo=True,
            pool_pre_ping=True,  # 연결 상태 확인
            pool_recycle=3600    # 1시간마다 연결 재생성
        )
    return _async_engine

# 10단계: get_async_session_factory 함수 작성
# DB 비동기 세션 팩토리를 관리하는 함수를 작성하세요

async def get_async_session_factory():
    global _async_session_factory
    if _async_session_factory is None:
        engine = await get_async_engine()
        _async_session_factory = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    return _async_session_factory

# 11단계: check_db_connection 함수 작성
# DB 연결 상태를 확인하는 함수를 작성하세요

async def check_db_connection() -> bool:
    try:
        session_factory = await get_async_session_factory()
        async with session_factory() as session:
            result = await session.execute(text("SELECT 1"))
            result.fetchone()  # await 제거 - fetchone()은 동기 함수
            print("Database connection test successful")
            return True
    except Exception as e:
        print(f"Database connection error: {e}")
        return False

        




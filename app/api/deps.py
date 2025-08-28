"""
12-14단계: 의존성 주입 함수들

이 모듈은 FastAPI에서 사용할 의존성 주입 함수들을 정의합니다.
FastAPI의 Depends를 사용하여 설정, 데이터베이스 연결, 헬스체크 등을 주입합니다.

작성해야 할 내용:
1. get_settings_dependency() 함수 (12단계): 설정 의존성 주입
2. get_db_connection_dependency() 함수 (13단계): DB 연결 의존성 주입
3. get_db_health_dependency() 함수 (14단계): DB 헬스체크 의존성

필요한 import:
- fastapi.Depends
- app.core.config에서 get_settings 함수
- app.core.db에서 get_db_connection, check_db_connection 함수

단계별 구현:
- 12단계: 설정 의존성 주입 함수 작성
- 13단계: DB 연결 의존성 주입 함수 작성
- 14단계: DB 헬스체크 의존성 함수 작성
- 15-18단계: 헬스체크 라우터에서 이 함수들을 사용 (health.py에서 구현)

예시 구조:
def get_settings_dependency():
    # 설정 의존성 주입
    pass

def get_db_connection_dependency():
    # DB 연결 의존성 주입
    pass

def get_db_health_dependency():
    # DB 헬스체크 의존성
    pass

이제 위 내용을 바탕으로 의존성 주입 함수들을 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from app.core.config import get_settings
from app.core.db import get_async_session_factory, check_db_connection
from sqlalchemy.ext.asyncio import AsyncSession

# 12단계: get_settings_dependency 함수 작성
def get_settings_dependency():
    return get_settings()

# 13단계: get_db 함수 작성 (SQLAlchemy 비동기 세션)
async def get_db() -> AsyncSession:
    session_factory = await get_async_session_factory()
    async with session_factory() as session:
        try:
            yield session
        finally:
            await session.close()

# 14단계: get_db_health_dependency 함수 작성
async def get_db_health_dependency():
    try:
        return await check_db_connection()
    except Exception as e:
        print(f"Health check error: {e}")
        return False

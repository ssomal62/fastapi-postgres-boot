"""
9-11단계: 데이터베이스 연결 관리 모듈

이 모듈은 PostgreSQL과의 연결을 관리하고 연결 상태를 확인합니다.
psycopg3를 사용하여 데이터베이스 연결 풀과 개별 연결을 관리합니다.

작성해야 할 내용:
1. get_connection_pool() 함수 (9단계): DB 연결 풀 관리
2. get_db_connection() 함수 (10단계): DB 연결 컨텍스트 매니저
3. check_db_connection() 함수 (11단계): DB 연결 상태 확인

필요한 import:
- psycopg.Connection, connect
- psycopg_pool.ConnectionPool
- contextlib.asynccontextmanager
- typing 모듈 (필요한 경우)

단계별 구현:
- 9단계: 연결 풀 관리 함수 작성
- 10단계: 개별 연결 컨텍스트 매니저 작성
- 11단계: 연결 상태 확인 함수 작성
- 15-18단계: 헬스체크에서 이 함수들을 사용 (health.py에서 구현)

예시 구조:
def get_connection_pool() -> ConnectionPool:
    # 연결 풀 생성 및 반환
    pass

@asynccontextmanager
def get_db_connection():
    # DB 연결 컨텍스트 매니저
    pass

def check_db_connection() -> bool:
    # DB 연결 상태 확인
    pass

이제 위 내용을 바탕으로 데이터베이스 연결 관리 함수들을 작성해보세요!


asyncpg (PostgreSQL 비동기 드라이버):
공식 문서: https://magicstack.github.io/asyncpg/
연결풀 예제: https://magicstack.github.io/asyncpg/current/api/index.html#asyncpg.create_pool
psycopg (PostgreSQL Python 드라이버):
공식 문서: https://www.psycopg.org/
비동기 풀: https://www.psycopg.org/psycopg3/docs/advanced/async.html#connection-pools
SQLAlchemy (ORM):
공식 문서: https://docs.sqlalchemy.org/
비동기 엔진: https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html
FastAPI 공식 예제:
데이터베이스 연결: https://fastapi.tiangolo.com/tutorial/sql-databases/
현재 프로젝트에서는 asyncpg를 사용하고 있다면 첫 번째 링크가 가장 유용할 것 같습니다.
"""

# 여기에 필요한 import 문을 작성하세요
from contextlib import asynccontextmanager
from typing import Optional
from app.core.config import get_settings
from psycopg_pool import AsyncConnectionPool

# 전역 연결 풀 변수
_pool: Optional[AsyncConnectionPool] = None
# 9단계: get_connection_pool 함수 작성
# DB 연결 풀을 관리하는 함수를 작성하세요

async def get_connection_pool() -> AsyncConnectionPool:
    global _pool
    if _pool is None:
        _pool = AsyncConnectionPool(
            conninfo=get_settings.postgres_url,
            min_size=1,
            max_size=10
        )
        await _pool.open()
    return _pool
# 10단계: get_db_connection 함수 작성
# DB 연결 컨텍스트 매니저를 작성하세요

@asynccontextmanager   # 비동기 컨텍스트 매니저를 만들어주는 데코레이터
async def get_db_connection(): # async def:  전체 함수 호출 단위에서 비동기 실행을 가능하게 함
    pool = await get_connection_pool()
    try:
        async with pool.connection() as conn: # async with: 특정 리소스 관리(연결/해제)에서 비동기 처리
            yield conn
    finally:
        pass


# 11단계: check_db_connection 함수 작성
# DB 연결 상태를 확인하는 함수를 작성하세요

async def check_db_connection() -> bool:
    try:
        async with get_db_connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute("SELECT 1")
                await cur.fetchone()
        return True
    except Exception as e:
        print(f"Database connection error: {e}")  # 디버깅용 에러 출력
        return False

        




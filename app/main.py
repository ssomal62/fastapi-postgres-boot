"""
3-5단계: FastAPI 애플리케이션 진입점

이 모듈은 FastAPI 애플리케이션의 메인 진입점입니다.
단계별로 기능을 추가하면서 점진적으로 확장합니다.

작성해야 할 내용:
1. 기본 FastAPI 앱 생성 (3단계): 가장 간단한 앱부터 시작
2. root() 엔드포인트 (4단계): 루트 경로 핸들러
3. 첫 실행 및 테스트 (5단계): 기본 앱이 작동하는지 확인
4. 설정 연결 (8단계): config.py와 main.py 연결
5. 라우터 등록 (17단계): health 라우터를 앱에 연결
6. 최종 라우터 등록 (30단계): 모든 라우터를 앱에 연결
7. 최종 실행 및 전체 테스트 (31단계): 모든 기능 테스트

필요한 import:
- fastapi.FastAPI
- fastapi.APIRouter (라우터 등록용)

단계별 구현:
- 3-5단계: 기본 앱 생성 및 첫 실행
- 8단계: 설정 연결
- 17단계: 헬스체크 라우터 등록
- 30단계: 모든 라우터 등록
- 31단계: 최종 테스트

예시 구조:
from fastapi import FastAPI
from app.api.routers import health, docs, search

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hello World"}

# 라우터 등록 (17단계)
app.include_router(health.router, prefix="/api/v1/health", tags=["health"])

# 최종 라우터 등록 (30단계)
app.include_router(docs.router, prefix="/api/v1/docs", tags=["docs"])
app.include_router(search.router, prefix="/api/v1/search", tags=["search"])

이제 위 내용을 바탕으로 단계별로 구현해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from sys import prefix
from fastapi import FastAPI

# 3단계: 기본 FastAPI 앱 생성
# 가장 간단한 FastAPI 앱을 생성하세요
#app = FastAPI()

# 8단계: 설정 연결 (config.py와 연결) - 3단계 주석처리 함
# 설정을 main.py에 연결하는 코드를 작성하세요

from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    description="FastAPI + PostgreSQL 프로젝트 시작",
    version="0.1.0",
    #docs_url="/docs" if settings.debug else None,
    #redoc_url="/redoc" if settings.debug else None,
    #openapi_url="/openapi.json" if settings.debug else None,
)

# 4단계: root() 엔드포인트 작성
# 루트 경로 핸들러를 작성하세요

@app.get("/")
def root():
    return {
        "message": "FastAPI + PostgreSQL 프로젝트 시작"
        }


# 17단계: 헬스체크 라우터 등록
# health 라우터를 앱에 연결하세요

from app.api.routers import health
from app.api.routers import docs
from app.api.routers import search

app.include_router(health.router, prefix="/api/v1/health", tags=["health"])
app.include_router(docs.router, prefix="/api/v1", tags=["docs"])


# 30단계: 최종 라우터 등록
# 모든 라우터를 앱에 연결하세요
app.include_router(search.router, prefix="/api/v1", tags=["search"])


# 31단계: 최종 실행 및 전체 테스트 준비
# 모든 기능이 연결된 상태로 테스트할 수 있도록 준비하세요

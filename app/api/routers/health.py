"""
15-16단계: 헬스체크 엔드포인트

이 모듈은 애플리케이션과 데이터베이스 상태를 확인할 수 있는 엔드포인트를 제공합니다.
FastAPI의 APIRouter를 사용하여 헬스체크 관련 엔드포인트를 구현합니다.

작성해야 할 내용:
1. health_check() 엔드포인트 (15단계): `/healthz` 핸들러
2. ready_check() 엔드포인트 (16단계): `/readyz` 핸들러

필요한 import:
- fastapi.APIRouter
- app.api.deps에서 의존성 함수들

단계별 구현:
- 15단계: health_check 엔드포인트 작성
- 16단계: ready_check 엔드포인트 작성
- 17단계: main.py에서 이 라우터를 등록 (main.py에서 구현)
- 18단계: 두 번째 실행 및 헬스체크 테스트

예시 구조:
from fastapi import APIRouter

router = APIRouter()

@router.get("/healthz")
def health_check():
    # 프로세스 생존 확인
    pass

@router.get("/readyz")
def ready_check():
    # DB 연결 상태 확인
    pass

이제 위 내용을 바탕으로 헬스체크 엔드포인트들을 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from fastapi import APIRouter, Depends
from datetime import datetime
from app.api.deps import get_settings_dependency, get_db_health_dependency

router = APIRouter()

# 15단계: health_check 엔드포인트 작성
# `/healthz` 경로를 처리하는 핸들러를 작성하세요
# 프로세스가 살아있는지 확인

@router.get("/healthz")
async def health_check(settings = Depends(get_settings_dependency)):
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "timestamp": datetime.now().isoformat()
    }



# 16단계: ready_check 엔드포인트 작성
# `/readyz` 경로를 처리하는 핸들러를 작성하세요
# 외부 의존성들의 상태, 데이터 베이스 연결, 외부 API, 파일 시스템 등

@router.get("/readyz")
async def ready_check():
    db_ready = await get_db_health_dependency()

    return {
        "status" : "ready" if db_ready else "not ready",
        "database" : "Connected" if db_ready else "Disconnected",
        "timestamp" : datetime.now().isoformat()
    }

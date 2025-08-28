"""
29단계: 문서 검색 엔드포인트

이 모듈은 문서 검색을 위한 API 엔드포인트를 제공합니다.
FastAPI의 APIRouter를 사용하여 풀텍스트 검색 엔드포인트를 구현합니다.

작성해야 할 내용:
1. search_documents() 엔드포인트 (29단계): `GET /search` 핸들러

필요한 import:
- fastapi.APIRouter, Query
- app.application.use_cases에서 SearchDocumentsUseCase
- app.domain.entities에서 Document 모델
- typing 모듈 (필요한 경우)

단계별 구현:
- 29단계: search_documents 엔드포인트 작성
- 30단계: main.py에서 이 라우터를 등록 (main.py에서 구현)

예시 구조:
from fastapi import APIRouter

router = APIRouter()

@router.get("/", response_model=List[Document])
def search_documents(q: str = Query(...), top_k: int = Query(10), lang: str = Query("english")):
    # 문서 검색
    pass

이제 위 내용을 바탕으로 문서 검색 엔드포인트를 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from fastapi import APIRouter, Query, Depends, status, HTTPException
from app.domain.entities import DocumentResponse, DocumentSearchRequest
from app.api.deps import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.application.use_cases.search_documents import SearchDocumentUseCase

router = APIRouter(prefix="/search", tags=["search"])

# 29단계: search_documents 엔드포인트 작성
# `GET /search` 경로를 처리하는 핸들러를 작성하세요

@router.get(
    "/", 
    response_model=list[DocumentResponse],
    status_code=status.HTTP_200_OK,
    summary="문서 검색"
    )
async def search_documents(
    q: str = Query(..., description="검색할 쿼리"),
    lang: str = Query("english", description="검색할 언어"),
    top_k: int = Query(10, ge=1, le=100, description="반환할 문서 수"),
    db: AsyncSession = Depends(get_db)
) -> list[DocumentResponse]:
    try:
        payload = DocumentSearchRequest(query=q, lang=lang, top_k=top_k)
        uc = SearchDocumentUseCase()
        result = await uc.execute(db, payload)
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        import traceback
        error_detail = f"Internal server error: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=error_detail)
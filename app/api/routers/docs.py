"""
27-28단계: 문서 CRUD 엔드포인트

이 모듈은 문서의 생성과 조회를 위한 API 엔드포인트를 제공합니다.
FastAPI의 APIRouter를 사용하여 문서 관련 엔드포인트를 구현합니다.

작성해야 할 내용:
1. create_document() 엔드포인트 (27단계): `POST /docs` 핸들러
2. get_document() 엔드포인트 (28단계): `GET /docs/{id}` 핸들러

필요한 import:
- fastapi.APIRouter, HTTPException
- app.application.use_cases에서 CreateDocumentUseCase, GetDocumentUseCase
- app.domain.entities에서 Document 모델
- pydantic 모듈 (요청/응답 모델용)

단계별 구현:
- 27단계: create_document 엔드포인트 작성
- 28단계: get_document 엔드포인트 작성
- 30단계: main.py에서 이 라우터를 등록 (main.py에서 구현)

예시 구조:
from fastapi import APIRouter

router = APIRouter()

@router.post("/", response_model=Document)
def create_document():
    # 문서 생성
    pass

@router.get("/{doc_id}", response_model=Document)
def get_document(doc_id: int):
    # 문서 조회
    pass

이제 위 내용을 바탕으로 문서 CRUD 엔드포인트들을 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from app.domain.entities import DocumentResponse, DocumentCreate
from fastapi import APIRouter, HTTPException, status, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.application.use_cases.create_document import CreateDocumentUseCase
from app.application.use_cases.get_document import GetDocumentUseCase

router = APIRouter(prefix="/docs", tags=["docs"])

# 27단계: create_document 엔드포인트 작성
# `POST /docs` 경로를 처리하는 핸들러를 작성하세요

@router.post(
    "/", 
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="문서 생성"
)
async def create_document(
    payload: DocumentCreate, 
    db: AsyncSession = Depends(get_db)
) -> DocumentResponse:
    uc = CreateDocumentUseCase()
    try:
        result = await uc.execute(db, payload)  # await 추가
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")



# 28단계: get_document 엔드포인트 작성
# `GET /docs/{id}` 경로를 처리하는 핸들러를 작성하세요

@router.get(
    "/{doc_id}",
    response_model=DocumentResponse,
    summary="문서 단건 조회"
)
async def get_document(
    doc_id: int = Path(..., ge=1, description="문서 ID"),
    db: AsyncSession = Depends(get_db)
) -> DocumentResponse:
    uc = GetDocumentUseCase()
    try:
        result = await uc.execute(db, doc_id)  # Connection 객체 전달
        if result is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not Found")
        return result
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")








  
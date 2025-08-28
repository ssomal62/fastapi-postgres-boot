# 🚀 FastAPI + PostgreSQL 단계별 구현 가이드

이 가이드는 FastAPI와 PostgreSQL을 사용하여 문서 저장 및 검색 시스템을 단계별로 구현하는 방법을 안내합니다.

## 📋 프로젝트 개요

**목표**: 문서를 저장하고 PostgreSQL의 풀텍스트 검색으로 검색할 수 있는 FastAPI 애플리케이션 구축

**기술 스택**:
- FastAPI (Python 웹 프레임워크)
- PostgreSQL (로컬 설치)
- psycopg3 (PostgreSQL 드라이버)
- Pydantic (데이터 검증)
- Dependency Injection (DI) 패턴
- uv (패키지 매니저)

---

## 🗂️ 프로젝트 구조

```
app/
├── main.py                 # FastAPI 애플리케이션 진입점
├── core/
│   ├── config.py          # 환경 설정 관리
│   └── db.py              # 데이터베이스 연결 관리
├── api/
│   ├── deps.py            # 의존성 주입 함수들
│   └── routers/
│       ├── health.py      # 헬스체크 엔드포인트
│       ├── docs.py        # 문서 CRUD 엔드포인트
│       └── search.py      # 검색 엔드포인트
├── domain/
│   └── entities.py        # 도메인 모델 (Pydantic)
├── application/
│   └── use_cases/
│       ├── create_document.py
│       ├── get_document.py
│       └── search_documents.py
└── infrastructure/
    └── repositories/
        └── documents_pg.py # PostgreSQL 데이터 접근 로직
```

---

## 📝 구현 순서 및 파일별 단계

### 📊 단계별 파일 작성 순서표

| 단계 | 디렉토리 | 파일 | 작성할 함수/내용 | 설명 | 상태 |
|------|----------|------|------------------|------|------|
| 1 | 루트 | `pyproject.toml` | 프로젝트 설정 및 의존성 | uv로 프로젝트 환경 설정 |  |
| 2 | 루트 | `env.example` | 환경 변수 예시 | 데이터베이스 연결 정보 등 |  |
| 3 | `app/main.py` | `main.py` | **기본 FastAPI 앱 생성** | **가장 간단한 앱부터 시작** |  |
| 4 | `app/main.py` | `main.py` | `root()` 엔드포인트 | 루트 경로 핸들러 |  |
| 5 | `app/main.py` | `main.py` | **첫 실행 및 테스트** | **기본 앱이 작동하는지 확인** |  |
| 6 | `app/core` | `config.py` | `Settings` 클래스 | 환경 변수 로드 및 관리 |  |
| 7 | `app/core` | `config.py` | `get_settings()` 함수 | 설정 인스턴스 반환 |  |
| 8 | `app/main.py` | `main.py` | **설정 연결** | **config.py와 main.py 연결** |  |
| 9 | `app/core` | `db.py` | `get_connection_pool()` 함수 | DB 연결 풀 관리 |  |
| 10 | `app/core` | `db.py` | `get_db_connection()` 함수 | DB 연결 컨텍스트 매니저 |  |
| 11 | `app/core` | `db.py` | `check_db_connection()` 함수 | DB 연결 상태 확인 |  |
| 12 | `app/api` | `deps.py` | `get_settings_dependency()` 함수 | 설정 의존성 주입 |  |
| 13 | `app/api` | `deps.py` | `get_db_connection_dependency()` 함수 | DB 연결 의존성 주입 |  |
| 14 | `app/api` | `deps.py` | `get_db_health_dependency()` 함수 | DB 헬스체크 의존성 |  |
| 15 | `app/api/routers` | `health.py` | `health_check()` 엔드포인트 | `/healthz` 핸들러 |  |
| 16 | `app/api/routers` | `health.py` | `ready_check()` 엔드포인트 | `/readyz` 핸들러 |  |
| 17 | `app/main.py` | `main.py` | **라우터 등록** | **health 라우터를 앱에 연결** |  |
| 18 | `app/main.py` | `main.py` | **두 번째 실행 및 테스트** | **헬스체크 엔드포인트 테스트** |  |
| 19 | `app/domain` | `entities.py` | `Document` 클래스 | 문서 Pydantic 모델 |  |
| 20 | 루트 | `schema.sql` | 테이블 생성 스크립트 | PostgreSQL 스키마 |  |
| 21 | `app/infrastructure/repositories` | `documents_pg.py` | `insert_document()` 함수 | 문서 저장 SQL |  |
| 22 | `app/infrastructure/repositories` | `documents_pg.py` | `get_document()` 함수 | 문서 조회 SQL |  |
| 23 | `app/infrastructure/repositories` | `documents_pg.py` | `search_documents()` 함수 | 문서 검색 SQL |  |
| 24 | `app/application/use_cases` | `create_document.py` | `CreateDocumentUseCase` 클래스 | 문서 생성 비즈니스 로직 |  |
| 25 | `app/application/use_cases` | `get_document.py` | `GetDocumentUseCase` 클래스 | 문서 조회 비즈니스 로직 |  |
| 26 | `app/application/use_cases` | `search_documents.py` | `SearchDocumentsUseCase` 클래스 | 문서 검색 비즈니스 로직 |  |
| 27 | `app/api/routers` | `docs.py` | `create_document()` 엔드포인트 | `POST /docs` 핸들러 |  |
| 28 | `app/api/routers` | `docs.py` | `get_document()` 엔드포인트 | `GET /docs/{id}` 핸들러 |  |
| 29 | `app/api/routers` | `search.py` | `search_documents()` 엔드포인트 | `GET /search` 핸들러 |  |
| 30 | `app/main.py` | `main.py` | **최종 라우터 등록** | **모든 라우터를 앱에 연결** |  |
| 31 | `app/main.py` | `main.py` | **최종 실행 및 전체 테스트** | **모든 기능 테스트** |  |

---

## 🎯 각 단계별 상세 설명

### 1-2단계: 프로젝트 환경 설정 ✅
**목적**: uv로 프로젝트 환경을 설정하고 기본 설정 파일들을 생성합니다.

### 3-5단계: **기본 FastAPI 앱 생성 및 첫 실행** 🆕
**목적**: **가장 간단한 FastAPI 앱을 만들고 즉시 실행해서 작동하는 것을 확인**합니다.
- **3단계**: 기본 FastAPI 앱 생성
- **4단계**: 루트 엔드포인트 추가
- **5단계**: 첫 실행 및 테스트 (중요!)

### 6-8단계: 설정 관리 및 연결 🆕
**목적**: 환경 변수 설정을 추가하고 기존 앱과 연결합니다.
- **6-7단계**: Settings 클래스 및 함수 작성
- **8단계**: 설정을 main.py에 연결

### 9-11단계: 데이터베이스 연결 ✅
**목적**: PostgreSQL과의 연결을 관리하는 시스템을 구축합니다.

### 12-14단계: 의존성 주입 ✅
**목적**: FastAPI에서 사용할 의존성 주입 함수들을 구현합니다.

### 15-18단계: **헬스체크 및 두 번째 실행** 🆕
**목적**: 헬스체크 엔드포인트를 구현하고 **두 번째 실행으로 테스트**합니다.
- **15-16단계**: 헬스체크 엔드포인트 구현
- **17단계**: 라우터 등록
- **18단계**: 두 번째 실행 및 헬스체크 테스트

### 19-20단계: 도메인 모델 및 스키마 ✅
**목적**: 문서 데이터 구조를 정의하고 데이터베이스 테이블을 생성합니다.

### 21-23단계: 데이터 접근 계층 ✅
**목적**: PostgreSQL과 상호작용하는 리포지토리 클래스를 구현합니다.

### 24-26단계: 비즈니스 로직 ✅
**목적**: 문서 생성, 조회, 검색에 대한 비즈니스 로직을 구현합니다.

### 27-31단계: **API 엔드포인트 및 최종 실행** 🆕
**목적**: 모든 API 엔드포인트를 구현하고 **최종 실행으로 전체 기능을 테스트**합니다.
- **27-29단계**: API 엔드포인트 구현
- **30단계**: 최종 라우터 등록
- **31단계**: 최종 실행 및 전체 기능 테스트

---

## 🚀 **새로운 실행 방법 (단계별)**

### **1단계: 기본 FastAPI 앱 실행 (3-5단계 완료 후)**
```bash
# 의존성 설치
uv venv && uv pip install -e .

# 기본 앱 실행
uv run uvicorn app.main:app --reload

# 테스트
curl http://localhost:8000/
# 응답: {"message": "Hello World"}
```

### **2단계: 헬스체크 추가 후 실행 (18단계 완료 후)**
```bash
# 헬스체크 테스트
curl http://localhost:8000/healthz
curl http://localhost:8000/readyz
```

### **3단계: PostgreSQL 설정 (20단계 완료 후)**
```bash
# PostgreSQL에 접속하여 데이터베이스 생성
psql -U postgres
CREATE DATABASE rag;
\q

# 스키마 적용
psql -h localhost -U postgres -d rag -f schema.sql
```

### **4단계: 환경 변수 설정 (6-8단계 완료 후)**
```bash
# env.example을 .env로 복사하고 실제 값으로 수정
cp env.example .env
# .env 파일을 편집하여 실제 PostgreSQL 연결 정보 입력
```

### **5단계: 최종 실행 및 전체 테스트 (31단계 완료 후)**
```bash
# 문서 생성
curl -X POST http://localhost:8000/docs/ \
  -H "Content-Type: application/json" \
  -d '{"title":"테스트 문서","content":"이것은 테스트 문서입니다","lang":"korean"}'

# 문서 조회
curl http://localhost:8000/docs/1

# 문서 검색
curl "http://localhost:8000/search/?q=테스트&top_k=5&lang=korean"
```

---

## 🧪 **새로운 테스트 시나리오 (단계별)**

### **1단계 테스트 (3-5단계 완료 후)**
- **기본 앱**: `/` 엔드포인트가 "Hello World" 반환

### **2단계 테스트 (18단계 완료 후)**
- **헬스체크**: `/healthz`와 `/readyz` 엔드포인트가 정상 응답

### **3단계 테스트 (31단계 완료 후)**
- **문서 생성**: `POST /docs`로 문서 저장 후 ID 반환 확인
- **문서 조회**: `GET /docs/{id}`로 저장된 문서 내용 확인
- **문서 검색**: `GET /search?q=...`로 풀텍스트 검색 결과 확인

### 경계값 테스트
1. **빈 제목/내용**: 400 에러 반환
2. **너무 긴 제목**: 400 에러 반환
3. **잘못된 언어**: 400 에러 반환
4. **존재하지 않는 ID**: 404 에러 반환

### 에러 처리 테스트
1. **데이터베이스 연결 실패**: `/readyz`에서 `ready: false` 반환
2. **잘못된 JSON**: 422 에러 반환
3. **서버 내부 오류**: 500 에러 반환

---

## 🎉 **새로운 접근 방식의 장점!**

### **즉시 결과 확인**
- 3-5단계 완료 후 **바로 FastAPI 앱 실행 가능**
- **복잡한 설정 없이** 기본 동작 확인

### **단계별 학습**
- **하나씩 추가**하면서 학습
- **에러가 나도** 어디서 문제인지 파악 가능

### **동기부여**
- **빠른 성공 경험**으로 학습 동기 유지
- **점진적 복잡성 증가**로 압도감 방지

---

## 🎯 **지금 당장 시작할 수 있는 것!**

### **3단계: app/main.py에 기본 코드 작성**
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hello World"}
```

### **4-5단계: 실행 및 테스트**
```bash
uv run uvicorn app.main:app --reload
curl http://localhost:8000/
```

**이제 위 내용을 바탕으로 단계별로 구현해보세요!**

**주의사항**: 
- **3-5단계부터 시작**하여 즉시 결과 확인
- **하나씩 추가**하면서 학습
- **각 단계마다 실행 테스트**로 진행 상황 확인

행운을 빕니다! 🚀

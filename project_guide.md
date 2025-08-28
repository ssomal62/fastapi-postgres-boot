
# 🎯 목표 (3일 · 코드 직접 타이핑)

* FastAPI 앱을 **uv**로 세팅하고 **DI(Depends)** 패턴으로 `Config → DB → UseCase` 주입에 익숙해진다.
* **PostgreSQL**에 문서를 저장하고, **Postgres 풀텍스트 검색**으로 질의한다. (pgvector 없이도 강력!)
* **헬스/레디니스**로 DB 연결 상태를 확인한다.
* “한 기능이라도 확실하게” → **문서 저장 + 풀텍스트 검색** 품질을 DoD로 검증.

---

# 🧱 기능 스펙(작고 단단하게)

## 엔드포인트

* `GET /healthz` : 프로세스 생존 OK
* `GET /readyz` : DB 연결/쿼리 OK
* `POST /docs` : `{title, content, lang?}` 입력 → 문서 저장(트랜잭션)
* `GET /docs/{id}` : 단건 조회
* `GET /search?q=...&top_k=10&lang?` : **Postgres Full-Text Search**로 상위 결과 반환

  * `q`를 `websearch_to_tsquery(lang, q)`로 파싱
  * `ts_rank_cd`로 점수 정렬
  * GIN 인덱스로 빠르게

## DB 스키마 (PostgreSQL)

```sql
CREATE TABLE documents (
  id           BIGSERIAL PRIMARY KEY,
  title        TEXT NOT NULL,
  content      TEXT NOT NULL,
  lang         TEXT NOT NULL DEFAULT 'english', -- 'english' | 'simple' | 'korean'(확장시)
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 검색용 컬럼 (생성 컬럼 + 인덱스)
ALTER TABLE documents
  ADD COLUMN content_tsv tsvector
  GENERATED ALWAYS AS (to_tsvector(lang, coalesce(title,'') || ' ' || coalesce(content,''))) STORED;

CREATE INDEX idx_documents_tsv ON documents USING GIN (content_tsv);
CREATE INDEX idx_documents_created_at ON documents (created_at);
```

> **포인트**: pgvector 없이도 Postgres FTS이면 “검색”을 충분히 체감 가능. (회사 표준에도 맞음)

---

# 🗂 디렉터리 구조 (레이어형 · DI 적용)

```
app/
  main.py
  core/
    config.py        # Settings(.env)
    db.py            # psycopg3 Connection/Pool + health check
  api/
    deps.py          # DI: get_settings, get_db, get_usecases...
    routers/
      health.py      # /healthz, /readyz
      docs.py        # POST /docs, GET /docs/{id}
      search.py      # GET /search
  domain/
    entities.py      # Document DTO (domain/pydantic 분리해도 OK)
  application/
    use_cases/
      create_document.py
      get_document.py
      search_documents.py
  infrastructure/
    repositories/
      documents_pg.py  # SQL 모음 (INSERT, SELECT, SEARCH)
pyproject.toml
.env.example
```

---

# ⚙️ 환경/의존성 (uv)

**pyproject.toml**

```toml
[project]
name = "fastapi-postgres-boot"
version = "0.1.0"
requires-python = ">=3.12"

dependencies = [
  "fastapi>=0.114",
  "uvicorn[standard]>=0.30",
  "pydantic>=2",
  "pydantic-settings>=2",
  "psycopg[binary]>=3.2"
]

[tool.uv]
dev-dependencies = ["pytest", "httpx", "ruff", "black", "mypy"]
```

**.env.example**

```
APP_NAME=fastapi-postgres-boot
LOG_LEVEL=INFO

POSTGRES_URL=postgresql://postgres:postgres@localhost:5432/rag
DB_CONNECT_TIMEOUT=3
```

---

# 🗓 실행 플랜(3일)

## Day 1 — 프로젝트 부팅 & DB 연결 (핵심: uv + DI 손에 익히기)

**목표**

* uv로 환경 만들고 FastAPI 실행
* DI로 Settings/DB 주입
* `/healthz` `/readyz` 구현

**할 일**

1. `uv venv && uv pip install -e . && uv run uvicorn app.main:app --reload`
2. `core/config.py`로 환경 로드, `core/db.py`로 psycopg3 연결 + ping 함수
3. `api/deps.py`에 `get_settings()`, `get_db()` 작성 (요청 단위 커넥션 or 풀)
4. `health.py`에 `/healthz`, `/readyz` (DB `SELECT 1`) 구현

**막히기 쉬운 곳 & 해결**

* `psycopg.OperationalError` → URL 오타/포트/방화벽 확인
* `.env` 미적용 → `pydantic-settings` `env_file` 설정 확인

**Check**

* `curl :8000/healthz` → `{"ok":true}`
* `curl :8000/readyz` → `{"db_ok":true,"ready":true}`

---

## Day 2 — 문서 저장(트랜잭션) & 단건 조회

**목표**

* `POST /docs` → INSERT 트랜잭션
* `GET /docs/{id}` → SELECT 단건
* 예외/밸리데이션/에러 응답 형식 통일

**할 일**

1. SQL 스키마 적용(상단 DDL)
   `psql -h localhost -U postgres -d rag -f schema.sql`
2. `repositories/documents_pg.py`:

   * `insert_document(title, content, lang)`
   * `get_document(id)`
3. `use_cases/create_document.py` / `get_document.py` 작성 → DB 함수 호출
4. `api/routers/docs.py`에서 Pydantic 요청/응답 스키마 정의, DI로 UseCase 주입

**막히기 쉬운 곳 & 해결**

* 트랜잭션 자동/수동 헷갈림 → psycopg3는 conn.autocommit 기본 False → `with conn, conn.cursor():` 패턴으로 깔끔
* 타임존/created\_at → DB `now()` 사용

**Check**

* `curl -X POST /docs -d '{"title":"t","content":"hello world"}'`
* `curl /docs/1` → 저장값 확인

---

## Day 3 — **검색** 완성 (Postgres FTS) & DoD 체크

**목표**

* `GET /search?q=...&top_k=...&lang?` → FTS로 랭킹 결과
* 페이지네이션/입력 검증/에러 처리
* README에 실행 방법/테스트 시나리오 정리

**할 일**

1. `repositories/documents_pg.py`에 **검색 SQL** 추가:

   ```sql
   SELECT id, title, ts_rank_cd(content_tsv, websearch_to_tsquery($1, $2)) AS rank
   FROM documents
   WHERE content_tsv @@ websearch_to_tsquery($1, $2)
   ORDER BY rank DESC
   LIMIT $3;
   ```

   * `$1=lang`, `$2=q`, `$3=top_k`
2. `use_cases/search_documents.py` 작성
3. `api/routers/search.py`에서 DI로 UseCase 호출, 쿼리 파라미터 검증
4. 엣지케이스: 빈 q, 너무 긴 q, 지원 안 되는 lang → 400 처리

**막히기 쉬운 곳 & 해결**

* `websearch_to_tsquery` 언어 미지원 → `lang` 기본 `'english'` 또는 `'simple'`
* 인덱스 안 먹힘 → `content_tsv` 생성 컬럼/GIN 인덱스 재확인

**Check (스모크)**

* 여러 문서 POST 후 `/search?q=hello` 결과 순위 확인
* 잘못된 lang→400, 너무 큰 top\_k→상한(예: 50) 적용

---

# 🧪 최소 테스트 시나리오

* **정상**: 문서 3개 생성 → `q`로 검색 시 기대 순서 상위 노출
* **경계**: `q` 빈 문자열 → 400, `top_k=0/음수` → 400, `lang=unknown` → 400
* **오류**: DB 중단 후 `/readyz`가 `ready:false` 반환

---

# ✅ DoD (Definition of Done)

* [ ] uv로 프로젝트 실행, `/healthz` `/readyz` 200
* [ ] `POST /docs` 트랜잭션 삽입 & `GET /docs/{id}` 정상 조회
* [ ] `GET /search` Postgres FTS로 점수 정렬 결과 반환
* [ ] 에러 응답 포맷 통일 (예: `{"error":"...", "detail":...}`)
* [ ] README에 **실행 방법**, **스키마 적용 방법**, **예제 curl** 포함

---

# 🧠 DI 포인트(딱 3개만 집중)

1. **Settings 주입**: `get_settings()` → 모든 곳에서 환경 의존 제거
2. **DB 주입**: `get_db()` → 핸들러는 커넥션/트랜잭션 제어만 신경
3. **UseCase 주입**: 라우터는 **UseCase 인터페이스만 호출** (SQL은 infra로 격리)

---

# ▶️ 실행 예시(로컬)

```bash
# 0) Postgres 띄우기 (docker 예시)
docker run -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=rag \
  -p 5432:5432 --name pg -d postgres:16

# 1) 스키마 적용
psql -h localhost -U postgres -d rag -f schema.sql

# 2) 앱 실행
uv venv && uv pip install -e .
uv run uvicorn app.main:app --reload

# 3) 헬스/레디
curl localhost:8000/healthz
curl localhost:8000/readyz

# 4) 문서 생성/조회/검색
curl -X POST localhost:8000/docs -H "Content-Type: application/json" \
  -d '{"title":"Test","content":"hello world from fastapi","lang":"english"}'

curl localhost:8000/docs/1
curl "localhost:8000/search?q=hello+world&top_k=5&lang=english"
```

---

# 🔧 확장 로드맵(선택 · 이후)

* 입력 파일 업로드 → 텍스트 추출(간단 처리) 후 `POST /docs`로 저장
* 검색 결과 하이라이트(Postgres `ts_headline`)
* Alembic 도입(마이그레이션), connection pool 설정, 요청/응답 로깅 미들웨어

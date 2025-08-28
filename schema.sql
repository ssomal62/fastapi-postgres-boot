-- 20단계: PostgreSQL 스키마 정의
-- 
-- 이 파일은 PostgreSQL 데이터베이스의 테이블 구조를 정의합니다.
-- 문서 저장 및 풀텍스트 검색을 위한 테이블과 인덱스를 생성합니다.
-- 
-- 작성해야 할 내용:
-- 1. documents 테이블 생성 (20단계): 문서 저장용 테이블
-- 2. 풀텍스트 검색용 컬럼 및 인덱스 생성
-- 
-- 단계별 구현:
-- - 20단계: 스키마 정의 및 적용
-- - 21-23단계: 리포지토리에서 이 스키마 사용
-- 
-- 실행 방법:
-- psql -h localhost -U postgres -d rag -f schema.sql
-- 
-- 테이블 구조:
-- - id: 문서 고유 식별자 (BIGSERIAL)
-- - title: 문서 제목 (TEXT)
-- - content: 문서 내용 (TEXT)
-- - lang: 문서 언어 (TEXT, 기본값 'english')
-- - created_at: 생성 시간 (TIMESTAMPTZ)
-- - updated_at: 수정 시간 (TIMESTAMPTZ)
-- - content_tsv: 풀텍스트 검색용 벡터 (GENERATED ALWAYS AS)
-- 
-- 인덱스:
-- - content_tsv: GIN 인덱스 (풀텍스트 검색용)
-- - created_at: B-tree 인덱스 (정렬용)

-- 여기에 테이블 생성 SQL을 작성하세요

-- 20단계: Document 테이블 생성
-- 문서 데이터를 저장하는 테이블을 생성합니다

CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    lang VARCHAR(50) DEFAULT 'english',
    tags TEXT[], -- PostgreSQL 배열 타입으로 태그 저장
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 풀텍스트 검색용 컬럼 추가
ALTER TABLE documents ADD COLUMN IF NOT EXISTS content_tsv tsvector 
GENERATED ALWAYS AS (
    to_tsvector('korean', title || ' ' || content)
) STORED;

-- updated_at 자동 업데이트를 위한 트리거 함수
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 트리거 생성
CREATE TRIGGER update_documents_updated_at 
    BEFORE UPDATE ON documents 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- 한국어 풀텍스트 검색을 위한 설정
CREATE TEXT SEARCH CONFIGURATION IF NOT EXISTS korean (COPY = simple);

-- 풀텍스트 검색용 GIN 인덱스 생성
CREATE INDEX IF NOT EXISTS idx_documents_content_tsv ON documents USING GIN(content_tsv);

-- 기존 인덱스 생성 (검색 성능 향상)
CREATE INDEX IF NOT EXISTS idx_documents_title ON documents(title);
CREATE INDEX IF NOT EXISTS idx_documents_lang ON documents(lang);
CREATE INDEX IF NOT EXISTS idx_documents_created_at ON documents(created_at);

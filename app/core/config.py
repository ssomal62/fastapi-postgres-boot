"""
6-7단계: 환경 설정 관리 모듈

이 모듈은 애플리케이션의 모든 환경 변수를 로드하고 관리합니다.
Pydantic Settings를 사용하여 타입 안전성을 보장합니다.

작성해야 할 내용:
1. Settings 클래스 (6단계): 환경 변수를 로드하는 Pydantic 모델
2. get_settings() 함수 (7단계): 설정 인스턴스를 반환하는 함수

필요한 import:
- pydantic_settings.BaseSettings, SettingsConfigDict
- pydantic.Field (타입 힌트와 설명을 위해)
- typing 모듈 (필요한 경우)

환경 변수 목록:
- app_name: 애플리케이션 이름
- log_level: 로그 레벨
- debug: 디버그 모드 여부
- postgres_url: PostgreSQL 연결 URL
- db_connect_timeout: DB 연결 타임아웃
- host: 서버 호스트
- port: 서버 포트
- reload: 자동 리로드 여부

단계별 구현:
- 6단계: Settings 클래스 작성
- 7단계: get_settings 함수 작성
- 8단계: main.py에서 이 설정을 사용 (main.py에서 구현)

예시 구조:
class Settings(BaseSettings):
    model_config = SettingsConfigDict(...)
    app_name: str = Field(default="...", description="...")
    # ... 다른 설정들

def get_settings() -> Settings:
    return settings

이제 위 내용을 바탕으로 Settings 클래스와 get_settings 함수를 작성해보세요!
"""

# 여기에 필요한 import 문을 작성하세요
from os import name
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional

# 6단계: Settings 클래스 작성
# 환경 변수를 로드하고 관리하는 Pydantic 모델을 작성하세요

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    app_name: str = Field(default="fastapi-postgres-boot", min_length=1, description="애플리케이션 이름")
    log_level: str = Field(default="INFO", description="로그 레벨 정보")
    debug: bool = Field(default=True, description="디버그 모드 활성화 여부")
    postgres_url: str = Field(default="postgresql://postgres:postgres@localhost:5432/rag", min_length=1, description="PostgreSQL 연결 URL")
    database_url: str = Field(default="postgresql://postgres:postgres@localhost:5432/rag")
    db_connect_timeout: int = Field(ge=1, le=60, description="DB 연결 타임아웃")
    host: str = Field(default="localhost", description="서버 호스트")
    port: int = Field(default=8000, description="서버 포트")
    reload: bool = Field(default=True, description="자동 리로드 여부")


# 7단계: get_settings 함수 작성

_settings = None

def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings

# 설정 인스턴스를 반환하는 함수를 작성하세요

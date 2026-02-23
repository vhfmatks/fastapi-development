# 프로젝트 구조

> 확장 가능하고 유지보수가 쉬운 FastAPI 프로젝트 구조

## 권장 디렉토리 구조

```
project/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 애플리케이션 진입점
│   ├── core/                   # 핵심 설정 및 유틸리티
│   │   ├── __init__.py
│   │   ├── config.py           # 환경 설정
│   │   ├── security.py         # 보안 관련 함수
│   │   └── exceptions.py       # 커스텀 예외
│   │
│   ├── api/                    # API 라우터
│   │   ├── __init__.py
│   │   ├── deps.py             # 공통 의존성
│   │   └── v1/                 # API 버전 관리
│   │       ├── __init__.py
│   │       ├── router.py       # 메인 라우터
│   │       └── endpoints/
│   │           ├── __init__.py
│   │           ├── users.py
│   │           └── items.py
│   │
│   ├── models/                 # SQLAlchemy 모델 (도메인)
│   │   ├── __init__.py
│   │   ├── base.py             # 베이스 모델
│   │   └── user.py
│   │
│   ├── schemas/                # Pydantic 스키마 (DTO)
│   │   ├── __init__.py
│   │   ├── base.py             # 베이스 스키마
│   │   └── user.py
│   │
│   ├── services/               # 비즈니스 로직
│   │   ├── __init__.py
│   │   └── user_service.py
│   │
│   ├── repositories/           # 데이터 접근 계층
│   │   ├── __init__.py
│   │   ├── base.py             # 베이스 리포지토리
│   │   └── user_repository.py
│   │
│   └── utils/                  # 유틸리티 함수
│       ├── __init__.py
│       └── helpers.py
│
├── tests/                      # 테스트 코드
│   ├── __init__.py
│   ├── conftest.py             # pytest fixtures
│   ├── unit/
│   │   └── test_user_service.py
│   └── integration/
│       └── test_users_api.py
│
├── alembic/                    # 데이터베이스 마이그레이션
│   └── versions/
│
├── docs/                       # 문서
│   └── development-guidelines/
│
├── .env                        # 환경 변수
├── .env.example                # 환경 변수 예시
├── pyproject.toml              # 프로젝트 설정
├── requirements.txt            # 의존성
└── README.md
```

## 레이어 구조 설명

### 1. Presentation Layer (API)
```python
# app/api/v1/endpoints/users.py
from fastapi import APIRouter, Depends
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import UserService

router = APIRouter()

@router.post("/users", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    service: UserService = Depends()
) -> UserResponse:
    return await service.create_user(user_data)
```

### 2. Service Layer (Business Logic)
```python
# app/services/user_service.py
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserResponse

class UserService:
    def __init__(self, repository: UserRepository = Depends()):
        self.repository = repository

    async def create_user(self, user_data: UserCreate) -> UserResponse:
        # 비즈니스 로직
        if await self.repository.exists_by_email(user_data.email):
            raise ValueError("Email already exists")
        
        user = await self.repository.create(user_data)
        return UserResponse.model_validate(user)
```

### 3. Repository Layer (Data Access)
```python
# app/repositories/user_repository.py
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User

class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_data: dict) -> User:
        user = User(**user_data)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def exists_by_email(self, email: str) -> bool:
        query = select(User).where(User.email == email)
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None
```

### 4. Domain Layer (Models)
```python
# app/models/user.py
from sqlalchemy import Column, Integer, String
from app.models.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
```

## 설정 관리

```python
# app/core/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str = "FastAPI Project"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str
    
    # Security
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache
def get_settings() -> Settings:
    return Settings()
```

## 모범 사례

### ✅ DO

```python
# 명확한 책임 분리
# API 계층은 요청/응답만 처리
@router.get("/users/{user_id}")
async def get_user(user_id: int, service: UserService = Depends()):
    return await service.get_user(user_id)
```

### ❌ DON'T

```python
# API 계층에서 비즈니스 로직 구현
@router.get("/users/{user_id}")
async def get_user(user_id: int, db: AsyncSession = Depends()):
    # 이렇게 하지 마세요 - API 계층에서 DB 직접 접근
    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    return result.scalar_one()
```

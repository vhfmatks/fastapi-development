# 의존성 주입 (Dependency Injection)

> FastAPI의 강력한 의존성 주입 시스템 활용 가이드

## 개요

FastAPI의 의존성 주입(DI) 시스템은 SOLID 원칙 중 DIP(Dependency Inversion Principle)를 구현하는 핵심 메커니즘입니다.

## 기본 개념

### 1. 간단한 의존성

```python
from fastapi import Depends

async def common_parameters(
    q: str | None = None,
    skip: int = 0,
    limit: int = 100
):
    return {"q": q, "skip": skip, "limit": limit}

@app.get("/items/")
async def read_items(commons: dict = Depends(common_parameters)):
    return commons
```

### 2. 클래스 기반 의존성

```python
class CommonQueryParams:
    def __init__(
        self,
        q: str | None = None,
        skip: int = 0,
        limit: int = 100
    ):
        self.q = q
        self.skip = skip
        self.limit = limit

@app.get("/items/")
async def read_items(commons: CommonQueryParams = Depends()):
    return {"q": commons.q, "skip": commons.skip, "limit": commons.limit}
```

### 3. 의존성 팩토리

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/users/")
async def read_users(db: Session = Depends(get_db)):
    return db.query(User).all()
```

## 고급 패턴

### 1. 계층형 의존성

```python
# 데이터베이스 세션
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

# 리포지토리
def get_user_repository(
    db: AsyncSession = Depends(get_db)
) -> UserRepository:
    return UserRepository(db)

# 서비스
def get_user_service(
    repository: UserRepository = Depends(get_user_repository)
) -> UserService:
    return UserService(repository)

# API 엔드포인트
@router.post("/users")
async def create_user(
    user_data: UserCreate,
    service: UserService = Depends(get_user_service)
):
    return await service.create_user(user_data)
```

### 2. 설정 의존성

```python
from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    
    class Config:
        env_file = ".env"

@lru_cache
def get_settings() -> Settings:
    return Settings()

# 사용
@app.get("/info")
async def info(settings: Settings = Depends(get_settings)):
    return {"app_name": settings.APP_NAME}
```

### 3. 인증 의존성

```python
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    settings: Settings = Depends(get_settings)
) -> User:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = await user_repository.get(user_id)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# 사용
@router.get("/users/me")
async def read_users_me(
    current_user: User = Depends(get_current_active_user)
):
    return current_user
```

### 4. 권한 검사 의존성

```python
from enum import Enum

class Role(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"

def require_roles(*required_roles: Role):
    async def role_checker(
        current_user: User = Depends(get_current_active_user)
    ) -> User:
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=403,
                detail="Not enough permissions"
            )
        return current_user
    return role_checker

# 사용
@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(require_roles(Role.ADMIN))
):
    await user_service.delete(user_id)
    return {"message": "User deleted"}
```

## 의존성 오버라이드 (테스트)

```python
# tests/conftest.py
from app.main import app
from app.dependencies import get_user_service

@pytest.fixture
def mock_user_service():
    class MockUserService:
        async def get_user(self, user_id: int):
            return User(id=user_id, name="Test User")
    
    return MockUserService()

@pytest.fixture
def client(mock_user_service):
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_get_user(client):
    response = client.get("/users/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Test User"
```

## 모범 사례

### ✅ DO

```python
# 명확한 의존성 체인 구성
def get_service(
    repo: Repository = Depends(get_repository),
    cache: Cache = Depends(get_cache)
) -> Service:
    return Service(repo, cache)
```

### ❌ DON'T

```python
# 전역 변수 사용
service = Service()  # 테스트하기 어려움

@app.get("/items")
async def get_items():
    return service.get_items()  # 의존성 주입 사용하지 않음
```

## 의존성 수명주기

| 타입 | 수명주기 | 사용 케이스 |
|------|---------|------------|
| `Depends()` | 요청별 | 대부분의 경우 |
| `Depends(클래스)` | 요청별 | 상태가 있는 의존성 |
| `lru_cache` | 애플리케이션 | 설정, 싱글톤 |
| `yield` | 요청별 + 정리 | DB 세션, 리소스 |

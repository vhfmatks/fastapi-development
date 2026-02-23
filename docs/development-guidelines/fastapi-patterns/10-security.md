# 보안 모범 사례

> FastAPI 애플리케이션 보안 가이드

## 인증 (Authentication)

### 1. OAuth2 with JWT

```python
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from passlib.context import CryptContext
from datetime import timedelta

# 설정
SECRET_KEY = "your-secret-key"  # 환경 변수에서 로드
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# 비밀번호 해시
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# JWT 토큰 생성
def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None
) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# 토큰 검증
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    user_repo: UserRepository = Depends(get_user_repository)
) -> User:
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = await user_repo.get(UUID(user_id))
    if user is None:
        raise credentials_exception
    return user

# 로그인 엔드포인트
@router.post("/token")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    user_repo: UserRepository = Depends(get_user_repository)
):
    user = await user_repo.get_by_username(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password"
        )
    
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": access_token, "token_type": "bearer"}
```

### 2. API Key 인증

```python
from fastapi.security import APIKeyHeader

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME)

async def get_api_key(
    api_key: str = Security(api_key_header),
    settings: Settings = Depends(get_settings)
) -> str:
    if api_key not in settings.VALID_API_KEYS:
        raise HTTPException(
            status_code=403,
            detail="Invalid API Key"
        )
    return api_key

@router.get("/protected")
async def protected_endpoint(api_key: str = Depends(get_api_key)):
    return {"message": "Access granted"}
```

## 권한 (Authorization)

### 1. 역할 기반 접근 제어 (RBAC)

```python
from enum import Enum
from functools import wraps

class Role(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"

def require_roles(*required_roles: Role):
    """역할 기반 권한 검사 데코레이터"""
    async def role_checker(
        current_user: User = Depends(get_current_active_user)
    ) -> User:
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Required roles: {required_roles}"
            )
        return current_user
    return role_checker

# 사용
@router.delete("/users/{user_id}")
async def delete_user(
    user_id: UUID,
    current_user: User = Depends(require_roles(Role.ADMIN))
):
    await user_service.delete(user_id)
    return {"message": "User deleted"}
```

### 2. 리소스 기반 접근 제어

```python
async def check_resource_access(
    resource_id: UUID,
    current_user: User = Depends(get_current_active_user),
    resource_repo: ResourceRepository = Depends(get_resource_repository)
) -> Resource:
    resource = await resource_repo.get(resource_id)
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    
    if resource.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="You don't have access to this resource"
        )
    
    return resource

@router.get("/resources/{resource_id}")
async def get_resource(
    resource: Resource = Depends(check_resource_access)
):
    return resource
```

## 입력 검증

### 1. SQL Injection 방지

```python
# ✅ Good: 파라미터화된 쿼리
query = select(User).where(User.email == user_input)

# ❌ Bad: 문자열 연결
query = f"SELECT * FROM users WHERE email = '{user_input}'"

# Raw SQL 사용 시
from sqlalchemy import text

query = text("SELECT * FROM users WHERE email = :email")
result = await session.execute(query, {"email": user_input})
```

### 2. XSS 방지

```python
from html import escape

class SafeString(str):
    """XSS 방지를 위한 안전한 문자열"""
    def __new__(cls, value: str):
        return super().__new__(cls, escape(value))

# Pydantic에서 사용
class CommentCreate(BaseModel):
    content: str
    
    @field_validator("content")
    @classmethod
    def sanitize_content(cls, v: str) -> str:
        # HTML 태그 제거 또는 이스케이프
        return escape(v)
```

### 3. 파일 업로드 보안

```python
import magic
from pathlib import Path

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/gif"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

async def validate_file_upload(file: UploadFile = File(...)) -> UploadFile:
    # 확장자 검사
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File extension {ext} not allowed"
        )
    
    # MIME 타입 검사
    content = await file.read()
    mime_type = magic.from_buffer(content, mime=True)
    if mime_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"File type {mime_type} not allowed"
        )
    
    # 크기 검사
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File too large"
        )
    
    await file.seek(0)
    return file

@router.post("/upload")
async def upload_file(
    file: UploadFile = Depends(validate_file_upload)
):
    # 안전한 파일명 생성
    safe_filename = f"{uuid4()}{Path(file.filename).suffix}"
    # ...
```

## CORS 설정

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://example.com",
        "https://api.example.com"
    ],  # 프로덕션에서는 구체적인 도메인만 허용
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
    max_age=3600,
)
```

## Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/endpoint")
@limiter.limit("100/minute")
async def limited_endpoint(request: Request):
    return {"message": "OK"}
```

## 보안 헤더

```python
from starlette.middleware.base import BaseHTTPMiddleware

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        
        return response

app.add_middleware(SecurityHeadersMiddleware)
```

## 민감 정보 보호

### 1. 환경 변수

```python
# .env 파일 (절대 커밋하지 말 것!)
SECRET_KEY=your-super-secret-key
DATABASE_URL=postgresql://user:pass@localhost/db
API_KEY=your-api-key

# settings.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str
    DATABASE_URL: str
    API_KEY: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### 2. 로깅에서 민감 정보 제외

```python
import logging

SENSITIVE_FIELDS = {"password", "token", "api_key", "secret"}

class SensitiveDataFilter(logging.Filter):
    def filter(self, record):
        msg = record.getMessage()
        for field in SENSITIVE_FIELDS:
            msg = msg.replace(field, f"{field}=***")
        record.msg = msg
        return True

logging.getLogger().addFilter(SensitiveDataFilter())
```

## OWASP Top 10 대응

| 취약점 | 대응 방법 |
|--------|----------|
| Injection | 파라미터화된 쿼리, ORM 사용 |
| Broken Auth | JWT + refresh token, MFA |
| Sensitive Data | 암호화, HTTPS |
| XXE | XML 파서 비활성화 |
| Broken Access | RBAC, 리소스 기반 검사 |
| Security Misconfig | 보안 헤더, CORS 설정 |
| XSS | 입력 이스케이프, CSP |
| Insecure Deserialization | Pydantic 검증 |
| Known Vulnerabilities | 의존성 업데이트 |
| Insufficient Logging | 감사 로그 구현 |

## 보안 체크리스트

- [ ] 모든 비밀번호는 bcrypt로 해시
- [ ] JWT 토큰 만료 시간 설정
- [ ] HTTPS 강제 사용
- [ ] CORS 제한적 허용
- [ ] Rate limiting 적용
- [ ] 입력 검증 모든 엔드포인트에 적용
- [ ] SQL Injection 방지 (ORM 사용)
- [ ] 파일 업로드 검증
- [ ] 로깅에서 민감 정보 제외
- [ ] 정기적 의존성 취약점 스캔

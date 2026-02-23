# 에러 처리 및 예외 핸들링

> FastAPI에서의 효과적인 에러 처리 전략

## 개요

일관된 에러 응답 형식과 체계적인 예외 처리는 API의 품질을 크게 향상시킵니다.

## 커스텀 예외 클래스

### 1. 기본 예외 구조

```python
# app/core/exceptions.py
from fastapi import HTTPException, status
from typing import Any

class AppException(HTTPException):
    """애플리케이션 기본 예외"""
    def __init__(
        self,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        detail: str = "Bad request",
        error_code: str = "BAD_REQUEST",
        headers: dict[str, str] | None = None,
        extra: dict[str, Any] | None = None
    ):
        self.error_code = error_code
        self.extra = extra or {}
        super().__init__(status_code=status_code, detail=detail, headers=headers)
```

### 2. 도메인별 예외

```python
class UserNotFoundException(AppException):
    def __init__(self, user_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
            error_code="USER_NOT_FOUND",
            extra={"user_id": user_id}
        )

class DuplicateEmailException(AppException):
    def __init__(self, email: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Email '{email}' already exists",
            error_code="DUPLICATE_EMAIL",
            extra={"email": email}
        )

class UnauthorizedException(AppException):
    def __init__(self, detail: str = "Not authenticated"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="UNAUTHORIZED",
            headers={"WWW-Authenticate": "Bearer"}
        )

class ForbiddenException(AppException):
    def __init__(self, detail: str = "Not enough permissions"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code="FORBIDDEN"
        )

class ValidationException(AppException):
    def __init__(self, detail: str, field: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            error_code="VALIDATION_ERROR",
            extra={"field": field}
        )
```

## 전역 예외 핸들러

### 1. 표준화된 에러 응답

```python
from pydantic import BaseModel
from fastapi import Request
from fastapi.responses import JSONResponse

class ErrorResponse(BaseModel):
    success: bool = False
    error_code: str
    message: str
    detail: dict[str, Any] | None = None
    request_id: str | None = None

@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error_code=exc.error_code,
            message=exc.detail,
            detail=exc.extra,
            request_id=getattr(request.state, "request_id", None)
        ).model_dump()
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error_code="HTTP_ERROR",
            message=str(exc.detail)
        ).model_dump()
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # 로깅
    logging.exception("Unhandled exception")
    
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error_code="INTERNAL_ERROR",
            message="An unexpected error occurred",
            request_id=getattr(request.state, "request_id", None)
        ).model_dump()
    )
```

### 2. Pydantic 검증 에러 핸들러

```python
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(
            error_code="VALIDATION_ERROR",
            message="Request validation failed",
            detail={"errors": errors}
        ).model_dump()
    )
```

## 비즈니스 로직에서의 예외 사용

```python
# app/services/user_service.py
class UserService:
    async def get_user(self, user_id: int) -> UserResponse:
        user = await self.repository.get(user_id)
        if not user:
            raise UserNotFoundException(user_id)
        return UserResponse.model_validate(user)
    
    async def create_user(self, user_data: UserCreate) -> UserResponse:
        # 이메일 중복 검사
        if await self.repository.exists_by_email(user_data.email):
            raise DuplicateEmailException(user_data.email)
        
        user = await self.repository.create(user_data.model_dump())
        return UserResponse.model_validate(user)
```

## 에러 코드 체계

| 범위 | 카테고리 | 예시 |
|------|---------|------|
| 1xxx | 인증/인가 | 1001: INVALID_TOKEN, 1002: TOKEN_EXPIRED |
| 2xxx | 사용자 | 2001: USER_NOT_FOUND, 2002: DUPLICATE_EMAIL |
| 3xxx | 상품 | 3001: PRODUCT_NOT_FOUND, 3002: OUT_OF_STOCK |
| 4xxx | 주문 | 4001: ORDER_NOT_FOUND, 4002: INVALID_STATUS |
| 5xxx | 결제 | 5001: PAYMENT_FAILED, 5002: REFUND_NOT_ALLOWED |
| 9xxx | 시스템 | 9001: INTERNAL_ERROR, 9002: SERVICE_UNAVAILABLE |

## 모범 사례

### ✅ DO

```python
# 구체적인 예외 사용
if not user:
    raise UserNotFoundException(user_id)

# 에러 로깅
except Exception as e:
    logging.error(f"Failed to create user: {e}", extra={"email": user_data.email})
    raise
```

### ❌ DON'T

```python
# 일반적인 HTTPException 사용
if not user:
    raise HTTPException(status_code=404, detail="Not found")

# 예외 무시
try:
    await send_email(user.email)
except Exception:
    pass  # 절대 하지 마세요
```

## 에러 모니터링 연동

```python
import sentry_sdk

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Sentry에 에러 전송
    sentry_sdk.capture_exception(exc)
    
    # 로컬 로깅
    logging.exception("Unhandled exception")
    
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
```

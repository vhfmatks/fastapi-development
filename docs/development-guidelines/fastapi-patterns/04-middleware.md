# 미들웨어 및 인터셉터

> FastAPI 미들웨어 패턴과 요청/응답 처리

## 개요

미들웨어는 요청이 엔드포인트에 도달하기 전과 응답이 클라이언트에게 반환되기 전에 실행되는 함수입니다.

## 기본 미들웨어

### 1. 함수 기반 미들웨어

```python
from fastapi import FastAPI, Request
import time

app = FastAPI()

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

### 2. 클래스 기반 미들웨어

```python
from starlette.middleware.base import BaseHTTPMiddleware

class ProcessTimeMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = f"{process_time:.4f}s"
        return response

app = FastAPI()
app.add_middleware(ProcessTimeMiddleware)
```

## 자주 사용되는 미들웨어

### 1. CORS 미들웨어

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://example.com", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=3600,
)
```

### 2. 로깅 미들웨어

```python
import logging
from uuid import uuid4

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id = str(uuid4())
        
        # 요청 로깅
        logging.info(
            f"Request started - ID: {request_id} "
            f"Method: {request.method} Path: {request.url.path}"
        )
        
        response = await call_next(request)
        
        # 응답 로깅
        logging.info(
            f"Request completed - ID: {request_id} "
            f"Status: {response.status_code}"
        )
        
        response.headers["X-Request-ID"] = request_id
        return response
```

### 3. 인증 미들웨어

```python
from fastapi import HTTPException, status

class AuthMiddleware(BaseHTTPMiddleware):
    # 인증이 필요없는 경로
    PUBLIC_PATHS = {"/health", "/docs", "/openapi.json", "/token"}
    
    async def dispatch(self, request, call_next):
        if request.url.path in self.PUBLIC_PATHS:
            return await call_next(request)
        
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated"
            )
        
        # 토큰 검증 로직
        try:
            token = auth_header.replace("Bearer ", "")
            user = await verify_token(token)
            request.state.user = user
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        return await call_next(request)
```

### 4. Rate Limiting 미들웨어

```python
from collections import defaultdict
from datetime import datetime, timedelta
import asyncio

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests = defaultdict(list)
        self._lock = asyncio.Lock()
    
    async def dispatch(self, request, call_next):
        client_ip = request.client.host
        
        async with self._lock:
            now = datetime.now()
            minute_ago = now - timedelta(minutes=1)
            
            # 오래된 요청 제거
            self.requests[client_ip] = [
                t for t in self.requests[client_ip] 
                if t > minute_ago
            ]
            
            # 요청 수 확인
            if len(self.requests[client_ip]) >= self.requests_per_minute:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests"
                )
            
            self.requests[client_ip].append(now)
        
        return await call_next(request)
```

### 5. 압축 미들웨어

```python
from fastapi.middleware.gzip import GZipMiddleware

app.add_middleware(GZipMiddleware, minimum_size=1000)
```

## 미들웨어 실행 순서

```
요청 → Middleware 1 → Middleware 2 → Middleware 3 → Endpoint
                                         ↓
응답 ← Middleware 1 ← Middleware 2 ← Middleware 3 ← Response
```

```python
# 역순으로 등록됨 (마지막에 등록된 것이 먼저 실행)
app.add_middleware(Middleware3)  # 세 번째로 실행
app.add_middleware(Middleware2)  # 두 번째로 실행
app.add_middleware(Middleware1)  # 첫 번째로 실행
```

## 예외 처리 미들웨어

```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error_id": str(uuid4())
        }
    )
```

## 모범 사례

### ✅ DO

```python
# 미들웨어에서 상태 저장
request.state.user = user
request.state.request_id = request_id
```

### ❌ DON'T

```python
# 미들웨어에서 무거운 작업 수행
async def dispatch(self, request, call_next):
    # 데이터베이스 조회 등 금지
    user = await db.query(User).filter(...).first()
    return await call_next(request)
```

## 미들웨어 구성 가이드

```python
# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

def create_app() -> FastAPI:
    app = FastAPI()
    
    # 1. 보안 관련 미들웨어 (가장 먼저)
    app.add_middleware(TrustedHostMiddleware, ...)
    
    # 2. CORS
    app.add_middleware(CORSMiddleware, ...)
    
    # 3. 로깅/모니터링
    app.add_middleware(LoggingMiddleware)
    
    # 4. 압축 (마지막에)
    app.add_middleware(GZipMiddleware)
    
    return app
```

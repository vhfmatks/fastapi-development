# FastAPI 0.100+ 새로운 기능

> FastAPI 최신 버전의 주요 변경사항과 새로운 기능

## 버전 개요

FastAPI 0.100+ 버전은 Pydantic v2와 완벽하게 통합되며, 성능 향상과 새로운 기능을 제공합니다.

## 주요 변경사항

### 1. Pydantic v2 통합

```python
from pydantic import BaseModel, Field, ConfigDict
from pydantic.alias_generators import to_camel

class Item(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
        str_min_length=1
    )
    
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0, description="Item price must be positive")
    quantity: int = Field(default=0, ge=0)
```

### 2. 개선된 OpenAPI 문서화

```python
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

app = FastAPI()

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Custom API",
        version="1.0.0",
        description="Custom API Description",
        routes=app.routes,
    )
    
    # 커스텀 보안 스키마 추가
    openapi_schema["components"]["securitySchemes"] = {
        "bearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
```

### 3. lifespan 컨텍스트 매니저

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Application starting up...")
    yield
    # Shutdown
    print("Application shutting down...")

app = FastAPI(lifespan=lifespan)
```

### 4. WebSocket 개선

```python
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: int):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"Client {client_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
```

### 5. 테스트 클라이언트 개선

```python
from fastapi.testclient import TestClient
from httpx import AsyncClient
import pytest

# 동기 테스트
def test_read_item():
    response = client.get("/items/1")
    assert response.status_code == 200

# 비동기 테스트
@pytest.mark.asyncio
async def test_async_read_item():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/items/1")
    assert response.status_code == 200
```

## 모범 사례

### ✅ DO

```python
# Pydantic v2 설정 사용
class Config(BaseModel):
    model_config = ConfigDict(
        extra="forbid",  # 정의되지 않은 필드 거부
        validate_assignment=True  # 할당 시 검증
    )
```

### ❌ DON'T

```python
# 구식 Config 클래스 사용 (Pydantic v1 스타일)
class Config:
    extra = "forbid"  # 더 이상 권장되지 않음
```

## 호환성 가이드

| FastAPI 버전 | Pydantic 버전 | Python 버전 |
|-------------|--------------|-------------|
| 0.100+ | v2.x | 3.8+ |
| 0.95-0.99 | v1.x | 3.7+ |

## 마이그레이션 체크리스트

- [ ] Pydantic v2 문법으로 업데이트
- [ ] `BaseSettings` → `pydantic-settings` 패키지로 이동
- [ ] `on_event` → `lifespan`으로 변경
- [ ] 테스트 코드 업데이트

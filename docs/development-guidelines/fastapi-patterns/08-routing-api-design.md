# 라우팅 및 API 설계

> RESTful API 설계와 FastAPI 라우팅 모범 사례

## RESTful API 설계 원칙

### 1. 리소스 중심 URL 설계

```python
# Good: 리소스 중심
GET    /users              # 사용자 목록
GET    /users/{user_id}    # 특정 사용자
POST   /users              # 사용자 생성
PUT    /users/{user_id}    # 사용자 전체 수정
PATCH  /users/{user_id}    # 사용자 부분 수정
DELETE /users/{user_id}    # 사용자 삭제

# 중첩 리소스
GET    /users/{user_id}/orders           # 사용자의 주문 목록
GET    /users/{user_id}/orders/{order_id} # 특정 주문

# Bad: 동작 중심
GET    /getUsers
POST   /createUser
DELETE /deleteUser?id=123
```

### 2. HTTP 메서드 올바른 사용

| 메서드 | 용도 | 멱등성 | 안전성 |
|--------|------|--------|--------|
| GET | 리소스 조회 | O | O |
| POST | 리소스 생성 | X | X |
| PUT | 리소스 전체 교체 | O | X |
| PATCH | 리소스 부분 수정 | X | X |
| DELETE | 리소스 삭제 | O | X |

## APIRouter 사용

### 1. 기본 라우터

```python
from fastapi import APIRouter, status

router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={
        404: {"description": "Not found"},
        400: {"description": "Bad request"}
    }
)

@router.get("/", response_model=list[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """사용자 목록 조회"""
    pass

@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_user(user: UserCreate):
    """사용자 생성"""
    pass
```

### 2. 라우터 모듈화

```
app/
├── routers/
│   ├── __init__.py
│   ├── users.py
│   ├── orders.py
│   └── products.py
├── main.py
```

```python
# app/main.py
from fastapi import FastAPI
from app.routers import users, orders, products

app = FastAPI()
app.include_router(users.router)
app.include_router(orders.router, prefix="/api/v1")
app.include_router(products.router)
```

### 3. 라우터 의존성

```python
from fastapi import Depends

# 라우터 레벨 의존성
router = APIRouter(
    prefix="/admin",
    dependencies=[Depends(require_admin)]
)

# 엔드포인트 레벨 의존성
@router.get("/users")
async def admin_list_users(
    admin: User = Depends(get_current_admin)
):
    pass
```

## 요청 처리

### 1. 경로 매개변수

```python
from fastapi import Path

@router.get("/users/{user_id}")
async def get_user(
    user_id: int = Path(..., ge=1, description="사용자 ID")
):
    pass

# 문자열 검증
@router.get("/items/{item_code}")
async def get_item(
    item_code: str = Path(..., pattern=r"^[A-Z]{3}-\d{4}$")
):
    pass
```

### 2. 쿼리 매개변수

```python
from fastapi import Query
from datetime import date

@router.get("/orders")
async def list_orders(
    status: str | None = Query(None, description="주문 상태"),
    start_date: date | None = Query(None, description="시작일"),
    end_date: date | None = Query(None, description="종료일"),
    min_amount: float | None = Query(None, ge=0),
    max_amount: float | None = Query(None, ge=0),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    pass

# 쿼리 모델 사용
class OrderFilter(BaseModel):
    status: str | None = None
    start_date: date | None = None
    end_date: date | None = None

@router.get("/orders")
async def list_orders(filter: OrderFilter = Query()):
    pass
```

### 3. 요청 본문

```python
from fastapi import Body

@router.post("/items")
async def create_item(
    item: ItemCreate = Body(..., description="아이템 정보")
):
    pass

# 다중 본문
@router.put("/users/{user_id}/profile")
async def update_profile(
    user_id: int,
    profile: ProfileUpdate,
    preferences: PreferencesUpdate
):
    pass
```

### 4. 폼 데이터

```python
from fastapi import Form, File, UploadFile

@router.post("/login")
async def login(
    username: str = Form(...),
    password: str = Form(...)
):
    pass

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    description: str = Form(None)
):
    pass
```

## 응답 처리

### 1. 응답 모델

```python
from fastapi import Response
from typing import Any

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

@router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    responses={
        200: {
            "description": "사용자 정보",
            "model": UserResponse
        },
        404: {
            "description": "사용자 없음",
            "model": ErrorResponse
        }
    }
)
async def get_user(user_id: int):
    pass
```

### 2. 응답 상태 코드

```python
from fastapi import status

@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_user(user: UserCreate):
    pass

@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_user(user_id: int):
    pass
```

### 3. 커스텀 응답

```python
from fastapi.responses import JSONResponse, StreamingResponse

@router.get("/export")
async def export_data():
    return StreamingResponse(
        generate_csv(),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=data.csv"
        }
    )

# 커스텀 JSON 응답
class CustomJSONResponse(JSONResponse):
    def render(self, content: Any) -> bytes:
        return json.dumps(
            {"data": content, "timestamp": datetime.utcnow().isoformat()}
        ).encode()
```

## 버전 관리

### 1. URL 기반 버전 관리

```python
app_v1 = APIRouter(prefix="/api/v1")
app_v2 = APIRouter(prefix="/api/v2")

@app_v1.get("/users")
async def list_users_v1():
    return {"version": 1}

@app_v2.get("/users")
async def list_users_v2():
    return {"version": 2}

app.include_router(app_v1)
app.include_router(app_v2)
```

### 2. 헤더 기반 버전 관리

```python
from fastapi import Header

async def get_version(
    accept_version: str = Header(None, alias="Accept-Version")
):
    return accept_version or "v1"

@router.get("/users")
async def list_users(version: str = Depends(get_version)):
    if version == "v2":
        return await list_users_v2()
    return await list_users_v1()
```

## 페이지네이션

### 1. 오프셋 기반

```python
from pydantic import BaseModel

class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    skip: int
    limit: int

@router.get("/users", response_model=PaginatedResponse[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    total = await user_service.count()
    items = await user_service.list(skip=skip, limit=limit)
    return PaginatedResponse(
        items=items,
        total=total,
        skip=skip,
        limit=limit
    )
```

### 2. 커서 기반

```python
class CursorPaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    next_cursor: str | None
    has_more: bool

@router.get("/feed")
async def get_feed(
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100)
):
    items, next_cursor = await feed_service.get(cursor=cursor, limit=limit)
    return CursorPaginatedResponse(
        items=items,
        next_cursor=next_cursor,
        has_more=next_cursor is not None
    )
```

## 모범 사례

### ✅ DO

```python
# 명확한 리소스 경로
GET /users/{user_id}/orders/{order_id}

# 적절한 HTTP 메서드 사용
PATCH /users/{user_id}  # 부분 수정

# 응답 모델 명시
@router.get("/users", response_model=list[UserResponse])
```

### ❌ DON'T

```python
# 동사 사용
GET /getUsers
POST /createUser

# 잘못된 HTTP 메서드
GET /users/{user_id}/delete  # DELETE 사용

# 과도한 중첩
GET /users/{user_id}/orders/{order_id}/items/{item_id}/reviews
# -> /reviews?user_id=X&order_id=Y 로 리팩토링
```

# 비동기 처리 (async/await)

> FastAPI의 비동기 패턴과 모범 사례

## 개요

FastAPI는 `async/await`를 기본으로 지원하며, 비동기 처리를 통해 높은 성능을 제공합니다.

## 기본 개념

### 1. 동기 vs 비동기

```python
# 동기 (Blocking)
@app.get("/users/{user_id}")
def get_user_sync(user_id: int):
    user = db.query(User).filter(User.id == user_id).first()  # 블로킹
    return user

# 비동기 (Non-blocking)
@app.get("/users/{user_id}")
async def get_user_async(user_id: int, db: AsyncSession = Depends(get_db)):
    query = select(User).where(User.id == user_id)
    result = await db.execute(query)  # 논블로킹
    return result.scalar_one()
```

### 2. 언제 async를 사용해야 하는가

| 상황 | async 사용 |
|------|-----------|
| 데이터베이스 I/O | ✅ 예 |
| 외부 API 호출 | ✅ 예 |
| 파일 I/O | ✅ 예 |
| CPU 집약적 작업 | ❌ 아니오 (별도 스레드) |
| 단순 계산 | ❌ 아니오 |

## 비동기 데이터베이스 패턴

### 1. SQLAlchemy 2.0 비동기

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

engine = create_async_engine("postgresql+asyncpg://user:pass@localhost/db")
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
```

### 2. 리포지토리 패턴

```python
class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get(self, user_id: int) -> User | None:
        query = select(User).where(User.id == user_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        query = select(User).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def create(self, user: User) -> User:
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user
    
    async def delete(self, user_id: int) -> bool:
        query = delete(User).where(User.id == user_id)
        result = await self.session.execute(query)
        await self.session.commit()
        return result.rowcount > 0
```

## 비동기 HTTP 클라이언트

### 1. httpx 사용

```python
import httpx

async def fetch_external_api(url: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()

# 서비스에서 사용
class ExternalApiService:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_user_info(self, user_id: str) -> dict:
        response = await self.client.get(f"{self.base_url}/users/{user_id}")
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        await self.client.aclose()
```

### 2. 의존성으로 주입

```python
async def get_http_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        yield client

@app.get("/external-data")
async def get_external_data(client: httpx.AsyncClient = Depends(get_http_client)):
    response = await client.get("https://api.example.com/data")
    return response.json()
```

## 병렬 처리

### 1. asyncio.gather

```python
import asyncio

async def get_user_dashboard(user_id: int) -> dict:
    # 여러 비동기 작업 병렬 실행
    user, orders, notifications = await asyncio.gather(
        user_service.get_user(user_id),
        order_service.get_orders(user_id),
        notification_service.get_notifications(user_id)
    )
    
    return {
        "user": user,
        "orders": orders,
        "notifications": notifications
    }
```

### 2. asyncio.create_task

```python
async def process_order(order_id: int):
    # 주문 처리
    order = await order_service.process(order_id)
    
    # 이메일 발송은 백그라운드에서
    asyncio.create_task(
        email_service.send_order_confirmation(order.user_email, order.id)
    )
    
    return order
```

### 3. BackgroundTasks

```python
from fastapi import BackgroundTasks

async def send_notification(user_id: int, message: str):
    # 알림 발송 로직
    pass

@app.post("/orders")
async def create_order(
    order_data: OrderCreate,
    background_tasks: BackgroundTasks
):
    order = await order_service.create(order_data)
    
    # 백그라운드에서 실행
    background_tasks.add_task(
        send_notification,
        user_id=order.user_id,
        message="Order created successfully"
    )
    
    return order
```

## CPU 집약적 작업 처리

### 1. run_in_executor

```python
import asyncio
from concurrent.futures import ProcessPoolExecutor

executor = ProcessPoolExecutor()

async def process_large_file(file_path: str) -> dict:
    loop = asyncio.get_event_loop()
    
    # CPU 집약적 작업을 별도 프로세스에서 실행
    result = await loop.run_in_executor(
        executor,
        process_file_sync,  # 동기 함수
        file_path
    )
    
    return result

def process_file_sync(file_path: str) -> dict:
    # 무거운 CPU 작업
    import pandas as pd
    df = pd.read_csv(file_path)
    return df.describe().to_dict()
```

## 세마포어를 이용한 동시성 제어

```python
from asyncio import Semaphore

# 최대 10개의 동시 연결 제한
db_semaphore = Semaphore(10)

async def get_user_with_limit(user_id: int) -> User:
    async with db_semaphore:
        return await user_repository.get(user_id)
```

## 모범 사례

### ✅ DO

```python
# 비동기 컨텍스트 매니저 사용
async with httpx.AsyncClient() as client:
    response = await client.get(url)

# 병렬로 독립적인 작업 실행
results = await asyncio.gather(
    fetch_user(user_id),
    fetch_orders(user_id),
    fetch_notifications(user_id)
)
```

### ❌ DON'T

```python
# 동기 함수를 비동기 함수에서 호출 (블로킹)
async def get_data():
    time.sleep(5)  # 절대 하지 마세요!
    return data

# 비동기 함수를 await 없이 호출
async def process():
    fetch_data()  # 경고: coroutine was never awaited
```

## 타임아웃 처리

```python
import asyncio

async def fetch_with_timeout(url: str, timeout: float = 5.0):
    try:
        async with asyncio.timeout(timeout):
            async with httpx.AsyncClient() as client:
                response = await client.get(url)
                return response.json()
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Request timeout"
        )
```

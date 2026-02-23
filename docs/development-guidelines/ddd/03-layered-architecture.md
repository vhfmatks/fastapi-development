# 레이어 아키텍처 (Layered Architecture)

> DDD 레이어 아키텍처를 FastAPI에 적용하는 가이드

## 개요

DDD 레이어 아키텍처는 시스템을 계층으로 분리하여 각 레이어가 명확한 책임을 가지도록 합니다. 이는 의존성을 제어하고, 코드의 유지보수성과 테스트 가능성을 향상시킵니다.

## 레이어 구조

```
┌─────────────────────────────────────────┐
│   Presentation Layer (API/Web)      │  ← 요청/응답 처리
├─────────────────────────────────────────┤
│   Application Layer                  │  ← 유스케이스 조율
├─────────────────────────────────────────┤
│   Domain Layer                      │  ← 비즈니스 로직
├─────────────────────────────────────────┤
│   Infrastructure Layer               │  ← 기술 구현 (DB, 메시징 등)
└─────────────────────────────────────────┘
```

## 1. Domain Layer (도메인 레이어)

### 책임

- 비즈니스 로직과 규칙 구현
- 도메인 모델 (Entity, Value Object, Aggregate)
- 도메인 서비스
- 도메인 이벤트
- 리포지토리 인터페이스

### 디렉토리 구조

```
app/domain/
├── __init__.py
├── shared/                          # 공통 도메인 (Shared Kernel)
│   ├── __init__.py
│   ├── base/
│   │   ├── entity.py
│   │   ├── value_object.py
│   │   ├── aggregate_root.py
│   │   └── repository.py
│   ├── value_objects.py
│   ├── domain_events.py
│   └── exceptions.py
│
└── contexts/                        # Bounded Context별 도메인
    ├── user/
    │   ├── __init__.py
    │   ├── entities.py
    │   ├── value_objects.py
    │   ├── aggregates.py
    │   ├── repositories.py          # 인터페이스만 정의
    │   ├── services.py             # 도메인 서비스
    │   └── exceptions.py
    │
    └── order/
        ├── __init__.py
        ├── entities.py
        ├── value_objects.py
        ├── aggregates.py
        ├── repositories.py
        ├── services.py
        └── exceptions.py
```

### 예시 코드

```python
# app/domain/shared/base/entity.py
from abc import ABC, abstractmethod
from uuid import UUID

class Entity(ABC):
    def __init__(self, id: UUID):
        self._id = id
    
    @property
    def id(self) -> UUID:
        return self._id
    
    @abstractmethod
    def validate(self) -> None:
        pass

# app/domain/contexts/user/entities.py
from app.domain.shared.base.entity import Entity
from app.domain.contexts.user.value_objects import UserId, Email

class User(Entity):
    def __init__(self, id: UserId, email: Email, name: str):
        super().__init__(id.value)
        self.id = id
        self.email = email
        self.name = name
        self.validate()
    
    def validate(self) -> None:
        if not self.email.value:
            raise ValueError("Email is required")

# app/domain/contexts/user/repositories.py
from abc import ABC, abstractmethod
from app.domain.contexts.user.entities import User
from app.domain.contexts.user.value_objects import UserId

class UserRepository(ABC):
    @abstractmethod
    async def save(self, user: User) -> None:
        pass
    
    @abstractmethod
    async def find_by_id(self, user_id: UserId) -> User | None:
        pass
```

## 2. Application Layer (애플리케이션 레이어)

### 책임

- 유스케이스 조율 (Use Cases)
- Command 및 Query 처리
- 도메인 객체 조합 및 실행
- 트랜잭션 경계 관리
- 도메인 이벤트 발행

### 디렉토리 구조

```
app/application/
├── __init__.py
├── commands/                         # CQRS Commands
│   ├── user/
│   │   ├── __init__.py
│   │   ├── create_user.py
│   │   ├── update_user.py
│   │   └── delete_user.py
│   └── order/
│       ├── create_order.py
│       ├── confirm_order.py
│       └── cancel_order.py
│
├── queries/                          # CQRS Queries
│   ├── user/
│   │   ├── get_user.py
│   │   └── list_users.py
│   └── order/
│       ├── get_order.py
│       └── list_orders.py
│
└── handlers/                         # Command/Query Handlers
    ├── __init__.py
    ├── command_handlers.py
    └── query_handlers.py
```

### Command 예시

```python
# app/application/commands/order/create_order.py
from dataclasses import dataclass
from uuid import UUID
from typing import List
from app.domain.contexts.order.entities import OrderItem

@dataclass(frozen=True)
class CreateOrder:
    command_name: str = "CreateOrder"
    order_id: UUID
    customer_id: UUID
    items: List[OrderItem]
    shipping_address: dict
```

### Command Handler 예시

```python
# app/application/handlers/command_handlers.py
from app.application.commands.order.create_order import CreateOrder
from app.domain.contexts.order.aggregates import Order
from app.domain.contexts.order.repositories import OrderRepository
from app.domain.contexts.order.value_objects import OrderId, Address
from app.infrastructure.messaging.event_bus import EventBus
from app.domain.shared.domain_events import DomainEvent

class CreateOrderHandler:
    """주문 생성 Command Handler"""
    
    def __init__(
        self,
        order_repository: OrderRepository,
        event_bus: EventBus
    ):
        self.order_repository = order_repository
        self.event_bus = event_bus
    
    async def handle(self, command: CreateOrder) -> Order:
        # 1. 주문 객체 생성
        shipping_address = Address(**command.shipping_address)
        order = Order(
            id=OrderId(command.order_id),
            customer_id=command.customer_id,
            items=command.items,
            shipping_address=shipping_address
        )
        
        # 2. 저장 (트랜잭션 경계)
        await self.order_repository.save(order)
        
        # 3. 이벤트 발행
        for event in order.collect_events():
            await self.event_bus.publish(event)
        
        return order
```

### Query 예시

```python
# app/application/queries/user/get_user.py
from dataclasses import dataclass
from uuid import UUID

@dataclass(frozen=True)
class GetUser:
    query_name: str = "GetUser"
    user_id: UUID

# app/application/queries/order/list_orders.py
from dataclasses import dataclass
from uuid import UUID
from typing import Optional
from app.domain.contexts.order.value_objects import OrderStatus

@dataclass(frozen=True)
class ListOrders:
    query_name: str = "ListOrders"
    customer_id: Optional[UUID] = None
    status: Optional[OrderStatus] = None
    skip: int = 0
    limit: int = 100
```

### Query Handler 예시

```python
# app/application/handlers/query_handlers.py
from app.application.queries.user.get_user import GetUser
from app.application.queries.order.list_orders import ListOrders
from app.domain.contexts.user.repositories import UserRepository
from app.domain.contexts.order.repositories import OrderRepository

class GetUserHandler:
    """사용자 조회 Query Handler"""
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
    
    async def handle(self, query: GetUser) -> User | None:
        return await self.user_repository.find_by_id(query.user_id)

class ListOrdersHandler:
    """주문 목록 조회 Query Handler"""
    
    def __init__(self, order_repository: OrderRepository):
        self.order_repository = order_repository
    
    async def handle(self, query: ListOrders) -> List[Order]:
        return await self.order_repository.find_by_customer(
            customer_id=query.customer_id,
            status=query.status,
            skip=query.skip,
            limit=query.limit
        )
```

## 3. Infrastructure Layer (인프라스트럭처 레이어)

### 책임

- 데이터베이스 구현 (SQLAlchemy, Tortoise ORM)
- 외부 서비스 통합 (REST API, 메시지 큐)
- 메시징 (이벤트 버스)
- 캐싱
- 파일 시스템 접근

### 디렉토리 구조

```
app/infrastructure/
├── __init__.py
├── persistence/                      # 데이터베이스 구현
│   ├── __init__.py
│   ├── database.py                   # DB 연결 설정
│   ├── models/                      # ORM 모델 (DB 스키매)
│   └── repositories/                # 리포지토리 구현
│       ├── __init__.py
│       ├── base.py
│       ├── sql_user_repository.py
│       └── sql_order_repository.py
│
├── messaging/                        # 메시징 구현
│   ├── __init__.py
│   ├── event_bus.py
│   ├── kafka_producer.py
│   └── handlers/
│
├── external_services/                 # 외부 서비스 클라이언트
│   ├── __init__.py
│   ├── payment_gateway.py
│   ├── email_service.py
│   └── sms_service.py
│
└── cache/                          # 캐싱 구현
    ├── __init__.py
    └── redis_cache.py
```

### SQLAlchemy Repository 구현 예시

```python
# app/infrastructure/persistence/repositories/sql_user_repository.py
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.domain.contexts.user.entities import User
from app.domain.contexts.user.repositories import UserRepository
from app.domain.contexts.user.value_objects import UserId, Email
from app.infrastructure.persistence.models import UserModel

class SqlUserRepository(UserRepository):
    """SQLAlchemy를 사용한 UserRepository 구현"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, user: User) -> None:
        # 도메인 객체를 DB 모델로 변환
        db_user = self._to_db_model(user)
        self.session.add(db_user)
        await self.session.flush()
    
    async def find_by_id(self, user_id: UserId) -> Optional[User]:
        query = select(UserModel).where(UserModel.id == user_id.value)
        result = await self.session.execute(query)
        db_user = result.scalar_one_or_none()
        return self._to_domain(db_user) if db_user else None
    
    async def find_by_email(self, email: Email) -> Optional[User]:
        query = select(UserModel).where(UserModel.email == email.value)
        result = await self.session.execute(query)
        db_user = result.scalar_one_or_none()
        return self._to_domain(db_user) if db_user else None
    
    async def exists_by_email(self, email: Email) -> bool:
        query = select(UserModel.id).where(UserModel.email == email.value)
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None
    
    async def find_active_users(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        query = select(UserModel).where(UserModel.is_active == True)
        query = query.offset(skip).limit(limit)
        result = await self.session.execute(query)
        return [self._to_domain(row) for row in result.scalars().all()]
    
    async def delete(self, user_id: UserId) -> bool:
        query = select(UserModel).where(UserModel.id == user_id.value)
        result = await self.session.execute(query)
        db_user = result.scalar_one_or_none()
        if db_user:
            await self.session.delete(db_user)
            return True
        return False
    
    @staticmethod
    def _to_db_model(user: User) -> UserModel:
        """도메인 객체 → DB 모델 변환"""
        return UserModel(
            id=user.id.value,
            email=user.email.value,
            name=user.name,
            is_active=user.is_active,
            is_verified=user.is_verified
        )
    
    @staticmethod
    def _to_domain(db_user: UserModel) -> User:
        """DB 모델 → 도메인 객체 변환"""
        return User(
            id=UserId(db_user.id),
            email=Email(db_user.email),
            name=db_user.name,
            is_active=db_user.is_active,
            is_verified=db_user.is_verified
        )
```

### 이벤트 버스 구현

```python
# app/infrastructure/messaging/event_bus.py
from typing import List, Callable, Dict
from app.domain.shared.domain_events import DomainEvent

class EventBus:
    """도메인 이벤트 버스 구현"""
    
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
    
    def subscribe(
        self,
        event_type: type,
        handler: Callable[[DomainEvent], None]
    ) -> None:
        """이벤트 핸들러 등록"""
        event_name = event_type.__name__
        if event_name not in self._handlers:
            self._handlers[event_name] = []
        self._handlers[event_name].append(handler)
    
    async def publish(self, event: DomainEvent) -> None:
        """이벤트 발행 (비동기)"""
        event_name = event.__class__.__name__
        handlers = self._handlers.get(event_name, [])
        
        for handler in handlers:
            await handler(event)
    
    async def publish_batch(self, events: List[DomainEvent]) -> None:
        """여러 이벤트 발행"""
        for event in events:
            await self.publish(event)
```

## 4. Presentation Layer (프레젠테이션 레이어)

### 책임

- HTTP 요청 처리 (FastAPI 라우터)
- 인증/인가
- 요청/응답 스키마 (Pydantic)
- 에러 응답
- API 문서화

### 디렉토리 구조

```
app/presentation/
├── __init__.py
├── api/
│   ├── __init__.py
│   ├── main.py                      # FastAPI 앱 진입점
│   ├── dependencies.py               # 의존성 주입
│   ├── exceptions.py                 # 예외 핸들러
│   │
│   └── v1/                        # API 버전
│       ├── __init__.py
│       ├── router.py                 # 메인 라우터
│       ├── schemas/                  # Pydantic 스키마
│       │   ├── user.py
│       │   └── order.py
│       └── endpoints/               # API 엔드포인트
│           ├── users.py
│           └── orders.py
│
└── websockets/                      # WebSocket 엔드포인트
    └── notifications.py
```

### API 라우터 예시

```python
# app/presentation/api/v1/endpoints/orders.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from app.application.commands.order.create_order import CreateOrder
from app.application.commands.order.confirm_order import ConfirmOrder
from app.application.handlers.command_handlers import CreateOrderHandler, ConfirmOrderHandler
from app.application.queries.order.list_orders import ListOrders
from app.application.handlers.query_handlers import ListOrdersHandler
from app.presentation.api.v1.schemas.order import (
    OrderCreateRequest,
    OrderResponse,
    OrderConfirmRequest
)

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    request: OrderCreateRequest,
    handler: CreateOrderHandler = Depends()
) -> OrderResponse:
    """주문 생성"""
    command = CreateOrder(
        order_id=request.order_id,
        customer_id=request.customer_id,
        items=request.items,
        shipping_address=request.shipping_address
    )
    
    order = await handler.handle(command)
    
    return OrderResponse.from_domain(order)

@router.post("/{order_id}/confirm", response_model=OrderResponse)
async def confirm_order(
    order_id: str,
    request: OrderConfirmRequest,
    handler: ConfirmOrderHandler = Depends()
) -> OrderResponse:
    """주문 확정"""
    command = ConfirmOrder(order_id=order_id)
    
    order = await handler.handle(command)
    
    return OrderResponse.from_domain(order)

@router.get("", response_model=List[OrderResponse])
async def list_orders(
    customer_id: str | None = None,
    skip: int = 0,
    limit: int = 100,
    handler: ListOrdersHandler = Depends()
) -> List[OrderResponse]:
    """주문 목록 조회"""
    query = ListOrders(
        customer_id=UUID(customer_id) if customer_id else None,
        skip=skip,
        limit=limit
    )
    
    orders = await handler.handle(query)
    
    return [OrderResponse.from_domain(order) for order in orders]
```

### 의존성 주입

```python
# app/presentation/api/dependencies.py
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.database import get_db
from app.domain.contexts.user.repositories import UserRepository
from app.domain.contexts.order.repositories import OrderRepository
from app.infrastructure.persistence.repositories.sql_user_repository import SqlUserRepository
from app.infrastructure.persistence.repositories.sql_order_repository import SqlOrderRepository
from app.infrastructure.messaging.event_bus import EventBus
from app.application.handlers.command_handlers import (
    CreateOrderHandler,
    ConfirmOrderHandler
)
from app.application.handlers.query_handlers import (
    GetUserHandler,
    ListOrdersHandler
)

# DB 세션 의존성
async def get_db_session() -> AsyncSession:
    async with get_db() as session:
        yield session

# 리포지토리 의존성
def get_user_repository(
    session: AsyncSession = Depends(get_db_session)
) -> UserRepository:
    return SqlUserRepository(session)

def get_order_repository(
    session: AsyncSession = Depends(get_db_session)
) -> OrderRepository:
    return SqlOrderRepository(session)

# 이벤트 버스 의존성 (싱글톤)
def get_event_bus() -> EventBus:
    return EventBus()

# Command Handler 의존성
def get_create_order_handler(
    order_repo: OrderRepository = Depends(get_order_repository),
    event_bus: EventBus = Depends(get_event_bus)
) -> CreateOrderHandler:
    return CreateOrderHandler(order_repo, event_bus)

def get_confirm_order_handler(
    order_repo: OrderRepository = Depends(get_order_repository),
    event_bus: EventBus = Depends(get_event_bus)
) -> ConfirmOrderHandler:
    return ConfirmOrderHandler(order_repo, event_bus)

# Query Handler 의존성
def get_get_user_handler(
    user_repo: UserRepository = Depends(get_user_repository)
) -> GetUserHandler:
    return GetUserHandler(user_repo)

def get_list_orders_handler(
    order_repo: OrderRepository = Depends(get_order_repository)
) -> ListOrdersHandler:
    return ListOrdersHandler(order_repo)
```

## 의존성 방향

```
               ┌─────────────────┐
               │  Presentation   │
               └────────┬────────┘
                        │ depends on
                        ▼
               ┌─────────────────┐
               │  Application   │
               └────────┬────────┘
                        │ depends on
                        ▼
               ┌─────────────────┐
               │    Domain      │
               └─────────────────┘
                        ▲ depends on (interfaces only)
                        │
               ┌─────────────────┐
               │ Infrastructure │
               └─────────────────┘
```

## 모범 사례

### ✅ DO

```python
# 1. 명확한 레이어 분리
# Presentation: 요청 처리
@router.post("/orders")
async def create_order(
    request: OrderCreateRequest,
    handler: CreateOrderHandler = Depends()
):
    return await handler.handle(request.to_command())

# Application: 유스케이스 조율
class CreateOrderHandler:
    async def handle(self, command: CreateOrder) -> Order:
        # 도메인 로직 실행
        pass

# Domain: 비즈니스 로직
class Order(AggregateRoot):
    def confirm(self) -> None:
        # 도메인 규칙
        pass

# Infrastructure: 기술 구현
class SqlOrderRepository(OrderRepository):
    async def save(self, order: Order) -> None:
        # DB 저장
        pass
```

### ❌ DON'T

```python
# 1. 레이어 간 직접 접근
class OrderService:
    async def create_order(self, data):
        # Bad: DB에 직접 접근 (Domain 레이어)
        session.add(OrderModel(**data))

# 2. 비즈니스 로직을 API 레이어에
@router.post("/orders")
async def create_order(request: OrderCreateRequest, db: AsyncSession):
    # Bad: 비즈니스 로직이 API에 있음
    if request.total_amount < 0:
        raise HTTPException(400, "Invalid amount")
    # ... 더 많은 로직

# 3. 도메인에 기술 의존성
class Order(AggregateRoot):
    def __init__(self, db: AsyncSession):  # Bad
        self.db = db
```

## 요약

| 레이어 | 책임 | 의존성 |
|--------|------|---------|
| **Presentation** | 요청/응답 처리 | Application |
| **Application** | 유스케이스 조율, 트랜잭션 | Domain |
| **Domain** | 비즈니스 로직, 도메인 모델 | 없음 (Pure Python) |
| **Infrastructure** | DB, 외부 API, 메시징 | Domain (인터페이스 구현) |

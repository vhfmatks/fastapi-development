# CQRS 패턴 (Command Query Responsibility Segregation)

> FastAPI에서 CQRS 패턴을 구현하는 가이드

## 개요

CQRS (Command Query Responsibility Segregation)는 시스템의 상태 변경(Command)과 상태 조회(Query)를 분리하는 패턴입니다. 이는 성능 최적화와 확장성을 제공합니다.

## CQRS 기본 개념

```
┌──────────────┐
│   Client    │
└──────┬───────┘
       │
       ├──────────────────┐
       │                  │
       ▼                  ▼
┌────────────┐    ┌────────────┐
│  Command   │    │   Query    │
│  Handler   │    │  Handler   │
└──────┬─────┘    └──────┬─────┘
       │                  │
       ▼                  ▼
┌────────────────────────────┐
│      Domain Layer        │
└────────────────────────────┘
       │
       ▼
┌────────────────────────────┐
│   Write DB (Master)      │
│   Read DB  (Replica)     │
└────────────────────────────┘
```

## Command와 Query 정의

### Command 예시

```python
# app/application/commands/user/create_user.py
from dataclasses import dataclass
from uuid import UUID
from app.domain.contexts.user.value_objects import Email, FullName

@dataclass(frozen=True)
class CreateUser:
    command_name: str = "CreateUser"
    user_id: UUID
    email: Email
    full_name: FullName
    password: str

@dataclass(frozen=True)
class UpdateUser:
    command_name: str = "UpdateUser"
    user_id: UUID
    email: Email | None = None
    full_name: FullName | None = None

@dataclass(frozen=True)
class DeleteUser:
    command_name: str = "DeleteUser"
    user_id: UUID

# app/application/commands/order/create_order.py
@dataclass(frozen=True)
class CreateOrder:
    command_name: str = "CreateOrder"
    order_id: UUID
    customer_id: UUID
    items: list[OrderItem]
    shipping_address: dict

@dataclass(frozen=True)
class ConfirmOrder:
    command_name: str = "ConfirmOrder"
    order_id: UUID

@dataclass(frozen=True)
class CancelOrder:
    command_name: str = "CancelOrder"
    order_id: UUID
    reason: str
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

@dataclass(frozen=True)
class ListUsers:
    query_name: str = "ListUsers"
    email: str | None = None
    is_active: bool | None = None
    skip: int = 0
    limit: int = 100

@dataclass(frozen=True)
class GetUserByEmail:
    query_name: str = "GetUserByEmail"
    email: str

# app/application/queries/order/get_order.py
@dataclass(frozen=True)
class GetOrder:
    query_name: str = "GetOrder"
    order_id: UUID

@dataclass(frozen=True)
class ListOrders:
    query_name: str = "ListOrders"
    customer_id: UUID | None = None
    status: str | None = None
    from_date: datetime | None = None
    to_date: datetime | None = None
    skip: int = 0
    limit: int = 100

@dataclass(frozen=True)
class GetOrderStatistics:
    query_name: str = "GetOrderStatistics"
    customer_id: UUID | None = None
    from_date: datetime | None = None
    to_date: datetime | None = None
```

## Command Handler 구현

```python
# app/application/handlers/command_handlers.py
from typing import Callable, Dict

class CommandHandler(ABC):
    """Command Handler의 기본 인터페이스"""
    
    @abstractmethod
    async def handle(self, command: Any) -> Any:
        pass

class CreateUserHandler(CommandHandler):
    """사용자 생성 Command Handler"""
    
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        event_bus: EventBus
    ):
        self.user_repository = user_repository
        self.password_hasher = password_hasher
        self.event_bus = event_bus
    
    async def handle(self, command: CreateUser) -> User:
        # 1. 비즈니스 규칙 검증
        if await self.user_repository.exists_by_email(command.email):
            raise UserAlreadyExistsError(
                f"User with email {command.email.value} already exists"
            )
        
        if not UserService.validate_password_strength(command.password):
            raise WeakPasswordError("Password does not meet security requirements")
        
        # 2. 도메인 객체 생성
        hashed_password = self.password_hasher.hash(command.password)
        user = User(
            id=command.user_id,
            email=command.email,
            full_name=command.full_name,
            hashed_password=hashed_password
        )
        
        # 3. 저장 (트랜잭션 경계)
        await self.user_repository.save(user)
        
        # 4. 이벤트 발행
        for event in user.collect_events():
            await self.event_bus.publish(event)
        
        return user

class CreateOrderHandler(CommandHandler):
    """주문 생성 Command Handler"""
    
    def __init__(
        self,
        order_repository: OrderRepository,
        product_repository: ProductRepository,
        event_bus: EventBus
    ):
        self.order_repository = order_repository
        self.product_repository = product_repository
        self.event_bus = event_bus
    
    async def handle(self, command: CreateOrder) -> Order:
        # 1. 상품 존재 확인
        for item in command.items:
            product = await self.product_repository.find_by_id(item.product_id)
            if not product:
                raise ProductNotFoundError(item.product_id)
        
        # 2. 도메인 객체 생성
        shipping_address = Address(**command.shipping_address)
        order = Order(
            id=OrderId(command.order_id),
            customer_id=command.customer_id,
            items=command.items,
            shipping_address=shipping_address
        )
        
        # 3. 저장
        await self.order_repository.save(order)
        
        # 4. 이벤트 발행
        for event in order.collect_events():
            await self.event_bus.publish(event)
        
        return order

class ConfirmOrderHandler(CommandHandler):
    """주문 확정 Command Handler"""
    
    def __init__(
        self,
        order_repository: OrderRepository,
        payment_service: PaymentGateway,
        event_bus: EventBus
    ):
        self.order_repository = order_repository
        self.payment_service = payment_service
        self.event_bus = event_bus
    
    async def handle(self, command: ConfirmOrder) -> Order:
        # 1. 주문 조회
        order = await self.order_repository.find_by_id(OrderId(command.order_id))
        if not order:
            raise OrderNotFoundError(command.order_id)
        
        # 2. 도메인 로직 실행
        order.confirm()
        
        # 3. 결제 처리
        await self.payment_service.charge(
            order_id=order.id.value,
            amount=order.calculate_total()
        )
        
        # 4. 저장
        await self.order_repository.save(order)
        
        # 5. 이벤트 발행
        for event in order.collect_events():
            await self.event_bus.publish(event)
        
        return order
```

## Query Handler 구현

```python
# app/application/handlers/query_handlers.py
from typing import Callable, Dict

class QueryHandler(ABC):
    """Query Handler의 기본 인터페이스"""
    
    @abstractmethod
    async def handle(self, query: Any) -> Any:
        pass

class GetUserHandler(QueryHandler):
    """사용자 조회 Query Handler"""
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
    
    async def handle(self, query: GetUser) -> UserResponse:
        user = await self.user_repository.find_by_id(UserId(query.user_id))
        
        if not user:
            raise UserNotFoundError(query.user_id)
        
        return UserResponse.from_domain(user)

class ListUsersHandler(QueryHandler):
    """사용자 목록 조회 Query Handler"""
    
    def __init__(self, user_query_repository: UserQueryRepository):
        self.user_query_repository = user_query_repository
    
    async def handle(self, query: ListUsers) -> List[UserResponse]:
        users = await self.user_query_repository.search(
            email=query.email,
            is_active=query.is_active,
            skip=query.skip,
            limit=query.limit
        )
        
        return [UserResponse.from_domain(user) for user in users]

class GetOrderHandler(QueryHandler):
    """주문 조회 Query Handler"""
    
    def __init__(self, order_query_repository: OrderQueryRepository):
        self.order_query_repository = order_query_repository
    
    async def handle(self, query: GetOrder) -> OrderResponse:
        order = await self.order_query_repository.find_by_id(query.order_id)
        
        if not order:
            raise OrderNotFoundError(query.order_id)
        
        return OrderResponse.from_domain(order)

class ListOrdersHandler(QueryHandler):
    """주문 목록 조회 Query Handler"""
    
    def __init__(self, order_query_repository: OrderQueryRepository):
        self.order_query_repository = order_query_repository
    
    async def handle(self, query: ListOrders) -> List[OrderResponse]:
        orders = await self.order_query_repository.search(
            customer_id=query.customer_id,
            status=query.status,
            from_date=query.from_date,
            to_date=query.to_date,
            skip=query.skip,
            limit=query.limit
        )
        
        return [OrderResponse.from_domain(order) for order in orders]

class GetOrderStatisticsHandler(QueryHandler):
    """주문 통계 조회 Query Handler"""
    
    def __init__(self, order_query_repository: OrderQueryRepository):
        self.order_query_repository = order_query_repository
    
    async def handle(self, query: GetOrderStatistics) -> OrderStatisticsResponse:
        stats = await self.order_query_repository.get_statistics(
            customer_id=query.customer_id,
            from_date=query.from_date,
            to_date=query.to_date
        )
        
        return OrderStatisticsResponse(
            total_orders=stats['total_orders'],
            total_amount=stats['total_amount'],
            average_order_value=stats['average_order_value'],
            orders_by_status=stats['orders_by_status']
        )
```

## Query Repository (Read Model 전용)

```python
# app/infrastructure/persistence/repositories/sql_user_query_repository.py
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.models import UserModel
from app.domain.contexts.user.entities import User

class UserQueryRepository:
    """사용자 조회 전용 리포지토리 (Read Model)"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def find_by_id(self, user_id: UUID) -> User | None:
        """ID로 사용자 조회"""
        query = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(query)
        db_user = result.scalar_one_or_none()
        return self._to_domain(db_user) if db_user else None
    
    async def search(
        self,
        email: str | None = None,
        is_active: bool | None = None,
        skip: int = 0,
        limit: int = 100
    ) -> list[User]:
        """조건 검색"""
        query = select(UserModel)
        
        conditions = []
        if email:
            conditions.append(UserModel.email.ilike(f"%{email}%"))
        if is_active is not None:
            conditions.append(UserModel.is_active == is_active)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return [self._to_domain(row) for row in result.scalars().all()]
    
    async def count(self) -> int:
        """전체 사용자 수"""
        query = select(func.count(UserModel.id))
        result = await self.session.execute(query)
        return result.scalar()
    
    @staticmethod
    def _to_domain(db_user: UserModel) -> User:
        """DB 모델 → 도메인 객체 변환"""
        return User(
            id=UserId(db_user.id),
            email=Email(db_user.email),
            full_name=FullName(db_user.name),
            is_active=db_user.is_active,
            is_verified=db_user.is_verified
        )

# app/infrastructure/persistence/repositories/sql_order_query_repository.py
from sqlalchemy import select, func, and_
from datetime import datetime
from decimal import Decimal

class OrderQueryRepository:
    """주문 조회 전용 리포지토리"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def find_by_id(self, order_id: UUID) -> Order | None:
        """ID로 주문 조회 (Eager Loading)"""
        from sqlalchemy.orm import selectinload
        
        query = select(OrderModel).options(
            selectinload(OrderModel.items)
        ).where(OrderModel.id == order_id)
        
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def search(
        self,
        customer_id: UUID | None = None,
        status: str | None = None,
        from_date: datetime | None = None,
        to_date: datetime | None = None,
        skip: int = 0,
        limit: int = 100
    ) -> list[Order]:
        """다중 조건 검색"""
        query = select(OrderModel)
        
        conditions = []
        if customer_id:
            conditions.append(OrderModel.customer_id == customer_id)
        if status:
            conditions.append(OrderModel.status == status)
        if from_date:
            conditions.append(OrderModel.created_at >= from_date)
        if to_date:
            conditions.append(OrderModel.created_at <= to_date)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def get_statistics(
        self,
        customer_id: UUID | None = None,
        from_date: datetime | None = None,
        to_date: datetime | None = None
    ) -> dict:
        """주문 통계 계산"""
        query = select(
            func.count(OrderModel.id).label('total_orders'),
            func.sum(OrderModel.total_amount).label('total_amount'),
            func.avg(OrderModel.total_amount).label('average_order_value'),
            OrderModel.status
        ).group_by(OrderModel.status)
        
        if customer_id:
            query = query.where(OrderModel.customer_id == customer_id)
        if from_date:
            query = query.where(OrderModel.created_at >= from_date)
        if to_date:
            query = query.where(OrderModel.created_at <= to_date)
        
        result = await self.session.execute(query)
        rows = result.all()
        
        total_orders = sum(row.total_orders for row in rows)
        total_amount = sum(row.total_amount or 0 for row in rows)
        average_order_value = total_amount / total_orders if total_orders > 0 else 0
        
        orders_by_status = {
            row.status: row.total_orders
            for row in rows
        }
        
        return {
            'total_orders': total_orders,
            'total_amount': total_amount,
            'average_order_value': average_order_value,
            'orders_by_status': orders_by_status
        }
```

## FastAPI 라우터 (CQRS 적용)

```python
# app/presentation/api/v1/endpoints/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from app.application.commands.user import CreateUser, UpdateUser, DeleteUser
from app.application.queries.user import GetUser, ListUsers
from app.application.handlers.command_handlers import (
    CreateUserHandler,
    UpdateUserHandler,
    DeleteUserHandler
)
from app.application.handlers.query_handlers import (
    GetUserHandler,
    ListUsersHandler
)
from app.presentation.api.v1.schemas.user import (
    UserCreateRequest,
    UserUpdateRequest,
    UserResponse,
    UserListResponse
)

router = APIRouter(prefix="/users", tags=["users"])

# Command: 사용자 생성
@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: UserCreateRequest,
    handler: CreateUserHandler = Depends()
) -> UserResponse:
    """사용자 생성 (Command)"""
    command = CreateUser(
        user_id=UUID(),
        email=Email(request.email),
        full_name=FullName(request.full_name),
        password=request.password
    )
    
    user = await handler.handle(command)
    
    return UserResponse.from_domain(user)

# Command: 사용자 수정
@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    request: UserUpdateRequest,
    handler: UpdateUserHandler = Depends()
) -> UserResponse:
    """사용자 수정 (Command)"""
    command = UpdateUser(
        user_id=UUID(user_id),
        email=Email(request.email) if request.email else None,
        full_name=FullName(request.full_name) if request.full_name else None
    )
    
    user = await handler.handle(command)
    
    return UserResponse.from_domain(user)

# Command: 사용자 삭제
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    handler: DeleteUserHandler = Depends()
) -> None:
    """사용자 삭제 (Command)"""
    command = DeleteUser(user_id=UUID(user_id))
    await handler.handle(command)

# Query: 사용자 조회
@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    handler: GetUserHandler = Depends()
) -> UserResponse:
    """사용자 조회 (Query)"""
    query = GetUser(user_id=UUID(user_id))
    
    return await handler.handle(query)

# Query: 사용자 목록
@router.get("", response_model=UserListResponse)
async def list_users(
    email: str | None = None,
    is_active: bool | None = None,
    skip: int = 0,
    limit: int = 100,
    handler: ListUsersHandler = Depends()
) -> UserListResponse:
    """사용자 목록 조회 (Query)"""
    query = ListUsers(
        email=email,
        is_active=is_active,
        skip=skip,
        limit=limit
    )
    
    return await handler.handle(query)
```

## 의존성 주입 설정

```python
# app/presentation/api/dependencies.py
from typing import Callable

# Command Handler 팩토리
def get_create_user_handler(
    user_repo: UserRepository = Depends(get_user_repository),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
    event_bus: EventBus = Depends(get_event_bus)
) -> CreateUserHandler:
    return CreateUserHandler(user_repo, password_hasher, event_bus)

def get_update_user_handler(
    user_repo: UserRepository = Depends(get_user_repository),
    event_bus: EventBus = Depends(get_event_bus)
) -> UpdateUserHandler:
    return UpdateUserHandler(user_repo, event_bus)

# Query Handler 팩토리
def get_get_user_handler(
    user_query_repo: UserQueryRepository = Depends(get_user_query_repository)
) -> GetUserHandler:
    return GetUserHandler(user_query_repo)

def get_list_users_handler(
    user_query_repo: UserQueryRepository = Depends(get_user_query_repository)
) -> ListUsersHandler:
    return ListUsersHandler(user_query_repo)
```

## 요약

| 개념 | Command | Query |
|--------|----------|--------|
| **목적** | 상태 변경 | 상태 조회 |
| **Handler** | CommandHandler | QueryHandler |
| **Repository** | Write (Master) | Read (Replica) |
| **데이터** | 단일 객체 | 컬렉션/통계 |
| **트랜잭션** | 필요 | 불필요 |
| **Caching** | 캐시 무효화 | 캐시 우선 |

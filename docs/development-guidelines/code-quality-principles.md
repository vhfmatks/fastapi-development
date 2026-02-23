# 코드 품질 원칙 (3E: Reusability, Readability, Extensibility)

> 재사용성, 가독성, 확장성을 위한 Python/FastAPI 개발 패턴 가이드

## 목차

1. [개요](#개요)
2. [Reusability (재사용성)](#1-reusability-재사용성)
3. [Readability (가독성)](#2-readability-가독성)
4. [Extensibility (확장성)](#3-extensibility-확장성)
5. [Python 특화 패턴](#4-python-특화-패턴)
6. [FastAPI 적용 예시](#5-fastapi-적용-예시)

---

## 개요

### 3E 원칙

| 원칙 | 정의 | 목표 |
|------|------|------|
| **Reusability** | 코드를 다른 컨텍스트에서 재사용 가능 | 중복 제거, DRY 원칙 |
| **Readability** | 코드의 의도를 명확하게 전달 | 유지보수성 향상 |
| **Extensibility** | 기존 코드 수정 없이 기능 확장 | OCP 준수 |

---

## 1. Reusability (재사용성)

### 1.1 Composition over Inheritance (상속보다 조합)

#### ❌ Before: 상속 사용

```python
# BAD: 깊은 상속 계층
class BaseRepository:
    def get(self, id: int): ...
    def save(self, entity): ...

class UserRepository(BaseRepository):
    def find_by_email(self, email: str): ...

class AdminUserRepository(UserRepository):
    def find_by_role(self, role: str): ...

class SuperAdminRepository(AdminUserRepository):
    # 상속이 깊어질수록 복잡도 증가
    pass
```

#### ✅ After: 조합 사용

```python
# GOOD: 믹스인과 조합
class Readable(Protocol):
    async def get(self, id: int) -> T | None: ...
    async def list(self, skip: int, limit: int) -> list[T]: ...

class Writable(Protocol):
    async def save(self, entity: T) -> T: ...
    async def delete(self, id: int) -> bool: ...

class SoftDeletable(Protocol):
    async def soft_delete(self, id: int) -> bool: ...

class UserRepository:
    """조합을 통한 유연한 기능 구성"""
    
    def __init__(
        self,
        reader: Readable[User],
        writer: Writable[User],
        soft_deleter: SoftDeletable | None = None
    ):
        self.reader = reader
        self.writer = writer
        self.soft_deleter = soft_deleter
    
    async def get(self, id: int) -> User | None:
        return await self.reader.get(id)
    
    async def save(self, user: User) -> User:
        return await self.writer.save(user)
    
    async def soft_delete(self, id: int) -> bool:
        if not self.soft_deleter:
            raise NotImplementedError("Soft delete not configured")
        return await self.soft_deleter.soft_delete(id)
```

### 1.2 Generic Repository Pattern

```python
# 재사용 가능한 제네릭 리포지토리
from typing import TypeVar, Generic, Protocol, Any

T = TypeVar("T")
ID = TypeVar("ID")

class Repository(Protocol[T, ID]):
    """제네릭 리포지토리 인터페이스"""
    
    async def find_by_id(self, id: ID) -> T | None: ...
    async def find_all(self, skip: int = 0, limit: int = 100) -> list[T]: ...
    async def save(self, entity: T) -> T: ...
    async def delete(self, id: ID) -> bool: ...

class SQLAlchemyRepository(Generic[T, ID]):
    """SQLAlchemy 기반 제네릭 구현"""
    
    def __init__(self, session: AsyncSession, model_class: type, id_type: type = int):
        self.session = session
        self.model_class = model_class
        self.id_type = id_type
    
    async def find_by_id(self, id: ID) -> T | None:
        stmt = select(self.model_class).where(self.model_class.id == id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def find_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        stmt = select(self.model_class).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def save(self, entity: T) -> T:
        self.session.add(entity)
        await self.session.commit()
        await self.session.refresh(entity)
        return entity
    
    async def delete(self, id: ID) -> bool:
        stmt = delete(self.model_class).where(self.model_class.id == id)
        result = await self.session.execute(stmt)
        await self.session.commit()
        return result.rowcount > 0

# 사용 예시
user_repo = SQLAlchemyRepository[User, int](session, UserModel)
order_repo = SQLAlchemyRepository[Order, UUID](session, OrderModel, UUID)
```

### 1.3 Decorator Pattern for Cross-Cutting Concerns

```python
from functools import wraps
from typing import TypeVar, Callable, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")

# 재사용 가능한 데코레이터들

def retry(max_attempts: int = 3, delay: float = 1.0):
    """재시도 데코레이터"""
    def decorator(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_exception = None
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(delay * (attempt + 1))
            raise last_exception
        return wrapper
    return decorator


def cache_result(ttl: int = 300):
    """결과 캐싱 데코레이터"""
    cache: dict[str, tuple[Any, float]] = {}
    
    def decorator(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            key = f"{func.__name__}:{args}:{kwargs}"
            now = time.time()
            
            if key in cache:
                value, timestamp = cache[key]
                if now - timestamp < ttl:
                    return value
            
            result = await func(*args, **kwargs)
            cache[key] = (result, now)
            return result
        
        return wrapper
    return decorator


def measure_time(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
    """실행 시간 측정 데코레이터"""
    @wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return await func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            logger.info(f"{func.__name__} took {elapsed:.4f}s")
    return wrapper


# 조합하여 사용
@retry(max_attempts=3)
@cache_result(ttl=60)
@measure_time
async def fetch_user(user_id: int) -> User:
    return await external_api.get_user(user_id)
```

### 1.4 Plugin Architecture

```python
# 플러그인 아키텍처
from typing import Protocol, Type

class PaymentPlugin(Protocol):
    """결제 플러그인 인터페이스"""
    
    name: str
    
    async def process(self, amount: float, **kwargs) -> PaymentResult: ...
    async def refund(self, transaction_id: str) -> bool: ...


class PluginRegistry:
    """플러그인 레지스트리"""
    
    _plugins: dict[str, PaymentPlugin] = {}
    
    @classmethod
    def register(cls, plugin: PaymentPlugin) -> None:
        cls._plugins[plugin.name] = plugin
    
    @classmethod
    def get(cls, name: str) -> PaymentPlugin:
        if name not in cls._plugins:
            raise ValueError(f"Unknown plugin: {name}")
        return cls._plugins[name]
    
    @classmethod
    def list_all(cls) -> list[str]:
        return list(cls._plugins.keys())


# 플러그인 구현
class TossPaymentPlugin:
    name = "toss"
    
    async def process(self, amount: float, **kwargs) -> PaymentResult:
        # 토스 결제 구현
        pass
    
    async def refund(self, transaction_id: str) -> bool:
        # 토스 환불 구현
        pass


class KakaoPayPlugin:
    name = "kakao"
    
    async def process(self, amount: float, **kwargs) -> PaymentResult:
        # 카카오페이 구현
        pass
    
    async def refund(self, transaction_id: str) -> bool:
        # 카카오페이 환불 구현
        pass


# 등록
PluginRegistry.register(TossPaymentPlugin())
PluginRegistry.register(KakaoPayPlugin())

# 사용
payment = PluginRegistry.get("toss")
result = await payment.process(10000)
```

---

## 2. Readability (가독성)

### 2.1 Self-Documenting Code

#### ❌ Before: 불명확한 코드

```python
def process(d, t):
    if t == 1:
        return d * 0.1
    elif t == 2:
        return d * 0.15
    return 0
```

#### ✅ After: 자가 문서화 코드

```python
from enum import Enum

class DiscountType(str, Enum):
    REGULAR = "regular"
    PREMIUM = "premium"
    VIP = "vip"

def calculate_discount(
    order_amount: Money,
    discount_type: DiscountType
) -> Money:
    """
    주문 금액에 대한 할인 금액 계산
    
    Args:
        order_amount: 원래 주문 금액
        discount_type: 할인 유형
    
    Returns:
        할인된 금액
    """
    discount_rates = {
        DiscountType.REGULAR: Decimal("0.10"),
        DiscountType.PREMIUM: Decimal("0.15"),
        DiscountType.VIP: Decimal("0.20"),
    }
    
    rate = discount_rates.get(discount_type, Decimal("0"))
    return order_amount * rate
```

### 2.2 Docstring Conventions

```python
# Google 스타일 (권장)
def create_order(
    customer_id: UUID,
    items: list[OrderItem],
    shipping_address: Address | None = None
) -> Order:
    """주문을 생성합니다.
    
    고객의 주문을 생성하고 초기 상태를 PENDING으로 설정합니다.
    재고 확인 후 주문이 확정됩니다.
    
    Args:
        customer_id: 주문할 고객의 UUID
        items: 주문할 상품 목록. 최소 1개 이상이어야 함
        shipping_address: 배송지 주소. None인 경우 고객 기본 주소 사용
    
    Returns:
        생성된 Order 엔터티
    
    Raises:
        ValueError: items가 비어있을 때
        InsufficientStockError: 재고가 부족할 때
        CustomerNotFoundError: 고객을 찾을 수 없을 때
    
    Example:
        >>> order = await create_order(
        ...     customer_id=UUID("..."),
        ...     items=[OrderItem(product_id=UUID("..."), quantity=2)]
        ... )
    """
    pass


# NumPy 스타일
def calculate_total(items: list[OrderItem]) -> Money:
    """
    주문 항목들의 총 금액을 계산합니다.
    
    Parameters
    ----------
    items : list[OrderItem]
        계산할 주문 항목들
    
    Returns
    -------
    Money
        모든 항목의 총 금액
    
    See Also
    --------
    calculate_discount : 할인 금액 계산
    apply_coupon : 쿠폰 적용
    """
    pass
```

### 2.3 Type Hints for Clarity

```python
from typing import TypedDict, NotRequired

# TypedDict로 명확한 구조 정의
class UserResponse(TypedDict):
    id: str
    email: str
    name: str
    is_active: bool
    created_at: str

# 선택적 필드가 있는 경우
class CreateOrderRequest(TypedDict):
    customer_id: str
    items: list[dict[str, Any]]
    coupon_code: NotRequired[str]
    gift_message: NotRequired[str]

# Union 타입 대신 명시적 타입
from typing import Literal

def process_payment(
    amount: float,
    currency: Literal["KRW", "USD", "EUR"],
    method: Literal["card", "bank", "point"]
) -> PaymentResult:
    pass

# Callable 타입 명시
from typing import Callable, Awaitable

EventHandler = Callable[[DomainEvent], Awaitable[None]]

class EventBus:
    def subscribe(self, event_type: type[DomainEvent], handler: EventHandler) -> None:
        pass
```

### 2.4 Code Organization Principles

```python
# 파일 상단 구조
"""
사용자 관련 비즈니스 로직을 처리하는 서비스 모듈

이 모듈은 사용자 생성, 조회, 수정, 삭제 기능을 제공합니다.
"""

# 1. 표준 라이브러리
from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime

# 2. 서드파티 라이브러리
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# 3. 로컬 모듈 (절대 경로)
from app.domain.entities.user import User
from app.domain.value_objects.email import Email
from app.domain.repositories.user_repository import UserRepository

# 4. 타입 체킹용 import
if TYPE_CHECKING:
    from app.application.dto.user_dto import UserCreateDTO

# 상수
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 30

# 클래스/함수 정의
```

---

## 3. Extensibility (확장성)

### 3.1 Strategy Pattern

```python
from typing import Protocol

# 전략 인터페이스
class PricingStrategy(Protocol):
    """가격 계산 전략"""
    
    def calculate(self, base_price: Money, quantity: int) -> Money:
        ...

# 구체적인 전략들
class RegularPricing:
    """일반 가격 계산"""
    
    def calculate(self, base_price: Money, quantity: int) -> Money:
        return base_price * quantity


class BulkDiscountPricing:
    """대량 구매 할인"""
    
    def __init__(self, discount_threshold: int = 10, discount_rate: float = 0.1):
        self.discount_threshold = discount_threshold
        self.discount_rate = discount_rate
    
    def calculate(self, base_price: Money, quantity: int) -> Money:
        total = base_price * quantity
        if quantity >= self.discount_threshold:
            total = total * (1 - self.discount_rate)
        return total


class TieredPricing:
    """계층형 가격"""
    
    def __init__(self, tiers: list[tuple[int, float]]):
        """
        Args:
            tiers: [(최소 수량, 단가 비율), ...]
                   예: [(1, 1.0), (10, 0.9), (50, 0.8)]
        """
        self.tiers = sorted(tiers, key=lambda x: x[0], reverse=True)
    
    def calculate(self, base_price: Money, quantity: int) -> Money:
        for min_qty, rate in self.tiers:
            if quantity >= min_qty:
                return base_price * rate * quantity
        return base_price * quantity


# 컨텍스트
class OrderCalculator:
    """주문 계산기 - 전략 선택 가능"""
    
    def __init__(self, pricing_strategy: PricingStrategy):
        self.pricing_strategy = pricing_strategy
    
    def calculate_total(
        self,
        base_price: Money,
        quantity: int
    ) -> Money:
        return self.pricing_strategy.calculate(base_price, quantity)


# 사용
regular_order = OrderCalculator(RegularPricing())
bulk_order = OrderCalculator(BulkDiscountPricing())
tiered_order = OrderCalculator(TieredPricing([(1, 1.0), (10, 0.9), (50, 0.8)]))
```

### 3.2 Factory Pattern

```python
from abc import ABC, abstractmethod
from typing import Type

# 팩토리 패턴
class NotificationFactory:
    """알림 팩토리"""
    
    _handlers: dict[str, Type[NotificationHandler]] = {}
    
    @classmethod
    def register(cls, notification_type: str, handler: Type[NotificationHandler]) -> None:
        cls._handlers[notification_type] = handler
    
    @classmethod
    def create(cls, notification_type: str, **kwargs) -> NotificationHandler:
        handler_class = cls._handlers.get(notification_type)
        if not handler_class:
            raise ValueError(f"Unknown notification type: {notification_type}")
        return handler_class(**kwargs)


# 핸들러 등록
NotificationFactory.register("email", EmailNotificationHandler)
NotificationFactory.register("sms", SMSNotificationHandler)
NotificationFactory.register("push", PushNotificationHandler)

# 사용
handler = NotificationFactory.create("email", smtp_host="smtp.example.com")
await handler.send(user, message)
```

### 3.3 Registry Pattern

```python
class FeatureRegistry:
    """기능 레지스트리"""
    
    _features: dict[str, Callable] = {}
    _enabled: set[str] = set()
    
    @classmethod
    def register(cls, name: str, func: Callable) -> None:
        """기능 등록"""
        cls._features[name] = func
    
    @classmethod
    def enable(cls, name: str) -> None:
        """기능 활성화"""
        if name in cls._features:
            cls._enabled.add(name)
    
    @classmethod
    def disable(cls, name: str) -> None:
        """기능 비활성화"""
        cls._enabled.discard(name)
    
    @classmethod
    def is_enabled(cls, name: str) -> bool:
        """기능 활성화 여부 확인"""
        return name in cls._enabled
    
    @classmethod
    async def execute(cls, name: str, *args, **kwargs) -> Any:
        """기능 실행"""
        if not cls.is_enabled(name):
            raise FeatureDisabledError(f"Feature '{name}' is not enabled")
        
        func = cls._features.get(name)
        if not func:
            raise FeatureNotFoundError(f"Feature '{name}' not found")
        
        return await func(*args, **kwargs)


# 데코레이터로 쉽게 등록
def feature(name: str):
    def decorator(func: Callable) -> Callable:
        FeatureRegistry.register(name, func)
        return func
    return decorator


@feature("dark_mode")
async def toggle_dark_mode(user_id: int) -> bool:
    # 다크 모드 토글 로직
    pass

# 설정에서 활성화
FeatureRegistry.enable("dark_mode")
```

### 3.4 Configuration-Driven Behavior

```python
from pydantic import BaseModel
from typing import Literal

# 설정 모델
class FeatureConfig(BaseModel):
    name: str
    enabled: bool = False
    rollout_percentage: float = 100
    target_users: list[str] = []

class AppConfig(BaseModel):
    features: list[FeatureConfig]
    pricing_strategy: Literal["regular", "bulk", "tiered"]
    notification_channels: list[Literal["email", "sms", "push"]]

# 설정 기반 동적 동작
class DynamicPricingService:
    """설정 기반 가격 서비스"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self._strategy = self._create_strategy()
    
    def _create_strategy(self) -> PricingStrategy:
        strategies = {
            "regular": RegularPricing(),
            "bulk": BulkDiscountPricing(),
            "tiered": TieredPricing([(1, 1.0), (10, 0.9), (50, 0.8)])
        }
        return strategies[self.config.pricing_strategy]
    
    async def calculate(self, base_price: Money, quantity: int) -> Money:
        return self._strategy.calculate(base_price, quantity)
```

---

## 4. Python 특화 패턴

### 4.1 Context Managers

```python
from contextlib import asynccontextmanager

# 컨텍스트 매니저
@asynccontextmanager
async def database_transaction(session: AsyncSession):
    """데이터베이스 트랜잭션 컨텍스트"""
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()

# 사용
async with database_transaction(session) as tx:
    user = await tx.execute(select(User).where(User.id == user_id))
    user.name = "New Name"
    # 자동 커밋 또는 롤백
```

### 4.2 Descriptors

```python
# 디스크립터를 활용한 속성 검증
class ValidatedAttribute:
    """검증된 속성 디스크립터"""
    
    def __init__(self, validator: Callable[[Any], bool], error_message: str = ""):
        self.validator = validator
        self.error_message = error_message
    
    def __set_name__(self, owner: type, name: str) -> None:
        self.name = f"_{name}"
    
    def __get__(self, obj: Any, owner: type | None = None) -> Any:
        if obj is None:
            return self
        return getattr(obj, self.name, None)
    
    def __set__(self, obj: Any, value: Any) -> None:
        if not self.validator(value):
            raise ValueError(self.error_message)
        setattr(obj, self.name, value)


class User:
    email = ValidatedAttribute(
        validator=lambda x: x and "@" in x,
        error_message="Invalid email format"
    )
    
    age = ValidatedAttribute(
        validator=lambda x: x is None or 0 <= x <= 150,
        error_message="Age must be between 0 and 150"
    )
```

### 4.3 Metaclasses (신중하게 사용)

```python
# 메타클래스를 활용한 싱글톤
class Singleton(type):
    _instances: dict[type, Any] = {}
    
    def __call__(cls, *args, **kwargs) -> Any:
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class DatabaseConnection(metaclass=Singleton):
    """싱글톤 데이터베이스 연결"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self._connection = None
    
    async def connect(self) -> None:
        # 연결 로직
        pass
```

---

## 5. FastAPI 적용 예시

### 종합 예시: 재사용 가능한 CRUD 서비스

```python
from typing import Generic, TypeVar, Protocol
from fastapi import APIRouter, Depends

T = TypeVar("T")
CreateDTO = TypeVar("CreateDTO")
UpdateDTO = TypeVar("UpdateDTO")
ResponseDTO = TypeVar("ResponseDTO")

class CRUDService(Protocol[T, CreateDTO, UpdateDTO]):
    async def create(self, dto: CreateDTO) -> T: ...
    async def get(self, id: int) -> T | None: ...
    async def list(self, skip: int, limit: int) -> list[T]: ...
    async def update(self, id: int, dto: UpdateDTO) -> T | None: ...
    async def delete(self, id: int) -> bool: ...


def create_crud_router(
    service: CRUDService[T, CreateDTO, UpdateDTO],
    response_model: type[ResponseDTO],
    create_dto: type[CreateDTO],
    update_dto: type[UpdateDTO],
    prefix: str,
    tags: list[str]
) -> APIRouter:
    """재사용 가능한 CRUD 라우터 생성기"""
    
    router = APIRouter(prefix=prefix, tags=tags)
    
    @router.post("/", response_model=response_model, status_code=201)
    async def create(request: create_dto):
        return await service.create(request)
    
    @router.get("/{id}", response_model=response_model)
    async def get(id: int):
        entity = await service.get(id)
        if not entity:
            raise HTTPException(404, "Not found")
        return entity
    
    @router.get("/", response_model=list[response_model])
    async def list_all(skip: int = 0, limit: int = 100):
        return await service.list(skip, limit)
    
    @router.put("/{id}", response_model=response_model)
    async def update(id: int, request: update_dto):
        entity = await service.update(id, request)
        if not entity:
            raise HTTPException(404, "Not found")
        return entity
    
    @router.delete("/{id}", status_code=204)
    async def delete(id: int):
        if not await service.delete(id):
            raise HTTPException(404, "Not found")
    
    return router


# 사용
user_router = create_crud_router(
    service=user_service,
    response_model=UserResponse,
    create_dto=UserCreate,
    update_dto=UserUpdate,
    prefix="/users",
    tags=["users"]
)

product_router = create_crud_router(
    service=product_service,
    response_model=ProductResponse,
    create_dto=ProductCreate,
    update_dto=ProductUpdate,
    prefix="/products",
    tags=["products"]
)
```

---

## 요약 체크리스트

### Reusability

- [ ] 상속 대신 조합 사용
- [ ] 제네릭 타입으로 재사용성 확보
- [ ] 데코레이터로 횡단 관심사 분리
- [ ] 플러그인 아키텍처로 확장성 확보

### Readability

- [ ] 명확한 네이밍 (의도 전달)
- [ ] 일관된 docstring 스타일
- [ ] 타입 힌트 적극 활용
- [ ] 파일/함수 구조화

### Extensibility

- [ ] 전략 패턴으로 알고리즘 교체 가능
- [ ] 팩토리 패턴으로 객체 생성 유연화
- [ ] 레지스트리 패턴으로 기능 발견
- [ ] 설정 기반 동적 동작

---

## 버전 정보

| 항목 | 값 |
|------|-----|
| 생성일 | 2026-02-23 |
| 버전 | 1.0.0 |
| 기반 | Python 3.11+, FastAPI 0.100+ |

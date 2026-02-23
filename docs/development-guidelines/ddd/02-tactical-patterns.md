# DDD 전술 패턴 (Tactical Patterns)

> 도메인 모델을 구체적으로 구현하는 전술적 패턴

## 개요

DDD 전술 패턴은 전략 패턴에서 정의한 Bounded Context 내에서 도메인 모델을 구체적으로 구현하는 방법입니다. Entity, Value Object, Aggregate, Repository, Domain Service 등이 포함됩니다.

## 1. Entity (엔티티)

### 개념

Entity는 식별자(ID)를 통해 식별되는 도메인 객체입니다. 시간이 지나도 식별자가 변하지 않으면 동일한 엔티티로 간주됩니다.

### 기본 Entity 구현

```python
# app/domain/shared/base/entity.py
from abc import ABC, abstractmethod
from typing import Any, Optional
from uuid import UUID
from datetime import datetime

class Entity(ABC):
    """도메인 엔티티의 기본 클래스"""
    
    def __init__(self, id: UUID):
        self._id = id
        self._created_at: datetime = datetime.utcnow()
        self._updated_at: Optional[datetime] = None
    
    @property
    def id(self) -> UUID:
        """엔티티의 식별자 (불변)"""
        return self._id
    
    @property
    def created_at(self) -> datetime:
        """생성 시간 (불변)"""
        return self._created_at
    
    @property
    def updated_at(self) -> Optional[datetime]:
        """마지막 업데이트 시간"""
        return self._updated_at
    
    def __eq__(self, other: Any) -> bool:
        """ID 기반 동등성 비교"""
        if not isinstance(other, Entity):
            return False
        return self._id == other._id
    
    def __hash__(self) -> int:
        """ID 기반 해시 (집합/딕셔너리 사용 가능)"""
        return hash(self._id)
    
    def mark_as_updated(self) -> None:
        """업데이트 시각 표시"""
        self._updated_at = datetime.utcnow()
    
    @abstractmethod
    def validate(self) -> None:
        """비즈니스 규칙 검증 (하위 클래스 구현)"""
        pass
```

### 구체적 Entity 예시

```python
# app/domain/contexts/user/entities.py
from dataclasses import dataclass
from app.domain.shared.base.entity import Entity
from app.domain.shared.base.value_object import ValueObject
from app.domain.contexts.user.value_objects import Email, UserId, FullName

@dataclass
class User(Entity):
    """사용자 엔티티"""
    
    id: UserId
    email: Email
    full_name: FullName
    is_active: bool = True
    is_verified: bool = False
    
    def __post_init__(self):
        self.validate()
    
    def validate(self) -> None:
        """비즈니스 규칙 검증"""
        if not self.email.value:
            raise ValueError("Email is required")
        if not self.full_name.value:
            raise ValueError("Full name is required")
    
    def activate(self) -> None:
        """사용자 활성화"""
        if self.is_active:
            raise UserAlreadyActiveError("User is already active")
        self.is_active = True
        self.mark_as_updated()
    
    def deactivate(self) -> None:
        """사용자 비활성화"""
        if not self.is_active:
            raise UserAlreadyInactiveError("User is already inactive")
        self.is_active = False
        self.mark_as_updated()
    
    def verify(self) -> None:
        """이메일 검증 완료"""
        if self.is_verified:
            raise UserAlreadyVerifiedError("User is already verified")
        self.is_verified = True
        self.mark_as_updated()
```

```python
# app/domain/contexts/order/entities.py
from typing import list
from dataclasses import dataclass, field
from app.domain.shared.base.entity import Entity
from app.domain.contexts.order.value_objects import OrderId, OrderStatus
from app.domain.shared.domain_events import DomainEvent

@dataclass
class Order(Entity):
    """주문 엔티티"""
    
    id: OrderId
    customer_id: UUID
    items: list[OrderItem]
    status: OrderStatus
    _events: list[DomainEvent] = field(default_factory=list, init=False, repr=False)
    
    def __post_init__(self):
        if len(self.items) == 0:
            raise InvalidOrderError("Order must have at least one item")
        self.validate()
    
    def validate(self) -> None:
        """비즈니스 규칙 검증"""
        if self.status != OrderStatus.PENDING and len(self._events) > 0:
            raise InvalidOrderStatusError("Cannot modify non-pending order")
    
    def confirm(self) -> None:
        """주문 확정"""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStatusError(
                f"Cannot confirm order in {self.status} status"
            )
        self.status = OrderStatus.CONFIRMED
        self._events.append(OrderConfirmedEvent(
            order_id=self.id.value,
            customer_id=self.customer_id,
            total_amount=self.calculate_total()
        ))
        self.mark_as_updated()
    
    def cancel(self, reason: str) -> None:
        """주문 취소"""
        if self.status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
            raise InvalidOrderStatusError(
                f"Cannot cancel order in {self.status} status"
            )
        self.status = OrderStatus.CANCELLED
        self._events.append(OrderCancelledEvent(
            order_id=self.id.value,
            customer_id=self.customer_id,
            reason=reason
        ))
        self.mark_as_updated()
    
    def calculate_total(self) -> Money:
        """총 금액 계산"""
        total = Money(0)
        for item in self.items:
            total = total.add(item.calculate_subtotal())
        return total
    
    def collect_events(self) -> list[DomainEvent]:
        """발생한 도메인 이벤트 수집"""
        events = self._events
        self._events = []
        return events

@dataclass
class OrderItem:
    """주문 항목 엔티티"""
    
    id: UUID
    product_id: UUID
    quantity: int
    unit_price: Money
    
    def __post_init__(self):
        if self.quantity <= 0:
            raise InvalidOrderItemError("Quantity must be positive")
        if self.unit_price.amount <= 0:
            raise InvalidOrderItemError("Unit price must be positive")
    
    def calculate_subtotal(self) -> Money:
        """소계 계산"""
        return self.unit_price.multiply(self.quantity)
```

## 2. Value Object (값 객체)

### 개념

Value Object는 식별자 없이 속성 값으로만 식별되는 불변 객체입니다. 도메인의 개념을 캡슐화하고, 불변성을 보장합니다.

### 기본 Value Object 구현

```python
# app/domain/shared/base/value_object.py
from abc import ABC, abstractmethod
from typing import Any
from dataclasses import dataclass

class ValueObject(ABC):
    """값 객체의 기본 클래스"""
    
    def __eq__(self, other: Any) -> bool:
        """모든 속성 기반 동등성 비교"""
        if not isinstance(other, self.__class__):
            return False
        return self.__dict__ == other.__dict__
    
    def __hash__(self) -> int:
        """모든 속성 기반 해시 (집합/딕셔너리 사용 가능)"""
        return hash(tuple(sorted(self.__dict__.items())))
    
    @abstractmethod
    def validate(self) -> None:
        """비즈니스 규칙 검증 (하위 클래스 구현)"""
        pass

# 불변 보장을 위한 데코레이터
def immutable(cls):
    """클래스의 불변성을 강제하는 데코레이터"""
    
    def __setattr__(self, name, value):
        raise AttributeError(f"{cls.__name__} is immutable")
    
    def __delattr__(self, name):
        raise AttributeError(f"{cls.__name__} is immutable")
    
    cls.__setattr__ = __setattr__
    cls.__delattr__ = __delattr__
    return cls
```

### 구체적 Value Object 예시

```python
# app/domain/shared/value_objects.py
from decimal import Decimal
from dataclasses import dataclass
from app.domain.shared.base.value_object import ValueObject, immutable

@immutable
@dataclass(frozen=True)
class Email(ValueObject):
    """이메일 값 객체"""
    
    value: str
    
    def __post_init__(self):
        self.validate()
    
    def validate(self) -> None:
        if not self.value:
            raise InvalidEmailError("Email is required")
        
        if "@" not in self.value:
            raise InvalidEmailError("Invalid email format")
        
        local, domain = self.value.split("@")
        
        if not local or not domain:
            raise InvalidEmailError("Invalid email format")
        
        if "." not in domain:
            raise InvalidEmailError("Invalid domain in email")
        
        if len(self.value) > 254:
            raise InvalidEmailError("Email too long (max 254 characters)")

@immutable
@dataclass(frozen=True)
class Money(ValueObject):
    """금액 값 객체"""
    
    amount: Decimal
    currency: str = "KRW"
    
    def __post_init__(self):
        if self.amount < 0:
            raise InvalidMoneyError("Amount cannot be negative")
        if self.currency not in ["KRW", "USD", "EUR"]:
            raise InvalidMoneyError(f"Unsupported currency: {self.currency}")
        self.validate()
    
    def validate(self) -> None:
        # 소수점 2자리로 반올림
        object.__setattr__(self, 'amount', self.amount.quantize(Decimal('0.01')))
    
    def add(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise InvalidMoneyOperationError(
                f"Cannot add {other.currency} to {self.currency}"
            )
        return Money(self.amount + other.amount, self.currency)
    
    def subtract(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise InvalidMoneyOperationError(
                f"Cannot subtract {other.currency} from {self.currency}"
            )
        return Money(self.amount - other.amount, self.currency)
    
    def multiply(self, factor: int) -> 'Money':
        if factor < 0:
            raise InvalidMoneyOperationError("Factor must be positive")
        return Money(self.amount * factor, self.currency)
    
    def is_zero(self) -> bool:
        return self.amount == 0
    
    def is_positive(self) -> bool:
        return self.amount > 0
    
    def format(self) -> str:
        """지역화된 형식으로 변환"""
        if self.currency == "KRW":
            return f"₩{self.amount:,.0f}"
        elif self.currency == "USD":
            return f"${self.amount:,.2f}"
        else:
            return f"{self.amount} {self.currency}"

@immutable
@dataclass(frozen=True)
class UserId(ValueObject):
    """사용자 ID 값 객체"""
    
    value: UUID
    
    def __post_init__(self):
        if not self.value:
            raise InvalidUserIdError("User ID cannot be empty")

@immutable
@dataclass(frozen=True)
class OrderId(ValueObject):
    """주문 ID 값 객체"""
    
    value: UUID
    
    def __post_init__(self):
        if not self.value:
            raise InvalidOrderIdError("Order ID cannot be empty")

@immutable
@dataclass(frozen=True)
class FullName(ValueObject):
    """전체 이름 값 객체"""
    
    value: str
    
    def __post_init__(self):
        self.validate()
    
    def validate(self) -> None:
        if not self.value or not self.value.strip():
            raise InvalidFullNameError("Full name is required")
        
        if len(self.value) > 100:
            raise InvalidFullNameError(
                "Full name too long (max 100 characters)"
            )
        
        # 이름은 공백을 포함해야 함 (성 + 이름)
        if len(self.value.split()) < 2:
            raise InvalidFullNameError(
                "Full name must contain at least first and last name"
            )
```

## 3. Aggregate (애그리거트)

### 개념

Aggregate는 일관성 경계를 정의하는 관련 엔티티와 값 객체의 클러스터입니다. Aggregate Root는 단일 진입점으로, 외부에서는 오직 Root를 통해서만 Aggregate 내부에 접근할 수 있습니다.

### 기본 Aggregate Root 구현

```python
# app/domain/shared/base/aggregate_root.py
from typing import List
from app.domain.shared.base.entity import Entity
from app.domain.shared.domain_events import DomainEvent

class AggregateRoot(Entity):
    """애그리거트 루트의 기본 클래스"""
    
    def __init__(self, id: UUID):
        super().__init__(id)
        self._events: List[DomainEvent] = []
    
    def add_event(self, event: DomainEvent) -> None:
        """도메인 이벤트 추가"""
        self._events.append(event)
    
    def collect_events(self) -> List[DomainEvent]:
        """발생한 도메인 이벤트 수집 및 초기화"""
        events = self._events
        self._events = []
        return events
    
    def get_pending_events_count(self) -> int:
        """대기 중인 이벤트 수 확인"""
        return len(self._events)
    
    def clear_events(self) -> None:
        """이벤트 초기화 (이벤트 발행 후 호출)"""
        self._events = []
```

### 구체적 Aggregate 예시

```python
# app/domain/contexts/order/aggregates.py
from app.domain.shared.base.aggregate_root import AggregateRoot
from app.domain.contexts.order.value_objects import OrderId, OrderStatus
from app.domain.contexts.order.entities import OrderItem
from app.domain.contexts.order.domain_events import (
    OrderCreatedEvent,
    OrderConfirmedEvent,
    OrderCancelledEvent
)

class Order(AggregateRoot):
    """주문 애그리거트 루트"""
    
    def __init__(
        self,
        id: OrderId,
        customer_id: UUID,
        items: List[OrderItem],
        shipping_address: Address
    ):
        super().__init__(id.value)
        self.customer_id = customer_id
        self.items = items
        self.shipping_address = shipping_address
        self.status = OrderStatus.PENDING
        
        # 생성 이벤트 발행
        self.add_event(OrderCreatedEvent(
            order_id=self.id.value,
            customer_id=self.customer_id,
            total_amount=self.calculate_total().amount
        ))
    
    def confirm(self) -> None:
        """주문 확정 (인메모리 상태 변경 + 이벤트 발행)"""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStatusError(
                f"Cannot confirm order in {self.status} status"
            )
        
        # 재고 확인 외부 서비스 호출 (Domain Service)
        from app.domain.contexts.order.services.order_service import OrderService
        OrderService.check_inventory_availability(self.items)
        
        self.status = OrderStatus.CONFIRMED
        self.add_event(OrderConfirmedEvent(
            order_id=self.id.value,
            customer_id=self.customer_id
        ))
    
    def cancel(self, reason: str) -> None:
        """주문 취소"""
        if self.status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
            raise InvalidOrderStatusError(
                f"Cannot cancel order in {self.status} status"
            )
        
        self.status = OrderStatus.CANCELLED
        self.add_event(OrderCancelledEvent(
            order_id=self.id.value,
            customer_id=self.customer_id,
            reason=reason
        ))
    
    def add_item(self, item: OrderItem) -> None:
        """주문 항목 추가"""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStatusError(
                "Cannot add items to non-pending order"
            )
        
        self.items.append(item)
    
    def remove_item(self, item_id: UUID) -> None:
        """주문 항목 제거"""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStatusError(
                "Cannot remove items from non-pending order"
            )
        
        self.items = [item for item in self.items if item.id != item_id]
    
    def update_shipping_address(self, address: Address) -> None:
        """배송 주소 수정"""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStatusError(
                "Cannot modify shipping address of non-pending order"
            )
        
        self.shipping_address = address
    
    def calculate_total(self) -> Money:
        """총 금액 계산"""
        total = Money(Decimal(0))
        for item in self.items:
            total = total.add(item.calculate_subtotal())
        return total
    
    def can_be_modified(self) -> bool:
        """수정 가능 여부 확인"""
        return self.status == OrderStatus.PENDING

# 주소 값 객체 (Aggregate 내부에서 사용)
@dataclass(frozen=True)
class Address:
    street: str
    city: str
    state: str
    postal_code: str
    country: str = "South Korea"
    
    def __post_init__(self):
        if not all([self.street, self.city, self.postal_code]):
            raise InvalidAddressError("All address fields are required")
```

### Aggregate 경계 규칙

```python
# app/domain/shared/aggregate_rules.py

class AggregateConsistencyRules:
    """애그리거트 일관성 규칙"""
    
    @staticmethod
    def validate_transaction_boundary(aggregate_root: AggregateRoot) -> None:
        """
        트랜잭션 경계 검증:
        - 하나의 트랜잭션은 하나의 Aggregate만 수정 가능
        - 여러 Aggregate를 수정하려면 도메인 이벤트 사용
        """
        if aggregate_root.get_pending_events_count() == 0:
            raise AggregateRuleViolationError(
                "Aggregates must have at least one pending event on transaction"
            )
    
    @staticmethod
    def validate_aggregate_size(
        entity_count: int,
        max_entities: int = 10
    ) -> None:
        """
        애그리거트 크기 검증:
        - 너무 큰 애그리거트는 성능 저하 유발
        - 일반적으로 10개 이하의 엔티티 권장
        """
        if entity_count > max_entities:
            raise AggregateRuleViolationError(
                f"Aggregate too large: {entity_count} entities "
                f"(max {max_entities} recommended)"
            )
```

## 4. Repository (리포지토리)

### 개념

Repository는 Aggregate Root의 컬렉션처럼 동작하는 인터페이스입니다. 도메인 레이어는 Repository 인터페이스만 알고, 실제 구현은 인프라스트럭처 레이어에 위치합니다.

### Repository 인터페이스 정의

```python
# app/domain/shared/base/repository.py
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, List
from app.domain.shared.base.aggregate_root import AggregateRoot

T = TypeVar('T', bound=AggregateRoot)

class Repository(ABC, Generic[T]):
    """리포지토리의 기본 인터페이스"""
    
    @abstractmethod
    async def save(self, aggregate: T) -> None:
        """
        Aggregate 저장 (생성 또는 수정)
        - 생성: 새 ID 할당
        - 수정: 기존 Aggregate 업데이트
        """
        pass
    
    @abstractmethod
    async def find_by_id(self, id: UUID) -> Optional[T]:
        """ID로 Aggregate 조회"""
        pass
    
    @abstractmethod
    async def find_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """모든 Aggregate 조회 (페이지네이션)"""
        pass
    
    @abstractmethod
    async def delete(self, id: UUID) -> bool:
        """Aggregate 삭제"""
        pass
    
    @abstractmethod
    async def exists(self, id: UUID) -> bool:
        """Aggregate 존재 여부 확인"""
        pass
```

### 구체적 Repository 인터페이스 예시

```python
# app/domain/contexts/user/repositories.py
from typing import Optional, List
from abc import ABC, abstractmethod
from app.domain.contexts.user.entities import User
from app.domain.contexts.user.value_objects import Email, UserId

class UserRepository(ABC):
    """사용자 리포지토리 인터페이스"""
    
    @abstractmethod
    async def save(self, user: User) -> None:
        """사용자 저장"""
        pass
    
    @abstractmethod
    async def find_by_id(self, user_id: UserId) -> Optional[User]:
        """ID로 사용자 조회"""
        pass
    
    @abstractmethod
    async def find_by_email(self, email: Email) -> Optional[User]:
        """이메일로 사용자 조회"""
        pass
    
    @abstractmethod
    async def exists_by_email(self, email: Email) -> bool:
        """이메일 중복 확인"""
        pass
    
    @abstractmethod
    async def find_active_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """활성 사용자 목록 조회"""
        pass
    
    @abstractmethod
    async def delete(self, user_id: UserId) -> bool:
        """사용자 삭제"""
        pass

# app/domain/contexts/order/repositories.py
from typing import Optional, List
from abc import ABC, abstractmethod
from app.domain.contexts.order.aggregates import Order
from app.domain.contexts.order.value_objects import OrderId, OrderStatus

class OrderRepository(ABC):
    """주문 리포지토리 인터페이스"""
    
    @abstractmethod
    async def save(self, order: Order) -> None:
        """주문 저장"""
        pass
    
    @abstractmethod
    async def find_by_id(self, order_id: OrderId) -> Optional[Order]:
        """ID로 주문 조회"""
        pass
    
    @abstractmethod
    async def find_by_customer(
        self,
        customer_id: UUID,
        status: Optional[OrderStatus] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Order]:
        """고객별 주문 조회"""
        pass
    
    @abstractmethod
    async def find_by_status(
        self,
        status: OrderStatus,
        skip: int = 0,
        limit: int = 100
    ) -> List[Order]:
        """상태별 주문 조회"""
        pass
    
    @abstractmethod
    async def find_pending_orders(self) -> List[Order]:
        """보류 중인 주문 목록 (배치 처리용)"""
        pass
```

## 5. Domain Service (도메인 서비스)

### 개념

Domain Service는 특정 Entity나 Value Object에 자연스럽게 속하지 않는 도메인 로직을 캡슐화합니다. 주로 여러 Aggregate 간의 조작이나 복잡한 비즈니스 규칙을 처리합니다.

### Domain Service 예시

```python
# app/domain/contexts/order/services.py
from app.domain.contexts.order.aggregates import Order
from app.domain.contexts.order.entities import OrderItem
from app.domain.contexts.order.value_objects import Money
from app.domain.shared.domain_events import DomainEvent

class OrderService:
    """주문 관련 도메인 서비스"""
    
    @staticmethod
    def check_inventory_availability(items: List[OrderItem]) -> bool:
        """
        재고 가용성 확인 (외부 서비스 호출)
        - Order Aggregate에 속하지 않음 (다른 Aggregate와 통신)
        - 정적 메서드로 구현 가능
        """
        # 실제 구현에서는 Inventory Context의 API 호출
        available = True
        
        for item in items:
            # 재고 확인 로직
            if not OrderService._check_stock(item.product_id, item.quantity):
                available = False
                break
        
        return available
    
    @staticmethod
    def _check_stock(product_id: UUID, quantity: int) -> bool:
        """개별 상품 재고 확인 (내부 헬퍼)"""
        # 실제 구현: 외부 API 호출
        return True
    
    @staticmethod
    def calculate_discount(
        user_tier: str,
        total_amount: Money
    ) -> Money:
        """
        할인 금액 계산
        - 사용자 등급과 구매 금액에 따른 복잡한 로직
        - Order에 포함하기 애매한 경우 Domain Service
        """
        discount_rate = 0.0
        
        if user_tier == "VIP":
            discount_rate = 0.15  # 15%
        elif user_tier == "Gold":
            discount_rate = 0.10  # 10%
        elif user_tier == "Silver":
            discount_rate = 0.05  # 5%
        
        # 대량 구매 추가 할인
        if total_amount.amount > Decimal('1000000'):
            discount_rate += 0.05  # 추가 5%
        
        discount_amount = total_amount.multiply(int(discount_rate * 100))
        discount_amount = Money(discount_amount.amount.divide(Decimal(100)))
        
        return discount_amount

# app/domain/contexts/user/services.py
from app.domain.contexts.user.entities import User
from app.domain.contexts.user.value_objects import Email
from app.domain.shared.value_objects import Money

class UserService:
    """사용자 관련 도메인 서비스"""
    
    @staticmethod
    def validate_password_strength(password: str) -> bool:
        """
        비밀번호 강도 검증
        - 복잡한 유효성 규칙
        - User Entity에 포함하기 과중한 경우
        """
        if len(password) < 8:
            return False
        
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in "!@#$%^&*()" for c in password)
        
        return all([has_upper, has_lower, has_digit, has_special])
    
    @staticmethod
    def calculate_user_tier(
        total_purchases: Money,
        order_count: int
    ) -> str:
        """
        사용자 등급 계산
        - 복잡한 비즈니스 로직
        - 여러 요소를 종합하여 등급 결정
        """
        if total_purchases.amount > Decimal('10000000'):
            return "VIP"
        elif total_purchases.amount > Decimal('5000000'):
            return "Gold"
        elif total_purchases.amount > Decimal('1000000'):
            return "Silver"
        else:
            return "Bronze"
```

## 요약

| 패턴 | 목적 | 불변성 | 식별자 |
|------|------|---------|---------|
| **Entity** | 생명주기가 있는 객체 | ❌ | ✅ (ID) |
| **Value Object** | 도메인 개념 캡슐화 | ✅ | ❌ (속성값) |
| **Aggregate** | 일관성 경계 정의 | ❌ | ✅ (Root ID) |
| **Repository** | Aggregate 컬렉션 인터페이스 | - | - |
| **Domain Service** | 애그리거트에 속하지 않는 로직 | - | - |

## 모범 사례

### ✅ DO

```python
# 1. Entity는 ID 기반 동등성
class Order(Entity):
    def __eq__(self, other):
        return self.id == other.id  # ID 비교

# 2. Value Object는 불변
@dataclass(frozen=True)
class Money(ValueObject):
    amount: Decimal
    currency: str = "KRW"

# 3. Aggregate Root만 외부 접근 허용
class Order(AggregateRoot):
    # OrderItem은 Order를 통해서만 접근
    pass

# 4. Repository는 인터페이스
class OrderRepository(ABC):
    @abstractmethod
    async def save(self, order: Order) -> None:
        pass
```

### ❌ DON'T

```python
# 1. Entity 속성 기반 동등성 (Bad)
class Order(Entity):
    def __eq__(self, other):
        return self.items == other.items  # ID 사용해야 함

# 2. 가변 Value Object (Bad)
class Money(ValueObject):
    def add(self, amount):
        self.amount += amount  # 불변이어야 함

# 3. Aggregate 내부 직접 접근 (Bad)
order.items[0].quantity = 10  # Bad: Order 메서드 사용

# 4. Repository 구현을 도메인에 (Bad)
class OrderRepository(ABC):
    async def save(self, order: Order):
        session.add(order)  # Bad: 인프라에 있어야 함
```

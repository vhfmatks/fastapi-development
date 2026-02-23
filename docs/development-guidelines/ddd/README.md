# Domain-Driven Design (DDD) 가이드

> FastAPI 백엔드 프로젝트를 위한 Domain-Driven Design 구현 가이드

## 개요

Domain-Driven Design (DDD)는 복잡한 소프트웨어 시스템을 도메인 중심으로 설계하는 아키텍처 접근 방식입니다. 본 가이드는 FastAPI와 Python 생태계에서 DDD 패턴을 실질적으로 적용하는 방법을 제공합니다.

## 목차

1. [DDD 전략 패턴](./01-strategic-patterns.md) - Bounded Context, Context Map, Ubiquitous Language
2. [DDD 전술 패턴](./02-tactical-patterns.md) - Entity, Value Object, Aggregate, Repository, Domain Service
3. [레이어 아키텍처](./03-layered-architecture.md) - Domain, Application, Infrastructure, Presentation 레이어
4. [리포지토리 패턴 구현](./04-repository-pattern.md) - SQLAlchemy/Tortoise ORM을 활용한 리포지토리
5. [도메인 이벤트 구현](./05-domain-events.md) - FastAPI에서의 도메인 이벤트 처리
6. [보편 언어 강제화](./06-ubiquitous-language.md) - 용어 표준화 및 코드 정책
7. **[안티 코루션 레이어](./07-anti-corruption-layer.md)** - 외부 시스템 통합 패턴
8. [모듈 구성](./08-module-organization.md) - DDD 모듈 구조 가이드
9. [CQRS 패턴](./09-cqrs-pattern.md) - Command Query Responsibility Segregation
10. [실전 예제](./10-real-world-examples.md) - Python/FastAPI 프로젝트 사례

## 핵심 개념

### Domain-Driven Design이란?

DDD는 다음 원칙을 기반으로 합니다:

- **도메인 모델 중심**: 비즈니스 로직과 규칙을 코드로 표현
- **보편 언어 (Ubiquitous Language)**: 개발자와 도메인 전문가가 동일한 용어 사용
- **경계 명시 (Explicit Boundaries)**: Bounded Context로 시스템 분리
- **지속성 무관성**: 도메인 로직과 데이터베이스 구현 분리

### DDD 적용 이유

| 이유 | 설명 |
|------|------|
| 복잡성 관리 | 대규모 시스템을 관리 가능한 단위로 분할 |
| 비즈니스 로직 명확화 | 도메인 지식이 코드에 직접 반영 |
| 유지보수성 향상 | 레이어 분리로 결합도 감소 |
| 확장성 보장 | 새로운 기능 추가 시 영향 범위 최소화 |
| 팀 협업 개선 | 보편 언어로 소통 효율 증대 |

## 빠른 시작

### 프로젝트 구조

```
app/
├── domain/                 # 도메인 레이어
│   ├── __init__.py
│   ├── shared/             # 공통 도메인
│   │   ├── base.py
│   │   ├── value_objects.py
│   │   └── domain_events.py
│   └── contexts/          # Bounded Context별 도메인
│       ├── user/
│       │   ├── entities.py
│       │   ├── value_objects.py
│       │   ├── repositories.py
│       │   └── services.py
│       └── order/
│           ├── entities.py
│           ├── value_objects.py
│           ├── repositories.py
│           └── services.py
│
├── application/           # 애플리케이션 레이어
│   ├── __init__.py
│   ├── commands/
│   │   └── user/
│   │       ├── create_user.py
│   │       └── update_user.py
│   ├── queries/
│   │   └── user/
│   │       ├── get_user.py
│   │       └── list_users.py
│   └── handlers/
│       ├── command_handlers.py
│       └── query_handlers.py
│
├── infrastructure/        # 인프라스트럭처 레이어
│   ├── __init__.py
│   ├── persistence/
│   │   ├── database.py
│   │   └── repositories/
│   │       └── sql_user_repository.py
│   ├── messaging/
│   │   ├── event_bus.py
│   │   └── handlers.py
│   └── external_services/
│
└── presentation/         # 프레젠테이션 레이어
    ├── __init__.py
    ├── api/
    │   ├── v1/
    │   │   ├── routers/
    │   │   ├── dependencies.py
    │   │   └── schemas.py
    └── websockets/
```

### 기본 패턴 예시

```python
# Value Object
from dataclasses import dataclass
from enum import Enum

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"

@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "KRW"
    
    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Amount cannot be negative")

# Entity
class Order:
    def __init__(self, id: UUID, customer_id: UUID, items: list[OrderItem]):
        self.id = id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING
        self._events: list[DomainEvent] = []
    
    def confirm(self) -> None:
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStatusError("Only pending orders can be confirmed")
        self.status = OrderStatus.CONFIRMED
        self._events.append(OrderConfirmed(self.id))
    
    def get_events(self) -> list[DomainEvent]:
        events = self._events
        self._events = []
        return events

# Repository (Interface)
from abc import ABC, abstractmethod
from typing import Optional

class OrderRepository(ABC):
    @abstractmethod
    async def save(self, order: Order) -> None:
        pass
    
    @abstractmethod
    async def find_by_id(self, order_id: UUID) -> Optional[Order]:
        pass
    
    @abstractmethod
    async def find_by_customer(self, customer_id: UUID) -> list[Order]:
        pass

# Application Service
class CreateOrderHandler:
    def __init__(self, order_repo: OrderRepository, event_bus: EventBus):
        self.order_repo = order_repo
        self.event_bus = event_bus
    
    async def handle(self, command: CreateOrder) -> Order:
        # 비즈니스 로직
        order = Order(
            id=UUID(),
            customer_id=command.customer_id,
            items=command.items
        )
        
        # 저장
        await self.order_repo.save(order)
        
        # 이벤트 발행
        for event in order.get_events():
            await self.event_bus.publish(event)
        
        return order
```

## 모범 사례

### ✅ DO

- 도메인 로직은 도메인 레이어에 위치
- 리포지토리는 인터페이스로 정의하고 구현은 인프라 레이어에
- 도메인 이벤트로 시스템 간 비동기 통신
- Bounded Context로 명확한 경계 유지
- Value Object로 불변 객체 사용

### ❌ DON'T

- 도메인 엔티티에 직접 DB 세션 주입
- 서비스 레이어에 모든 로직 몰아넣기
- 데이터베이스 스키마를 도메인 모델로 사용
- 컨텍스트 간 직접 DB 참조
- 도메인 이벤트 대신 메시지 큐에 직접 의존

## 관련 문서

- [FastAPI 패턴 가이드](../fastapi-patterns/README.md)
- [TDD 가이드](../tdd/README.md)
- [명명 규칙](../naming-conventions/README.md)
- [아키텍처 패턴](../architecture/README.md)

## 추가 학습 자료

- Domain-Driven Design: Tackling Complexity in the Heart of Software (Eric Evans)
- Implementing Domain-Driven Design (Vaughn Vernon)
- [DDD Community](https://ddcommunity.org/)
- [Context Mapper](https://contextmapper.org/)

## 버전 정보

- **생성일**: 2026-02-23
- **버전**: 1.0.0
- **기반**: Eric Evans DDD, Python 3.11+, FastAPI 0.100+

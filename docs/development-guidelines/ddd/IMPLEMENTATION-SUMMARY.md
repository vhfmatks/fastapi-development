# DDD 구현 요약 (Implementation Summary)

> FastAPI 백엔드 프로젝트에서 DDD를 적용하는 전체 가이드

## 문서 목차

본 DDD 가이드는 다음 문서로 구성됩니다:

| 파일 | 설명 | 상태 |
|------|------|------|
| [README.md](./README.md) | DDD 개요 및 빠른 시작 | ✅ 완료 |
| [01-strategic-patterns.md](./01-strategic-patterns.md) | Bounded Context, Context Map, Ubiquitous Language | ✅ 완료 |
| [02-tactical-patterns.md](./02-tactical-patterns.md) | Entity, Value Object, Aggregate, Repository, Domain Service | ✅ 완료 |
| [03-layered-architecture.md](./03-layered-architecture.md) | 4계층 아키텍처 구현 | ✅ 완료 |
| [04-repository-pattern.md](./04-repository-pattern.md) | SQLAlchemy/Tortoise ORM 리포지토리 구현 | ✅ 완료 |
| [05-domain-events.md](./05-domain-events.md) | 도메인 이벤트 구현 및 처리 | ✅ 완료 |
| [06-ubiquitous-language.md](./06-ubiquitous-language.md) | 보편 언어 강제화 전략 | 📝 필요 |
| [07-anti-corruption-layer.md](./07-anti-corruption-layer.md) | 외부 시스템 통합 패턴 | 📝 필요 |
| [08-module-organization.md](./08-module-organization.md) | DDD 모듈 구성 가이드 | 📝 필요 |
| [09-cqrs-pattern.md](./09-cqrs-pattern.md) | CQRS 패턴 구현 | ✅ 완료 |
| [10-real-world-examples.md](./10-real-world-examples.md) | 실전 사례 및 코드 예시 | ✅ 완료 |

## 빠른 시작 체크리스트

### 1단계: 전략 패턴 정의

- [ ] Bounded Context 식별
- [ ] Context Map 작성
- [ ] 보편 언어 정의
- [ ] 도메인 모델 분류 (Core/Supporting/Generic)

### 2단계: 전술 패턴 구현

- [ ] Entity 기본 클래스 정의
- [ ] Value Object 기본 클래스 정의
- [ ] Aggregate Root 기본 클래스 정의
- [ ] Repository 인터페이스 정의
- [ ] Domain Service 구현

### 3단계: 레이어 아키텍처 적용

- [ ] Domain Layer 구조 생성
- [ ] Application Layer 구조 생성
- [ ] Infrastructure Layer 구조 생성
- [ ] Presentation Layer 구조 생성

### 4단계: 리포지토리 구현

- [ ] SQLAlchemy 기본 Repository 구현
- [ ] ORM 모델 정의
- [ ] 도메인 모델 ↔ DB 모델 변환 로직
- [ ] 의존성 주입 설정

### 5단계: 도메인 이벤트 구현

- [ ] DomainEvent 기본 클래스 정의
- [ ] 이벤트 버스 구현
- [ ] 이벤트 핸들러 구현
- [ ] 외부 메시징 시스템 통합 (Kafka/RabbitMQ)

### 6단계: CQRS 적용

- [ ] Command/Query 분리
- [ ] Command Handler 구현
- [ ] Query Handler 구현
- [ ] Read Model 전용 Repository 구현
- [ ] FastAPI 라우터에 적용

## 완료된 문서 요약

### README.md (7.4 KB)
- DDD 개요 및 핵심 개념 설명
- 빠른 시작 가이드
- 기본 패턴 예시 코드
- 모범 사례/안티 패턴

### 01-strategic-patterns.md (18 KB)
- Bounded Context 구현 원칙
- Context Map (Mermaid 다이어그램 포함)
- Ubiquitous Language 용어 사전
- Core Domain, Supporting, Generic 분류

### 02-tactical-patterns.md (27 KB)
- Entity 구현 (동등성, 해시, 검증)
- Value Object 구현 (불변성, 검증)
- Aggregate Root 구현 (이벤트 관리)
- Repository 인터페이스 정의
- Domain Service 예시

### 03-layered-architecture.md (22 KB)
- 4계층 아키텍처 상세 설명
- 각 레이어의 책임 및 예시 코드
- 의존성 방향 다이어그램
- FastAPI 라우터 구현 예시

### 04-repository-pattern.md (13 KB)
- Repository 인터페이스 정의
- SQLAlchemy Repository 구현
- Tortoise ORM Repository 구현
- Eager Loading 패턴
- Repository 팩토리

### 05-domain-events.md (13 KB)
- DomainEvent 기본 클래스
- 이벤트 버스 구현 (InMemory, Kafka)
- 이벤트 핸들러 등록
- Event Store 구현 (Event Sourcing)

### 09-cqrs-pattern.md (20 KB)
- Command와 Query 정의
- Command Handler 구현
- Query Handler 구현
- Read Model 전용 Repository
- FastAPI 라우터에 CQRS 적용

### 10-real-world-examples.md (19 KB)
- 이커머스 플랫폼 예시
- 결제 시스템 예시 (토스페이먼츠, 나이스페이)
- 알림 시스템 예시 (이메일 발송)
- 재고 관리 시스템 예시

## 추가로 필요한 문서

### 06-ubiquitous-language.md
- 용어 검증 도구 구현
- 코드 리뷰 자동화
- 용어 사전 관리 시스템

### 07-anti-corruption-layer.md
- 레거시 시스템 통합 패턴
- 데이터 변환 및 매핑
- 외부 API 클라이언트 구현

### 08-module-organization.md
- Bounded Context별 모듈 구조
- 공유 모듈 (Shared Kernel) 관리
- 의존성 규칙

## 코드 예시 스타일 가이드

### 1. Entity 구현

```python
class Order(Entity):
    def __init__(self, id: OrderId, customer_id: UUID):
        super().__init__(id.value)
        self.id = id
        self.customer_id = customer_id
        self.validate()
    
    def __eq__(self, other):
        return self.id == other.id  # ID 기반 비교
```

### 2. Value Object 구현

```python
@dataclass(frozen=True)
class Money(ValueObject):
    amount: Decimal
    currency: str = "KRW"
    
    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Amount cannot be negative")
```

### 3. Aggregate Root 구현

```python
class Order(AggregateRoot):
    def __init__(self, id: OrderId, ...):
        super().__init__(id.value)
        self.add_event(OrderCreatedEvent(...))
    
    def collect_events(self) -> List[DomainEvent]:
        events = self._events
        self._events = []
        return events
```

### 4. Repository 구현

```python
class SqlOrderRepository(OrderRepository):
    async def save(self, order: Order) -> None:
        db_order = self._to_db_model(order)
        self.session.add(db_order)
        await self.session.flush()
    
    async def find_by_id(self, order_id: OrderId) -> Order | None:
        query = select(OrderModel).where(OrderModel.id == order_id.value)
        result = await self.session.execute(query)
        return self._to_domain(result.scalar_one_or_none())
```

### 5. Command Handler 구현

```python
class CreateOrderHandler:
    async def handle(self, command: CreateOrder) -> Order:
        # 1. 도메인 객체 생성
        order = Order(...)
        
        # 2. 저장
        await self.order_repository.save(order)
        
        # 3. 이벤트 발행
        for event in order.collect_events():
            await self.event_bus.publish(event)
        
        return order
```

### 6. FastAPI 라우터

```python
@router.post("/orders", response_model=OrderResponse)
async def create_order(
    request: OrderCreateRequest,
    handler: CreateOrderHandler = Depends()
) -> OrderResponse:
    command = CreateOrder(...)
    order = await handler.handle(command)
    return OrderResponse.from_domain(order)
```

## 테스트 전략

### 단위 테스트

```python
import pytest
from app.domain.contexts.order.aggregates import Order
from app.domain.contexts.order.value_objects import OrderId

def test_order_creation():
    order = Order(
        id=OrderId(UUID()),
        customer_id=UUID(),
        items=[...]
    )
    
    assert order.status == OrderStatus.PENDING
    assert len(order.collect_events()) == 1
```

### 통합 테스트

```python
from fastapi.testclient import TestClient
from app.presentation.api.main import app

def test_create_order_endpoint():
    client = TestClient(app)
    
    response = client.post(
        "/api/v1/orders",
        json={
            "customer_id": str(UUID()),
            "items": [...]
        }
    )
    
    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"
```

## 관련 라이브러리 및 도구

| 카테고리 | 라이브러리 | 용도 |
|----------|---------|------|
| **ORM** | SQLAlchemy 2.0+ | 비동기 DB 액세스 |
| **ORM** | Tortoise ORM | 간단한 DB 액세스 |
| **메시징** | aiokafka | Kafka 통합 |
| **메시징** | aio-pika | RabbitMQ 통합 |
| **검증** | Pydantic v2 | 데이터 검증 |
| **의존성 주입** | FastAPI Depends | 의존성 관리 |
| **테스트** | pytest, pytest-asyncio | 테스트 프레임워크 |

## 추가 학습 자료

- [Domain-Driven Design: Tackling Complexity in the Heart of Software](https://www.domainlanguage.com/ddd/) - Eric Evans
- [Implementing Domain-Driven Design](https://www.dddcommunity.org/book-vaughn-vernon.html) - Vaughn Vernon
- [DDD Community](https://ddcommunity.org/) - DDD 커뮤니티
- [Python DDD Examples](https://github.com/cosmic-python/python-ddd) - Python DDD 예제

## 버전 정보

- **생성일**: 2026-02-23
- **버전**: 1.0.0
- **기반**: Eric Evans DDD, Python 3.11+, FastAPI 0.100+, SQLAlchemy 2.0+

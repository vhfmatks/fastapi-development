# 도메인 이벤트 (Domain Events)

> FastAPI에서 도메인 이벤트를 구현하고 처리하는 가이드

## 개요

도메인 이벤트는 도메인 내에서 발생한 중요한 사건을 나타냅니다. 이는 시스템의 느슨한 결합을 가능하게 하고, 비동기 통신을 지원합니다.

## 기본 도메인 이벤트 구조

```python
# app/domain/shared/domain_events.py
from abc import ABC, abstractmethod
from datetime import datetime
from dataclasses import dataclass
from typing import Any
from uuid import UUID

class DomainEvent(ABC):
    """도메인 이벤트의 기본 클래스"""
    
    def __init__(
        self,
        aggregate_id: UUID,
        aggregate_type: str,
        event_type: str
    ):
        self.aggregate_id = aggregate_id
        self.aggregate_type = aggregate_type
        self.event_type = event_type
        self.occurred_on = datetime.utcnow()
        self._version = 1
    
    @property
    def version(self) -> int:
        return self._version
    
    def to_dict(self) -> dict[str, Any]:
        """이벤트를 딕셔너리로 변환 (메시징용)"""
        return {
            "aggregate_id": str(self.aggregate_id),
            "aggregate_type": self.aggregate_type,
            "event_type": self.event_type,
            "occurred_on": self.occurred_on.isoformat(),
            "version": self.version,
            "data": self._get_event_data()
        }
    
    @abstractmethod
    def _get_event_data(self) -> dict[str, Any]:
        """이벤트별 데이터 반환"""
        pass
```

## 구체적 이벤트 예시

```python
# app/domain/contexts/order/domain_events.py
from dataclasses import dataclass
from decimal import Decimal
from app.domain.shared.domain_events import DomainEvent

@dataclass(frozen=True)
class OrderCreatedEvent(DomainEvent):
    """주문 생성 이벤트"""
    
    order_id: UUID
    customer_id: UUID
    total_amount: Decimal
    
    def __post_init__(self):
        super().__init__(
            aggregate_id=self.order_id,
            aggregate_type="Order",
            event_type="OrderCreated"
        )
    
    def _get_event_data(self) -> dict:
        return {
            "order_id": str(self.order_id),
            "customer_id": str(self.customer_id),
            "total_amount": str(self.total_amount)
        }

@dataclass(frozen=True)
class OrderConfirmedEvent(DomainEvent):
    """주문 확정 이벤트"""
    
    order_id: UUID
    customer_id: UUID
    
    def __post_init__(self):
        super().__init__(
            aggregate_id=self.order_id,
            aggregate_type="Order",
            event_type="OrderConfirmed"
        )
    
    def _get_event_data(self) -> dict:
        return {
            "order_id": str(self.order_id),
            "customer_id": str(self.customer_id)
        }

@dataclass(frozen=True)
class OrderCancelledEvent(DomainEvent):
    """주문 취소 이벤트"""
    
    order_id: UUID
    customer_id: UUID
    reason: str
    
    def __post_init__(self):
        super().__init__(
            aggregate_id=self.order_id,
            aggregate_type="Order",
            event_type="OrderCancelled"
        )
    
    def _get_event_data(self) -> dict:
        return {
            "order_id": str(self.order_id),
            "customer_id": str(self.customer_id),
            "reason": self.reason
        }
```

## 이벤트 버스 구현

```python
# app/infrastructure/messaging/event_bus.py
from typing import Callable, Dict, List, Optional
import asyncio
from app.domain.shared.domain_events import DomainEvent

class InMemoryEventBus:
    """인메모리 이벤트 버스 (개발/테스트용)"""
    
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._published_events: List[DomainEvent] = []
    
    def subscribe(
        self,
        event_class: type[DomainEvent],
        handler: Callable[[DomainEvent], None]
    ) -> None:
        """이벤트 핸들러 등록"""
        event_type = event_class.__name__
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
    
    async def publish(self, event: DomainEvent) -> None:
        """이벤트 발행"""
        self._published_events.append(event)
        
        event_type = event.__class__.__name__
        handlers = self._handlers.get(event_type, [])
        
        # 병렬로 핸들러 실행
        tasks = [handler(event) for handler in handlers]
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def publish_batch(self, events: List[DomainEvent]) -> None:
        """여러 이벤트 발행"""
        for event in events:
            await self.publish(event)
    
    def clear_published_events(self) -> None:
        """발행된 이벤트 초기화 (테스트용)"""
        self._published_events = []
    
    def get_published_events(self) -> List[DomainEvent]:
        """발행된 이벤트 조회 (테스트용)"""
        return self._published_events.copy()
```

## Kafka 이벤트 발행자

```python
# app/infrastructure/messaging/kafka_producer.py
from typing import Any, Dict
from aiokafka import AIOKafkaProducer
import json
from app.domain.shared.domain_events import DomainEvent

class KafkaEventPublisher:
    """Kafka를 통한 이벤트 발행"""
    
    def __init__(self, bootstrap_servers: str):
        self.producer = AIOKafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
    
    async def start(self) -> None:
        """프로듀서 시작"""
        await self.producer.start()
    
    async def stop(self) -> None:
        """프로듀서 종료"""
        await self.producer.stop()
    
    async def publish(self, event: DomainEvent, topic: str) -> None:
        """이벤트를 Kafka 토픽으로 발행"""
        event_data = event.to_dict()
        
        await self.producer.send_and_wait(
            topic=topic,
            value=event_data,
            key=str(event.aggregate_id)
        )
    
    async def publish_batch(
        self,
        events: List[DomainEvent],
        topic: str
    ) -> None:
        """여러 이벤트 발행"""
        for event in events:
            await self.publish(event, topic)
```

## 이벤트 핸들러

```python
# app/infrastructure/messaging/handlers/order_event_handlers.py
from app.domain.contexts.order.domain_events import (
    OrderCreatedEvent,
    OrderConfirmedEvent,
    OrderCancelledEvent
)

class OrderCreatedHandler:
    """주문 생성 이벤트 핸들러"""
    
    def __init__(self, notification_service, inventory_client):
        self.notification_service = notification_service
        self.inventory_client = inventory_client
    
    async def __call__(self, event: OrderCreatedEvent) -> None:
        # 고객에게 알림
        await self.notification_service.send_order_confirmation(
            customer_id=event.customer_id,
            order_id=event.order_id
        )
        
        # 재고 예약
        await self.inventory_client.reserve_stock(
            items=event.items
        )

class OrderConfirmedHandler:
    """주문 확정 이벤트 핸들러"""
    
    def __init__(self, payment_service):
        self.payment_service = payment_service
    
    async def __call__(self, event: OrderConfirmedEvent) -> None:
        # 결제 처리
        await self.payment_service.process_payment(
            order_id=event.order_id
        )

class OrderCancelledHandler:
    """주문 취소 이벤트 핸들러"""
    
    def __init__(self, inventory_client, refund_service):
        self.inventory_client = inventory_client
        self.refund_service = refund_service
    
    async def __call__(self, event: OrderCancelledEvent) -> None:
        # 재고 예약 해제
        await self.inventory_client.release_stock(
            order_id=event.order_id
        )
        
        # 환불 처리
        await self.refund_service.process_refund(
            order_id=event.order_id,
            reason=event.reason
        )
```

## 이벤트 핸들러 등록

```python
# app/infrastructure/messaging/handlers/__init__.py
from app.infrastructure.messaging.event_bus import InMemoryEventBus
from app.infrastructure.messaging.handlers.order_event_handlers import (
    OrderCreatedHandler,
    OrderConfirmedHandler,
    OrderCancelledHandler
)
from app.domain.contexts.order.domain_events import (
    OrderCreatedEvent,
    OrderConfirmedEvent,
    OrderCancelledEvent
)

def register_event_handlers(
    event_bus: InMemoryEventBus,
    notification_service,
    inventory_client,
    payment_service,
    refund_service
) -> None:
    """모든 이벤트 핸들러 등록"""
    
    # 주문 관련 핸들러
    event_bus.subscribe(
        OrderCreatedEvent,
        OrderCreatedHandler(notification_service, inventory_client)
    )
    
    event_bus.subscribe(
        OrderConfirmedEvent,
        OrderConfirmedHandler(payment_service)
    )
    
    event_bus.subscribe(
        OrderCancelledEvent,
        OrderCancelledHandler(inventory_client, refund_service)
    )
```

## FastAPI 애플리케이션 시작 시 등록

```python
# app/presentation/api/main.py
from fastapi import FastAPI
from app.infrastructure.messaging.event_bus import InMemoryEventBus
from app.infrastructure.messaging.kafka_producer import KafkaEventPublisher
from app.infrastructure.messaging.handlers import register_event_handlers
from app.infrastructure.external_services import (
    NotificationService,
    InventoryClient,
    PaymentService,
    RefundService
)

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    """애플리케이션 시작 시 초기화"""
    # 이벤트 버스 초기화
    global event_bus, kafka_publisher
    event_bus = InMemoryEventBus()
    kafka_publisher = KafkaEventPublisher(
        bootstrap_servers="localhost:9092"
    )
    await kafka_publisher.start()
    
    # 외부 서비스 초기화
    notification_service = NotificationService()
    inventory_client = InventoryClient()
    payment_service = PaymentService()
    refund_service = RefundService()
    
    # 이벤트 핸들러 등록
    register_event_handlers(
        event_bus=event_bus,
        notification_service=notification_service,
        inventory_client=inventory_client,
        payment_service=payment_service,
        refund_service=refund_service
    )

@app.on_event("shutdown")
async def shutdown_event():
    """애플리케이션 종료 시 정리"""
    if kafka_publisher:
        await kafka_publisher.stop()
```

## 이벤트 저장 (Event Sourcing)

```python
# app/infrastructure/persistence/event_store.py
from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.shared.domain_events import DomainEvent

class EventStore:
    """이벤트 저장소 (Event Sourcing용)"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, event: DomainEvent) -> None:
        """이벤트 저장"""
        event_record = EventRecord(
            aggregate_id=str(event.aggregate_id),
            aggregate_type=event.aggregate_type,
            event_type=event.event_type,
            occurred_on=event.occurred_on,
            event_data=json.dumps(event.to_dict())
        )
        self.session.add(event_record)
        await self.session.flush()
    
    async def get_events_for_aggregate(
        self,
        aggregate_id: UUID
    ) -> List[DomainEvent]:
        """애그리거트의 모든 이벤트 조회"""
        query = select(EventRecord).where(
            EventRecord.aggregate_id == str(aggregate_id)
        ).order_by(EventRecord.occurred_on)
        
        result = await self.session.execute(query)
        records = result.scalars().all()
        
        return [self._deserialize_event(record) for record in records]
    
    @staticmethod
    def _deserialize_event(record: EventRecord) -> DomainEvent:
        """저장된 이벤트를 도메인 이벤트로 변환"""
        # 이벤트 타입별 역직렬화 로직
        event_data = json.loads(record.event_data)
        event_class = EVENT_REGISTRY[record.event_type]
        return event_class(**event_data)
```

## 요약

| 컴포넌트 | 역할 | 사용 예시 |
|----------|------|----------|
| **DomainEvent** | 이벤트 기본 클래스 | `OrderCreatedEvent`, `OrderConfirmedEvent` |
| **EventBus** | 이벤트 발행 및 핸들러 등록 | `InMemoryEventBus`, `KafkaEventPublisher` |
| **EventHandler** | 이벤트 수신 및 처리 | `OrderCreatedHandler` |
| **EventStore** | 이벤트 영속화 (Event Sourcing) | `EventStore` |

# 리포지토리 패턴 (Repository Pattern)

> SQLAlchemy/Tortoise ORM을 활용한 리포지토리 구현 가이드

## 개요

리포지토리 패턴은 데이터 접근 로직을 캡슐화하고, 도메인 레이어가 데이터베이스 구현에 의존하지 않도록 합니다.

## 리포지토리 인터페이스

```python
# app/domain/shared/base/repository.py
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, List
from uuid import UUID

T = TypeVar('T', bound='AggregateRoot')

class Repository(ABC, Generic[T]):
    """리포지토리의 기본 인터페이스"""
    
    @abstractmethod
    async def save(self, aggregate: T) -> None:
        """Aggregate 저장 (생성 또는 수정)"""
        pass
    
    @abstractmethod
    async def find_by_id(self, id: UUID) -> Optional[T]:
        """ID로 Aggregate 조회"""
        pass
    
    @abstractmethod
    async def find_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> List[T]:
        """모든 Aggregate 조회 (페이지네이션)"""
        pass
    
    @abstractmethod
    async def exists(self, id: UUID) -> bool:
        """Aggregate 존재 여부 확인"""
        pass
    
    @abstractmethod
    async def delete(self, id: UUID) -> bool:
        """Aggregate 삭제"""
        pass
```

## SQLAlchemy Repository 구현

### 기본 Repository 클래스

```python
# app/infrastructure/persistence/repositories/base.py
from typing import Generic, TypeVar, Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar('ModelType')
DomainType = TypeVar('DomainType')

class SqlAlchemyRepository(Repository, Generic[ModelType, DomainType]):
    """SQLAlchemy를 사용한 기본 리포지토리"""
    
    def __init__(self, model: type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session
    
    async def save(self, domain_obj: DomainType) -> None:
        """도메인 객체 저장"""
        db_obj = self._to_db_model(domain_obj)
        self.session.add(db_obj)
        await self.session.flush()
    
    async def find_by_id(self, id: UUID) -> Optional[DomainType]:
        """ID로 조회"""
        query = select(self.model).where(self.model.id == id)
        result = await self.session.execute(query)
        db_obj = result.scalar_one_or_none()
        return self._to_domain(db_obj) if db_obj else None
    
    async def find_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> List[DomainType]:
        """전체 조회 (페이지네이션)"""
        query = select(self.model).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return [self._to_domain(row) for row in result.scalars().all()]
    
    async def exists(self, id: UUID) -> bool:
        """존재 여부 확인"""
        query = select(self.model.id).where(self.model.id == id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None
    
    async def delete(self, id: UUID) -> bool:
        """삭제"""
        query = select(self.model).where(self.model.id == id)
        result = await self.session.execute(query)
        db_obj = result.scalar_one_or_none()
        
        if db_obj:
            await self.session.delete(db_obj)
            return True
        return False
    
    @abstractmethod
    def _to_db_model(self, domain_obj: DomainType) -> ModelType:
        """도메인 → DB 모델 변환"""
        pass
    
    @abstractmethod
    def _to_domain(self, db_obj: ModelType) -> DomainType:
        """DB 모델 → 도메인 변환"""
        pass
```

### 사용자 Repository

```python
# app/infrastructure/persistence/repositories/sql_user_repository.py
from sqlalchemy import select, or_, and_
from app.domain.contexts.user.entities import User
from app.domain.contexts.user.value_objects import Email, UserId
from app.infrastructure.persistence.models import UserModel

class SqlUserRepository(SqlAlchemyRepository[UserModel, User]):
    """사용자 리포지토리 구현"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(UserModel, session)
    
    async def save(self, user: User) -> None:
        await super().save(user)
    
    async def find_by_id(self, user_id: UserId) -> Optional[User]:
        return await super().find_by_id(user_id.value)
    
    async def find_by_email(self, email: Email) -> Optional[User]:
        """이메일로 사용자 조회"""
        query = select(UserModel).where(UserModel.email == email.value)
        result = await self.session.execute(query)
        db_user = result.scalar_one_or_none()
        return self._to_domain(db_user) if db_user else None
    
    async def exists_by_email(self, email: Email) -> bool:
        """이메일 중복 확인"""
        query = select(UserModel.id).where(UserModel.email == email.value)
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None
    
    async def find_active_users(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """활성 사용자 조회"""
        query = select(UserModel).where(
            and_(UserModel.is_active == True, UserModel.is_deleted == False)
        ).offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return [self._to_domain(row) for row in result.scalars().all()]
    
    def _to_db_model(self, user: User) -> UserModel:
        """도메인 → DB 모델 변환"""
        return UserModel(
            id=user.id.value,
            email=user.email.value,
            full_name=user.full_name.value,
            hashed_password=user.hashed_password,
            is_active=user.is_active,
            is_verified=user.is_verified
        )
    
    def _to_domain(self, db_user: UserModel) -> User:
        """DB 모델 → 도메인 변환"""
        return User(
            id=UserId(db_user.id),
            email=Email(db_user.email),
            full_name=FullName(db_user.full_name),
            hashed_password=db_user.hashed_password,
            is_active=db_user.is_active,
            is_verified=db_user.is_verified
        )
```

### 주문 Repository (Eager Loading)

```python
# app/infrastructure/persistence/repositories/sql_order_repository.py
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload, joinedload
from app.domain.contexts.order.aggregates import Order
from app.domain.contexts.order.entities import OrderItem
from app.infrastructure.persistence.models import OrderModel, OrderItemModel

class SqlOrderRepository(SqlAlchemyRepository[OrderModel, Order]):
    """주문 리포지토리 구현"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(OrderModel, session)
    
    async def save(self, order: Order) -> None:
        await super().save(order)
    
    async def find_by_id(self, order_id: UUID) -> Optional[Order]:
        """ID로 조회 (Eager Loading 포함)"""
        query = select(OrderModel).options(
            selectinload(OrderModel.items).selectinload(OrderItemModel.product),
            joinedload(OrderModel.customer)
        ).where(OrderModel.id == order_id)
        
        result = await self.session.execute(query)
        db_order = result.scalar_one_or_none()
        return self._to_domain(db_order) if db_order else None
    
    async def find_by_customer(
        self,
        customer_id: UUID,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Order]:
        """고객별 주문 조회"""
        conditions = [OrderModel.customer_id == customer_id]
        
        if status:
            conditions.append(OrderModel.status == status)
        
        query = select(OrderModel).where(
            and_(*conditions)
        ).offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return [self._to_domain(row) for row in result.scalars().all()]
    
    async def find_pending_orders(self) -> List[Order]:
        """보류 중인 주문 조회 (배치 처리용)"""
        query = select(OrderModel).where(
            OrderModel.status == "PENDING"
        ).options(selectinload(OrderModel.items))
        
        result = await self.session.execute(query)
        return [self._to_domain(row) for row in result.scalars().all()]
    
    def _to_db_model(self, order: Order) -> OrderModel:
        """도메인 → DB 모델 변환"""
        return OrderModel(
            id=order.id.value,
            customer_id=order.customer_id,
            status=order.status.value,
            total_amount=float(order.calculate_total().amount),
            created_at=order.created_at
        )
    
    def _to_domain(self, db_order: OrderModel) -> Order:
        """DB 모델 → 도메인 변환"""
        items = [
            OrderItem(
                id=item.id,
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=Money(item.unit_price)
            )
            for item in db_order.items
        ]
        
        return Order(
            id=OrderId(db_order.id),
            customer_id=db_order.customer_id,
            items=items,
            status=OrderStatus(db_order.status)
        )
```

## Tortoise ORM Repository

### Tortoise 기본 Repository

```python
# app/infrastructure/persistence/repositories/tortoise_base.py
from typing import Generic, TypeVar, Optional, List
from uuid import UUID
from tortoise import Tortoise

ModelType = TypeVar('ModelType')
DomainType = TypeVar('DomainType')

class TortoiseRepository(Repository, Generic[ModelType, DomainType]):
    """Tortoise ORM을 사용한 기본 리포지토리"""
    
    def __init__(self, model: type[ModelType]):
        self.model = model
    
    async def save(self, domain_obj: DomainType) -> None:
        """도메인 객체 저장"""
        db_obj = self._to_db_model(domain_obj)
        await db_obj.save()
    
    async def find_by_id(self, id: UUID) -> Optional[DomainType]:
        """ID로 조회"""
        db_obj = await self.model.filter(id=id).first()
        return self._to_domain(db_obj) if db_obj else None
    
    async def find_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> List[DomainType]:
        """전체 조회 (페이지네이션)"""
        db_objs = await self.model.all().offset(skip).limit(limit)
        return [self._to_domain(obj) for obj in db_objs]
    
    async def exists(self, id: UUID) -> bool:
        """존재 여부 확인"""
        return await self.model.filter(id=id).exists()
    
    async def delete(self, id: UUID) -> bool:
        """삭제"""
        db_obj = await self.model.filter(id=id).first()
        
        if db_obj:
            await db_obj.delete()
            return True
        return False
    
    @abstractmethod
    def _to_db_model(self, domain_obj: DomainType) -> ModelType:
        pass
    
    @abstractmethod
    def _to_domain(self, db_obj: ModelType) -> DomainType:
        pass
```

## 리포지토리 팩토리

```python
# app/infrastructure/persistence/repositories/factory.py
from typing import Dict, Type
from sqlalchemy.ext.asyncio import AsyncSession

class RepositoryFactory:
    """리포지토리 팩토리"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self._repositories: Dict[str, Repository] = {}
    
    def get_repository(self, repository_type: Type[Repository]) -> Repository:
        """리포지토리 인스턴스 반환 (싱글톤)"""
        repository_name = repository_type.__name__
        
        if repository_name not in self._repositories:
            self._repositories[repository_name] = repository_type(self.session)
        
        return self._repositories[repository_name]
    
    def clear_all(self) -> None:
        """모든 캐시된 리포지토리 초기화 (테스트용)"""
        self._repositories.clear()

# 사용 예시
factory = RepositoryFactory(session)

user_repo = factory.get_repository(SqlUserRepository)
order_repo = factory.get_repository(SqlOrderRepository)
```

## 의존성 주입

```python
# app/presentation/api/dependencies.py
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.database import get_db_session
from app.infrastructure.persistence.repositories.sql_user_repository import SqlUserRepository
from app.infrastructure.persistence.repositories.sql_order_repository import SqlOrderRepository

def get_user_repository(
    session: AsyncSession = Depends(get_db_session)
) -> UserRepository:
    return SqlUserRepository(session)

def get_order_repository(
    session: AsyncSession = Depends(get_db_session)
) -> OrderRepository:
    return SqlOrderRepository(session)
```

## 요약

| ORM | 장점 | 단점 |
|-----|--------|--------|
| **SQLAlchemy** | 성능 우수, Eager Loading 지원 | 복잡한 쿼리 작성 필요 |
| **Tortoise ORM** | 사용 간편, 비동기 기본 | SQLAlchemy만큼 성능 우수하지 않음 |
| **MongoDB** | 유연한 스키마 | 트랜잭션 지원 제한적 |

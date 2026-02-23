# ERD 및 스키마 설계 가이드

> PostgreSQL + SQLAlchemy을 활용한 데이터베이스 스키마 설계 및 ERD 작성 표준

## 목차

1. [개요](#개요)
2. [ERD 설계 원칙](#1-erd-설계-원칙)
3. [정규화 전략](#2-정규화-전략)
4. [PostgreSQL 테이블 설계](#3-postgresql-테이블-설계)
5. [SQLAlchemy 모델 패턴](#4-sqlalchemy-모델-패턴)
6. [관계(Relationship) 패턴](#5-관계relationship-패턴)
7. [인덱스 설계](#6-인덱스-설계)
8. [감사(Audit) 컬럼 패턴](#7-감사audit-컬럼-패턴)
9. [명명 규칙](#8-명명-규칙)

---

## 개요

### 설계 원칙

| 원칙 | 설명 |
|------|------|
| **데이터 무결성** | 제약조건으로 데이터 일관성 보장 |
| **확장성** | 비즈니스 변화에 유연하게 대응 |
| **성능** | 쿼리 패턴에 맞는 인덱스 설계 |
| **가독성** | 명확한 명명 규칙과 문서화 |

---

## 1. ERD 설계 원칙

### 엔터티 관계 패턴

#### 1:1 관계 (One-to-One)

```
┌─────────────┐       ┌─────────────┐
│   users     │ 1   1 │ user_profiles│
│─────────────│───────│─────────────│
│ id (PK)     │       │ id (PK)     │
│ email       │       │ user_id (FK)│
│ password    │       │ bio         │
└─────────────┘       │ avatar_url  │
                      └─────────────┘
```

```python
# SQLAlchemy 구현
class User(Base):
    __tablename__ = "users"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    
    # 1:1 관계
    profile: Mapped["UserProfile | None"] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )


class UserProfile(Base):
    __tablename__ = "user_profiles"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,  # 1:1 보장
        nullable=False
    )
    bio: Mapped[str | None] = mapped_column(Text)
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    
    user: Mapped["User"] = relationship(back_populates="profile")
```

#### 1:N 관계 (One-to-Many)

```
┌─────────────┐       ┌─────────────┐
│   users     │ 1   N │   orders    │
│─────────────│───────│─────────────│
│ id (PK)     │       │ id (PK)     │
│ email       │       │ user_id (FK)│
└─────────────┘       │ total       │
                      └─────────────┘
```

```python
class User(Base):
    __tablename__ = "users"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    
    # 1:N 관계
    orders: Mapped[list["Order"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="Order.created_at.desc()"
    )


class Order(Base):
    __tablename__ = "orders"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    
    user: Mapped["User"] = relationship(back_populates="orders")
```

#### N:M 관계 (Many-to-Many)

```
┌─────────────┐       ┌─────────────────┐       ┌─────────────┐
│   orders    │ N   N │  order_items    │ N   N │   products  │
│─────────────│───────│─────────────────│───────│─────────────│
│ id (PK)     │       │ order_id (FK)   │       │ id (PK)     │
│ user_id     │       │ product_id (FK) │       │ name        │
└─────────────┘       │ quantity        │       │ price       │
                      │ unit_price      │       └─────────────┘
                      └─────────────────┘
```

```python
# Association Object 패턴 (추가 데이터 포함)
class Order(Base):
    __tablename__ = "orders"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    
    order_items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan"
    )


class Product(Base):
    __tablename__ = "products"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    
    order_items: Mapped[list["OrderItem"]] = relationship(
        back_populates="product"
    )


class OrderItem(Base):
    """연결 엔터티 - 추가 데이터 보관"""
    __tablename__ = "order_items"
    
    order_id: Mapped[UUID] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True
    )
    product_id: Mapped[UUID] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        primary_key=True
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="주문 시점의 상품 가격"
    )
    
    order: Mapped["Order"] = relationship(back_populates="order_items")
    product: Mapped["Product"] = relationship(back_populates="order_items")
```

---

## 2. 정규화 전략

### 정규화 수준

| 수준 | 목표 | 규칙 |
|------|------|------|
| **1NF** | 원자성 | 각 컬럼은 하나의 값만 저장 |
| **2NF** | 부분 함수 종속 제거 | 복합키의 일부에만 종속된 속성 제거 |
| **3NF** | 이행 함수 종속 제거 | PK가 아닌 컬럼에 종속된 속성 제거 |
| **BCNF** | 결정자 함수 종속 | 모든 결정자가 후보키 |

### 비정규화 전략 (성능 최적화)

```python
# 비정규화 예시: 주문에 총 금액 캐싱
class Order(Base):
    __tablename__ = "orders"
    
    id: Mapped[UUID] = mapped_column(primary_key=True)
    
    # 비정규화: 계산 가능하지만 조회 성능을 위해 저장
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        comment="order_items 합계 (비정규화)"
    )
    item_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        comment="주문 상품 수 (비정규화)"
    )
    
    order_items: Mapped[list["OrderItem"]] = relationship()
    
    def recalculate_totals(self) -> None:
        """비정규화 필드 재계산"""
        self.total_amount = sum(
            item.quantity * item.unit_price 
            for item in self.order_items
        )
        self.item_count = len(self.order_items)
```

---

## 3. PostgreSQL 테이블 설계

### 기본 테이블 템플릿

```python
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4
from typing import Annotated

from sqlalchemy import String, Text, Numeric, Boolean, DateTime
from sqlalchemy import ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

# 재사용 가능한 타입 정의
int_pk = Annotated[int, mapped_column(primary_key=True)]
uuid_pk = Annotated[UUID, mapped_column(primary_key=True, default=uuid4)]
timestamp = Annotated[datetime, mapped_column(DateTime(timezone=True))]
soft_delete = Annotated[bool, mapped_column(Boolean, default=False, index=True)]


class BaseModel(Base):
    """모든 모델의 기본 클래스"""
    __abstract__ = True
    
    id: Mapped[uuid_pk]
    created_at: Mapped[timestamp] = mapped_column(
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[timestamp] = mapped_column(
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    is_deleted: Mapped[soft_delete] = mapped_column(
        default=False,
        index=True
    )
```

### Primary Key 전략

```python
# UUID v4 (권장)
class User(Base):
    __tablename__ = "users"
    
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()")
    )

# IDENTITY (PostgreSQL 10+)
class LegacyModel(Base):
    __tablename__ = "legacy_table"
    
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # 또는
    # id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
```

### JSON/JSONB 컬럼 활용

```python
from sqlalchemy.dialects.postgresql import JSONB

class Product(Base):
    __tablename__ = "products"
    
    id: Mapped[uuid_pk]
    name: Mapped[str] = mapped_column(String(200))
    
    # JSONB for flexible attributes
    attributes: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        comment="제품 속성 (유연한 스키마)"
    )
    
    # JSONB for localized content
    translations: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        comment="다국어 번역 {ko: {...}, en: {...}}"
    )

# JSONB 쿼리 예시
# SELECT * FROM products WHERE attributes->>'color' = 'red'
# SELECT * FROM products WHERE attributes @> '{"brand": "Nike"}'
```

---

## 4. SQLAlchemy 모델 패턴

### Declarative Base 설정

```python
# infrastructure/database/base.py
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID as PG_UUID


class Base(DeclarativeBase):
    """모든 모델의 기본 클래스"""
    pass


class TimestampMixin:
    """생성/수정 시간 Mixin"""
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


class SoftDeleteMixin:
    """Soft Delete Mixin"""
    is_deleted: Mapped[bool] = mapped_column(
        default=False,
        index=True
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    
    def soft_delete(self) -> None:
        self.is_deleted = True
        self.deleted_at = datetime.utcnow()


class AuditableMixin:
    """감사 Mixin"""
    created_by: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        nullable=True
    )
    updated_by: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        nullable=True
    )


# 조합하여 사용
class BaseEntity(Base, TimestampMixin, SoftDeleteMixin, AuditableMixin):
    """완전한 기능을 갖춘 기본 엔터티"""
    __abstract__ = True
    
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
```

### 모델 상속 패턴

#### 1. Single Table Inheritance

```python
from sqlalchemy import String
from sqlalchemy.orm import mapped_column, Mapped

class Notification(Base):
    """단일 테이블 상속"""
    __tablename__ = "notifications"
    
    id: Mapped[uuid_pk]
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    
    # Discriminator column
    notification_type: Mapped[str] = mapped_column(String(50))
    
    __mapper_args__ = {
        "polymorphic_on": notification_type,
        "polymorphic_identity": "base"
    }


class EmailNotification(Notification):
    """이메일 알림"""
    __mapper_args__ = {"polymorphic_identity": "email"}
    
    email_address: Mapped[str] = mapped_column(String(255))
    subject: Mapped[str] = mapped_column(String(200))


class PushNotification(Notification):
    """푸시 알림"""
    __mapper_args__ = {"polymorphic_identity": "push"}
    
    device_token: Mapped[str] = mapped_column(String(500))
    title: Mapped[str] = mapped_column(String(100))
```

#### 2. Joined Table Inheritance

```python
class Payment(Base):
    """조인 테이블 상속"""
    __tablename__ = "payments"
    
    id: Mapped[uuid_pk]
    order_id: Mapped[UUID] = mapped_column(ForeignKey("orders.id"))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    
    payment_type: Mapped[str] = mapped_column(String(50))
    
    __mapper_args__ = {
        "polymorphic_on": payment_type,
        "polymorphic_identity": "base"
    }


class CreditCardPayment(Payment):
    __tablename__ = "credit_card_payments"
    
    id: Mapped[UUID] = mapped_column(
        ForeignKey("payments.id"),
        primary_key=True
    )
    card_last_four: Mapped[str] = mapped_column(String(4))
    card_brand: Mapped[str] = mapped_column(String(20))
    
    __mapper_args__ = {"polymorphic_identity": "credit_card"}


class BankTransferPayment(Payment):
    __tablename__ = "bank_transfer_payments"
    
    id: Mapped[UUID] = mapped_column(
        ForeignKey("payments.id"),
        primary_key=True
    )
    bank_name: Mapped[str] = mapped_column(String(100))
    account_number: Mapped[str] = mapped_column(String(50))
    
    __mapper_args__ = {"polymorphic_identity": "bank_transfer"}
```

---

## 5. 관계(Relationship) 패턴

### Cascade 옵션

```python
# Cascade 옵션 매트릭스
"""
cascade="all"           # save-update + merge + refresh-expire + delete
cascade="all, delete"   # all + delete (DB 레벨 삭제)
cascade="all, delete-orphan"  # all + delete + orphan 삭제
cascade="save-update"   # 부모 저장 시 자식도 저장
cascade="merge"         # 부자 관계 병합
"""

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[uuid_pk]
    
    # 강한 연관: 사용자 삭제 시 프로필도 삭제
    profile: Mapped["UserProfile | None"] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        single_parent=True
    )
    
    # 약한 연관: 사용자 삭제 시 주문은 보존
    orders: Mapped[list["Order"]] = relationship(
        back_populates="user",
        cascade="save-update, merge"  # delete 제외
    )
```

### Eager Loading 전략

```python
from sqlalchemy.orm import selectinload, joinedload, subqueryload

# 1. selectinload (권장) - IN 쿼리 사용
async def get_user_with_orders(user_id: UUID):
    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.orders))
    )
    result = await session.execute(stmt)
    return result.scalar_one()

# 2. joinedload - JOIN 사용 (1:1, N:1에 적합)
async def get_order_with_user(order_id: UUID):
    stmt = (
        select(Order)
        .where(Order.id == order_id)
        .options(joinedload(Order.user))
    )
    result = await session.execute(stmt)
    return result.scalar_one()

# 3. 중첩 로딩
async def get_order_full(order_id: UUID):
    stmt = (
        select(Order)
        .where(Order.id == order_id)
        .options(
            joinedload(Order.user),
            selectinload(Order.order_items)
            .joinedload(OrderItem.product)
        )
    )
    result = await session.execute(stmt)
    return result.unique().scalar_one()
```

---

## 6. 인덱스 설계

### 인덱스 명명 규칙

```
{인덱스타입}_{테이블명}_{컬럼명들}

예시:
idx_users_email              # 단일 컬럼 인덱스
idx_users_name_email         # 복합 인덱스
uq_users_email               # 유니크 인덱스
idx_orders_user_created      # 조회 패턴 기반 복합 인덱스
```

### 인덱스 패턴

```python
from sqlalchemy import Index

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[uuid_pk]
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), index=True)
    created_at: Mapped[datetime] = mapped_column(index=True)
    
    __table_args__ = (
        # 복합 인덱스 (WHERE + ORDER BY)
        Index("idx_users_status_created", status, created_at.desc()),
        
        # 부분 인덱스 (PostgreSQL)
        Index(
            "idx_users_active",
            email,
            postgresql_where=(status == "active")
        ),
        
        # 표현식 인덱스
        Index(
            "idx_users_email_lower",
            func.lower(email),
            postgresql_using="btree"
        ),
    )


class Order(Base):
    __tablename__ = "orders"
    
    id: Mapped[uuid_pk]
    user_id: Mapped[UUID] = mapped_column(index=True)
    status: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime]
    
    __table_args__ = (
        # GIN 인덱스 (JSONB, 배열)
        Index("idx_orders_metadata", "metadata", postgresql_using="gin"),
        
        # 복합 인덱스 (커버링 인덱스)
        Index(
            "idx_orders_user_status_created",
            user_id,
            status,
            created_at.desc()
        ),
    )
```

### 인덱스 설계 체크리스트

- [ ] WHERE 절에 자주 사용되는 컬럼
- [ ] JOIN 조건에 사용되는 컬럼
- [ ] ORDER BY에 사용되는 컬럼
- [ ] 선택도가 높은 컬럼 우선
- [ ] 복합 인덱스 순서 고려 (equality → range)
- [ ] 과도한 인덱싱 피하기 (쓰기 성능 저하)

---

## 7. 감사(Audit) 컬럼 패턴

### 표준 감사 컬럼

```python
from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, String, Boolean, event
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.declarative import declared_attr


class Auditable:
    """감사 컬럼 Mixin"""
    
    @declared_attr
    def created_at(cls) -> Mapped[datetime]:
        return mapped_column(
            DateTime(timezone=True),
            server_default=func.now(),
            nullable=False
        )
    
    @declared_attr
    def updated_at(cls) -> Mapped[datetime]:
        return mapped_column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=False
        )
    
    @declared_attr
    def created_by(cls) -> Mapped[UUID | None]:
        return mapped_column(PG_UUID(as_uuid=True), nullable=True)
    
    @declared_attr
    def updated_by(cls) -> Mapped[UUID | None]:
        return mapped_column(PG_UUID(as_uuid=True), nullable=True)


class SoftDeletable:
    """Soft Delete Mixin"""
    
    @declared_attr
    def is_deleted(cls) -> Mapped[bool]:
        return mapped_column(Boolean, default=False, index=True)
    
    @declared_attr
    def deleted_at(cls) -> Mapped[datetime | None]:
        return mapped_column(DateTime(timezone=True), nullable=True)
    
    @declared_attr
    def deleted_by(cls) -> Mapped[UUID | None]:
        return mapped_column(PG_UUID(as_uuid=True), nullable=True)
    
    def soft_delete(self, deleted_by: UUID | None = None) -> None:
        """Soft delete 실행"""
        self.is_deleted = True
        self.deleted_at = datetime.utcnow()
        self.deleted_by = deleted_by
    
    def restore(self) -> None:
        """Soft delete 복구"""
        self.is_deleted = False
        self.deleted_at = None
        self.deleted_by = None


# Soft Delete 쿼리 필터
from sqlalchemy import event
from sqlalchemy.orm import Session

@event.listens_for(Session, "do_orm_execute")
def filter_soft_deleted(execute_state):
    """자동으로 soft delete 필터 적용"""
    if execute_state.is_select:
        for entity in execute_state.select_statement.column_fields:
            if hasattr(entity, "is_deleted"):
                execute_state.select_statement = execute_state.select_statement.where(
                    entity.is_deleted == False
                )
```

---

## 8. 명명 규칙

### 테이블 명명

| 규칙 | 예시 | 설명 |
|------|------|------|
| 복수형 사용 | `users`, `orders` | 엔터티 컬렉션 의미 |
| snake_case | `order_items` | PostgreSQL 표준 |
| 접두사 금지 | `tbl_users` ❌ | 불필요한 접두사 제거 |
| 예약어 회피 | `user` ❌ → `users` | SQL 예약어 충돌 방지 |

### 컬럼 명명

```python
class User(Base):
    __tablename__ = "users"
    
    # 기본 컬럼
    id: Mapped[UUID]           # PK
    email: Mapped[str]         # 속성명
    
    # 외래키
    role_id: Mapped[UUID]      # FK: {참조테이블단수}_id
    
    # 불리언
    is_active: Mapped[bool]    # is_{상태}
    has_verified: Mapped[bool] # has_{속성}
    
    # 타임스탬프
    created_at: Mapped[datetime]   # {동작}_at
    updated_at: Mapped[datetime]
    deleted_at: Mapped[datetime | None]
    
    # 금액
    total_amount: Mapped[Decimal]  # {의미}_amount
    unit_price: Mapped[Decimal]    # {의미}_price
```

### 제약조건 명명

```python
class Order(Base):
    __tablename__ = "orders"
    
    id: Mapped[uuid_pk]
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    order_number: Mapped[str] = mapped_column(
        String(50),
        unique=True
    )
    
    __table_args__ = (
        # Check 제약조건
        CheckConstraint(
            "total_amount >= 0",
            name="ck_orders_total_positive"
        ),
        
        # Unique 제약조건
        UniqueConstraint(
            "order_number",
            name="uq_orders_order_number"
        ),
    )
```

### 제약조건 명명 템플릿

```
PK: {테이블}_pkey
FK: fk_{테이블}_{참조테이블}_{컬럼}
UQ: uq_{테이블}_{컬럼들}
CK: ck_{테이블}_{조건설명}
IX: idx_{테이블}_{컬럼들}
```

---

## 요약 체크리스트

### ERD 설계

- [ ] 모든 관계가 명확히 정의됨
- [ ] 카디널리티가 표시됨
- [ ] 정규화 수준이 적절함
- [ ] 비정규화가 필요한 곳에 적용됨

### 테이블 설계

- [ ] 적절한 PK 전략 선택
- [ ] FK 제약조건 설정
- [ ] 인덱스 전략 수립
- [ ] 감사 컬럼 포함

### SQLAlchemy 모델

- [ ] 관계 cascade 설정
- [ ] Eager loading 전략
- [ ] Mixin 활용
- [ ] 명명 규칙 준수

---

## 버전 정보

| 항목 | 값 |
|------|-----|
| 생성일 | 2026-02-23 |
| 버전 | 1.0.0 |
| 기반 | PostgreSQL 15+, SQLAlchemy 2.0+ |

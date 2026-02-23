# 데이터베이스 연결 패턴

> FastAPI에서의 데이터베이스 연결 및 ORM 패턴

## SQLAlchemy 2.0 비동기 설정

### 1. 기본 설정

```python
# app/db/database.py
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker
)
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/dbname"

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

class Base(DeclarativeBase):
    pass
```

### 2. 세션 관리

```python
from typing import AsyncGenerator
from fastapi import Depends

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

## 모델 정의

### 1. 기본 모델

```python
# app/models/user.py
from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
import uuid

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(default=True)
    is_superuser: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime | None] = mapped_column(onupdate=datetime.utcnow)
    
    # 관계
    orders: Mapped[list["Order"]] = relationship(back_populates="user")
```

### 2. 믹스인 패턴

```python
class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        onupdate=datetime.utcnow,
        nullable=True
    )

class SoftDeleteMixin:
    is_deleted: Mapped[bool] = mapped_column(default=False)
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)

class User(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"
    # ...
```

## 리포지토리 패턴

### 1. 기본 리포지토리

```python
# app/repositories/base.py
from typing import Generic, TypeVar, Type
from sqlalchemy import select

ModelType = TypeVar("ModelType", bound=Base)

class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session
    
    async def get(self, id: Any) -> ModelType | None:
        query = select(self.model).where(self.model.id == id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[ModelType]:
        query = select(self.model).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def create(self, obj_in: dict) -> ModelType:
        db_obj = self.model(**obj_in)
        self.session.add(db_obj)
        await self.session.flush()
        await self.session.refresh(db_obj)
        return db_obj
    
    async def update(
        self,
        db_obj: ModelType,
        obj_in: dict
    ) -> ModelType:
        for field, value in obj_in.items():
            setattr(db_obj, field, value)
        await self.session.flush()
        await self.session.refresh(db_obj)
        return db_obj
    
    async def delete(self, id: Any) -> bool:
        query = delete(self.model).where(self.model.id == id)
        result = await self.session.execute(query)
        return result.rowcount > 0
```

### 2. 특화 리포지토리

```python
# app/repositories/user.py
class UserRepository(BaseRepository[User]):
    def __init__(self, session: AsyncSession):
        super().__init__(User, session)
    
    async def get_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def get_by_username(self, username: str) -> User | None:
        query = select(User).where(User.username == username)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def search(
        self,
        query_str: str,
        skip: int = 0,
        limit: int = 100
    ) -> list[User]:
        query = select(User).where(
            or_(
                User.username.ilike(f"%{query_str}%"),
                User.email.ilike(f"%{query_str}%")
            )
        ).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())
```

### 3. 리포지토리 의존성

```python
# app/dependencies.py
def get_user_repository(
    db: AsyncSession = Depends(get_db)
) -> UserRepository:
    return UserRepository(db)

# 사용
@router.get("/users/{user_id}")
async def get_user(
    user_id: UUID,
    repo: UserRepository = Depends(get_user_repository)
):
    user = await repo.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
```

## 트랜잭션 관리

### 1. 서비스 레이어 트랜잭션

```python
# app/services/order.py
class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        product_repo: ProductRepository,
        db: AsyncSession
    ):
        self.order_repo = order_repo
        self.product_repo = product_repo
        self.db = db
    
    async def create_order(
        self,
        user_id: UUID,
        items: list[OrderItemCreate]
    ) -> Order:
        try:
            # 재고 확인
            for item in items:
                product = await self.product_repo.get(item.product_id)
                if product.stock < item.quantity:
                    raise ValueError(f"Insufficient stock for {product.name}")
            
            # 주문 생성
            order = await self.order_repo.create({
                "user_id": user_id,
                "status": "pending"
            })
            
            # 재고 차감
            for item in items:
                await self.product_repo.decrease_stock(
                    item.product_id,
                    item.quantity
                )
            
            await self.db.commit()
            return order
            
        except Exception as e:
            await self.db.rollback()
            raise
```

### 2. 중첩 트랜잭션 (SAVEPOINT)

```python
async def complex_operation(db: AsyncSession):
    async with db.begin_nested():  # SAVEPOINT
        # 작업 1
        await db.execute(...)
        
        try:
            async with db.begin_nested():  # 중첩 SAVEPOINT
                # 작업 2 (실패 가능)
                await db.execute(...)
        except Exception:
            pass  # 작업 2 실패 무시
```

## 마이그레이션 (Alembic)

### 1. 설정

```python
# alembic/env.py
from app.db.database import Base
from app.models import *  # 모든 모델 import

target_metadata = Base.metadata
```

### 2. 마이그레이션 생성

```bash
# 자동 생성
alembic revision --autogenerate -m "Add user table"

# 수동 생성
alembic revision -m "Add index to email"

# 적용
alembic upgrade head

# 롤백
alembic downgrade -1
```

### 3. 마이그레이션 파일 예시

```python
# versions/001_add_user_table.py
def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('username', sa.String(50), nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('username')
    )
    op.create_index('ix_users_email', 'users', ['email'])

def downgrade() -> None:
    op.drop_index('ix_users_email', table_name='users')
    op.drop_table('users')
```

## 성능 최적화

### 1. Eager Loading

```python
from sqlalchemy.orm import selectinload, joinedload

# N+1 문제 방지
query = select(User).options(
    selectinload(User.orders).selectinload(Order.items)
)

# JOIN으로 한 번에 조회
query = select(User).options(
    joinedload(User.profile)
)
```

### 2. 벌크 연산

```python
# 벌크 삽입
await session.execute(
    insert(User).values([
        {"email": "user1@example.com", "username": "user1"},
        {"email": "user2@example.com", "username": "user2"}
    ])
)

# 벌크 업데이트
await session.execute(
    update(User)
    .where(User.is_active == False)
    .values(status="inactive")
)
```

### 3. 연결 풀 최적화

```python
engine = create_async_engine(
    DATABASE_URL,
    pool_size=10,           # 기본 연결 수
    max_overflow=20,        # 추가 허용 연결 수
    pool_pre_ping=True,     # 연결 상태 확인
    pool_recycle=3600       # 연결 재사용 시간 (초)
)
```

## 모범 사례

### ✅ DO

```python
# 리포지토리 패턴 사용
class UserRepository(BaseRepository[User]):
    async def get_by_email(self, email: str) -> User | None:
        ...

# Eager Loading
query = select(User).options(selectinload(User.orders))

# 세션 생명주기 관리
async with AsyncSessionLocal() as session:
    ...
```

### ❌ DON'T

```python
# 서비스에서 직접 쿼리
@router.get("/users")
async def get_users(db: AsyncSession = Depends(get_db)):
    query = select(User)  # Bad: 리포지토리 사용

# N+1 문제
users = await repo.get_all()
for user in users:
    orders = await order_repo.get_by_user(user.id)  # N+1

# 글로벌 세션
db_session = AsyncSessionLocal()  # Bad: 요청별 세션 사용
```

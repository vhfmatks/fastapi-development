# SQL 및 쿼리 작성 표준

> PostgreSQL + SQLAlchemy을 활용한 SQL 쿼리 작성 및 최적화 가이드

## 목차

1. [SQL 쿼리 작성 표준](#1-sql-쿼리-작성-표준)
2. [JOIN 모범 사례](#2-join-모범-사례)
3. [쿼리 성능 가이드라인](#3-쿼리-성능-가이드라인)
4. [SQLAlchemy 쿼리 패턴](#4-sqlalchemy-쿼리-패턴)
5. [트랜잭션 관리](#5-트랜잭션-관리)
6. [페이지네이션 전략](#6-페이지네이션-전략)
7. [보안 고려사항](#7-보안-고려사항)

---

## 1. SQL 쿼리 작성 표준

### SELECT 문 패턴

```sql
-- ✅ 권장: 명시적 컬럼 지정
SELECT 
    u.id,
    u.email,
    u.name,
    u.created_at
FROM users u
WHERE u.is_deleted = false
ORDER BY u.created_at DESC
LIMIT 100;

-- ❌ 비권장: SELECT *
SELECT * FROM users;  -- 불필요한 데이터 전송
```

### 서브쿼리 vs CTE

```sql
-- ❌ 복잡한 서브쿼리
SELECT *
FROM orders
WHERE user_id IN (
    SELECT id FROM users WHERE status = 'active'
);

-- ✅ CTE (Common Table Expression) 사용
WITH active_users AS (
    SELECT id
    FROM users
    WHERE status = 'active'
    AND is_deleted = false
)
SELECT 
    o.id,
    o.total_amount,
    o.created_at
FROM orders o
INNER JOIN active_users au ON o.user_id = au.id
ORDER BY o.created_at DESC;

-- ✅ 복잡한 쿼리에 여러 CTE 사용
WITH 
active_users AS (
    SELECT id, email
    FROM users
    WHERE status = 'active'
),
recent_orders AS (
    SELECT 
        user_id,
        COUNT(*) as order_count,
        SUM(total_amount) as total_spent
    FROM orders
    WHERE created_at > NOW() - INTERVAL '30 days'
    GROUP BY user_id
)
SELECT 
    au.email,
    COALESCE(ro.order_count, 0) as recent_orders,
    COALESCE(ro.total_spent, 0) as total_spent
FROM active_users au
LEFT JOIN recent_orders ro ON au.id = ro.user_id;
```

### 윈도우 함수 활용

```sql
-- 순위 계산
SELECT 
    id,
    user_id,
    total_amount,
    ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC) as order_rank
FROM orders;

-- 누적 합계
SELECT 
    id,
    created_at,
    amount,
    SUM(amount) OVER (ORDER BY created_at) as running_total
FROM payments;

-- 이전 값 참조
SELECT 
    id,
    status,
    created_at,
    LAG(status) OVER (ORDER BY created_at) as prev_status
FROM order_status_history;
```

---

## 2. JOIN 모범 사례

### JOIN 타입 선택 가이드

| JOIN 타입 | 사용 시나리오 |
|-----------|---------------|
| **INNER JOIN** | 양쪽 테이블 모두 데이터가 있는 경우 |
| **LEFT JOIN** | 왼쪽 테이블 기준, 오른쪽은 없어도 됨 |
| **RIGHT JOIN** | 거의 사용 안 함 (LEFT JOIN으로 변환) |
| **FULL OUTER JOIN** | 양쪽 모두 없어도 모든 행 필요 |
| **CROSS JOIN** | 모든 조합 (드물게 사용) |

### JOIN 패턴

```sql
-- ✅ INNER JOIN: 기본 패턴
SELECT 
    o.id as order_id,
    o.total_amount,
    u.email as user_email
FROM orders o
INNER JOIN users u ON o.user_id = u.id
WHERE o.status = 'completed';

-- ✅ LEFT JOIN: 관련 데이터가 없어도 포함
SELECT 
    u.id,
    u.email,
    COUNT(o.id) as order_count,
    COALESCE(SUM(o.total_amount), 0) as total_spent
FROM users u
LEFT JOIN orders o ON u.id = o.user_id AND o.status != 'cancelled'
GROUP BY u.id, u.email;

-- ✅ 다중 테이블 JOIN
SELECT 
    o.id as order_id,
    u.email as customer_email,
    p.name as product_name,
    oi.quantity,
    oi.unit_price
FROM orders o
INNER JOIN users u ON o.user_id = u.id
INNER JOIN order_items oi ON o.id = oi.order_id
INNER JOIN products p ON oi.product_id = p.id
WHERE o.created_at > NOW() - INTERVAL '7 days';

-- ✅ SELF JOIN: 계층 구조
SELECT 
    e.name as employee_name,
    m.name as manager_name
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.id;
```

---

## 3. 쿼리 성능 가이드라인

### 인덱스 활용 패턴

```sql
-- ✅ 인덱스 활용: WHERE 절
-- idx_users_status_created 인덱스 존재 시
SELECT * FROM users
WHERE status = 'active'
ORDER BY created_at DESC
LIMIT 20;

-- ✅ 인덱스 활용: 복합 인덱스
-- idx_orders_user_status_created (user_id, status, created_at DESC)
SELECT * FROM orders
WHERE user_id = '123'
AND status = 'completed'
ORDER BY created_at DESC;

-- ❌ 인덱스 미활용: 함수 사용
SELECT * FROM users
WHERE LOWER(email) = 'test@example.com';  -- 인덱스 무시

-- ✅ 인덱스 활용: 표현식 인덱스 또는 앱에서 처리
SELECT * FROM users
WHERE email = 'test@example.com';  -- 앱에서 lower 처리
```

### N+1 문제 해결

```sql
-- ❌ N+1 문제 발생
-- 각 주문마다 사용자 조회
SELECT * FROM orders;  -- 100개 주문
-- 그 다음 100번의 사용자 조회
SELECT * FROM users WHERE id = ?;  -- x100

-- ✅ JOIN으로 해결
SELECT 
    o.*,
    u.email,
    u.name
FROM orders o
INNER JOIN users u ON o.user_id = u.id;

-- ✅ IN 절로 일괄 조회
-- 1. 주문 조회
SELECT id, user_id FROM orders WHERE ...;
-- 2. 사용자 일괄 조회
SELECT * FROM users WHERE id IN (1, 2, 3, ..., 100);
```

### 대량 데이터 처리

```sql
-- ✅ 배치 INSERT
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES 
    (1, 101, 2, 10000),
    (1, 102, 1, 25000),
    (1, 103, 3, 5000);

-- ✅ UPSERT (INSERT ON CONFLICT)
INSERT INTO user_preferences (user_id, key, value)
VALUES ('123', 'theme', 'dark')
ON CONFLICT (user_id, key) 
DO UPDATE SET value = EXCLUDED.value, updated_at = NOW();

-- ✅ COPY (대량 데이터)
-- PostgreSQL COPY 명령어로 대량 데이터 가져오기
```

---

## 4. SQLAlchemy 쿼리 패턴

### Core vs ORM 선택

```python
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import Session, selectinload, joinedload

# ✅ ORM: 비즈니스 로직이 복잡한 경우
async def get_user_with_orders(user_id: UUID) -> User | None:
    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.orders))
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

# ✅ Core: 단순 조회, 성능 중요
async def get_active_user_count() -> int:
    stmt = (
        select(func.count(User.id))
        .where(User.status == "active")
        .where(User.is_deleted == false())
    )
    result = await session.execute(stmt)
    return result.scalar()
```

### 로딩 전략

```python
from sqlalchemy.orm import (
    selectinload,    # IN 쿼리 (1:N, N:M 권장)
    joinedload,      # JOIN (1:1, N:1 권장)
    subqueryload,    # 서브쿼리
    raiseload,       # Lazy loading 방지
)

# ✅ selectinload: 1:N 관계
async def get_users_with_orders():
    stmt = (
        select(User)
        .options(selectinload(User.orders))
    )
    # SQL: SELECT * FROM users;
    #      SELECT * FROM orders WHERE user_id IN (...);

# ✅ joinedload: N:1 관계
async def get_orders_with_users():
    stmt = (
        select(Order)
        .options(joinedload(Order.user))
    )
    # SQL: SELECT orders.*, users.* FROM orders JOIN users ...

# ✅ 중첩 로딩
async def get_orders_full():
    stmt = (
        select(Order)
        .options(
            joinedload(Order.user),
            selectinload(Order.order_items)
            .joinedload(OrderItem.product)
        )
    )

# ✅ Lazy loading 방지
async def get_users_safe():
    stmt = (
        select(User)
        .options(raiseload(User.orders))  # 접근 시 에러
    )
```

### 필터링 패턴

```python
from sqlalchemy import and_, or_, not_
from datetime import datetime

# ✅ 기본 필터
stmt = select(User).where(User.status == "active")

# ✅ 복합 조건
stmt = select(User).where(
    and_(
        User.status == "active",
        User.created_at > datetime(2024, 1, 1),
        or_(
            User.role == "admin",
            User.role == "moderator"
        )
    )
)

# ✅ IN 절
stmt = select(User).where(User.status.in_(["active", "pending"]))

# ✅ LIKE / ILIKE
stmt = select(User).where(User.email.ilike("%@gmail.com"))

# ✅ NULL 체크
stmt = select(User).where(User.deleted_at.is_(None))

# ✅ 동적 필터
def build_user_filters(
    status: str | None = None,
    role: str | None = None,
    created_after: datetime | None = None
):
    filters = []
    if status:
        filters.append(User.status == status)
    if role:
        filters.append(User.role == role)
    if created_after:
        filters.append(User.created_at > created_after)
    return and_(*filters) if filters else true()

stmt = select(User).where(build_user_filters(status="active"))
```

### 집계 쿼리

```python
from sqlalchemy import func

# ✅ COUNT
async def count_active_users() -> int:
    stmt = select(func.count(User.id)).where(User.status == "active")
    result = await session.execute(stmt)
    return result.scalar()

# ✅ GROUP BY
async def get_user_order_counts():
    stmt = (
        select(
            User.id,
            User.email,
            func.count(Order.id).label("order_count"),
            func.sum(Order.total_amount).label("total_spent")
        )
        .outerjoin(Order, User.id == Order.user_id)
        .group_by(User.id, User.email)
        .having(func.count(Order.id) > 0)
    )
    result = await session.execute(stmt)
    return result.all()

# ✅ 집계 with 필터
async def get_monthly_revenue(year: int):
    stmt = (
        select(
            func.extract('month', Order.created_at).label('month'),
            func.sum(Order.total_amount).label('revenue')
        )
        .where(
            and_(
                func.extract('year', Order.created_at) == year,
                Order.status == 'completed'
            )
        )
        .group_by(func.extract('month', Order.created_at))
        .order_by(func.extract('month', Order.created_at))
    )
```

---

## 5. 트랜잭션 관리

### 격리 수준

```python
from sqlalchemy import isolation_level

# ✅ READ COMMITTED (기본값)
# 커밋된 데이터만 읽기
engine = create_async_engine(
    DATABASE_URL,
    isolation_level="READ COMMITTED"
)

# ✅ REPEATABLE READ
# 동일 트랜잭션 내에서 일관된 읽기
engine = create_async_engine(
    DATABASE_URL,
    isolation_level="REPEATABLE READ"
)

# ✅ SERIALIZABLE
# 가장 엄격, 동시성 낮음
engine = create_async_engine(
    DATABASE_URL,
    isolation_level="SERIALIZABLE"
)
```

### 트랜잭션 패턴

```python
from contextlib import asynccontextmanager

# ✅ 기본 트랜잭션
async def create_order(order_data: OrderCreate):
    async with session.begin():
        order = Order(**order_data.dict())
        session.add(order)
        # 자동 커밋

# ✅ 명시적 커밋/롤백
async def transfer_points(from_id: UUID, to_id: UUID, amount: int):
    async with session.begin():
        # 출금
        from_user = await session.get(User, from_id)
        if from_user.points < amount:
            raise InsufficientPointsError()
        from_user.points -= amount
        
        # 입금
        to_user = await session.get(User, to_id)
        to_user.points += amount
        
        # 로그
        session.add(PointTransfer(from_user=from_id, to_user=to_id, amount=amount))
        
    # 자동 커밋

# ✅ Savepoint
async def create_order_with_items(order_data: OrderCreate):
    async with session.begin():
        # 주문 생성
        order = Order(...)
        session.add(order)
        await session.flush()
        
        # 주문 항목 추가
        for item in order_data.items:
            try:
                async with session.begin_nested():  # Savepoint
                    order_item = OrderItem(order_id=order.id, ...)
                    session.add(order_item)
            except Exception as e:
                # 이 항목만 건너뛰고 계속
                logger.warning(f"Failed to add item: {e}")
                continue
```

### 교착상태 방지

```python
# ✅ 일관된 순서로 리소스 잠금
async def transfer_funds(from_account: UUID, to_account: UUID, amount: Decimal):
    # 항상 낮은 ID가 먼저
    ids = sorted([from_account, to_account])
    
    async with session.begin():
        # 순서대로 잠금
        acc1 = await session.get(Account, ids[0], with_for_update=True)
        acc2 = await session.get(Account, ids[1], with_for_update=True)
        
        # 이체 로직
        ...

# ✅ 타임아웃 설정
engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"server_settings": {"lock_timeout": "5000"}}  # 5초
)
```

---

## 6. 페이지네이션 전략

### OFFSET 페이지네이션

```python
# ❌ 대량 데이터에서 느림
async def get_orders_offset(page: int, limit: int = 20):
    offset = (page - 1) * limit
    stmt = (
        select(Order)
        .order_by(Order.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    # 문제: OFFSET이 클수록 스캔할 행이 많음
```

### 커서 페이지네이션 (권장)

```python
from datetime import datetime
from typing import Annotated

# ✅ 커서 기반 페이지네이션
async def get_orders_cursor(
    cursor: datetime | None = None,
    limit: int = 20
) -> tuple[list[Order], datetime | None]:
    """
    커서 기반 페이지네이션
    - 성능: O(1) - 인덱스 활용
    - 일관성: 페이지 이동 중 데이터 변화해도 중복/누락 없음
    """
    stmt = select(Order).order_by(Order.created_at.desc()).limit(limit + 1)
    
    if cursor:
        stmt = stmt.where(Order.created_at < cursor)
    
    result = await session.execute(stmt)
    orders = list(result.scalars().all())
    
    # 다음 커서 계산
    next_cursor = None
    if len(orders) > limit:
        orders = orders[:limit]
        next_cursor = orders[-1].created_at
    
    return orders, next_cursor

# ✅ 사용 예시
# 첫 페이지
orders, next_cursor = await get_orders_cursor()
# 다음 페이지
orders, next_cursor = await get_orders_cursor(cursor=next_cursor)
```

### 전체 카운트 최적화

```python
# ✅ 대량 데이터 카운트 최적화
async def get_orders_with_count(page: int, limit: int):
    # 별도 쿼리로 카운트
    count_stmt = select(func.count(Order.id))
    total = (await session.execute(count_stmt)).scalar()
    
    # 데이터 조회
    data_stmt = (
        select(Order)
        .order_by(Order.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    )
    orders = list((await session.execute(data_stmt)).scalars().all())
    
    return {
        "items": orders,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit
    }

# ✅ 추정 카운트 (대량 데이터)
async def get_estimated_count():
    """정확하지 않지만 빠른 추정"""
    stmt = text("""
        SELECT reltuples::bigint AS estimate
        FROM pg_class
        WHERE relname = 'orders'
    """)
    result = await session.execute(stmt)
    return result.scalar()
```

---

## 7. 보안 고려사항

### SQL 인젝션 방지

```python
from sqlalchemy import text, bindparam

# ❌ 절대 사용 금지
def search_users_bad(keyword: str):
    query = f"SELECT * FROM users WHERE name LIKE '%{keyword}%'"
    # SQL 인젝션 취약!

# ✅ 파라미터 바인딩
async def search_users(keyword: str):
    stmt = (
        select(User)
        .where(User.name.ilike(f"%{keyword}%"))
    )
    # SQLAlchemy가 자동으로 이스케이프

# ✅ Raw SQL 사용 시
async def search_users_raw(keyword: str):
    stmt = text(
        "SELECT * FROM users WHERE name ILIKE :keyword"
    ).bindparams(keyword=f"%{keyword}%")
    result = await session.execute(stmt)
    return result.fetchall()
```

### 동적 쿼리 안전하게 구성

```python
from sqlalchemy.sql.expression import true

# ✅ 화이트리스트 방식
ALLOWED_SORT_FIELDS = {"created_at", "name", "email"}
ALLOWED_SORT_ORDERS = {"asc", "desc"}

async def get_users_sorted(
    sort_by: str = "created_at",
    order: str = "desc"
):
    # 검증
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = "created_at"
    if order not in ALLOWED_SORT_ORDERS:
        order = "desc"
    
    # 안전한 정렬
    order_col = getattr(User, sort_by)
    stmt = select(User).order_by(
        order_col.desc() if order == "desc" else order_col.asc()
    )
```

---

## 요약 체크리스트

### 쿼리 작성

- [ ] 명시적 컬럼 지정 (SELECT *)
- [ ] CTE 활용으로 가독성 향상
- [ ] 적절한 JOIN 타입 선택
- [ ] 인덱스 활용 확인

### 성능

- [ ] N+1 문제 해결
- [ ] Eager Loading 전략
- [ ] 커서 페이지네이션
- [ ] 대량 데이터 배치 처리

### 보안

- [ ] 파라미터 바인딩
- [ ] 화이트리스트 검증
- [ ] SQL 인젝션 방지

---

## 버전 정보

| 항목 | 값 |
|------|-----|
| 생성일 | 2026-02-23 |
| 버전 | 1.0.0 |
| 기반 | PostgreSQL 15+, SQLAlchemy 2.0+ |

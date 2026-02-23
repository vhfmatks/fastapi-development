# Clean Architecture - FastAPI 구현 가이드

> FastAPI 백엔드를 위한 Clean Architecture, Layered Architecture, Hexagonal Architecture 구현 가이드

## 목차

1. [개요](#개요)
2. [Clean Architecture 4계층](#1-clean-architecture-4계층)
3. [Layered Architecture](#2-layered-architecture)
4. [Hexagonal Architecture (Ports & Adapters)](#3-hexagonal-architecture-ports--adapters)
5. [의존성 역전 원칙 구현](#4-의존성-역전-원칙-구현)
6. [프로젝트 폴더 구조](#5-프로젝트-폴더-구조)
7. [인터페이스/어댑터 패턴](#6-인터페이스어댑터-패턴)
8. [경계 강제화 전략](#7-경계-강제화-전략)
9. [마이그레이션 가이드](#8-마이그레이션-가이드)

---

## 개요

### Clean Architecture란?

Clean Architecture는 Robert C. Martin (Uncle Bob)이 제안한 아키텍처로, 다음 원칙을 기반으로 합니다:

1. **프레임워크 독립성**: 프레임워크에 의존하지 않음
2. **테스트 용이성**: 비즈니스 규칙을 외부 없이 테스트 가능
3. **UI 독립성**: UI 변경이 비즈니스 규칙에 영향 없음
4. **데이터베이스 독립성**: 데이터베이스 변경이 비즈니스 규칙에 영향 없음
5. **외부 에이전트 독립성**: 외부 세계와의 인터페이스 변경이 비즈니스 규칙에 영향 없음

### 아키텍처 비교

| 아키텍처 | 핵심 개념 | 복잡도 | 적용 시나리오 |
|----------|-----------|--------|---------------|
| **Layered** | 수평 계층 분리 | 낮음 | 단순 CRUD 애플리케이션 |
| **Clean** | 동심원 의존성 규칙 | 중간 | 비즈니스 로직이 중요한 애플리케이션 |
| **Hexagonal** | 포트와 어댑터 | 높음 | 외부 시스템 연동이 많은 애플리케이션 |

---

## 1. Clean Architecture 4계층

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frameworks & Drivers                      │
│  (Web Framework, Database, External APIs, UI)                   │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Interface Adapters                        ││
│  │  (Controllers, Gateways, Presenters)                        ││
│  │  ┌─────────────────────────────────────────────────────────┐││
│  │  │                   Use Cases                              │││
│  │  │  (Application Business Rules)                           │││
│  │  │  ┌─────────────────────────────────────────────────────┐│││
│  │  │  │                  Entities                            ││││
│  │  │  │  (Enterprise Business Rules)                        ││││
│  │  │  └─────────────────────────────────────────────────────┘│││
│  │  └─────────────────────────────────────────────────────────┘││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘

의존성 규칙: 외부 → 내부 방향으로만 의존
```

### 1.1 Entities (엔터티)

엔터프라이즈 비즈니스 규칙을 캡슐화합니다. 가장 일반적이고 외부에 의존하지 않습니다.

```python
# domain/entities/user.py
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from typing import TypeVar, Generic

from domain.value_objects.email import Email
from domain.value_objects.password import HashedPassword
from domain.events.base import DomainEvent
from domain.events.user_events import UserCreated, UserEmailChanged

T = TypeVar("T")

@dataclass
class User:
    """사용자 엔터티 - 비즈니스 규칙 포함"""
    
    id: UUID
    email: Email
    password: HashedPassword
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    _events: list[DomainEvent] = field(default_factory=list, repr=False)
    
    @classmethod
    def create(
        cls, 
        email: Email, 
        password: HashedPassword
    ) -> "User":
        """팩토리 메서드 - 사용자 생성"""
        user = cls(
            id=uuid4(),
            email=email,
            password=password,
            is_active=True
        )
        user._add_event(UserCreated(user.id, user.email.value))
        return user
    
    def change_email(self, new_email: Email) -> None:
        """이메일 변경 - 비즈니스 규칙"""
        if self.email == new_email:
            return
        
        self.email = new_email
        self.updated_at = datetime.utcnow()
        self._add_event(UserEmailChanged(self.id, new_email.value))
    
    def deactivate(self) -> None:
        """사용자 비활성화 - 비즈니스 규칙"""
        if not self.is_active:
            raise ValueError("User is already deactivated")
        
        self.is_active = False
        self.updated_at = datetime.utcnow()
    
    def verify_password(self, password: str) -> bool:
        """비밀번호 검증"""
        return self.password.verify(password)
    
    def _add_event(self, event: DomainEvent) -> None:
        """도메인 이벤트 추가"""
        self._events.append(event)
    
    def pull_events(self) -> list[DomainEvent]:
        """이벤트 꺼내기 (발행용)"""
        events = self._events.copy()
        self._events.clear()
        return events
```

### 1.2 Use Cases (유스케이스)

애플리케이션 특화 비즈니스 규칙. 엔터티의 흐름을 조율합니다.

```python
# application/use_cases/user/create_user.py
from typing import Protocol
from dataclasses import dataclass

from domain.entities.user import User
from domain.value_objects.email import Email
from domain.value_objects.password import PlainPassword
from domain.repositories.user_repository import UserRepository
from domain.services.password_hasher import PasswordHasher
from domain.events.event_bus import EventBus

@dataclass
class CreateUserCommand:
    """사용자 생성 명령"""
    email: str
    password: str

@dataclass
class CreateUserResult:
    """사용자 생성 결과"""
    user_id: str
    email: str

class CreateUserUseCase:
    """사용자 생성 유스케이스"""
    
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        event_bus: EventBus
    ):
        self.user_repository = user_repository
        self.password_hasher = password_hasher
        self.event_bus = event_bus
    
    async def execute(self, command: CreateUserCommand) -> CreateUserResult:
        """
        사용자 생성 실행
        
        1. 이메일 중복 검사
        2. 비밀번호 해싱
        3. 사용자 엔터티 생성
        4. 저장소에 저장
        5. 도메인 이벤트 발행
        """
        # 1. 이메일 VO 생성 (자체 검증 포함)
        email = Email(command.email)
        
        # 2. 중복 검사
        existing = await self.user_repository.find_by_email(email)
        if existing:
            raise UserAlreadyExistsError(f"User with email {email} already exists")
        
        # 3. 비밀번호 해싱
        plain_password = PlainPassword(command.password)
        hashed_password = self.password_hasher.hash(plain_password)
        
        # 4. 사용자 생성
        user = User.create(email, hashed_password)
        
        # 5. 저장
        await self.user_repository.save(user)
        
        # 6. 이벤트 발행
        for event in user.pull_events():
            await self.event_bus.publish(event)
        
        return CreateUserResult(
            user_id=str(user.id),
            email=user.email.value
        )
```

### 1.3 Interface Adapters (인터페이스 어댑터)

데이터를 Use Case와 Entity에 가장 편리한 형식에서 
외부 시스템(데이터베이스, 웹)에 가장 편리한 형식으로 변환합니다.

```python
# adapters/controllers/user_controller.py
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr

from application.use_cases.user.create_user import (
    CreateUserCommand,
    CreateUserUseCase,
    CreateUserResult
)
from application.use_cases.user.get_user import GetUserUseCase

# Request/Response 스키마 (외부 세계용)
class CreateUserRequest(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    is_active: bool

# 컨트롤러 (어댑터)
class UserController:
    """FastAPI 컨트롤러 - HTTP 요청을 유스케이스로 변환"""
    
    def __init__(self, router: APIRouter):
        self.router = router
        self._register_routes()
    
    def _register_routes(self) -> None:
        @self.router.post("/users", response_model=UserResponse, status_code=201)
        async def create_user(
            request: CreateUserRequest,
            use_case: CreateUserUseCase = Depends(self._get_create_user_use_case)
        ) -> UserResponse:
            # HTTP Request → Use Case Command 변환
            command = CreateUserCommand(
                email=request.email,
                password=request.password
            )
            
            try:
                # Use Case 실행
                result = await use_case.execute(command)
                
                # Use Case Result → HTTP Response 변환
                return UserResponse(
                    id=result.user_id,
                    email=result.email,
                    is_active=True
                )
            except UserAlreadyExistsError as e:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=str(e)
                )
            except ValueError as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=str(e)
                )
    
    def _get_create_user_use_case(
        self,
        user_repo = Depends(get_user_repository),
        password_hasher = Depends(get_password_hasher),
        event_bus = Depends(get_event_bus)
    ) -> CreateUserUseCase:
        return CreateUserUseCase(user_repo, password_hasher, event_bus)
```

### 1.4 Frameworks & Drivers (프레임워크 & 드라이버)

외부 세계와의 인터페이스입니다. FastAPI, SQLAlchemy, PostgreSQL 등이 여기에 해당합니다.

```python
# infrastructure/persistence/database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# infrastructure/persistence/models.py
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid

class UserModel(Base):
    """SQLAlchemy 모델 - 데이터베이스 테이블 매핑"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)

# infrastructure/persistence/user_repository_impl.py
from sqlalchemy import select
from domain.entities.user import User
from domain.value_objects.email import Email
from domain.value_objects.password import HashedPassword
from domain.repositories.user_repository import UserRepository

class SQLAlchemyUserRepository(UserRepository):
    """UserRepository 구현체 - SQLAlchemy 사용"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, user: User) -> None:
        """사용자 저장"""
        model = UserModel(
            id=user.id,
            email=user.email.value,
            password_hash=user.password.hash_value,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        self.session.add(model)
        await self.session.commit()
    
    async def find_by_email(self, email: Email) -> User | None:
        """이메일로 사용자 찾기"""
        stmt = select(UserModel).where(UserModel.email == email.value)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        
        if model is None:
            return None
        
        # 모델 → 엔터티 변환
        return User(
            id=model.id,
            email=Email(model.email),
            password=HashedPassword.from_hash(model.password_hash),
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    async def find_by_id(self, user_id: UUID) -> User | None:
        """ID로 사용자 찾기"""
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        
        if model is None:
            return None
        
        return self._to_entity(model)
    
    def _to_entity(self, model: UserModel) -> User:
        """SQLAlchemy 모델 → 도메인 엔터티 변환"""
        return User(
            id=model.id,
            email=Email(model.email),
            password=HashedPassword.from_hash(model.password_hash),
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
```

---

## 2. Layered Architecture

전통적인 3계층 아키텍처로, 관심사를 수평으로 분리합니다.

```
┌─────────────────────────────────────┐
│         Presentation Layer          │  ← Controllers, Routes
│    (FastAPI Routers, Schemas)       │
├─────────────────────────────────────┤
│          Business Layer             │  ← Services, Business Logic
│       (Domain Services, Use Cases)  │
├─────────────────────────────────────┤
│          Data Access Layer          │  ← Repositories, Models
│    (SQLAlchemy, Database)           │
└─────────────────────────────────────┘
```

### 구현 예시

```python
# presentation/api/v1/routers/users.py
from fastapi import APIRouter, Depends
from typing import Annotated

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse)
async def create_user(
    request: CreateUserRequest,
    service: Annotated[UserService, Depends(get_user_service)]
):
    return await service.create_user(request)

# application/services/user_service.py
class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository
    
    async def create_user(self, request: CreateUserRequest) -> User:
        # 비즈니스 로직
        existing = await self.repository.find_by_email(request.email)
        if existing:
            raise UserAlreadyExistsError()
        
        user = User(
            email=Email(request.email),
            password=hash_password(request.password)
        )
        
        return await self.repository.save(user)

# infrastructure/persistence/user_repository.py
class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, user: User) -> User:
        model = UserModel.from_domain(user)
        self.session.add(model)
        await self.session.commit()
        return model.to_domain()
    
    async def find_by_email(self, email: str) -> User | None:
        # ...
```

---

## 3. Hexagonal Architecture (Ports & Adapters)

애플리케이션을 중심에 두고, 외부 세계와의 통신을 포트와 어댑터로 처리합니다.

```
                    ┌─────────────────┐
                    │   REST API      │
                    │   Adapter       │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  Driving Port   │
                    │  (Primary)      │
                    └────────┬────────┘
                             │
┌──────────────┐    ┌────────▼────────┐    ┌──────────────┐
│   Message    │    │                 │    │   Database   │
│   Queue      │◄───┤   Application   ├───►│   Adapter    │
│   Adapter    │    │     Core        │    │              │
└──────────────┘    │                 │    └──────────────┘
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  Driven Port    │
                    │  (Secondary)    │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │   External      │
                    │   Service       │
                    │   Adapter       │
                    └─────────────────┘
```

### 포트 (Ports) 정의

```python
# domain/ports/primary/user_service_port.py
from typing import Protocol

class UserServicePort(Protocol):
    """주도 포트 (Driving Port) - 애플리케이션 진입점"""
    
    async def create_user(
        self, 
        email: str, 
        password: str
    ) -> UserDTO:
        ...
    
    async def get_user(self, user_id: str) -> UserDTO:
        ...

# domain/ports/secondary/user_repository_port.py
class UserRepositoryPort(Protocol):
    """피주도 포트 (Driven Port) - 외부 시스템 연동"""
    
    async def save(self, user: User) -> None:
        ...
    
    async def find_by_id(self, user_id: UUID) -> User | None:
        ...
    
    async def find_by_email(self, email: Email) -> User | None:
        ...
```

### 어댑터 (Adapters) 구현

```python
# adapters/primary/rest/user_controller.py
class UserRestController:
    """REST API 어댑터 - 주도 어댑터"""
    
    def __init__(self, user_service: UserServicePort):
        self.user_service = user_service
    
    async def create_user(self, request: Request) -> Response:
        user_dto = await self.user_service.create_user(
            email=request.email,
            password=request.password
        )
        return Response(user_dto)

# adapters/secondary/persistence/sql_user_repository.py
class SQLUserRepository:
    """SQL 저장소 어댑터 - 피주도 어댑터"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, user: User) -> None:
        model = self._to_model(user)
        self.session.add(model)
        await self.session.commit()
    
    async def find_by_email(self, email: Email) -> User | None:
        # ...

# adapters/secondary/external/notification_adapter.py
class EmailNotificationAdapter:
    """이메일 알림 어댑터 - 피주도 어댑터"""
    
    async def send_welcome_email(self, user: User) -> None:
        # 외부 이메일 서비스 호출
        pass
```

---

## 4. 의존성 역전 원칙 구현

### 의존성 주입 컨테이너

```python
# infrastructure/di/container.py
from functools import lru_cache
from typing import TypeVar, Callable

T = TypeVar("T")

class DIContainer:
    """간단한 의존성 주입 컨테이너"""
    
    def __init__(self):
        self._factories: dict[type, Callable] = {}
        self._singletons: dict[type, object] = {}
    
    def register_transient(
        self, 
        interface: type[T], 
        implementation: Callable[[], T]
    ) -> None:
        """매번 새 인스턴스 생성"""
        self._factories[interface] = implementation
    
    def register_singleton(
        self, 
        interface: type[T], 
        implementation: Callable[[], T]
    ) -> None:
        """싱글톤 인스턴스"""
        self._singletons[interface] = None
        self._factories[interface] = implementation
    
    def resolve(self, interface: type[T]) -> T:
        """의존성 해결"""
        if interface in self._singletons:
            if self._singletons[interface] is None:
                self._singletons[interface] = self._factories[interface]()
            return self._singletons[interface]
        
        return self._factories[interface]()

# FastAPI 통합
# infrastructure/di/fastapi_integration.py
from fastapi import Depends

def get_container() -> DIContainer:
    container = DIContainer()
    
    # 인프라스트럭처 등록
    container.register_singleton(
        AsyncSession,
        lambda: async_session_factory()
    )
    
    # 리포지토리 등록
    container.register_transient(
        UserRepository,
        lambda: SQLAlchemyUserRepository(container.resolve(AsyncSession))
    )
    
    # 유스케이스 등록
    container.register_transient(
        CreateUserUseCase,
        lambda: CreateUserUseCase(
            user_repository=container.resolve(UserRepository),
            password_hasher=container.resolve(PasswordHasher),
            event_bus=container.resolve(EventBus)
        )
    )
    
    return container

def get_create_user_use_case(
    container: DIContainer = Depends(get_container)
) -> CreateUserUseCase:
    return container.resolve(CreateUserUseCase)
```

---

## 5. 프로젝트 폴더 구조

### Clean Architecture 기반 구조

```
app/
├── domain/                         # ========== ENTITIES ==========
│   ├── __init__.py
│   ├── entities/                   # 도메인 엔터티
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── order.py
│   ├── value_objects/              # 값 객체
│   │   ├── __init__.py
│   │   ├── email.py
│   │   ├── password.py
│   │   └── money.py
│   ├── events/                     # 도메인 이벤트
│   │   ├── __init__.py
│   │   ├── base.py
│   │   └── user_events.py
│   ├── repositories/               # 리포지토리 인터페이스
│   │   ├── __init__.py
│   │   ├── user_repository.py
│   │   └── order_repository.py
│   └── services/                   # 도메인 서비스
│       ├── __init__.py
│       └── password_hasher.py
│
├── application/                    # ========== USE CASES ==========
│   ├── __init__.py
│   ├── use_cases/
│   │   ├── user/
│   │   │   ├── __init__.py
│   │   │   ├── create_user.py
│   │   │   ├── get_user.py
│   │   │   └── update_user.py
│   │   └── order/
│   │       ├── __init__.py
│   │       └── create_order.py
│   ├── dto/                        # Data Transfer Objects
│   │   ├── __init__.py
│   │   └── user_dto.py
│   └── common/
│       ├── __init__.py
│       └── result.py
│
├── adapters/                       # ========== INTERFACE ADAPTERS ==========
│   ├── __init__.py
│   ├── controllers/                # 입력 어댑터
│   │   ├── __init__.py
│   │   └── user_controller.py
│   ├── presenters/                 # 출력 어댑터
│   │   ├── __init__.py
│   │   └── user_presenter.py
│   ├── persistence/                # 영속성 어댑터
│   │   ├── __init__.py
│   │   ├── models/                 # ORM 모델
│   │   │   ├── __init__.py
│   │   │   └── user_model.py
│   │   ├── mappers/                # 엔터티-모델 변환
│   │   │   ├── __init__.py
│   │   │   └── user_mapper.py
│   │   └── repositories/           # 리포지토리 구현
│   │       ├── __init__.py
│   │       └── sql_user_repository.py
│   └── external/                   # 외부 서비스 어댑터
│       ├── __init__.py
│       ├── email_adapter.py
│       └── payment_adapter.py
│
├── infrastructure/                 # ========== FRAMEWORKS & DRIVERS ==========
│   ├── __init__.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   └── migrations/
│   ├── di/                         # 의존성 주입
│   │   ├── __init__.py
│   │   └── container.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   └── logging/
│       ├── __init__.py
│       └── logger.py
│
├── presentation/                   # ========== 프레젠테이션 ==========
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── routers/
│   │   │   │   ├── __init__.py
│   │   │   │   └── users.py
│   │   │   ├── schemas/
│   │   │   │   ├── __init__.py
│   │   │   │   └── user_schemas.py
│   │   │   └── dependencies.py
│   │   └── middleware/
│   │       ├── __init__.py
│   │       └── auth_middleware.py
│   └── websockets/
│       └── __init__.py
│
└── main.py                         # 애플리케이션 진입점
```

---

## 6. 인터페이스/어댑터 패턴

### 데이터베이스 어댑터

```python
# adapters/persistence/base/repository_base.py
from typing import TypeVar, Generic, Protocol
from abc import ABC, abstractmethod

T = TypeVar("T")

class Repository(Protocol[T]):
    """리포지토리 프로토콜"""
    
    async def find_by_id(self, id: UUID) -> T | None: ...
    async def find_all(self, skip: int = 0, limit: int = 100) -> list[T]: ...
    async def save(self, entity: T) -> T: ...
    async def delete(self, id: UUID) -> bool: ...

class SQLAlchemyRepositoryBase(Generic[T], ABC):
    """SQLAlchemy 리포지토리 기본 구현"""
    
    def __init__(self, session: AsyncSession, model_class: type):
        self.session = session
        self.model_class = model_class
    
    async def find_by_id(self, id: UUID) -> T | None:
        stmt = select(self.model_class).where(self.model_class.id == id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None
    
    @abstractmethod
    def _to_entity(self, model: Any) -> T:
        """모델 → 엔터티 변환"""
        pass
    
    @abstractmethod
    def _to_model(self, entity: T) -> Any:
        """엔터티 → 모델 변환"""
        pass
```

### 외부 API 어댑터

```python
# adapters/external/payment/payment_adapter.py
from typing import Protocol

class PaymentGateway(Protocol):
    """결제 게이트웨이 포트"""
    
    async def process_payment(
        self,
        amount: Money,
        payment_method: PaymentMethod
    ) -> PaymentResult:
        ...

class TossPaymentAdapter:
    """토스 결제 어댑터"""
    
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url
        self.client = httpx.AsyncClient()
    
    async def process_payment(
        self,
        amount: Money,
        payment_method: PaymentMethod
    ) -> PaymentResult:
        # 토스 API 호출
        response = await self.client.post(
            f"{self.base_url}/payments",
            json={
                "amount": amount.amount,
                "currency": amount.currency,
                "method": payment_method.type
            },
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        
        data = response.json()
        return PaymentResult(
            success=response.is_success,
            transaction_id=data.get("paymentKey"),
            error_message=data.get("message")
        )
```

---

## 7. 경계 강제화 전략

### Import 규칙 검사 (pytest)

```python
# tests/architecture/test_dependencies.py
import ast
from pathlib import Path

def test_domain_has_no_external_imports():
    """도메인 레이어가 외부에 의존하지 않음을 검증"""
    forbidden_imports = {
        "fastapi", "sqlalchemy", "pydantic", "httpx", "redis"
    }
    
    domain_path = Path("app/domain")
    for file in domain_path.rglob("*.py"):
        content = file.read_text()
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module = alias.name.split(".")[0]
                    assert module not in forbidden_imports, \
                        f"Domain imports forbidden module: {module} in {file}"
            
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    module = node.module.split(".")[0]
                    assert module not in forbidden_imports, \
                        f"Domain imports forbidden module: {module} in {file}"

def test_adapters_do_not_import_use_cases():
    """어댑터가 유스케이스를 직접 import하지 않음"""
    adapters_path = Path("app/adapters")
    
    for file in adapters_path.rglob("*.py"):
        content = file.read_text()
        assert "from application.use_cases" not in content, \
            f"Adapter should not import use cases: {file}"
```

### pyproject.toml 규칙

```toml
[tool.architecture]
# 허용된 import 방향
layers = ["domain", "application", "adapters", "infrastructure", "presentation"]
allowed_imports = [
    "domain -> []",                    # 도메인은 아무것도 import하지 않음
    "application -> [domain]",          # 애플리케이션은 도메인만
    "adapters -> [domain, application]", # 어댑터는 도메인, 애플리케이션
    "infrastructure -> [domain, application, adapters]",
    "presentation -> [application, adapters, infrastructure]",
]
```

---

## 8. 마이그레이션 가이드

### 레이어드 → 클린 아키텍처 마이그레이션

#### Step 1: 도메인 엔터티 추출

```python
# Before: ORM 모델에 비즈니스 로직 포함
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    email = Column(String)
    
    def send_email(self, subject: str, body: str):
        # 비즈니스 로직이 모델에 포함
        email_service.send(self.email, subject, body)

# After: 도메인 엔터티로 분리
# domain/entities/user.py
@dataclass
class User:
    id: UUID
    email: Email
    
    def change_email(self, new_email: Email) -> None:
        # 비즈니스 로직
        self.email = new_email

# infrastructure/persistence/models.py
class UserModel(Base):
    __tablename__ = "users"
    id = Column(UUID, primary_key=True)
    email = Column(String)
    # 순수 데이터 매핑만
```

#### Step 2: 리포지토리 인터페이스 정의

```python
# domain/repositories/user_repository.py
class UserRepository(Protocol):
    async def find_by_email(self, email: Email) -> User | None: ...
    async def save(self, user: User) -> None: ...
```

#### Step 3: 유스케이스 분리

```python
# Before: 서비스에 모든 로직
class UserService:
    async def create_user(self, email: str, password: str):
        # 유효성 검사, 생성, 저장, 이메일 발송 모두 포함
        pass

# After: 유스케이스로 분리
class CreateUserUseCase:
    async def execute(self, command: CreateUserCommand):
        # 오케스트레이션만 담당
        pass
```

---

## 요약 체크리스트

### 아키텍처 검증

- [ ] 도메인 레이어가 외부 프레임워크에 의존하지 않음
- [ ] 유스케이스가 도메인만 의존
- [ ] 어댑터가 인터페이스(포트)를 구현
- [ ] 의존성이 항상 외부 → 내부 방향
- [ ] 모든 계층 경계가 명확히 분리됨

### FastAPI 통합

- [ ] 라우터가 유스케이스만 호출
- [ ] 스키마 변환이 어댑터에서 수행
- [ ] 의존성 주입이 컨테이너를 통해 관리
- [ ] 미들웨어가 프레젠테이션 계층에 위치

---

## 버전 정보

| 항목 | 값 |
|------|-----|
| 생성일 | 2026-02-23 |
| 버전 | 1.0.0 |
| 기반 | Clean Architecture (Robert C. Martin), FastAPI 0.100+ |

# SOLID 원칙 - Python/FastAPI 가이드

> FastAPI 백엔드 개발에 적용한 SOLID 원칙과 구체적인 코드 예시

## 목차

1. [개요](#개요)
2. [SRP - 단일 책임 원칙](#1-srp---단일-책임-원칙-single-responsibility-principle)
3. [OCP - 개방-폐쇄 원칙](#2-ocp---개방-폐쇄-원칙-open-closed-principle)
4. [LSP - 리스코프 치환 원칙](#3-lsp---리스코프-치환-원칙-liskov-substitution-principle)
5. [ISP - 인터페이스 분리 원칙](#4-isp---인터페이스-분리-원칙-interface-segregation-principle)
6. [DIP - 의존성 역전 원칙](#5-dip---의존성-역전-원칙-dependency-inversion-principle)
7. [코드 스멜 탐지](#6-코드-스멜-탐지)
8. [리팩토링 패턴](#7-리팩토링-패턴)
9. [강제화 도구](#8-강제화-도구)

---

## 개요

SOLID 원칙은 유지보수 가능하고 확장 가능한 소프트웨어를 설계하기 위한 5가지 원칙입니다.

| 원칙 | 이름 | 핵심 개념 |
|------|------|-----------|
| **S** | Single Responsibility | 하나의 클래스는 하나의 이유만으로 변경되어야 함 |
| **O** | Open/Closed | 확장에는 열려있고, 수정에는 닫혀있어야 함 |
| **L** | Liskov Substitution | 하위 타입은 상위 타입을 대체할 수 있어야 함 |
| **I** | Interface Segregation | 클라이언트가 사용하지 않는 인터페이스에 의존하지 않아야 함 |
| **D** | Dependency Inversion | 추상화에 의존하고, 구체화에 의존하지 않아야 함 |

---

## 1. SRP - 단일 책임 원칙 (Single Responsibility Principle)

### 정의
클래스는 하나의 책임만 가져야 하며, 변경해야 하는 이유도 하나여야 합니다.

### ❌ 위반 사례

```python
# BAD: 여러 책임이 섞인 UserService
class UserService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_user(self, user_data: dict) -> User:
        # 1. 유효성 검사
        if not user_data.get("email"):
            raise ValueError("Email is required")
        if "@" not in user_data["email"]:
            raise ValueError("Invalid email format")
        
        # 2. 비밀번호 해싱
        hashed_password = bcrypt.hashpw(
            user_data["password"].encode(), 
            bcrypt.gensalt()
        )
        
        # 3. 데이터베이스 저장
        user = User(
            email=user_data["email"],
            password=hashed_password
        )
        self.db.add(user)
        self.db.commit()
        
        # 4. 이메일 발송
        send_email(
            to=user_data["email"],
            subject="Welcome!",
            body="Welcome to our service!"
        )
        
        # 5. 로깅
        logger.info(f"User created: {user.id}")
        
        return user
```

**문제점:**
- 사용자 생성 로직
- 유효성 검사
- 비밀번호 해싱
- 이메일 발송
- 로깅

5가지 책임이 하나의 클래스에 혼재되어 있습니다.

### ✅ 올바른 구현

```python
# 1. 유효성 검사 - 별도 Validator
class UserValidator:
    @staticmethod
    def validate_email(email: str) -> None:
        if not email:
            raise ValueError("Email is required")
        if "@" not in email:
            raise ValueError("Invalid email format")
    
    @staticmethod
    def validate_password(password: str) -> None:
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters")


# 2. 비밀번호 해싱 - 별도 서비스
class PasswordHasher:
    def hash(self, password: str) -> str:
        return bcrypt.hashpw(
            password.encode(), 
            bcrypt.gensalt()
        ).decode()
    
    def verify(self, password: str, hashed: str) -> bool:
        return bcrypt.checkpw(
            password.encode(), 
            hashed.encode()
        )


# 3. 이메일 발송 - 별도 서비스
class EmailService:
    def send_welcome_email(self, email: str) -> None:
        send_email(
            to=email,
            subject="Welcome!",
            body="Welcome to our service!"
        )


# 4. 로깅 - 데코레이터 또는 별도 서비스
class AuditLogger:
    def log_user_created(self, user_id: int) -> None:
        logger.info(f"User created: {user_id}")


# 5. 사용자 생성 - 조율자 역할만
class UserService:
    def __init__(
        self,
        db: Session,
        validator: UserValidator,
        password_hasher: PasswordHasher,
        email_service: EmailService,
        audit_logger: AuditLogger
    ):
        self.db = db
        self.validator = validator
        self.password_hasher = password_hasher
        self.email_service = email_service
        self.audit_logger = audit_logger
    
    async def create_user(self, user_data: UserCreate) -> User:
        # 유효성 검사
        self.validator.validate_email(user_data.email)
        self.validator.validate_password(user_data.password)
        
        # 비밀번호 해싱
        hashed_password = self.password_hasher.hash(user_data.password)
        
        # 데이터베이스 저장
        user = User(
            email=user_data.email,
            password=hashed_password
        )
        self.db.add(user)
        await self.db.commit()
        
        # 부가 기능 (실패해도 사용자 생성에 영향 없도록)
        try:
            self.email_service.send_welcome_email(user.email)
        except Exception as e:
            logger.warning(f"Failed to send welcome email: {e}")
        
        self.audit_logger.log_user_created(user.id)
        
        return user
```

### FastAPI 라우터에서의 SRP

```python
# ❌ BAD: 라우터에 비즈니스 로직 포함
@router.post("/users/")
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    # 유효성 검사
    if not user_data.email:
        raise HTTPException(400, "Email required")
    
    # 비즈니스 로직
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(409, "User already exists")
    
    user = User(email=user_data.email)
    db.add(user)
    db.commit()
    
    return user


# ✅ GOOD: 라우터는 요청/응답만 처리
@router.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    """
    사용자 생성 엔드포인트
    - 요청 검증: Pydantic이 자동 처리
    - 비즈니스 로직: UserService에 위임
    - 응답 변환: response_model이 자동 처리
    """
    return await user_service.create_user(user_data)
```

---

## 2. OCP - 개방-폐쇄 원칙 (Open/Closed Principle)

### 정의
소프트웨어 엔티티는 확장에는 열려있고, 수정에는 닫혀있어야 합니다.

### ❌ 위반 사례

```python
# BAD: 새로운 결제 수단 추가 시 코드 수정 필요
class PaymentProcessor:
    def process_payment(self, payment_type: str, amount: float) -> dict:
        if payment_type == "credit_card":
            return self._process_credit_card(amount)
        elif payment_type == "paypal":
            return self._process_paypal(amount)
        elif payment_type == "bank_transfer":
            return self._process_bank_transfer(amount)
        # 새로운 결제 수단 추가 시 이 메서드를 수정해야 함!
    
    def _process_credit_card(self, amount: float) -> dict:
        # 신용카드 결제 로직
        pass
    
    def _process_paypal(self, amount: float) -> dict:
        # 페이팔 결제 로직
        pass
    
    def _process_bank_transfer(self, amount: float) -> dict:
        # 계좌이체 결제 로직
        pass
```

### ✅ 올바른 구현

```python
from abc import ABC, abstractmethod
from typing import Protocol

# 추상화: 결제 처리 인터페이스
class PaymentStrategy(Protocol):
    async def process(self, amount: float, **kwargs) -> PaymentResult:
        ...


# 구체적인 구현들
class CreditCardPayment:
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    async def process(self, amount: float, **kwargs) -> PaymentResult:
        card_number = kwargs.get("card_number")
        # 신용카드 결제 API 호출
        return PaymentResult(
            success=True,
            transaction_id="cc_123",
            provider="credit_card"
        )


class PayPalPayment:
    def __init__(self, client_id: str, secret: str):
        self.client_id = client_id
        self.secret = secret
    
    async def process(self, amount: float, **kwargs) -> PaymentResult:
        # 페이팔 API 호출
        return PaymentResult(
            success=True,
            transaction_id="pp_456",
            provider="paypal"
        )


class TossPayment:
    """새로운 결제 수단 - 기존 코드 수정 없이 추가"""
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    async def process(self, amount: float, **kwargs) -> PaymentResult:
        # 토스 결제 API 호출
        return PaymentResult(
            success=True,
            transaction_id="toss_789",
            provider="toss"
        )


# 컨텍스트: 결제 처리기
class PaymentProcessor:
    def __init__(self):
        self._strategies: dict[str, PaymentStrategy] = {}
    
    def register_strategy(
        self, 
        payment_type: str, 
        strategy: PaymentStrategy
    ) -> None:
        """새로운 결제 전략 등록 - 확장 포인트"""
        self._strategies[payment_type] = strategy
    
    async def process_payment(
        self, 
        payment_type: str, 
        amount: float,
        **kwargs
    ) -> PaymentResult:
        strategy = self._strategies.get(payment_type)
        if not strategy:
            raise ValueError(f"Unknown payment type: {payment_type}")
        return await strategy.process(amount, **kwargs)


# FastAPI 의존성 주입
def get_payment_processor() -> PaymentProcessor:
    processor = PaymentProcessor()
    
    # 결제 전략 등록 (설정에서 로드)
    processor.register_strategy(
        "credit_card",
        CreditCardPayment(settings.CREDIT_CARD_API_KEY)
    )
    processor.register_strategy(
        "paypal",
        PayPalPayment(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_SECRET)
    )
    processor.register_strategy(
        "toss",
        TossPayment(settings.TOSS_API_KEY)
    )
    
    return processor


# 라우터
@router.post("/payments/")
async def create_payment(
    payment_request: PaymentRequest,
    processor: PaymentProcessor = Depends(get_payment_processor)
):
    return await processor.process_payment(
        payment_request.type,
        payment_request.amount,
        **payment_request.metadata
    )
```

---

## 3. LSP - 리스코프 치환 원칙 (Liskov Substitution Principle)

### 정의
하위 타입은 상위 타입을 대체할 수 있어야 합니다. 즉, 부모 클래스의 동작을 보장받아야 합니다.

### ❌ 위반 사례

```python
# BAD: LSP 위반
class Bird:
    def fly(self) -> str:
        return "Flying high"


class Penguin(Bird):
    def fly(self) -> str:
        # 펭귄은 날 수 없음 - LSP 위반!
        raise NotImplementedError("Penguins can't fly!")


def make_bird_fly(bird: Bird) -> str:
    return bird.fly()  # Penguin이 들어오면 에러 발생!


# 사용
penguin = Penguin()
make_bird_fly(penguin)  # RuntimeError!
```

### ✅ 올바른 구현

```python
# GOOD: 적절한 추상화
class Bird:
    def move(self) -> str:
        """새의 이동 방식"""
        raise NotImplementedError


class FlyingBird(Bird):
    def move(self) -> str:
        return self.fly()
    
    def fly(self) -> str:
        return "Flying high"


class SwimmingBird(Bird):
    def move(self) -> str:
        return self.swim()
    
    def swim(self) -> str:
        return "Swimming"


class Sparrow(FlyingBird):
    pass


class Penguin(SwimmingBird):
    pass


# FastAPI 리포지토리 예시
class BaseRepository(Generic[T]):
    """기본 리포지토리 인터페이스"""
    
    async def get(self, id: int) -> T | None:
        raise NotImplementedError
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        raise NotImplementedError
    
    async def create(self, entity: T) -> T:
        raise NotImplementedError
    
    async def update(self, entity: T) -> T:
        raise NotImplementedError
    
    async def delete(self, id: int) -> bool:
        raise NotImplementedError


class UserRepository(BaseRepository[User]):
    """User 리포지토리 - 기본 동작 모두 지원"""
    
    async def get(self, id: int) -> User | None:
        # 구현
        pass
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        # 구현
        pass
    
    # ... 나머지 메서드 구현


class ReadOnlyRepository(BaseRepository[T]):
    """읽기 전용 리포지토리 - LSP 준수"""
    
    async def create(self, entity: T) -> T:
        raise NotImplementedError("This is a read-only repository")
    
    async def update(self, entity: T) -> T:
        raise NotImplementedError("This is a read-only repository")
    
    async def delete(self, id: int) -> bool:
        raise NotImplementedError("This is a read-only repository")


class LogRepository(ReadOnlyRepository[Log]):
    """로그는 읽기만 가능 - LSP 준수"""
    
    async def get(self, id: int) -> Log | None:
        # 구현
        pass
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Log]:
        # 구현
        pass
```

---

## 4. ISP - 인터페이스 분리 원칙 (Interface Segregation Principle)

### 정의
클라이언트가 사용하지 않는 인터페이스에 의존하지 않아야 합니다. 인터페이스를 작게 유지하세요.

### ❌ 위반 사례

```python
# BAD: 너무 큰 인터페이스
class Worker(Protocol):
    def work(self) -> None: ...
    def eat(self) -> None: ...
    def sleep(self) -> None: ...


class HumanWorker:
    def work(self) -> None:
        print("Working")
    
    def eat(self) -> None:
        print("Eating lunch")
    
    def sleep(self) -> None:
        print("Sleeping")


class RobotWorker:
    def work(self) -> None:
        print("Working")
    
    def eat(self) -> None:
        # 로봇은 먹지 않음 - 불필요한 구현!
        raise NotImplementedError("Robots don't eat")
    
    def sleep(self) -> None:
        # 로봇은 자지 않음 - 불필요한 구현!
        raise NotImplementedError("Robots don't sleep")
```

### ✅ 올바른 구현

```python
# GOOD: 분리된 인터페이스
class Workable(Protocol):
    def work(self) -> None: ...


class Feedable(Protocol):
    def eat(self) -> None: ...


class Sleepable(Protocol):
    def sleep(self) -> None: ...


class HumanWorker(Workable, Feedable, Sleepable):
    def work(self) -> None:
        print("Working")
    
    def eat(self) -> None:
        print("Eating lunch")
    
    def sleep(self) -> None:
        print("Sleeping")


class RobotWorker(Workable):
    def work(self) -> None:
        print("Working 24/7")


# FastAPI 서비스 예시
class ReadableRepository(Protocol[T]):
    """읽기 전용 리포지토리 인터페이스"""
    async def get(self, id: int) -> T | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]: ...
    async def count(self) -> int: ...


class WritableRepository(Protocol[T]):
    """쓰기 전용 리포지토리 인터페이스"""
    async def create(self, entity: T) -> T: ...
    async def update(self, entity: T) -> T: ...
    async def delete(self, id: int) -> bool: ...


class FullRepository(ReadableRepository[T], WritableRepository[T], Protocol[T]):
    """전체 리포지토리 인터페이스"""
    pass


# 서비스에서 필요한 인터페이스만 의존
class UserQueryService:
    """사용자 조회 서비스 - 읽기만 필요"""
    
    def __init__(self, repo: ReadableRepository[User]):
        self.repo = repo
    
    async def get_user(self, user_id: int) -> User | None:
        return await self.repo.get(user_id)
    
    async def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        return await self.repo.get_all(skip, limit)


class UserCommandService:
    """사용자 명령 서비스 - 읽기/쓰기 모두 필요"""
    
    def __init__(self, repo: FullRepository[User]):
        self.repo = repo
    
    async def create_user(self, user_data: UserCreate) -> User:
        return await self.repo.create(User(**user_data.dict()))
    
    async def update_user(self, user_id: int, user_data: UserUpdate) -> User:
        user = await self.repo.get(user_id)
        if not user:
            raise NotFoundException("User not found")
        return await self.repo.update(user)
```

---

## 5. DIP - 의존성 역전 원칙 (Dependency Inversion Principle)

### 정의
1. 상위 모듈은 하위 모듈에 의존하지 않아야 합니다. 둘 다 추상화에 의존해야 합니다.
2. 추상화는 세부 사항에 의존하지 않아야 합니다. 세부 사항이 추상화에 의존해야 합니다.

### ❌ 위반 사례

```python
# BAD: 구체화에 직접 의존
class UserService:
    def __init__(self):
        # 구체적인 구현에 직접 의존 - DIP 위반
        self.db = SQLAlchemySession()
        self.email_sender = SMTPEmailSender()
        self.logger = FileLogger()
    
    async def create_user(self, email: str) -> User:
        user = User(email=email)
        self.db.add(user)
        await self.db.commit()
        
        await self.email_sender.send(email, "Welcome!")
        self.logger.log(f"Created user: {email}")
        
        return user
```

### ✅ 올바른 구현

```python
# GOOD: 추상화에 의존

# 1. 추상화 정의 (인터페이스)
class UserRepository(Protocol):
    async def save(self, user: User) -> User: ...
    async def find_by_email(self, email: str) -> User | None: ...


class EmailSender(Protocol):
    async def send(self, to: str, subject: str, body: str) -> None: ...


class Logger(Protocol):
    def info(self, message: str) -> None: ...
    def error(self, message: str, exc: Exception | None = None) -> None: ...


# 2. 구체적인 구현
class SQLAlchemyUserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def save(self, user: User) -> User:
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user
    
    async def find_by_email(self, email: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()


class SMTPEmailSender:
    def __init__(self, smtp_host: str, smtp_port: int):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
    
    async def send(self, to: str, subject: str, body: str) -> None:
        # SMTP 이메일 발송 로직
        pass


class ConsoleLogger:
    def info(self, message: str) -> None:
        print(f"[INFO] {message}")
    
    def error(self, message: str, exc: Exception | None = None) -> None:
        print(f"[ERROR] {message}")
        if exc:
            print(f"Exception: {exc}")


# 3. 상위 모듈은 추상화에만 의존
class UserService:
    def __init__(
        self,
        user_repo: UserRepository,
        email_sender: EmailSender,
        logger: Logger
    ):
        self.user_repo = user_repo
        self.email_sender = email_sender
        self.logger = logger
    
    async def create_user(self, email: str) -> User:
        # 비즈니스 로직만 포함
        existing = await self.user_repo.find_by_email(email)
        if existing:
            raise UserAlreadyExistsError(email)
        
        user = User(email=email)
        saved_user = await self.user_repo.save(user)
        
        try:
            await self.email_sender.send(
                to=email,
                subject="Welcome!",
                body="Welcome to our service!"
            )
        except Exception as e:
            self.logger.error(f"Failed to send welcome email: {e}")
        
        self.logger.info(f"Created user: {email}")
        
        return saved_user


# 4. FastAPI 의존성 주입
async def get_user_repository(
    session: AsyncSession = Depends(get_async_session)
) -> UserRepository:
    return SQLAlchemyUserRepository(session)


def get_email_sender() -> EmailSender:
    return SMTPEmailSender(
        smtp_host=settings.SMTP_HOST,
        smtp_port=settings.SMTP_PORT
    )


def get_logger() -> Logger:
    return ConsoleLogger()


def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
    email_sender: EmailSender = Depends(get_email_sender),
    logger: Logger = Depends(get_logger)
) -> UserService:
    return UserService(user_repo, email_sender, logger)


# 5. 라우터
@router.post("/users/", response_model=UserResponse)
async def create_user(
    request: CreateUserRequest,
    service: UserService = Depends(get_user_service)
):
    return await service.create_user(request.email)
```

---

## 6. 코드 스멜 탐지

### SRP 위반 탐지

| 스멜 | 설명 | 해결책 |
|------|------|--------|
| 거대한 클래스 | 클래스가 200줄 이상 | 책임 분리 |
| 많은 의존성 | 생성자에 5개 이상의 인자 | 책임 분리 |
| God Object | 모든 것을 하는 클래스 | 서비스 분리 |
| 여러 변경 이유 | 클래스가 다양한 이유로 변경됨 | 관심사 분리 |

### OCP 위반 탐지

| 스멜 | 설명 | 해결책 |
|------|------|--------|
| if-else 타입 체크 | 타입에 따른 분기문 | 전략 패턴 |
| switch-case 남용 | 유형별 처리 로직 | 팩토리 + 전략 패턴 |
| 신규 기능 시 기존 코드 수정 | 확장 불가능한 구조 | 추상화 도입 |

### LSP 위반 탐지

| 스멜 | 설명 | 해결책 |
|------|------|--------|
| 자식에서 예외 발생 | 오버라이드 메서드가 예외 throw | 계층 재설계 |
| 빈 구현 | 메서드가 아무것도 하지 않음 | 인터페이스 분리 |
| 변경된 동작 | 부모와 다른 동작 수행 | 명세 준수 |

### ISP 위반 탐지

| 스멜 | 설명 | 해결책 |
|------|------|--------|
| 빈 메서드 구현 | 인터페이스 메서드를 비워둠 | 인터페이스 분리 |
| NotImplementedError | 구현하지 않는 메서드 | 인터페이스 세분화 |
| 클라이언트가 사용하지 않는 의존성 | 불필요한 메서드 의존 | 인터페이스 분리 |

### DIP 위반 탐지

| 스멜 | 설명 | 해결책 |
|------|------|--------|
| new 키워드 직접 사용 | 구체 클래스 직접 생성 | 의존성 주입 |
| 구체 클래스 import | 구현체에 직접 의존 | 추상화 도입 |
| 정적 메서드 호출 | 구체화에 결합 | 인스턴스 메서드로 변경 |

---

## 7. 리팩토링 패턴

### Extract Class (클래스 추출)

```python
# Before: 거대한 클래스
class Order:
    def calculate_total(self): ...
    def apply_discount(self): ...
    def validate(self): ...
    def save_to_db(self): ...
    def send_confirmation_email(self): ...
    def generate_invoice_pdf(self): ...


# After: 책임 분리
class Order:
    def __init__(self, items: list[OrderItem]):
        self.items = items
        self._events: list[DomainEvent] = []

class OrderCalculator:
    def calculate_total(self, order: Order) -> Money: ...

class OrderValidator:
    def validate(self, order: Order) -> None: ...

class OrderRepository:
    async def save(self, order: Order) -> None: ...

class OrderNotificationService:
    async def send_confirmation(self, order: Order) -> None: ...

class InvoiceGenerator:
    def generate_pdf(self, order: Order) -> bytes: ...
```

### Replace Conditional with Polymorphism (조건문을 다형성으로)

```python
# Before: 조건문 타입 체크
def calculate_discount(customer_type: str, amount: float) -> float:
    if customer_type == "regular":
        return amount * 0.05
    elif customer_type == "premium":
        return amount * 0.10
    elif customer_type == "vip":
        return amount * 0.15
    return 0


# After: 다형성
class DiscountStrategy(Protocol):
    def calculate(self, amount: float) -> float: ...

class RegularDiscount:
    def calculate(self, amount: float) -> float:
        return amount * 0.05

class PremiumDiscount:
    def calculate(self, amount: float) -> float:
        return amount * 0.10

class VIPDiscount:
    def calculate(self, amount: float) -> float:
        return amount * 0.15
```

---

## 8. 강제화 도구

### mypy 타입 체킹

```toml
# pyproject.toml
[tool.mypy]
python_version = "3.11"
strict = true
disallow_untyped_defs = true
disallow_any_generics = true
check_untyped_defs = true
warn_return_any = true
warn_unused_ignores = true
```

### Ruff 규칙

```toml
[tool.ruff]
select = [
    "E",    # pycodestyle errors
    "F",    # pyflakes
    "W",    # pycodestyle warnings
    "N",    # pep8-naming
    "UP",   # pyupgrade
    "B",    # flake8-bugbear
    "C4",   # flake8-comprehensions
    "SIM",  # flake8-simplify
    "TCH",  # flake8-type-checking
]

[tool.ruff.pep8-naming]
classmethod-decorators = ["classmethod", "pydantic.validator"]
```

### 아키텍처 테스트 (pytest)

```python
# tests/architecture/test_solid.py
import pytest
from pathlib import Path
import ast

def test_no_circular_imports():
    """순환 import 검사"""
    # 구현
    pass

def test_domain_layer_no_infrastructure_imports():
    """도메인 레이어가 인프라에 의존하지 않음"""
    domain_path = Path("app/domain")
    for file in domain_path.rglob("*.py"):
        content = file.read_text()
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert "infrastructure" not in alias.name, \
                        f"Domain should not import infrastructure: {file}"

def test_services_depend_on_interfaces():
    """서비스가 추상화에 의존"""
    # Protocol 사용 검사
    pass
```

---

## 요약 체크리스트

### 코드 리뷰 시 확인 사항

- [ ] **SRP**: 클래스/함수가 하나의 책임만 가지는가?
- [ ] **OCP**: 새로운 기능 추가 시 기존 코드를 수정하지 않는가?
- [ ] **LSP**: 하위 타입이 상위 타입을 완전히 대체할 수 있는가?
- [ ] **ISP**: 클라이언트가 사용하지 않는 메서드에 의존하지 않는가?
- [ ] **DIP**: 추상화에 의존하고 구체화에 의존하지 않는가?

---

## 버전 정보

| 항목 | 값 |
|------|-----|
| 생성일 | 2026-02-23 |
| 버전 | 1.0.0 |
| 기반 | Python 3.11+, FastAPI 0.100+ |

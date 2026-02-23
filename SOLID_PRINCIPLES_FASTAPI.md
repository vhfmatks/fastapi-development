# SOLID Principles in Python and FastAPI

**Comprehensive guidelines with concrete code examples for code review enforcement**

---

## Table of Contents

1. [Introduction](#introduction)
2. [S - Single Responsibility Principle (SRP)](#s---single-responsibility-principle-srp)
3. [O - Open/Closed Principle (OCP)](#o---openclosed-principle-ocp)
4. [L - Liskov Substitution Principle (LSP)](#l---liskov-substitution-principle-lsp)
5. [I - Interface Segregation Principle (ISP)](#i---interface-segregation-principle-isp)
6. [D - Dependency Inversion Principle (DIP)](#d---dependency-inversion-principle-dip)
7. [Code Smells Detection](#code-smells-detection)
8. [Refactoring Patterns](#refactoring-patterns)
9. [Python-Specific Considerations](#pythonspecific-considerations)
10. [FastAPI-Specific Patterns](#fastapispecific-patterns)
11. [Enforcement Tools](#enforcement-tools)

---

## Introduction

SOLID principles are five design principles that guide developers toward creating maintainable, scalable, and robust software. When applied to Python and FastAPI applications, these principles help:

- **Improve Maintainability**: Easier to fix bugs and add features
- **Enhance Testability**: Decoupled components are easier to test
- **Increase Flexibility**: Adapting to new business rules is less painful
- **Simplify Collaboration**: Well-structured code is easier for teams to work with

**Why SOLID in FastAPI?**

FastAPI's features align naturally with SOLID:
- Type hints enable clear interfaces
- Pydantic models enforce data validation separation
- Dependency Injection (`Depends()`) supports DIP
- Router structure promotes SRP
- Async/await patterns support layered architecture

---

## S - Single Responsibility Principle (SRP)

### Definition

**A class or module should have only one reason to change, meaning it should have only one responsibility.**

In FastAPI, this means separating concerns across different layers:
- **Routers**: Only handle HTTP request/response
- **Services**: Contain business logic and orchestration
- **Repositories**: Handle data access only
- **Schemas/Models**: Define data structures and validation
- **Utils**: Common utility functions

### SRP Violations in FastAPI

#### ❌ Violation 1: Fat Endpoint (God Function)

```python
# routers/users.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
import smtplib

router = APIRouter()

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

# VIOLATION: This endpoint handles multiple responsibilities
@router.post("/users/")
def create_user(
    user: UserCreate,
    session: Session = Depends(get_db)
):
    # Responsibility 1: Business validation
    if len(user.password) < 8:
        raise HTTPException(status_code=400, detail="Password too short")
    
    # Responsibility 2: Database query (direct import!)
    if session.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=409, detail="User already exists")
    
    # Responsibility 3: Database insertion
    db_user = User(username=user.username, email=user.email, password=user.password)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    
    # Responsibility 4: Email sending (direct import!)
    try:
        send_welcome_email(user.email, user.username)
    except Exception as e:
        print(f"Error sending email: {e}")
    
    # Responsibility 5: Response formatting
    return {"id": db_user.id, "status": "created"}

# Assume this function exists elsewhere
def send_welcome_email(email, username):
    # Complex SMTP logic
    pass
```

**Problems:**
- Endpoint handles 5 different responsibilities
- Direct imports create tight coupling
- Cannot test email logic in isolation
- Cannot swap email provider easily
- Changes to password logic require modifying endpoint

---

#### ✅ Correction: Separate Layers

```python
# routers/users.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from dependencies import get_user_service

router = APIRouter()

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

# CORRECT: Thin endpoint - only HTTP handling
@router.post("/users/")
def create_user(
    user: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    try:
        user_id = user_service.register_user(
            user.username,
            user.email,
            user.password
        )
        return {"id": user_id, "status": "created"}
    except WeakPasswordException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except DuplicateUserException as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


# services/user_service.py
from repositories.user_repository import UserRepository
from services.email_service import EmailService
from exceptions import WeakPasswordException, DuplicateUserException

class UserService:
    def __init__(
        self,
        user_repo: UserRepository,
        email_service: EmailService
    ):
        self.user_repo = user_repo
        self.email_service = email_service
    
    # Single responsibility: User registration orchestration
    def register_user(self, username: str, email: str, password: str) -> int:
        # Business rule validation
        if len(password) < 8:
            raise WeakPasswordException("Password too short")
        
        # Check for duplicates
        if self.user_repo.user_exists(username, email):
            raise DuplicateUserException("User already exists")
        
        # Delegate to repository
        user_id = self.user_repo.create_user(username, email, password)
        
        # Delegate to email service (async or background)
        try:
            self.email_service.send_welcome_email(email, username)
        except Exception as e:
            # Log error but don't fail registration
            print(f"Warning: Could not send welcome email: {e}")
        
        return user_id


# repositories/user_repository.py
from sqlalchemy.orm import Session
from models import User

class UserRepository:
    def __init__(self, db: Session):
        self.db = db
    
    # Single responsibility: Data access
    def user_exists(self, username: str, email: str) -> bool:
        return self.db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first() is not None
    
    def create_user(self, username: str, email: str, password: str) -> int:
        db_user = User(username=username, email=email, password=password)
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user.id


# services/email_service.py
from abc import ABC, abstractmethod

class EmailService(ABC):
    @abstractmethod
    def send_welcome_email(self, recipient_email: str, username: str):
        pass


class SMTPEmailService(EmailService):
    def send_welcome_email(self, recipient_email: str, username: str):
        # SMTP-specific implementation
        print(f"Sending welcome email to {recipient_email} for {username}")
        # Actual SMTP logic here...


# exceptions.py
class WeakPasswordException(Exception):
    pass

class DuplicateUserException(Exception):
    pass


# dependencies.py
from sqlalchemy.orm import Session
from repositories.user_repository import UserRepository
from services.email_service import SMTPEmailService

def get_db() -> Session:
    # Database connection provider
    pass

def get_user_service(db: Session = Depends(get_db)) -> UserService:
    repo = UserRepository(db)
    email_service = SMTPEmailService()
    return UserService(user_repo=repo, email_service=email_service)
```

**Benefits:**
- Each class has ONE responsibility
- Can test each layer independently
- Can swap email implementation (e.g., use SendGrid, SES, etc.)
- Changes to business logic don't affect data access layer

#### ❌ Violation 2: Mixed Responsibilities in Service

```python
# services/order_service.py
from repositories import OrderRepository, PaymentRepository
from utils import calculate_tax, send_invoice_email

class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        payment_repo: PaymentRepository
    ):
        self.order_repo = order_repo
        self.payment_repo = payment_repo
    
    def process_order(self, order_data):
        # VIOLATION: Handles multiple unrelated concerns
        order = self.order_repo.create(order_data)
        payment = self.payment_repo.charge(order_data.payment_method)
        
        # Tax calculation - separate concern!
        tax = calculate_tax(order.amount)
        
        # Email sending - separate concern!
        send_invoice_email(order.user_email, order.total)
        
        # Reporting - separate concern!
        self.log_order(order)
        
        # Inventory update - separate concern!
        self.update_inventory(order.items)
```

---

#### ✅ Correction: Extract Responsibilities

```python
# services/order_service.py
from repositories import OrderRepository, PaymentRepository
from services.tax_service import TaxService
from services.notification_service import NotificationService
from services.reporting_service import ReportingService
from services.inventory_service import InventoryService

class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        payment_repo: PaymentRepository,
        tax_service: TaxService,  # Injected
        notification_service: NotificationService,  # Injected
        reporting_service: ReportingService,  # Injected
        inventory_service: InventoryService,  # Injected
    ):
        self.order_repo = order_repo
        self.payment_repo = payment_repo
        self.tax_service = tax_service
        self.notification_service = notification_service
        self.reporting_service = reporting_service
        self.inventory_service = inventory_service
    
    # Single responsibility: Order processing orchestration
    def process_order(self, order_data):
        order = self.order_repo.create(order_data)
        
        # Delegate tax calculation
        tax = self.tax_service.calculate(order_data.amount)
        
        # Delegate payment
        payment = self.payment_repo.charge(order_data.payment_method)
        
        # Delegate notifications
        self.notification_service.send_invoice(order.user_email, order.total)
        
        # Delegate reporting
        self.reporting_service.log_order(order)
        
        # Delegate inventory
        self.inventory_service.update(order.items)
        
        return {
            "order_id": order.id,
            "total": order.total,
            "tax": tax
        }


# services/tax_service.py
class TaxService:
    def calculate(self, amount: float) -> float:
        # Tax calculation logic only
        return amount * 0.08
```

### SRP Checklist for Code Reviews

- [ ] Does the class/function have one clear purpose?
- [ ] Can the purpose be stated in one sentence?
- [ ] Are multiple responsibilities mixed in one module?
- [ ] Would changing one responsibility affect unrelated code?
- [ ] Is database logic separated from business logic?
- [ ] Is email/notification logic separate from core logic?

---

## O - Open/Closed Principle (OCP)

### Definition

**Software entities (classes, modules, functions) should be open for extension, but closed for modification.**

In FastAPI, this means:
- Extend functionality through new classes/functions
- Use inheritance or composition instead of modifying existing code
- Use strategy pattern for varying behaviors
- Use dependency injection for pluggable implementations

### OCP Violations in FastAPI

#### ❌ Violation 1: Switch Statement for Payment Methods

```python
# services/payment_service.py
class PaymentService:
    def process_payment(self, amount: float, method: str):
        if method == "credit_card":
            # Process credit card
            return self._process_credit_card(amount)
        elif method == "paypal":
            # Process PayPal
            return self._process_paypal(amount)
        elif method == "bitcoin":
            # Process Bitcoin
            return self._process_bitcoin(amount)
        # VIOLATION: Must modify this method to add new payment methods
        else:
            raise ValueError(f"Unsupported payment method: {method}")
```

**Problems:**
- Adding "Apple Pay" requires modifying existing method
- Risk of breaking existing payment methods
- Growing switch statement
- Cannot test new payment method independently

---

#### ✅ Correction: Strategy Pattern with Dependency Injection

```python
# services/payment_methods.py
from abc import ABC, abstractmethod

class PaymentMethod(ABC):
    """Open for extension - new payment methods implement this"""
    @abstractmethod
    def process(self, amount: float) -> bool:
        pass


class CreditCardPayment(PaymentMethod):
    def process(self, amount: float) -> bool:
        print(f"Processing ${amount} via Credit Card")
        # Credit card logic
        return True


class PayPalPayment(PaymentMethod):
    def process(self, amount: float) -> bool:
        print(f"Processing ${amount} via PayPal")
        # PayPal logic
        return True


class BitcoinPayment(PaymentMethod):
    def process(self, amount: float) -> bool:
        print(f"Processing ${amount} via Bitcoin")
        # Bitcoin logic
        return True


# NEW: Add Apple Pay without touching existing classes!
class ApplePayPayment(PaymentMethod):
    def process(self, amount: float) -> bool:
        print(f"Processing ${amount} via Apple Pay")
        # Apple Pay logic
        return True


# services/payment_service.py
class PaymentService:
    def __init__(self, payment_method: PaymentMethod):
        self.payment_method = payment_method  # Injected dependency
    
    # Closed for modification - just delegates
    def process_payment(self, amount: float) -> bool:
        return self.payment_method.process(amount)


# dependencies.py
from typing import Literal

def get_payment_method(method_name: str) -> PaymentMethod:
    """Factory function - closed for modification"""
    methods = {
        "credit_card": CreditCardPayment,
        "paypal": PayPalPayment,
        "bitcoin": BitcoinPayment,
        "apple_pay": ApplePayPayment,  # Added later!
    }
    
    if method_name not in methods:
        raise ValueError(f"Unsupported payment method: {method_name}")
    
    return methods[method_name]()


# routers/payments.py
from fastapi import APIRouter, Depends
from dependencies import get_payment_method, PaymentService

router = APIRouter()

@router.post("/pay")
def make_payment(
    amount: float,
    method_name: str,
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Depends on PaymentMethod abstraction - open for extension"""
    return payment_service.process_payment(amount)
```

**Benefits:**
- New payment methods added as new classes
- Existing payment classes never modified
- Each payment method can be tested independently
- Factory selects implementation at runtime

#### ❌ Violation 2: Modifying Pydantic Base Models

```python
# schemas/user.py
from pydantic import BaseModel, EmailStr

class UserBaseSchema(BaseModel):
    email: EmailStr
    first_name: str
    middle_name: str
    last_name: str

# VIOLATION: Modifying base class
class UserSchema(UserBaseSchema):
    email: EmailStr
    first_name: str
    middle_name: str
    last_name: str
    id: int  # Added to base
    is_active: bool = False  # Added to base
    refresh_token: str | None = None  # Added to base
    access_token: str | None = None  # Added to base
```

**Problems:**
- Base class modified - violates OCP
- All subclasses affected by changes
- Cannot have different base classes for different use cases

---

#### ✅ Correction: Extend Don't Modify

```python
# schemas/user.py
from pydantic import BaseModel, EmailStr
from typing import Optional

class UserBaseSchema(BaseModel):
    """Closed for modification"""
    email: EmailStr
    first_name: str
    middle_name: str
    last_name: str


class UserCreateSchema(UserBaseSchema):
    """Extends base - open for extension"""
    password: str


class UserResponseSchema(UserBaseSchema):
    """Extends base - open for extension"""
    id: int
    is_active: bool = False
    refresh_token: Optional[str] = None
    access_token: Optional[str] = None


class UserWithTokensSchema(UserResponseSchema):
    """Further extension"""
    tokens: list[str]
```

### OCP Checklist for Code Reviews

- [ ] Can new functionality be added without modifying existing code?
- [ ] Are changes isolated to new classes/modules?
- [ ] Is inheritance used instead of modification?
- [ ] Are conditional logic branches replaced with polymorphism?
- [ ] Are dependencies injected instead of hard-coded?

---

## L - Liskov Substitution Principle (LSP)

### Definition

**Objects of a superclass must be replaceable with objects of a subclass without affecting program correctness.**

In Python, this means:
- Subclasses honor the behavioral contract of their parent class
- Subclasses don't break assumptions made by client code
- Methods maintain expected return types
- Preconditions aren't strengthened (can't add stricter validation)
- Postconditions aren't weakened (can't remove error handling)

### LSP Violations in FastAPI

#### ❌ Violation 1: Repository Breaking Contract

```python
# repositories/base_repository.py
from sqlalchemy.orm import Session
from abc import ABC, abstractmethod

class BaseRepository(ABC):
    """Base repository with contract: returns database model"""
    @abstractmethod
    def get(self, id: int):
        """Returns the database model"""
        pass


# repositories/user_repository.py
class UserRepository(BaseRepository):
    def __init__(self, db: Session):
        self.db = db
    
    # VIOLATION: Returns dict instead of model (breaks contract!)
    def get(self, id: int) -> dict:
        user = self.db.query(User).filter(User.id == id).first()
        if user:
            return {"id": user.id, "name": user.username}  # Wrong return type!
        return {}


# services/user_service.py
class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo
    
    def get_user_info(self, id: int) -> dict:
        # Expects User model based on BaseRepository contract
        user = self.repo.get(id)
        
        # VIOLATION: Assumes dict return, will break!
        return {
            "user_id": user["id"],  # This works if dict returned
            "user_name": user["name"]
        }
```

**Problems:**
- Subclass returns different type than parent specifies
- Client code makes assumptions about return type
- Type checkers won't catch this at runtime
- Replacing with different repository breaks code

---

#### ✅ Correction: Honor Parent Contract

```python
# repositories/base_repository.py
from sqlalchemy.orm import Session
from typing import TypeVar, Generic
from abc import ABC, abstractmethod

T = TypeVar('T')

class BaseRepository(ABC, Generic[T]):
    """Base repository with contract: returns database model"""
    @abstractmethod
    def get(self, id: int) -> T | None:
        """Returns the database model"""
        pass


# repositories/user_repository.py
class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        self.db = db
    
    # CORRECT: Returns User model (honors contract!)
    def get(self, id: int) -> User | None:
        user = self.db.query(User).filter(User.id == id).first()
        return user


# services/user_service.py
from models import User

class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo
    
    def get_user_info(self, id: int) -> dict:
        # Correct: Expects User model based on BaseRepository contract
        user = self.repo.get(id)
        
        if user:
            return {
                "user_id": user.id,
                "user_name": user.username
            }
        
        return {}
```

#### ❌ Violation 2: Base Class Behavior Change in Subclass

```python
# services/caching_service.py
from abc import ABC, abstractmethod

class BaseService(ABC):
    """Base service with retry logic"""
    @abstractmethod
    def execute(self, data):
        pass
    
    def execute_with_retry(self, data, max_retries: int = 3):
        """Retry logic with exponential backoff"""
        for attempt in range(max_retries):
            try:
                return self.execute(data)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                time.sleep(2 ** attempt)  # Exponential backoff


class CachedService(BaseService):
    """Subclass that caches results"""
    def __init__(self):
        self.cache = {}
    
    # VIOLATION: Changes retry behavior without honoring it!
    def execute_with_retry(self, data, max_retries: int = 3):
        # Ignores max_retries parameter!
        if data in self.cache:
                return self.cache[data]
        
        # Always retries exactly 3 times - hardcoded!
        for attempt in range(3):
            try:
                result = self.execute(data)
                self.cache[data] = result
                return result
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(1)
```

**Problems:**
- Subclass silently changes parent behavior
- `max_retries` parameter is ignored
- Client's retry expectations are violated
- Cannot swap `CachedService` for `BaseService` without breaking code

---

#### ✅ Correction: Preserve Parent Behavior

```python
# services/caching_service.py
from abc import ABC, abstractmethod
from typing import Optional

class BaseService(ABC):
    """Base service with retry logic"""
    @abstractmethod
    def execute(self, data):
        pass
    
    def execute_with_retry(
        self,
        data,
        max_retries: int = 3,
        backoff_base: float = 2.0
    ):
        """Retry logic with configurable parameters"""
        for attempt in range(max_retries):
            try:
                return self.execute(data)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                time.sleep(backoff_base ** attempt)  # Configurable backoff


class CachedService(BaseService):
    """Subclass that caches results"""
    def __init__(self, cache_ttl: int = 300):
        self.cache = {}
        self.cache_ttl = cache_ttl
    
    def execute(self, data):
        if data in self.cache:
                return self.cache[data]
        
        result = super().execute(data)  # Call parent execute
        self.cache[data] = result
        return result
    
    def execute_with_retry(self, data, max_retries: int = 3, backoff_base: float = 2.0):
        """CORRECT: Pass parameters to parent"""
        if data in self.cache:
                return self.cache[data]
        
        return super().execute_with_retry(data, max_retries, backoff_base)
```

### LSP Checklist for Code Reviews

- [ ] Does the subclass honor the parent's method contract?
- [ ] Are return types compatible with parent specification?
- [ ] Does the subclass preserve parent invariants?
- [ ] Are preconditions not strengthened (adding validation)?
- [ ] Are postconditions not weakened (removing error handling)?
- [ ] Can the subclass be used anywhere the parent is expected?
- [ ] Does `isinstance()` checking indicate a design issue?

---

## I - Interface Segregation Principle (ISP)

### Definition

**Clients should not be forced to depend on interfaces they don't use. Break large interfaces into smaller, specific ones.**

In FastAPI with Python, this means:
- Use granular protocols/ABCs
- Protocol composition with `&` operator
- Separate read/write interfaces
- Protocol unions (`A | B`) for optional dependencies
- Mixin interfaces vs protocol composition

### ISP Violations in FastAPI

#### ❌ Violation 1: Fat Repository Interface

```python
# repositories/base_repository.py
from abc import ABC, abstractmethod
from typing import List, Optional

# VIOLATION: Fat interface - forces implementation of unused methods
class UserRepository(ABC):
    @abstractmethod
    def get(self, id: int) -> User | None:
        pass
    
    @abstractmethod
    def create(self, user_data) -> int:
        pass
    
    @abstractmethod
    def update(self, id: int, user_data) -> None:
        pass
    
    @abstractmethod
    def delete(self, id: int) -> None:
        pass
    
    # These methods may not be needed by all implementations!
    @abstractmethod
    def soft_delete(self, id: int) -> None:
        pass
    
    @abstractmethod
    def bulk_import(self, users: List[dict]) -> None:
        pass


class SqlUserRepository(UserRepository):
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, id: int) -> User | None:
        return self.db.query(User).filter(User.id == id).first()
    
    def create(self, user_data) -> int:
        # Implementation
        pass
    
    def update(self, id: int, user_data) -> None:
        # Implementation
        pass
    
    def delete(self, id: int) -> None:
        # Implementation
        pass
    
    # VIOLATION: Must implement these even if not needed!
    def soft_delete(self, id: int) -> None:
        raise NotImplementedError("Soft delete not supported")
    
    def bulk_import(self, users: List[dict]) -> None:
        raise NotImplementedError("Bulk import not supported")


# Simple in-memory repo that doesn't need these methods
class InMemoryUserRepository(UserRepository):
    def get(self, id: int) -> User | None:
        # Implementation
        pass
    
    def create(self, user_data) -> int:
        # Implementation
        pass
    
    def update(self, id: int, user_data) -> None:
        # Implementation
        pass
    
    def delete(self, id: int) -> None:
        # Implementation
        pass
    
    def soft_delete(self, id: int) -> None:
        # VIOLATION: Forced to implement
        pass
    
    def bulk_import(self, users: List[dict]) -> None:
        # VIOLATION: Forced to implement
        pass
```

**Problems:**
- Simple repositories must implement methods they don't need
- `NotImplementedError` or dummy implementations pollute code
- Interface is too large to understand
- Violates "client should only depend on what they use"

---

#### ✅ Correction: Segregate Interfaces

```python
# repositories/read_repository.py
from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional

T = TypeVar('T')

class ReadRepository(ABC, Generic[T]):
    """Granular read-only interface"""
    @abstractmethod
    def get(self, id: int) -> T | None:
        pass
    
    @abstractmethod
    def list(self, limit: int = 100, offset: int = 0) -> List[T]:
        pass
    
    @abstractmethod
    def find(self, **filters) -> List[T]:
        pass


# repositories/write_repository.py
class WriteRepository(ABC, Generic[T]):
    """Granular write-only interface"""
    @abstractmethod
    def create(self, data) -> T:
        pass
    
    @abstractmethod
    def update(self, id: int, data) -> None:
        pass
    
    @abstractmethod
    def delete(self, id: int) -> None:
        pass


# repositories/user_repository.py
from typing import Protocol

class ReadUserRepository(Protocol):
    """Protocol for read operations - more Pythonic than ABC"""
    def get(self, id: int) -> User | None: ...
    def list(self, limit: int = 100, offset: int = 0) -> list[User]: ...
    def find(self, **filters) -> list[User]: ...


    def count(self, **filters) -> int: ...


    # Note: No create/update/delete methods!


class WriteUserRepository(Protocol):
    """Protocol for write operations"""
    def create(self, user_data) -> User: ...
    def update(self, id: int, user_data) -> None: ...
    def delete(self, id: int) -> None: ...


    # Note: No get/list/find methods!


# OR: Use ABC for read+write
class ReadWriteUserRepository(ABC, Generic[User]):
    """Combined read+write interface when needed"""
    def get(self, id: int) -> User | None: ...
    def list(self, limit: int = 100, offset: int = 0) -> list[User]: ...
    def find(self, **filters) -> list[User]: ...
    def create(self, data) -> User: ...
    def update(self, id: int, data) -> None: ...
    def delete(self, id: int) -> None: ...


```

**Using segregated interfaces:**

```python
# services/user_read_service.py
from repositories import ReadUserRepository

class UserReadService:
    """Only depends on read operations"""
    def __init__(self, repo: ReadUserRepository):
        self.repo = repo
    
    def get_user_profile(self, id: int):
        user = self.repo.get(id)
        return {"id": user.id, "name": user.username}


# services/user_write_service.py
from repositories import WriteUserRepository

class UserWriteService:
    """Only depends on write operations"""
    def __init__(self, repo: WriteUserRepository):
        self.repo = repo
    
    def create_user(self, user_data):
        user_id = self.repo.create(user_data)
        return {"id": user_id, "status": "created"}


# Or combined when needed
class UserService:
    """Depends on both read and write interfaces"""
    def __init__(
        self,
        repo: ReadWriteUserRepository  # Combined when needed
    ):
        self.repo = repo
    
    def get_user_profile(self, id: int):
        user = self.repo.get(id)
        return {"id": user.id, "name": user.username}
    
    def create_user(self, user_data):
        user_id = self.repo.create(user_data)
        return {"id": user_id, "status": "created"}
```

#### ❌ Violation 2: Service with Unrelated Methods

```python
# services/notification_service.py
from abc import ABC, abstractmethod

# VIOLATION: Fat interface mixing unrelated concerns
class NotificationService(ABC):
    @abstractmethod
    def send_email(self, to: str, subject: str, body: str) -> bool:
        pass
    
    @abstractmethod
    def send_sms(self, to: str, message: str) -> bool:
        pass
    
    @abstractmethod
    def send_push(self, device_id: str, message: str) -> bool:
        pass
    
    @abstractmethod
    def send_webhook(self, url: str, payload: dict) -> bool:
        pass
    
    @abstractmethod
    def log_notification(self, notification_id: str, status: str) -> bool:
        pass


class EmailNotificationService(NotificationService):
    """Only cares about email"""
    def send_email(self, to: str, subject: str, body: str) -> bool:
        # Email logic
        pass
    
    # VIOLATION: Must implement all these methods!
    def send_sms(self, to: str, message: str) -> bool:
        raise NotImplementedError("SMS not supported")
    
    def send_push(self, device_id: str, message: str) -> bool:
        raise NotImplementedError("Push not supported")
    
    def send_webhook(self, url: str, payload: dict) -> bool:
        raise NotImplementedError("Webhook not supported")
    
    def log_notification(self, notification_id: str, status: str) -> bool:
        raise NotImplementedError("Logging not supported")
```

---

#### ✅ Correction: Protocol Composition

```python
# services/email_service.py
from typing import Protocol

class EmailSender(Protocol):
    """Granular protocol for email sending"""
    def send(self, to: str, subject: str, body: str) -> bool: ...


    def send_template(self, template: str, context: dict, to: str) -> bool: ...


    def send_batch(self, recipients: list[str], subject: str, body: str) -> bool: ...


```

**Using protocol composition:**

```python
# services/user_service.py
from typing import Protocol

class EmailSender(Protocol):
    def send(self, to: str, subject: str, body: str) -> bool: ...


class Logger(Protocol):
    def log(self, message: str, level: str) -> None: ...

class EmailUserCreator:
    """Combines email and logging via composition"""
    def __init__(
        self,
        email_service: EmailSender,
        logger: Logger
    ):
        self.email_service = email_service
        self.logger = logger
    
    def create_user_and_notify(self, user_data):
        # Create user (business logic)
        user_id = self._create_user(user_data)
        
        # Compose: send email using email_service
        self.email_service.send(
            to=user_data.email,
            subject="Welcome!",
            body=f"Your account is ready, {user_data.username}"
        )
        
        # Compose: log using logger
        self.logger.log(f"User created: {user_id}", level="INFO")
        
        return user_id
    
    def _create_user(self, user_data):
        # Internal creation logic
        pass
```

### ISP Checklist for Code Reviews

- [ ] Does the interface have only related methods?
- [ ] Are clients forced to implement methods they don't use?
- [ ] Can the interface be split into smaller, focused ones?
- [ ] Are protocols/ABCs granular enough?
- [ ] Can clients compose multiple small interfaces?
- [ ] Are there unused methods in the interface?

---

## D - Dependency Inversion Principle (DIP)

### Definition

**High-level modules should not depend on low-level modules. Both should depend on abstractions.**

In FastAPI, this is critical:
- Use `Depends()` with abstractions (protocols/ABCs)
- High-level modules (services) depend on abstractions, not concretions
- Low-level modules (repositories) implement abstractions
- Easy swapping of implementations for testing

### DIP Violations in FastAPI

#### ❌ Violation 1: Direct Concrete Dependencies in Router

```python
# routers/users.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

# VIOLATION: Direct import of concrete implementations
from repositories.sqlalchemy_user_repository import SQLAlchemyUserRepository
from services.smtp_email_service import SMTPEmailService
from database import get_db

router = APIRouter()

class UserCreate(BaseModel):
    username: str
    email: str
    password: str


@router.post("/users/")
def create_user(
    user: UserCreate,
    session = Depends(get_db)  # Low-level detail in router!
):
    # VIOLATION: Directly instantiates concrete implementations
    email_service = SMTPEmailService()  # Tight coupling!
    user_repo = SQLAlchemyUserRepository(session)  # Tight coupling!
    
    # Business logic
    if len(user.password) < 8:
        raise HTTPException(status_code=400, detail="Password too short")
    
    user_id = user_repo.create_user(user.username, user.email, user.password)
    email_service.send_welcome_email(user.email, user.username)
    
    return {"id": user_id, "status": "created"}
```

**Problems:**
- Router depends on concrete `SMTPEmailService` (can't swap for testing)
- Router depends on concrete `SQLAlchemyUserRepository` (can't swap for tests)
- Cannot easily change email provider or database
- Business logic tightly coupled to infrastructure

---

#### ✅ Correction: Dependency Injection with Abstractions

```python
# repositories/user_repository.py
from abc import ABC, abstractmethod
from typing import Protocol

# Abstract interface - high-level depends on this
class UserRepository(Protocol):
    def create_user(self, username: str, email: str, password: str) -> int: ...
    def get_user(self, id: int) -> User | None: ...
    def user_exists(self, username: str, email: str) -> bool: ...


```


---

## Code Smells Detection

### Common Anti-Patterns in Python/FastAPI

#### 1. God Objects/Fat Controllers

**Detection:**
- Class/function has >3 unrelated responsibilities
- Mixes HTTP handling, business logic, data access, and external calls
- Too many dependencies (>5)
- Long methods (>50 lines)
- Cyclomatic complexity >10

**Example Violation:**
```python
class FatService:
    """VIOLATION: God object with too many responsibilities"""
    def __init__(self, db, cache, email, sms, payments, logging, analytics, notification):
        self.db = db
        self.cache = cache
        self.email = email
        self.sms = sms
        self.payments = payments
        self.logging = logging
        self.analytics = analytics
        self.notification = notification
    
    def process_user_action(self, user_id, action):
        # Handles payment, notification, logging, analytics - too much!
        if action == "buy":
            self.payments.charge(user_id)
            self.notification.send(user_id)
            self.analytics.track(user_id, action)
        elif action == "refund":
            self.payments.refund(user_id)
            self.notification.send(user_id)
            self.analytics.track(user_id, action)
```

**Remediation:** Extract into separate services following SRP

#### 2. Tight Coupling Through Direct Imports

**Detection:**
- Direct imports of concrete classes in high-level modules
- Hard-coded class instantiations
- Cannot substitute implementations for testing
- Dependency graphs show circular references

**Example Violation:**
```python
# routers/orders.py
from services import OrderService  # Concrete import!
from repositories import OrderRepository  # Concrete import!

@router.post("/orders")
def create_order(data: OrderCreate, service: OrderService = OrderService()):
    """VIOLATION: Directly depends on concrete OrderService"""
    return service.create_order(data)
```

**Remediation:** Use dependency injection with abstractions

#### 3. Hard-Coded Dependencies

**Detection:**
- Direct instantiation: `EmailService()` instead of injection
- Hard-coded values in functions
- Configuration mixed with business logic
- Cannot override for testing

**Example Violation:**
```python
class UserService:
    def __init__(self):
        # VIOLATION: Hard-coded concrete dependency
        self.email_sender = SMTPEmailService()  # Cannot swap!
        self.sms_sender = TwilioService()  # Cannot swap!
    
    def send_notification(self, user_id, message):
        self.email_sender.send(...)
        self.sms_sender.send(...)
```

**Remediation:** Use `Depends()` with abstract interfaces

#### 4. Fat Interfaces

**Detection:**
- ABC/Protocol with >7 methods
- Clients only use 2-3 methods from interface
- Methods with unrelated responsibilities
- Interface serves multiple purposes

**Example Violation:**
```python
class FatServiceInterface(ABC):
    """VIOLATION: Fat interface"""
    @abstractmethod
    def method_a(self): pass
    @abstractmethod
    def method_b(self): pass
    @abstractmethod
    def method_c(self): pass
    @abstractmethod
    def method_d(self): pass
    @abstractmethod
    def method_e(self): pass
    @abstractmethod
    def method_f(self): pass
    @abstractmethod
    def method_g(self): pass
```

**Remediation:** Split into granular interfaces

### Automated Detection Tools

#### Cyclomatic Complexity

```bash
# Install complexity analyzer
pip install radon

# Analyze complexity
radon cc app/ -s -a -nb
```

Thresholds:
- **A**: 1-10 (simple)
- **B**: 11-20 (moderate)
- **C**: 21-50 (complex, needs refactoring)
- **D**: >50 (dangerous, should split)

#### Class Size Metrics

```bash
# Lines of code
wc -l routers/*.py services/*.py

# Method count
grep -r "def " *.py | wc -l

# Identify large classes
radon mi app/
```

Thresholds:
- **Small**: <100 lines, <5 methods
- **Medium**: 100-300 lines, 5-10 methods
- **Large**: >300 lines, >10 methods (review recommended)

---

### Code Review Checklist for SOLID Violations

#### SRP Review Checklist
- [ ] Does each class have ONE clear purpose?
- [ ] Can the purpose be stated in one sentence?
- [ ] Is HTTP handling separate from business logic?
- [ ] Is database access in a separate repository?
- [ ] Are notifications/emails in a separate service?

#### OCP Review Checklist
- [ ] Can new functionality be added without modifying existing classes?
- [ ] Are changes isolated to new classes/modules?
- [ ] Is inheritance/composition used for extension?
- [ ] Are conditional branches replaced with polymorphism?
- [ ] Is a factory pattern used for selecting implementations?

#### LSP Review Checklist
- [ ] Do subclasses honor the parent's method contract?
- [ ] Are return types compatible with type hints?
- [ ] Does subclass preserve parent invariants?
- [ ] Are preconditions not strengthened?
- [ ] Are postconditions not weakened?
- [ ] Can subclass be used anywhere parent is expected?

#### ISP Review Checklist
- [ ] Does the interface have only related methods?
- [ ] Can clients be forced to implement unused methods?
- [ ] Is the interface granular enough?
- [ ] Can clients compose multiple small interfaces?
- [ ] Are protocols/ABCs focused on single responsibility?

#### DIP Review Checklist
- [ ] Do high-level modules depend on abstractions, not concretions?
- [ ] Are abstractions (protocols/ABCs) defined first?
- [ ] Can implementations be swapped easily?
- [ ] Is `Depends()` used for dependency injection?
- [ ] Are low-level modules (repositories) injected, not imported directly?
- [ ] Can different implementations be used in tests/production?

---

## Refactoring Patterns

### 1. Extract Method Refactoring

**When to Use:** Extract method when it has multiple responsibilities

**Example:**
```python
# BEFORE: Multiple responsibilities
def process_order(order_data):
    # Responsibility 1: Validate
    if not order_data.items:
        raise ValueError("No items")
    
    # Responsibility 2: Create order
    order_id = create_order_in_db(order_data)
    
    # Responsibility 3: Send email
    send_order_email(order_id, order_data.user_email)
    
    # Responsibility 4: Log
    log_order_created(order_id)
    
    return order_id


# AFTER: Extract responsibilities
def process_order(order_data):
    validate_order(order_data)
    order_id = create_order_in_db(order_data)
    send_order_email(order_id, order_data.user_email)
    log_order_created(order_id)
    return order_id

def validate_order(order_data):
    if not order_data.items:
        raise ValueError("No items")

def create_order_in_db(order_data):
    # Database logic
    pass

def send_order_email(order_id, user_email):
    # Email logic
    pass

def log_order_created(order_id):
    # Logging logic
    pass
```

### 2. Extract Class Refactoring

**When to Use:** Extract class when multiple classes share similar functionality

**Example:**
```python
# BEFORE: Duplicated validation logic across classes
class UserCreateValidator:
    def validate_password(self, password: str):
        if len(password) < 8:
            raise ValidationError("Too short")

class AdminCreateValidator:
    def validate_password(self, password: str):
        if len(password) < 12:
            raise ValidationError("Too short")

class UserUpdateValidator:
    def validate_password(self, password: str):
        if len(password) < 8:
            raise ValidationError("Too short")
```


```python
# AFTER: Extract to base class
class BasePasswordValidator(ABC):
    @abstractmethod
    def validate(self, password: str) -> None:
        pass


class MinLengthValidator(BasePasswordValidator):
    def __init__(self, min_length: int):
        self.min_length = min_length
    
    def validate(self, password: str) -> None:
        if len(password) < self.min_length:
            raise ValidationError(f"Password too short")


class UserCreateValidator(MinLengthValidator):
    def __init__(self):
        super().__init__(8)


class AdminCreateValidator(MinLengthValidator):
    def __init__(self):
        super().__init__(12)
```

### 3. Replace Type Code with Subclass (OCP)

**When to Use:** Add new behavior via subclass instead of modifying existing code

**Example:**
```python
# BEFORE: Modification with risk
class OrderProcessor:
    def process_order(self, order_type, data):
        if order_type == "standard":
            return self._process_standard(data)
        elif order_type == "express":
            return self._process_express(data)
        # VIOLATION: Modify to add new type
        elif order_type == "premium":
            return self._process_premium(data)  # Added later
```

```python
# AFTER: Extend without modification
class OrderProcessor:
    def process_order(self, order_type, data):
        if order_type == "standard":
            return self._process_standard(data)
        elif order_type == "express":
            return self._process_express(data)
        # NEW: Add via subclass, no modification needed
        elif order_type == "premium":
            PremiumOrderProcessor(self).process_order(order_type, data)


class PremiumOrderProcessor(OrderProcessor):
    def process_order(self, order_type, data):
        # Premium-specific logic
        return {"status": "premium_processed", "data": data}
```

### 4. Replace Inheritance with Delegation (LSP/DIP)

**When to Use:** Use composition instead of deep inheritance

**Example:**
```python
# BEFORE: Deep inheritance hierarchy
class BaseService:
    def execute(self, data):
        pass


class EmailService(BaseService):
    def __init__(self):
        self.smtp_client = SMTPClient()
    
    def execute(self, data):
        return self.smtp_client.send(data)


class SMSService(BaseService):
    def __init__(self):
        self.sms_provider = TwilioProvider()
    
    def execute(self, data):
        return self.sms_provider.send(data)


class NotificationService(EmailService, SMSService):
    """VIOLATION: Multiple inheritance - fragile"""
    def __init__(self):
        # Calls both parents (diamond problem risk)
        EmailService.__init__(self)
        SMSService.__init__(self)
```

```python
# AFTER: Composition instead of inheritance
class NotificationService:
    """Uses composition - flexible and testable"""
    def __init__(
        self,
        email_sender: EmailSenderProtocol,
        sms_sender: SMSSenderProtocol
    ):
        self.email_sender = email_sender
        self.sms_sender = sms_sender
    
    def execute(self, data):
        if data.type == "email":
            return self.email_sender.send(data)
        elif data.type == "sms":
            return self.sms_sender.send(data)


# Email and SMS as protocols
class EmailSenderProtocol(Protocol):
    def send(self, data) -> bool: ...


class SMSSenderProtocol(Protocol):
    def send(self, data) -> bool: ...
```

### FastAPI-Specific Refactorings

#### Service Layer Extraction

**Extract business logic from routers**

```python
# BEFORE: Router with business logic
@router.post("/users/")
def create_user(user: UserCreate):
    # Business validation in router
    if len(user.password) < 8:
        raise HTTPException(status_code=400, detail="Too short")
    
    # Database access in router
    user_id = db.add(User(**user.dict()))
    
    return {"id": user_id}
```

```python
# AFTER: Thin router with service injection
@router.post("/users/")
def create_user(
    user: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    """Router only handles HTTP"""
    user_id = user_service.create_user(user)
    return {"id": user_id}


class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
    
    def create_user(self, user_data) -> int:
        # Business validation in service
        if len(user_data.password) < 8:
            raise ValueError("Too short")
        
        return self.user_repo.create(user_data)
```

#### Repository Pattern Implementation

**Extract data access logic**

```python
# BEFORE: Direct database access
@router.get("/users/{id}")
def get_user(id: int, db: Session = Depends(get_db)):
    """VIOLATION: Repository logic in router"""
    user = db.query(User).filter(User.id == id).first()
    return user
```

```python
# AFTER: Repository with dependency injection
@router.get("/users/{id}")
def get_user(
    id: int,
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Router depends on abstraction"""
    return user_repo.get(id)
```

---

## Python-Specific Considerations

### Duck Typing vs SOLID

**Key Insight:** Python's duck typing complements SOLID by enabling structural subtyping without explicit inheritance

#### When to Use Duck Typing

```python
from typing import Protocol

# Protocol for duck typing - flexible and Pythonic
class Logger(Protocol):
    def log(self, message: str) -> None: ...

class EmailSender(Protocol):
    def send(self, to: str, body: str) -> bool: ...


```

**Benefits:**
- Any object with `.log()` method can be used
- No need for explicit inheritance
- More flexible than ABC
- Reduces coupling

#### When to Use Formal Protocols (PEP 544)

```python
from typing import Protocol, runtime_checkable

# Protocol with runtime check - stricter
@runtime_checkable
class Database(Protocol):
    def execute(self, query: str) -> list: ...
    def close(self) -> None: ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...
```

**Benefits:**
- Type checkers (mypy) verify protocol compliance
- Clear contract definition
- Better IDE autocomplete
- Structural subtyping support

### ABC vs Protocol Decision Tree

```
                        ┌─────────────────┐
                        │
      ┌─────────────────┴─────────────────┐
      │ Should I use ABC or Protocol? │
      └─────────────────┬─────────────────┘
                        │
        ┌────────────────┴───────────────┐
        │                                │
    Yes │                               │ No
        │                                   │
        ▼                                   ▼
   ┌─────────┐                         ┌─────────┐
   │ Use ABC │                         │ Use Protocol│
   └────┬────┘                         └────┬────┘
        │                                   │
        ┌────────────────┐                    ┌────────────────┐
        │ Need runtime    │                    │ Need structural  │
        │ checking?         │                    │ subtyping?      │
        ▼                 Yes                 ▼    No           ▼
   ┌─────────┐                   ┌─────────┐   ┌─────────┐
   │Protocol  │                   │ABC     │   │Protocol  │
   └─────────┘                   └─────────┘   └─────────┘
```

**Decision Criteria:**

**Use ABC when:**
- You need `@abstractmethod` decorator
- You want `isinstance(obj, ABC_Class)` checks
- Base class should provide shared implementation
- You're building a framework/library

**Use Protocol when:**
- You want type checking (mypy)
- You want structural subtyping (duck typing)
- You're building an application (not a library)
- Multiple implementations exist independently
- You want protocol composition

### mypy Configuration for SOLID

```toml
# pyproject.toml
[tool.mypy]
plugins = [
    "mypy.plugins.protocol",
]

# Strict mode for SOLID violations
strict = true

# Warn about LSP violations
warn_return_any = true
warn_unused_ignores = false

# Check protocol compliance
# (Protocol checking requires Python 3.8+)
disallow_untyped_defs = true
```

**Check Commands:**

```bash
# Type checking
mypy app/ --strict --show-error-codes

# Check for protocol violations
mypy app/ --enable-incremental
```

---

## FastAPI-Specific Patterns

### 1. Thin Router Pattern (SRP)

**Purpose:** Routers only handle HTTP concerns

```python
from fastapi import APIRouter, Depends, HTTPException
from dependencies import get_order_service

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/")
def create_order(
    order_data: OrderCreate,
    order_service: OrderService = Depends(get_order_service)
):
    """Thin router - delegates everything"""
    try:
        order_id = order_service.create_order(order_data)
        return {"order_id": order_id, "status": "created"}
    except OrderValidationException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal error")
```

### 2. Service Layer Pattern (SRP + DIP)

**Purpose:** Business logic orchestrated with dependencies

```python
from typing import Protocol

class OrderService:
    """Business logic with dependency injection"""
    
    def __init__(
        self,
        order_repo: OrderRepository,  # Abstraction (DIP)
        payment_service: PaymentService,  # Abstraction (DIP)
        notification_service: NotificationService,  # Abstraction (DIP)
    ):
        self.order_repo = order_repo
        self.payment_service = payment_service
        self.notification_service = notification_service
    
    def create_order(self, order_data: OrderCreate) -> Order:
        # Business rule: Validation
        if not order_data.items:
            raise OrderValidationException("No items")
        
        # Orchestrate across layers
        order = self.order_repo.create(order_data)
        self.payment_service.charge(order.payment_method, order.total)
        self.notification_service.send_receipt(order.user_email, order.total)
        
        return order
```

### 3. Repository Pattern (ISP + DIP)

**Purpose:** Data access abstraction

```python
from typing import Protocol, Generic, TypeVar

T = TypeVar('T')

class Repository(Protocol, Generic[T]):
    """Repository protocol - data access abstraction"""
    def get(self, id: int) -> T | None: ...
    def create(self, data: T) -> T: ...
    def update(self, id: int, data: T) -> None: ...
    def delete(self, id: int) -> None: ...
    def list(self, **filters) -> list[T]: ...
    def count(self, **filters) -> int: ...


```

**Concrete Implementations:**

```python
# repositories/sqlalchemy_repository.py
class SQLAlchemyRepository(Generic[T], Repository[T]):
    """SQLAlchemy implementation of Repository protocol"""
    def __init__(self, db: Session, model: type[T]):
        self.db = db
        self.model = model
    
    def get(self, id: int) -> T | None:
        return self.db.query(self.model).filter(self.model.id == id).first()
    
    # ... other methods


# repositories/memory_repository.py (for testing)
class InMemoryRepository(Generic[T], Repository[T]):
    """In-memory implementation for testing"""
    def __init__(self):
        self._storage: dict[int, T] = {}
    
    def get(self, id: int) -> T | None:
        return self._storage.get(id)
    
    def create(self, data: T) -> T:
        new_id = len(self._storage) + 1
        self._storage[new_id] = data
        return data
```

**Using in Service:**

```python
# services/order_service.py
from repositories import Repository

class OrderService:
    def __init__(self, order_repo: Repository[Order]):
        """Depends on Repository abstraction, not concrete"""
        self.order_repo = order_repo
```

### 4. Configuration Pattern (DIP)

**Purpose:** Environment-based configuration

```python
# config/settings.py
from pydantic import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    """Configuration with environment variable support"""
    
    # Database
    database_url: str
    database_pool_size: int = 10
    
    # Email
    smtp_host: str = "localhost"
    smtp_port: int = 587
    smtp_user: str
    smtp_password: str
    
    # Feature flags
    enable_email_notifications: bool = True
    enable_sms_notifications: bool = False
    
    class Config:
        env_file = ".env"
        env_prefix = "APP_"
```

**Dependency Override for Testing:**

```python
# conftest.py (pytest fixtures)
from config import Settings

# Production settings
def get_settings() -> Settings:
    return Settings()


# Test settings
def get_test_settings() -> Settings:
    return Settings(
        database_url="sqlite:///test.db",
        smtp_host="localhost",
        enable_email_notifications=False  # Override for tests
    )


# Override in test
@pytest.fixture
def settings_override():
    """Override settings for testing"""
    return get_test_settings()


# Test with override
def test_order_creation(settings_override):
    """Test with overridden settings"""
    order_service = OrderService(settings=settings_override())
    # Test with mocked settings
```

---

## Enforcement Tools

### 1. Pylint Configuration

```toml
# pyproject.toml
[tool.pylint.main]

# Enable SOLID-related checks
load-plugins = [
    "pylint.extensions.docstring",
]

# Disable unnecessary checks that conflict with SOLID
disable = [
    "C0103",  # Missing docstring on magic method
    "R0901",  # Too few public methods (can be good for focused classes)
]

# Check for too many arguments (SRP violation)
max-args = 7

# Check for too many public methods (ISP violation)
max-public-methods = 20

# Check for complex constructs (OCP/LSP violations)
max-branches = 12
max-returns = 6

# Check for cyclomatic complexity
max-complexity = 10
```

**Installation:**

```bash
pip install pylint pylint-sqlalchemy pylint-fastapi
```

**Running:**

```bash
# Check specific file
pylint services/user_service.py --max-line-length=100

# Full project with SOLID focus
pylint app/ --rcfile=.pylintrc.solid
```

**Custom Pylint Rules for SOLID:**

```python
# pylintrc.solid.py
from pylint.checkers import BaseChecker

class TooManyResponsibilitiesChecker(BaseChecker):
    """Check for SRP violations - too many methods"""
    
    name = "too-many-responsibilities"
    msgs = {
        "C9001": (
            "Class has too many methods (>10), likely SRP violation"
        )
    }
    
    def visit_classdef(self, node):
        if node.bases and len(node.body) > 10:
            self.add_message("C9001", node=node)
```

### 2. mypy Configuration

```toml
# pyproject.toml
[tool.mypy]
python_version = "3.8"
strict = true
warn_return_any = true
warn_unused_ignores = false

# Check for SOLID violations
disallow_untyped_defs = true
disallow_any_generics = true
no_implicit_optional = true
strict_optional = true
```

**Commands:**

```bash
# Type check with SOLID focus
mypy app/ --strict --show-error-codes --html-report mypy-report.html

# Check protocol compliance
mypy app/ --enable-incremental --warn-redundant-casts
```

### 3. Radon (Cyclomatic Complexity)

```toml
# setup.cfg or pyproject.toml
[radon]
format = "html"
output_file = "radon-report.html"
skip = "test_*.py"
```

**Commands:**

```bash
# Analyze complexity
radon cc app/ -s -a -nb

# Check specific file
radon cc services/user_service.py
```

**Thresholds for Refactoring:**

- **1-10 (A)**: Simple, no action needed
- **11-20 (B)**: Moderate, consider refactoring
- **21-50 (C)**: Complex, should refactor
- **>50 (D)**: Danger zone, must split

### 4. pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      # Type checking
      - id: mypy
        name: mypy
        entry: mypy --strict
        language: system
        types: [python]
      
      # Complexity checking
      - id: radon
        name: radon
        entry: radon cc app/ -B -C -F
        language: system
        pass_filenames: test_*.py
      
      # Linting
      - id: pylint
        name: pylint
        entry: pylint --rcfile=.pylintrc.solid
        language: system
        pass_filenames: test_*.py
```

### 5. GitHub Actions for Automated Enforcement

```yaml
# .github/workflows/solid-check.yml
name: SOLID Principles Check

on:
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  solid-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: "3.11"
      
      - name: Install dependencies
        run: |
          pip install mypy pylint radon
      
      - name: Run mypy
        run: |
          mypy app/ --strict
      
      - name: Run pylint
        run: |
          pylint app/ --rcfile=.pylintrc.solid
      
      - name: Run radon
        run: |
          radon cc app/ -B -C -F
      
      - name: Comment on PR
        uses: actions/github-script@v6
        if: failure()
        env:
          COMMENT: |
            ${{ steps.radon.outputs }}
```

### Automated Code Review Bot

```python
# Use GitHub Actions to comment on SOLID violations
# Requires GitHub App installation

# Example: Comment on PR when complexity is too high
def check_solid_violations(pr_files):
    """Analyze PR and comment on SOLID violations"""
    for file_path in pr_files:
        # Check complexity
        result = subprocess.run(
            ["radon", "cc", file_path, "-B", "-C"],
            capture_output=True
        )
        
        if result.returncode == 0:
            complexity = json.loads(result.stdout)
            
            # Comment if complexity is high
            if complexity["average_complexity"] > 10:
                comment = f"""
                ⚠️ SOLID Violation Alert
                
                **File:** `{file_path}`
                **Cyclomatic Complexity:** {complexity['average_complexity']}
                
                This violates SRP (too many responsibilities) and may indicate:
                - God object/function
                - Need for refactoring
                
                Consider splitting into smaller, focused classes.
                """
                post_comment(comment)
```

---

## Summary: SOLID in FastAPI Development

### Quick Reference

| Principle | Key Concept | FastAPI Pattern | Tool Support |
|-----------|---------------|----------------|--------------|
| SRP | One responsibility per class | Thin routers, service layer | Pylint (max-args), Radon (complexity) |
| OCP | Open for extension, closed for modification | Strategy pattern, factory functions | Pylint (max-branches) |
| LSP | Subtypes substitutable for base type | Protocol-based design, honor contracts | mypy (type checking) |
| ISP | Small, focused interfaces | Granular protocols, protocol composition | Pylint (max-public-methods) |
| DIP | Depend on abstractions, not concretions | Depends() with protocols/ABCs | Pylint (import dependencies) |

### Best Practices Summary

1. **Always start with abstractions** before implementations
2. **Use dependency injection** (FastAPI `Depends()`) everywhere
3. **Keep classes small and focused** (SRP)
4. **Prefer composition over deep inheritance** (LSP/DIP)
5. **Use protocols for flexible contracts** (Python 3.8+)
6. **Separate HTTP, business, and data layers**
7. **Make everything testable** by injecting dependencies
8. **Use configuration management** instead of hard-coding
9. **Apply code reviews with checklists** consistently
10. **Automate enforcement** with linters and CI/CD

---

## References

- [FastAPI Official Documentation](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [Applying SOLID Principles in FastAPI](https://medium.com/@annavaws/applying-solid-principles-in-fastapi-a-practical-guide-cf0b109c803c)
- [Building Resilient APIs with SOLID](https://medium.com/@clarence.grady/building-resilient-apis-embracing-solid-principles-in-python-with-fastapi-3c76c77e2d7a)
- [SOLID Principles in Python - Real Python](https://realpython.com/solid-principles-python/)
- [Python SOLID Full Guide](https://files.realpython.com/media/The-SOLID-Principles-in-Python-Improve-Your-OOP-Design_Watermarked.a70bbae152e8.jpg)
- [PEP 544 - Protocols](https://peps.python.org/pep-0544/)

---

**Document Version:** 1.0.0
**Last Updated:** February 23, 2026
**Maintained by:** Development Team

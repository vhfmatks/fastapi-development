# Python Naming Conventions

Comprehensive Python naming guidelines based on PEP 8 with extensions for modern Python practices.

---

## Table of Contents

1. [Core Principles](#core-principles)
2. [Variable Naming](#variable-naming)
3. [Function Naming](#function-naming)
4. [Class Naming](#class-naming)
5. [Constant Naming](#constant-naming)
6. [Module and Package Naming](#module-and-package-naming)
7. [Type Variable Naming](#type-variable-naming)
8. [Private and Protected Members](#private-and-protected-members)
9. [Special Method Naming](#special-method-naming)
10. [Async Function Naming](#async-function-naming)
11. [Beyond PEP 8: Modern Python](#beyond-pep-8-modern-python)

---

## Core Principles

### The Golden Rule
> **Names should reveal intent** - If you need a comment to explain what a variable does, rename it.

### Readability Hierarchy
1. **Clarity** > Brevity (except in very narrow scopes)
2. **Explicit** > Implicit
3. **Verbs** for actions, **Nouns** for things

### Common Anti-Patterns

| ❌ Bad | ✅ Good | Why? |
|--------|---------|-------|
| `d` | `days_until_deadline` | Single letters lack meaning |
| `data` | `user_profile` | Too generic |
| `temp` | `temporary_user_cache` | Vague purpose |
| `flag` | `is_admin` | Flag is a keyword, use predicate |
| `handle_data` | `process_user_request()` | "handle" and "data" are too generic |

---

## Variable Naming

### Standard Variables

```python
# ✅ GOOD: snake_case, descriptive
user_name = "John"
max_retry_count = 3
is_authenticated = True
email_address = "user@example.com"

# ❌ BAD: camelCase, cryptic, or too short
userName = "John"  # Not Pythonic
max = 3  # Too short
auth = True  # Not descriptive enough
e = "user@example.com"  # Single letter
```

### Boolean Variables

Use `is_`, `has_`, `can_`, `should_`, `will_` prefixes:

```python
# ✅ GOOD: Predicate form
is_active = True
has_permission = False
can_edit = True
should_retry = False
will_update = True

# ❌ BAD: Not predicates
active = True  # Missing "is_"
permission = False  # Missing "has_"
edit = True  # Missing "can_"
```

### Collection Variables

Pluralize collection names to indicate multiple items:

```python
# ✅ GOOD: Plural forms
users = [user1, user2, user3]
order_items = ["item1", "item2"]
error_messages = ["Error 1", "Error 2"]

# ❌ BAD: Singular for collections
user = [user1, user2, user3]  # Misleading
order_item = ["item1", "item2"]  # Misleading
```

### Temporary Variables

Even short-lived variables should be descriptive:

```python
# ✅ GOOD: Even temporary variables have meaning
def process_user_profile(user_data: dict):
    # Extract with meaningful names
    user_id = user_data.get("user_id")
    profile_type = user_data.get("profile_type")
    return user_id, profile_type

# ❌ BAD: Single letters in non-trivial scopes
def process_user_profile(user_data: dict):
    # Cryptic!
    uid = user_data.get("user_id")
    pt = user_data.get("profile_type")
    return uid, pt
```

**Exception**: Single letters are acceptable in:
- Loop indices (`for i in range(10):`)
- Lambda arguments when meaning is obvious
- Very short mathematical formulas

---

## Function Naming

### Standard Functions

```python
# ✅ GOOD: verb_noun snake_case
def get_user_by_id(user_id: int) -> User:
    """Retrieve a user by their ID."""
    pass

def create_user_account(username: str, email: str) -> User:
    """Create a new user account."""
    pass

def validate_email_address(email: str) -> bool:
    """Check if email is valid."""
    pass

def calculate_total_amount(items: list[Item]) -> float:
    """Calculate total price of all items."""
    pass

# ❌ BAD: Wrong case, wrong word order
def getUserById(user_id: int):  # camelCase in Python
def userAccountCreate(username, email):  # Noun-verb, not verb-noun
def isEmailValid(email):  # Predicate for non-boolean return
def totalAmountCalculate(items):  # Noun-verb for function
```

### Common Verb Prefixes

| Verb | Usage | Example |
|------|--------|---------|
| `get_` | Retrieve data without side effects | `get_user()`, `get_config()` |
| `fetch_` | Retrieve from external source | `fetch_user_data()`, `fetch_weather()` |
| `create_` | Make new entity | `create_user()`, `create_order()` |
| `update_` | Modify existing entity | `update_user()`, `update_status()` |
| `delete_` | Remove entity | `delete_user()`, `remove_cache()` |
| `save_` | Persist to storage | `save_to_db()`, `save_to_file()` |
| `validate_` | Check validity | `validate_input()`, `validate_email()` |
| `calculate_` | Compute value | `calculate_total()`, `calculate_average()` |
| `process_` | Handle/transform | `process_payment()`, `process_order()` |
| `check_` | Test condition | `check_permissions()`, `check_status()` |
| `find_` | Search for something | `find_by_name()`, `find_duplicates()` |
| `send_` | Transmit externally | `send_email()`, `send_notification()` |
| `build_` | Construct complex object | `build_response()`, `build_url()` |
| `parse_` | Interpret data | `parse_json()`, `parse_date()` |
| `convert_` | Transform format | `convert_to_json()`, `convert_to_string()` |
| `format_` | Prepare for display | `format_date()`, `format_currency()` |

### Boolean-Returning Functions

```python
# ✅ GOOD: `is_`, `has_`, `can_` predicates
def is_admin(user: User) -> bool:
    """Check if user has admin privileges."""
    return user.role == "admin"

def has_permission(user: User, resource: str) -> bool:
    """Check if user can access resource."""
    return resource in user.permissions

def can_edit(user: User, document: Document) -> bool:
    """Check if user can edit document."""
    return document.owner_id == user.id

# ❌ BAD: Non-predicate names for boolean functions
def admin(user: User) -> bool:  # Should be is_admin()
def permission(user: User, resource: str) -> bool:  # Should be has_permission()
def edit(user: User, document: Document) -> bool:  # Should be can_edit()
```

### Generator Functions

Append `_generator` suffix if return type is not immediately obvious:

```python
# ✅ GOOD: Clear generator functions
def get_users_generator(batch_size: int = 100):
    """Yield users in batches for memory efficiency."""
    offset = 0
    while True:
        users = fetch_users(offset, batch_size)
        if not users:
            break
        yield from users
        offset += batch_size

# Alternative: Clear from context
def stream_user_updates():
    """Stream user updates in real-time."""
    while True:
        update = get_next_update()
        if update:
            yield update
```

---

## Class Naming

### Standard Classes

```python
# ✅ GOOD: PascalCase, nouns
class UserService:
    """Service for user-related business logic."""
    pass

class UserRepository:
    """Repository for user data access."""
    pass

class EmailValidator:
    """Validator for email addresses."""
    pass

class OrderProcessor:
    """Processes orders."""
    pass

# ❌ BAD: Wrong case, wrong part of speech
class userService:  # camelCase
class user_repository:  # snake_case
class Validating:  # Verb/participle, should be noun
class ProcessOrder:  # Verb phrase, should be noun
```

### Class Suffixes

| Suffix | Usage | Example |
|--------|--------|---------|
| `Service` | Business logic | `UserService`, `OrderService` |
| `Repository` | Data access | `UserRepository`, `ProductRepository` |
| `Model` | Database model | `UserModel`, `ProductModel` |
| `Schema` | Pydantic model | `UserSchema`, `UserCreateSchema` |
| `Validator` | Validation logic | `EmailValidator`, `PasswordValidator` |
| `Manager` | Resource management | `CacheManager`, `ConnectionManager` |
| `Builder` | Object construction | `ResponseBuilder`, `URIBuilder` |
| `Factory` | Object creation | `ServiceFactory`, `RepositoryFactory` |
| `Handler` | Event/request handling | `RequestHandler`, `ErrorHandler` |
| `Adapter` | Interface adaptation | `CacheAdapter`, `StorageAdapter` |
| `Strategy` | Swappable algorithm | `PaymentStrategy`, `CacheStrategy` |
| `Config` | Configuration | `DatabaseConfig`, `APIConfig` |
| `Exception` | Custom errors | `UserNotFoundException`, `ValidationError` |

### Abstract Base Classes

Use `Base` or `Abstract` prefix for ABCs:

```python
# ✅ GOOD: Clear ABCs
class BaseService(ABC):
    """Base class for all services."""
    pass

class AbstractRepository(ABC):
    """Abstract repository interface."""
    pass

class BaseValidator(ABC):
    """Base validator with common logic."""
    pass

# ❌ BAD: Unclear base classes
class Service(ABC):  # Too generic
class Repository(ABC):  # Missing "Base" or "Abstract"
```

### Mixin Classes

Use `Mixin` suffix:

```python
# ✅ GOOD: Clear mixins
class TimestampMixin:
    """Adds timestamp fields to models."""
    created_at: datetime
    updated_at: datetime

class LoggableMixin:
    """Adds logging capabilities."""
    def log(self, message: str):
        print(f"[LOG] {message}")

# ❌ BAD: Unclear mixins
class Timestamp:  # Not clear it's a mixin
class Loggable:  # Missing "Mixin"
```

---

## Constant Naming

### Module-Level Constants

```python
# ✅ GOOD: UPPER_SNAKE_CASE at module level
MAX_RETRY_COUNT = 3
DEFAULT_TIMEOUT = 30
API_BASE_URL = "https://api.example.com"
MIN_PASSWORD_LENGTH = 8

# Configuration constants
DATABASE_URL = "postgresql://localhost/mydb"
CACHE_TTL = 3600  # seconds

# ❌ BAD: Wrong case or wrong location
max_retry_count = 3  # Should be UPPER_SNAKE_CASE
MAX_RETRY = 3  # Too short
APIURL = "https://api.example.com"  # Missing underscores
```

### Class-Level Constants

```python
# ✅ GOOD: UPPER_SNAKE_CASE in classes
class Config:
    MAX_CONNECTIONS = 100
    DEFAULT_TIMEOUT = 30
    API_VERSION = "v1"

class UserService:
    MIN_AGE = 18
    MAX_LOGIN_ATTEMPTS = 5
    ACCOUNT_LOCKOUT_DURATION = 3600  # seconds

# ❌ BAD: Wrong case
class Config:
    max_connections = 100  # Should be UPPER
    defaultTimeout = 30  # camelCase
```

### Enum Members

```python
# ✅ GOOD: UPPER_SNAKE_CASE for enum members
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"

class OrderStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

# ❌ BAD: Wrong case for enum members
class UserRole(str, Enum):
    Admin = "admin"  # PascalCase
    moderator = "moderator"  # snake_case
```

### Magic Numbers

Replace magic numbers with named constants:

```python
# ✅ GOOD: Named constants
def process_retry(request, max_attempts: int = MAX_RETRY_COUNT):
    for attempt in range(max_attempts):
        if attempt == MAX_RETRY_COUNT - 1:
            raise Exception("Max retries exceeded")
        try:
            return execute_request(request)
        except:
            time.sleep(RETRY_DELAY)
            continue

MAX_RETRY_COUNT = 3
RETRY_DELAY = 5  # seconds

# ❌ BAD: Magic numbers
def process_retry(request, max_attempts: int = 3):
    for attempt in range(max_attempts):
        if attempt == 2:  # What does 2 mean?
            raise Exception("Max retries exceeded")
        try:
            return execute_request(request)
        except:
            time.sleep(5)  # What does 5 mean?
            continue
```

---

## Module and Package Naming

### Module Files

```python
# ✅ GOOD: snake_case.py
user_service.py
database_repository.py
email_validator.py
order_processor.py

# ❌ BAD: Wrong case or wrong separators
userService.py  # camelCase
database-repository.py  # hyphen (invalid)
database_repository.PY  # uppercase extension
DatabaseRepository.py  # PascalCase
```

### Package Directories

```python
# ✅ GOOD: snake_case directories
app/
├── services/
├── repositories/
├── validators/
└── processors/

# ❌ BAD: Wrong case
app/
├── Services/  # PascalCase
├── service/  # singular when should be plural
└── email_validator/  # module, not package
```

### Module Organization Example

```python
# services/__init__.py
from .user_service import UserService
from .order_service import OrderService
from .email_service import EmailService

__all__ = ["UserService", "OrderService", "EmailService"]
```

---

## Type Variable Naming

### Generic Type Variables

```python
# ✅ GOOD: Single capital letters for generics
from typing import TypeVar, Generic

T = TypeVar('T')  # Any type
K = TypeVar('K')  # Key type
V = TypeVar('V')  # Value type

class Repository(Generic[T]):
    def get(self, id: int) -> T:
        pass

class Dictionary(Generic[K, V]):
    def get(self, key: K) -> V:
        pass

# ❌ BAD: Wrong case for type variables
t = TypeVar('t')  # Should be uppercase
Type = TypeVar('Type')  # Too long, reserved word risk
```

### Descriptive Type Variables

For complex types, use descriptive names with suffix `_T`:

```python
# ✅ GOOD: Descriptive for complex types
UserId_T = TypeVar('UserId_T', bound=int)
Email_T = TypeVar('Email_T', bound=str)

class UserService:
    def get_user(self, user_id: UserId_T) -> User:
        pass
    
    def find_by_email(self, email: Email_T) -> User:
        pass
```

---

## Private and Protected Members

### Single Underscore: Protected (Internal API)

```python
# ✅ GOOD: _prefix for protected members
class UserService:
    def __init__(self, repository):
        self._repository = repository  # Protected, use internally
        self._cache = {}  # Internal cache
    
    def _validate_user(self, user: User) -> bool:
        """Internal validation, not part of public API."""
        return user.is_active

# Usage: Internal only (not enforced by Python)
service = UserService(repo)
service._validate_user(user)  # Possible but discouraged
```

### Double Underscore: Private (Name Mangling)

```python
# ✅ GOOD: __prefix for private members
class UserService:
    def __init__(self, repository):
        self.__repository = repository  # Private (name mangled)
        self.__cache = {}  # Private (name mangled)
    
    def __validate_user(self, user: User) -> bool:
        """Private validation."""
        return user.is_active

# Usage: Name mangling prevents accidental access
service = UserService(repo)
service.__validate_user(user)  # AttributeError!
service._UserService__validate_user(user)  # Possible but very discouraged
```

### Module-Level Private Functions

```python
# ✅ GOOD: _prefix for internal module functions
def _calculate_hash(value: str) -> str:
    """Internal helper for calculating hash."""
    return hashlib.md5(value.encode()).hexdigest()

def _format_date(dt: datetime) -> str:
    """Internal date formatter."""
    return dt.strftime("%Y-%m-%d")

# Public API
def get_user_profile(user_id: int) -> dict:
    user = fetch_user(user_id)
    return {
        "hash": _calculate_hash(user.email),
        "created": _format_date(user.created_at)
    }
```

---

## Special Method Naming

### Dunder Methods

```python
# ✅ GOOD: Proper dunder methods
class User:
    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email
    
    def __repr__(self) -> str:
        """Developer representation."""
        return f"User(name={self.name!r}, email={self.email!r})"
    
    def __str__(self) -> str:
        """User-friendly representation."""
        return self.name
    
    def __eq__(self, other: object) -> bool:
        """Equality comparison."""
        if not isinstance(other, User):
            return NotImplemented
        return self.email == other.email
    
    def __hash__(self) -> int:
        """Make hashable for sets/dicts."""
        return hash(self.email)

# ❌ BAD: Custom dunder methods
class User:
    def __custom_method__(self):  # Non-standard dunder
        pass
    
    def __validate__(self):  # Should be regular method
        pass
```

### Context Managers

```python
# ✅ GOOD: Standard context manager methods
class DatabaseConnection:
    def __enter__(self):
        """Enter context."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context."""
        self.close()
        return False  # Don't suppress exceptions

# Usage
with DatabaseConnection() as conn:
    conn.execute_query("SELECT * FROM users")
```

### Async Context Managers

```python
# ✅ GOOD: Async context manager
class AsyncDatabaseConnection:
    async def __aenter__(self):
        """Enter async context."""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Exit async context."""
        await self.close()
        return False

# Usage
async with AsyncDatabaseConnection() as conn:
    await conn.execute_query("SELECT * FROM users")
```

---

## Async Function Naming

### Async Functions

```python
# ✅ GOOD: Clear async naming
async def fetch_user_async(user_id: int) -> User:
    """Fetch user from external API asynchronously."""
    async with aiohttp.ClientSession() as session:
        async with session.get(f"/users/{user_id}") as response:
            data = await response.json()
            return User(**data)

async def send_email_async(
    recipient: str,
    subject: str,
    body: str
) -> bool:
    """Send email asynchronously."""
    await email_client.send_async(recipient, subject, body)
    return True

# ❌ BAD: Missing async suffix or misleading
async def get_user(user_id: int) -> User:  # Should hint async
def fetch_user_async(user_id: int) -> User:  # Missing async keyword
async def get_user_data(user_id: int):  # Generic, unclear it's async
```

### Naming Convention Options

| Convention | Usage | Example |
|------------|--------|---------|
| `async def verb_noun_async` | Explicit async indication | `fetch_user_async()` |
| `async def verb_noun` | When context is clear | `fetch_user()` |
| `async def a_verb_noun` | Short prefix | `afetch_user()` (rare) |

**Recommendation**: Use `async def verb_noun()` when file is clearly async module, otherwise use `_async` suffix.

---

## Beyond PEP 8: Modern Python

### Type Hints in Names

Include type hints in complex cases:

```python
# ✅ GOOD: Type hints clarify complex types
def get_users(
    page: int,
    page_size: int
) -> PageResult[User]:
    """Get paginated users."""
    pass

def process_items(
    items: list[Item] | None
) -> list[ProcessedItem]:
    """Process items with optional input."""
    pass

# Type alias for clarity
UserId = int
Email = str

def get_user_by_email(email: Email) -> User | None:
    """Get user by email address."""
    pass
```

### Dataclass Naming

```python
# ✅ GOOD: Clear dataclass names
from dataclasses import dataclass

@dataclass
class UserProfile:
    """User profile data."""
    name: str
    email: str
    age: int

@dataclass
class APIResponse:
    """Standard API response wrapper."""
    success: bool
    data: dict | None
    error: str | None

# ❌ BAD: Unclear dataclass names
@dataclass
class Data:  # Too generic
    name: str
    email: str
```

### Pydantic Model Naming

```python
# ✅ GOOD: Schema suffix for Pydantic models
from pydantic import BaseModel, EmailStr

class UserCreateSchema(BaseModel):
    """Schema for user creation requests."""
    username: str
    email: EmailStr
    password: str

class UserResponseSchema(BaseModel):
    """Schema for user responses."""
    id: int
    username: str
    email: EmailStr
    is_active: bool

class UserUpdateSchema(BaseModel):
    """Schema for user updates."""
    email: EmailStr | None = None
    is_active: bool | None = None

# ❌ BAD: Missing Schema suffix
class UserCreate(BaseModel):  # Unclear if it's Pydantic model
    username: str
    email: EmailStr
```

---

## Code Review Checklist for Python Naming

- [ ] **Variables**: Use snake_case and are descriptive?
- [ ] **Booleans**: Use predicate form (`is_`, `has_`, `can_`)?
- [ ] **Collections**: Use plural form for lists/dicts?
- [ ] **Functions**: Use verb_noun snake_case?
- [ ] **Classes**: Use PascalCase nouns?
- [ ] **Constants**: Use UPPER_SNAKE_CASE?
- [ ] **Privates**: Use `_` for protected, `__` for private?
- [ ] **Magic Numbers**: Replaced with named constants?
- [ ] **Abbreviations**: Avoided unless widely known?
- [ ] **Type Hints**: Included for complex types?
- [ ] **Async Functions**: Clearly marked as async?
- [ ] **Single Letters**: Only used in trivial scopes?
- [ ] **Generic Names**: Avoided (`data`, `temp`, `flag`)?

---

## Quick Reference

| Category | Convention | Example |
|-----------|-------------|---------|
| Variables | `snake_case` | `user_name`, `is_active` |
| Functions | `verb_noun()` | `get_user()`, `calculate_total()` |
| Classes | `PascalCase` | `UserService`, `UserRepository` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT` |
| Modules | `snake_case.py` | `user_service.py` |
| Packages | `snake_case/` | `services/` |
| Type Variables | `SingleCapital` | `T`, `K`, `V` |
| Protected | `_leading_underscore` | `_internal_method()` |
| Private | `__double_underscore` | `__private_method()` |
| Async | `async def verb_noun` | `async def fetch_user()` |
| Booleans | `is_/has_/can_` | `is_admin()`, `has_permission()` |
| Collections | Plural | `users`, `items` |

---

## References

- [PEP 8: Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 484: Type Hints](https://peps.python.org/pep-0484/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [Real Python: Python Naming Conventions](https://realpython.com/python-pep8-naming/)

---

**Last Updated**: 2026-02-23  
**Version**: 1.0.0  
**Based on**: PEP 8, Python 3.11+

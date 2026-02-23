# FastAPI & REST API Naming Conventions

Comprehensive naming guidelines for FastAPI projects including routers, dependencies, middleware, and REST API endpoints.

---

## Table of Contents

1. [FastAPI-Specific Patterns](#fastapi-specific-patterns)
2. [Router Naming](#router-naming)
3. [Endpoint Function Naming](#endpoint-function-naming)
4. [URL Path Naming](#url-path-naming)
5. [Dependency Function Naming](#dependency-function-naming)
6. [Middleware Naming](#middleware-naming)
7. [Pydantic Schema Naming](#pydantic-schema-naming)
8. [Exception Naming](#exception-naming)
9. [WebSocket Naming](#websocket-naming)
10. [Background Task Naming](#background-task-naming)

---

## FastAPI-Specific Patterns

### Core Principles

1. **HTTP Method Maps to Action**
   - `GET` → Retrieve (noun)
   - `POST` → Create (verb+noun)
   - `PUT` → Replace (verb+noun)
   - `PATCH` → Partial Update (verb+noun)
   - `DELETE` → Remove (verb+noun)

2. **RESTful Resource Hierarchy**
   - Resources are nouns (`users`, `orders`)
   - Collections are plural (`/users/`, `/orders/`)
   - Individual items use ID (`/users/123/`)

3. **FastAPI Integration**
   - Routers: Plural noun modules (`routers/users.py`)
   - Dependencies: Clear provider functions (`get_current_user()`)
   - Middleware: Descriptive class names (`LoggingMiddleware`)

---

## Router Naming

### Router File Naming

```python
# ✅ GOOD: Plural noun, snake_case
# routers/users.py
router = APIRouter(prefix="/users", tags=["Users"])

# routers/orders.py
router = APIRouter(prefix="/orders", tags=["Orders"])

# routers/auth.py
router = APIRouter(prefix="/auth", tags=["Authentication"])

# ❌ BAD: Wrong case or wrong form
# routers/user.py  # Singular, should be plural
# routers/UserRouter.py  # PascalCase, wrong
# routers/user-routes.py  # hyphen, invalid
```

### Router Instance Naming

```python
# ✅ GOOD: Clear, descriptive router instances
user_router = APIRouter(prefix="/users", tags=["Users"])
order_router = APIRouter(prefix="/orders", tags=["Orders"])
admin_router = APIRouter(prefix="/admin", tags=["Admin"])

# ❌ BAD: Unclear router names
router1 = APIRouter()  # What does router1 do?
user_api = APIRouter()  # api is redundant
r = APIRouter()  # Too short
```

### Router Organization

```python
# ✅ GOOD: Organized by domain
# routers/__init__.py
from fastapi import APIRouter
from .users import router as users_router
from .orders import router as orders_router
from .auth import router as auth_router

api_router = APIRouter()
api_router.include_router(users_router)
api_router.include_router(orders_router)
api_router.include_router(auth_router)
```

---

## Endpoint Function Naming

### CRUD Endpoints

```python
# ✅ GOOD: Action-resource pattern
@router.get("/users/")
def get_users(skip: int = 0, limit: int = 100):
    """Get list of users (collection)."""
    pass

@router.get("/users/{user_id}")
def get_user(user_id: int):
    """Get single user by ID."""
    pass

@router.post("/users/")
def create_user(user: UserCreate):
    """Create new user."""
    pass

@router.put("/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):
    """Replace entire user."""
    pass

@router.patch("/users/{user_id}")
def patch_user(user_id: int, user: UserUpdate):
    """Partial update user."""
    pass

@router.delete("/users/{user_id}")
def delete_user(user_id: int):
    """Delete user."""
    pass

# ❌ BAD: Wrong pattern, missing HTTP method context
@router.get("/users/")
def users():  # Unclear action
    pass

@router.get("/users/")
def user_list():  # Use get_users
    pass

@router.get("/users/{user_id}")
def single_user(user_id: int):  # Use get_user
    pass
```

### Action Endpoints (Non-CRUD)

```python
# ✅ GOOD: Verb-noun for actions
@router.post("/users/{user_id}/activate")
def activate_user(user_id: int):
    """Activate a user account."""
    pass

@router.post("/users/{user_id}/deactivate")
def deactivate_user(user_id: int):
    """Deactivate a user account."""
    pass

@router.post("/orders/{order_id}/cancel")
def cancel_order(order_id: int):
    """Cancel an order."""
    pass

@router.post("/orders/{order_id}/refund")
def refund_order(order_id: int):
    """Process refund for order."""
    pass

# ❌ BAD: Noun phrases for actions
@router.post("/users/{user_id}/activation")  # Should be activate
def user_activation(user_id: int):
    pass
```

### Nested Resource Endpoints

```python
# ✅ GOOD: Clear parent-child relationship
@router.get("/users/{user_id}/orders")
def get_user_orders(user_id: int, skip: int = 0, limit: int = 100):
    """Get orders belonging to user."""
    pass

@router.post("/users/{user_id}/orders")
def create_user_order(user_id: int, order: OrderCreate):
    """Create order for specific user."""
    pass

@router.get("/users/{user_id}/orders/{order_id}")
def get_user_order(user_id: int, order_id: int):
    """Get specific order belonging to user."""
    pass

@router.post("/orders/{order_id}/items")
def add_order_items(order_id: int, items: list[ItemCreate]):
    """Add items to order."""
    pass
```

### Search and Filter Endpoints

```python
# ✅ GOOD: Clear search/filter actions
@router.get("/users/search")
def search_users(
    query: str,
    skip: int = 0,
    limit: int = 100
):
    """Search users by query."""
    pass

@router.get("/users/filter")
def filter_users(
    email: str | None = None,
    is_active: bool | None = None,
    role: str | None = None
):
    """Filter users by criteria."""
    pass

@router.get("/users/{user_id}/orders/filter")
def filter_user_orders(
    user_id: int,
    status: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None
):
    """Filter orders by user and criteria."""
    pass
```

---

## URL Path Naming

### Resource Paths

```python
# ✅ GOOD: kebab-case, plural nouns
router = APIRouter()

# Collections
@router.get("/users/")
@router.get("/orders/")
@router.get("/products/")
@router.get("/categories/")

# Individual items
@router.get("/users/{user_id}")
@router.get("/orders/{order_id}")

# ❌ BAD: Wrong case or wrong form
@router.get("/Users/")  # PascalCase
@router.get("/user/")  # Singular
@router.get("/userProfiles/")  # camelCase
@router.get("/user_profiles/")  # snake_case in URL (use kebab-case)
```

### Nested Paths

```python
# ✅ GOOD: Clear hierarchy
@router.get("/users/{user_id}/orders/")
@router.get("/users/{user_id}/orders/{order_id}/")
@router.get("/orders/{order_id}/items/")
@router.get("/orders/{order_id}/items/{item_id}/")

# ❌ BAD: Ambiguous nesting
@router.get("/user/{user_id}/order/{order_id}/")  # Singular nouns
@router.get("/orders/{order_id}/item/{item_id}/")  # Singular
```

### Action Paths

```python
# ✅ GOOD: Verb endpoints for actions
@router.post("/users/{user_id}/activate")
@router.post("/users/{user_id}/deactivate")
@router.post("/orders/{order_id}/cancel")
@router.post("/orders/{order_id}/refund")
@router.post("/payments/{payment_id}/retry")

# ❌ BAD: Noun endpoints for actions
@router.post("/users/{user_id}/activation")  # Unclear if GET or POST
@router.post("/orders/{order_id}/cancellation")  # Use verb
```

### Path Parameters

```python
# ✅ GOOD: Descriptive parameter names
@router.get("/users/{user_id}/")
def get_user(user_id: int):  # Clear what ID refers to
    pass

@router.get("/orders/{order_id}/items/{item_id}/")
def get_order_item(order_id: int, item_id: int):
    pass

@router.get("/products/{product_id}/reviews/{review_id}/")
def get_product_review(product_id: int, review_id: int):
    pass

# ❌ BAD: Generic parameter names
@router.get("/users/{id}/")
def get_user(id: int):  # What kind of ID?
    pass

@router.get("/orders/{oid}/items/{iid}/")  # Cryptic abbreviations
def get_order_item(oid: int, iid: int):
    pass
```

### Query Parameters

```python
# ✅ GOOD: snake_case, descriptive
@router.get("/users/")
def get_users(
    skip: int = 0,
    limit: int = 100,
    sort_by: str = "created_at",
    order: str = "desc"
):
    """Get users with pagination and sorting."""
    pass

@router.get("/products/")
def get_products(
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    in_stock: bool = True
):
    """Filter products."""
    pass

# ❌ BAD: Short or unclear names
@router.get("/users/")
def get_users(
    s: int = 0,  # What is 's'?
    l: int = 100,  # What is 'l'?
    sb: str = "created_at"  # Cryptic
):
    pass
```

---

## Dependency Function Naming

### Authentication Dependencies

```python
# ✅ GOOD: Clear provider functions
async def get_current_user(
    token: str = Depends(oauth2_scheme)
) -> User:
    """Get currently authenticated user."""
    return verify_token(token)

async def get_optional_user(
    token: str | None = None
) -> User | None:
    """Get user if authenticated, otherwise None."""
    if token:
        return verify_token(token)
    return None

async def get_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current user, raise if not admin."""
    if not current_user.is_admin:
        raise HTTPException(status_code=403)
    return current_user

# ❌ BAD: Unclear dependency names
async def user(token: str):  # Is this fetching or validating?
    pass

async def auth(token: str):  # Too generic
    pass

async def current(token: str):  # Current what?
    pass
```

### Database Dependencies

```python
# ✅ GOOD: Clear database providers
def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_async_db():
    """Get async database session."""
    async with AsyncSessionLocal() as session:
        yield session

def get_redis():
    """Get Redis connection."""
    return redis.Redis.from_url(REDIS_URL)

# ❌ BAD: Unclear or too generic
def db():  # What database?
    pass

def session():  # What kind of session?
    pass

def conn():  # Abbreviation, unclear
    pass
```

### Service Dependencies

```python
# ✅ GOOD: Service provider functions
def get_user_service(
    db: Session = Depends(get_db)
) -> UserService:
    """Get user service instance."""
    return UserService(db)

def get_order_service(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> OrderService:
    """Get order service for current user."""
    return OrderService(db, current_user)

def get_email_service() -> EmailService:
    """Get email service (singleton)."""
    return EmailService()

# ❌ BAD: Unclear service providers
def service():  # What service?
    pass

def get_service():  # Too generic
    pass

def svc():  # Abbreviation
    pass
```

### Repository Dependencies

```python
# ✅ GOOD: Repository provider functions
def get_user_repository(
    db: Session = Depends(get_db)
) -> UserRepository:
    """Get user repository."""
    return UserRepository(db)

def get_order_repository(
    db: Session = Depends(get_db)
) -> OrderRepository:
    """Get order repository."""
    return OrderRepository(db)

# ❌ BAD: Unclear repository providers
def repo():  # What repo?
    pass

def get_repo():  # Too generic
    pass
```

---

## Middleware Naming

### Middleware Classes

```python
# ✅ GOOD: Descriptive suffixes
class LoggingMiddleware:
    """Log all requests and responses."""
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        # Logging logic
        pass

class AuthenticationMiddleware:
    """Authenticate requests."""
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        # Auth logic
        pass

class CORSMiddleware:
    """Handle CORS headers."""
    pass

class TimingMiddleware:
    """Measure request duration."""
    pass

# ❌ BAD: Unclear middleware names
class Middleware:  # Too generic
    pass

class Auth:  # Missing middleware suffix
    pass

class Log:  # Too short
    pass
```

### Middleware Registration

```python
# ✅ GOOD: Clear variable names for middleware instances
from fastapi import FastAPI
from middleware import (
    LoggingMiddleware,
    AuthenticationMiddleware,
    CORSMiddleware
)

app = FastAPI()

# Register with descriptive names
logging_middleware = LoggingMiddleware(app)
auth_middleware = AuthenticationMiddleware(app)
cors_middleware = CORSMiddleware(app)

app.add_middleware(LoggingMiddleware)
app.add_middleware(AuthenticationMiddleware)
app.add_middleware(CORSMiddleware)
```

---

## Pydantic Schema Naming

### Request Schemas

```python
# ✅ GOOD: Action + Schema suffix
class UserCreateSchema(BaseModel):
    """Schema for creating users."""
    username: str
    email: EmailStr
    password: str

class UserUpdateSchema(BaseModel):
    """Schema for updating users."""
    email: EmailStr | None = None
    is_active: bool | None = None

class UserLoginSchema(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str

class OrderCreateSchema(BaseModel):
    """Schema for creating orders."""
    user_id: int
    items: list[OrderItemCreate]

class OrderUpdateSchema(BaseModel):
    """Schema for updating orders."""
    status: str | None = None
    shipping_address: str | None = None

# ❌ BAD: Missing action or unclear
class UserSchema(BaseModel):  # For create or update?
    pass

class UserInput(BaseModel):  # What input?
    pass

class UserData(BaseModel):  # Too generic
    pass
```

### Response Schemas

```python
# ✅ GOOD: Response suffix
class UserResponseSchema(BaseModel):
    """Schema for user responses."""
    id: int
    username: str
    email: EmailStr
    is_active: bool
    created_at: datetime

class OrderResponseSchema(BaseModel):
    """Schema for order responses."""
    id: int
    user_id: int
    status: str
    total: float
    created_at: datetime

class PaginatedResponseSchema(BaseModel):
    """Generic paginated response."""
    items: list[Any]
    total: int
    skip: int
    limit: int

# ❌ BAD: Unclear response schemas
class UserSchema(BaseModel):  # Request or response?
    pass

class UserOut(BaseModel):  # Non-standard
    pass

class UserResult(BaseModel):  # Vague
    pass
```

### Nested Schemas

```python
# ✅ GOOD: Clear relationships
class OrderItemResponseSchema(BaseModel):
    """Schema for order item in response."""
    product_id: int
    quantity: int
    price: float

class OrderResponseSchema(BaseModel):
    """Schema for order with items."""
    id: int
    user_id: int
    status: str
    items: list[OrderItemResponseSchema]  # Nested schema
    total: float
    created_at: datetime

class UserWithOrdersResponseSchema(BaseModel):
    """Schema for user with orders."""
    id: int
    username: str
    email: EmailStr
    orders: list[OrderResponseSchema]  # Nested
```

### List/Collection Schemas

```python
# ✅ GOOD: Clear collection schemas
class UserListResponseSchema(BaseModel):
    """Schema for list of users."""
    users: list[UserResponseSchema]
    total: int
    page: int
    page_size: int

class OrderListResponseSchema(BaseModel):
    """Schema for list of orders."""
    orders: list[OrderResponseSchema]
    total: int
    page: int
    page_size: int

# ❌ BAD: Unclear collection schemas
class UsersSchema(BaseModel):  # List or single?
    pass

class UserListSchema(BaseModel):  # Missing Response
    pass
```

---

## Exception Naming

### Custom Exceptions

```python
# ✅ GOOD: Descriptive exception names
class UserNotFoundException(HTTPException):
    """Raised when user not found."""
    def __init__(self, user_id: int):
        super().__init__(
            status_code=404,
            detail=f"User with ID {user_id} not found"
        )

class DuplicateUserException(HTTPException):
    """Raised when user already exists."""
    def __init__(self, email: str):
        super().__init__(
            status_code=409,
            detail=f"User with email {email} already exists"
        )

class InvalidCredentialsException(HTTPException):
    """Raised when login credentials are invalid."""
    def __init__(self):
        super().__init__(
            status_code=401,
            detail="Invalid email or password"
        )

class PermissionDeniedException(HTTPException):
    """Raised when user lacks permission."""
    def __init__(self, resource: str):
        super().__init__(
            status_code=403,
            detail=f"Permission denied for resource: {resource}"
        )

# ❌ BAD: Unclear exception names
class UserError(HTTPException):  # What error?
    pass

class NotFound(HTTPException):  # What not found?
    pass

class Exception(HTTPException):  # Name collision!
    pass
```

### Exception Handlers

```python
# ✅ GOOD: Clear handler functions
@app.exception_handler(UserNotFoundException)
async def user_not_found_handler(request: Request, exc: UserNotFoundException):
    """Handle user not found errors."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )

@app.exception_handler(ValidationException)
async def validation_exception_handler(request: Request, exc: ValidationException):
    """Handle validation errors."""
    return JSONResponse(
        status_code=400,
        content={"error": "Validation failed", "details": exc.errors()}
    )

# ❌ BAD: Unclear handler names
@app.exception_handler(UserNotFoundException)
async def handler(request: Request, exc):  # Handler of what?
    pass

async def handle(request: Request, exc):  # Too generic
    pass
```

---

## WebSocket Naming

### WebSocket Endpoints

```python
# ✅ GOOD: Descriptive WebSocket endpoints
@router.websocket("/ws/chat/{room_id}")
async def chat_websocket_endpoint(websocket: WebSocket, room_id: int):
    """WebSocket endpoint for chat room."""
    await websocket.accept()
    # Chat logic
    pass

@router.websocket("/ws/notifications")
async def notifications_websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time notifications."""
    await websocket.accept()
    # Notification logic
    pass

@router.websocket("/ws/orders/{user_id}")
async def orders_websocket_endpoint(websocket: WebSocket, user_id: int):
    """WebSocket endpoint for order updates."""
    await websocket.accept()
    # Order update logic
    pass

# ❌ BAD: Unclear WebSocket names
@router.websocket("/ws/chat")
async def endpoint(websocket: WebSocket):  # What endpoint?
    pass

@router.websocket("/ws/notifications")
async def websocket(websocket: WebSocket):  # Too generic
    pass

@router.websocket("/ws/orders")
async def ws(websocket: WebSocket):  # Abbreviation
    pass
```

### WebSocket Manager Classes

```python
# ✅ GOOD: Clear manager classes
class ConnectionManager:
    """Manage WebSocket connections."""
    
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept and store connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Remove connection."""
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: str):
        """Send message to all connections."""
        for connection in self.active_connections:
            await connection.send_text(message)

class ChatRoomManager:
    """Manage chat room connections."""
    
    def __init__(self):
        self.rooms: dict[int, list[WebSocket]] = {}
    
    async def join_room(self, room_id: int, websocket: WebSocket):
        """Add user to room."""
        if room_id not in self.rooms:
            self.rooms[room_id] = []
        self.rooms[room_id].append(websocket)
    
    async def send_to_room(self, room_id: int, message: str):
        """Send message to room members."""
        if room_id in self.rooms:
            for connection in self.rooms[room_id]:
                await connection.send_text(message)

# ❌ BAD: Unclear manager names
class Manager:  # Too generic
    pass

class WSManager:  # Abbreviation
    pass

class Connection:  # Not a manager
    pass
```

---

## Background Task Naming

### Background Task Functions

```python
# ✅ GOOD: Descriptive task names
@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    # Initialize database connections
    pass

@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    # Cleanup connections
    pass

@router.post("/users/")
async def create_user(user: UserCreate):
    """Create user and send welcome email in background."""
    user_id = await create_user_in_db(user)
    
    # Background task
    BackgroundTasks.add_task(
        send_welcome_email,
        user.email,
        user.username
    )
    
    return {"id": user_id}

async def send_welcome_email(email: str, username: str):
    """Send welcome email asynchronously."""
    # Email sending logic
    pass

# ❌ BAD: Unclear task names
@app.on_event("startup")
async def event():  # What event?
    pass

@app.on_event("shutdown")
async def cleanup():  # Good, but could be more specific
    pass

async def task(email: str, username: str):  # What task?
    pass
```

---

## Code Review Checklist for FastAPI Naming

- [ ] **Router Files**: Plural nouns, snake_case?
- [ ] **Router Instances**: Descriptive names?
- [ ] **Endpoint Functions**: Action-resource pattern?
- [ ] **URL Paths**: kebab-case, plural nouns?
- [ ] **Path Parameters**: Descriptive names?
- [ ] **Query Parameters**: snake_case, descriptive?
- [ ] **Dependencies**: Clear provider function names?
- [ ] **Middleware**: Descriptive suffixes?
- [ ] **Pydantic Schemas**: Action + Schema suffix?
- [ ] **Exceptions**: Descriptive, indicate error type?
- [ ] **WebSockets**: Descriptive endpoint names?
- [ ] **Background Tasks**: Clear purpose?

---

## Quick Reference

| Category | Convention | Example |
|-----------|-------------|---------|
| Router Files | `plural_noun.py` | `users.py`, `orders.py` |
| Router Instance | `resource_router` | `user_router` |
| GET Collection | `get_resources()` | `get_users()` |
| GET Item | `get_resource()` | `get_user()` |
| POST | `create_resource()` | `create_user()` |
| PUT | `update_resource()` | `update_user()` |
| PATCH | `patch_resource()` | `patch_user()` |
| DELETE | `delete_resource()` | `delete_user()` |
| URL Paths | `kebab-case` | `/user-profiles/` |
| Path Params | `{resource_id}` | `{user_id}` |
| Query Params | `snake_case` | `skip`, `limit` |
| Dependencies | `get_what()` | `get_current_user()` |
| Middleware | `PurposeMiddleware` | `LoggingMiddleware` |
| Request Schema | `ResourceCreateSchema` | `UserCreateSchema` |
| Response Schema | `ResourceResponseSchema` | `UserResponseSchema` |
| Exception | `SpecificException` | `UserNotFoundException` |

---

## References

- [FastAPI Official Documentation](https://fastapi.tiangolo.com/)
- [REST API Design Best Practices](https://restfulapi.net/)
- [OpenAPI Specification](https://swagger.io/specification/)
- [HTTP Methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods)

---

**Last Updated**: 2026-02-23  
**Version**: 1.0.0  
**Based on**: FastAPI 0.100+, REST API Best Practices

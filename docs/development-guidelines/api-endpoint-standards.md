# API Endpoint Design Standards and Guidelines

**Comprehensive guidelines for REST API endpoint design, management, and documentation in FastAPI projects**

---

## Table of Contents

1. [RESTful API Design Principles](#1-restful-api-design-principles)
2. [Endpoint Organization](#2-endpoint-organization)
3. [Request/Response Standards](#3-requestresponse-standards)
4. [HTTP Status Code Usage](#4-http-status-code-usage)
5. [FastAPI Router Patterns](#5-fastapi-router-patterns)
6. [Endpoint Documentation](#6-endpoint-documentation)
7. [Code Examples](#7-code-examples)

---

## 1. RESTful API Design Principles

### 1.1 Resource Naming Conventions

#### ✅ **Best Practices**

- **Use nouns, not verbs**: Let HTTP methods (GET, POST, DELETE) handle actions
  - ✅ `/users` - Collection of users
  - ❌ `/getUsers` - Verb in URL

- **Use plural nouns for collections**: Consistent convention
  - ✅ `/users`, `/products`, `/orders`
  - ❌ `/user`, `/product` (for collections)

- **Use kebab-case for multi-word resources**: Lowercase with hyphens
  - ✅ `/user-profiles`, `/order-items`
  - ❌ `/userProfiles`, `/user_profiles`, `/UserProfiles`

- **Keep URIs consistent**: Follow the same pattern throughout
  - ✅ `/users/{id}/orders`, `/users/{id}/payments`
  - ❌ `/user/{id}/orders`, `/users/{user_id}/payments`

- **Avoid special characters**: No underscores, file extensions, or special characters
  - ✅ `/api/v1/users`
  - ❌ `/api/users.php`, `/api/user_data`

- **Simplify nested resources**: Avoid overly deep structures
  - ✅ `/users/{id}/orders` (max 2-3 levels)
  - ❌ `/users/{id}/orders/{id}/items/{id}/reviews/{id}`

#### Resource Naming Examples

| Resource Pattern | Correct | Incorrect | Reason |
|----------------|----------|-------------|--------|
| User collection | `/users` | `/getUsers`, `/user/list` | Noun + plural |
| Single user | `/users/{id}` | `/user/{id}` | Consistency |
| User orders | `/users/{id}/orders` | `/orders_by_user/{id}` | Hierarchy |
| Search users | `/users?search=john` | `/search/users` | Query parameter |
| User status | `/users/{id}/status` | `/users/status/{id}` | Resource-first |

### 1.2 HTTP Method Semantics

#### GET - Retrieve Resources

```python
# Retrieve collection
@router.get("/users")
async def list_users():
    # Return all users (with pagination)
    pass

# Retrieve single resource
@router.get("/users/{user_id}")
async def get_user(user_id: int):
    # Return single user
    pass

# Retrieve nested resource
@router.get("/users/{user_id}/orders")
async def get_user_orders(user_id: int):
    # Return user's orders
    pass
```

**Rules:**
- ✅ Safe and idempotent
- ✅ Should not modify server state
- ✅ Can be cached

#### POST - Create Resources

```python
@router.post("/users", status_code=201)
async def create_user(user_data: UserCreate):
    # Create new user
    # Return created resource with ID
    pass

@router.post("/users/{user_id}/orders", status_code=201)
async def create_order(user_id: int, order_data: OrderCreate):
    # Create order for user
    pass
```

**Rules:**
- ✅ Creates a new resource
- ✅ Return `201 Created` status
- ✅ Return `Location` header with new resource URL

#### PUT - Replace Resources

```python
@router.put("/users/{user_id}")
async def replace_user(user_id: int, user_data: UserUpdate):
    # Completely replace user
    # Return updated resource
    pass
```

**Rules:**
- ✅ Idempotent (multiple requests = same result)
- ✅ Replaces entire resource
- ✅ Requires complete resource representation

#### PATCH - Partial Updates

```python
@router.patch("/users/{user_id}")
async def update_user(user_id: int, user_data: UserPatch):
    # Partially update user
    # Return updated resource
    pass
```

**Rules:**
- ✅ Non-idempotent (may differ on each call)
- ✅ Updates part of resource
- ✅ Should handle partial data

#### DELETE - Remove Resources

```python
@router.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int):
    # Delete user
    # Return no content
    pass
```

**Rules:**
- ✅ Idempotent
- ✅ Return `204 No Content`
- ✅ Optional: Return deleted resource in response body

### 1.3 URL Structure Patterns

#### Standard URL Patterns

```python
# Base URL with version
BASE_URL = "/api/v1"

# Resource patterns
GET    {BASE_URL}/users              # List users
GET    {BASE_URL}/users/{id}         # Get user
POST   {BASE_URL}/users              # Create user
PUT    {BASE_URL}/users/{id}         # Replace user
PATCH  {BASE_URL}/users/{id}         # Update user
DELETE  {BASE_URL}/users/{id}         # Delete user

# Nested resource patterns
GET    {BASE_URL}/users/{user_id}/orders              # User's orders
GET    {BASE_URL}/users/{user_id}/orders/{order_id}    # Specific order
POST   {BASE_URL}/users/{user_id}/orders             # Create order

# Action endpoints (when HTTP methods aren't sufficient)
POST   {BASE_URL}/users/{id}/activate            # Activate user
POST   {BASE_URL}/orders/{id}/cancel             # Cancel order
POST   {BASE_URL}/reservations/{id}/confirm        # Confirm
```

### 1.4 Query Parameter Conventions

#### Filtering

```python
@router.get("/products")
async def list_products(
    category: str | None = None,        # Simple filter
    min_price: float | None = None,       # Range filter
    max_price: float | None = None,       # Range filter
    in_stock: bool | None = None,        # Boolean filter
    tags: list[str] = Query(default=[])   # Multiple values
):
    # Build query based on filters
    pass
```

**Examples:**
- `GET /products?category=books`
- `GET /products?min_price=10&max_price=50`
- `GET /products?in_stock=true`
- `GET /products?tags=fiction&tags=bestseller`

#### Sorting

```python
@router.get("/products")
async def list_products(
    sort_by: str = "created_at",           # Sort field
    sort_order: str = "desc"             # asc or desc
):
    # Apply sorting
    pass
```

**Examples:**
- `GET /products?sort_by=price&sort_order=asc`
- `GET /users?sort_by=name&sort_order=desc`

#### Pagination

```python
from pydantic import BaseModel

class PaginationParams(BaseModel):
    page: int = Query(1, ge=1)
    per_page: int = Query(20, ge=1, le=100)

@router.get("/users")
async def list_users(params: PaginationParams = Depends()):
    offset = (params.page - 1) * params.per_page
    limit = params.per_page
    # Apply pagination
    pass
```

**Examples:**
- `GET /users?page=1&per_page=20`
- `GET /products?offset=0&limit=50`

#### Field Selection (Partial Response)

```python
@router.get("/users")
async def list_users(
    fields: str | None = Query(None, description="Comma-separated field list")
):
    # Return only requested fields
    pass
```

**Examples:**
- `GET /users?fields=id,name,email`
- `GET /products?fields=name,price,category`

### 1.5 Request/Response Body Standards

#### Request Body Patterns

```python
# Use Pydantic models for validation
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str | None = None
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "username": "john_doe",
                "email": "john@example.com",
                "password": "securePassword123",
                "full_name": "John Doe"
            }]
        }
    }

@router.post("/users", status_code=201)
async def create_user(user_data: UserCreate):
    # user_data is validated Pydantic model
    pass
```

#### Response Body Patterns

```python
# Use separate response models
class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    full_name: str | None = None
    created_at: datetime
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 123,
                "username": "john_doe",
                "email": "john@example.com",
                "full_name": "John Doe",
                "created_at": "2026-02-23T12:00:00Z"
            }]
        }
    }

class PaginatedResponse(BaseModel, Generic[T]):
    data: list[T]
    total: int
    page: int
    per_page: int
    total_pages: int

@router.get("/users", response_model=PaginatedResponse[UserResponse])
async def list_users(params: PaginationParams = Depends()):
    # Return paginated, typed response
    pass
```

---

## 2. Endpoint Organization

### 2.1 Router Grouping Strategies

#### Domain-Based Router Structure

```python
# routers/__init__.py
from fastapi import APIRouter
from .users import router as users_router
from .products import router as products_router
from .orders import router as orders_router
from .auth import router as auth_router

# Aggregate routers
api_router = APIRouter()
api_router.include_router(users_router, prefix="/users", tags=["Users"])
api_router.include_router(products_router, prefix="/products", tags=["Products"])
api_router.include_router(orders_router, prefix="/orders", tags=["Orders"])
api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])

# routers/users.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_users():
    pass

@router.post("/")
async def create_user():
    pass

@router.get("/{user_id}")
async def get_user(user_id: int):
    pass

# routers/products.py
router = APIRouter()

@router.get("/")
async def list_products():
    pass

# routers/orders.py
router = APIRouter()

@router.get("/")
async def list_orders():
    pass
```

#### Function-Based Router Structure

```python
# routers/users.py
from fastapi import APIRouter, Depends
from services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/")
async def list_users(service: UserService = Depends(get_user_service)):
    pass

@router.post("/")
async def create_user(service: UserService = Depends(get_user_service)):
    pass

@router.get("/{user_id}")
async def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service)
):
    pass
```

### 2.2 Versioning Approaches

#### URL Path Versioning (Recommended)

**Pros:**
- Clear and explicit in URL
- Easy to route different versions
- Works with all HTTP clients
- Caching-friendly

**Cons:**
- Longer URLs
- Requires URL changes for each version

```python
# main.py
from fastapi import FastAPI
from routers import v1_router, v2_router

app = FastAPI(title="My API", version="1.0.0")

# Include versioned routers
app.include_router(v1_router, prefix="/api/v1")
app.include_router(v2_router, prefix="/api/v2")

# routers/v1/users.py
from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["v1 Users"])

@router.get("/")
async def list_users_v1():
    # V1 implementation
    return {"users": [...]}

# routers/v2/users.py
from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["v2 Users"])

@router.get("/")
async def list_users_v2():
    # V2 implementation (with new fields)
    return {"users": [...], "metadata": {...}}
```

**Examples:**
- `GET /api/v1/users`
- `POST /api/v1/users`
- `GET /api/v2/users`

#### Header Versioning

**Pros:**
- URLs remain clean
- Easy for consumers
- Can default to latest version

**Cons:**
- Harder to test (need to set headers)
- May not work with all clients
- Less visible in API URLs

```python
from fastapi import Header, HTTPException

API_VERSION_HEADER = "X-API-Version"

@router.get("/users")
async def list_users(
    version: str = Header(None, alias=API_VERSION_HEADER)
):
    if version == "2":
        return await list_users_v2()
    else:
        # Default to v1
        return await list_users_v1()
```

**Examples:**
```
GET /users
Headers:
  X-API-Version: 2
```

#### Query Parameter Versioning

**Pros:**
- Easy to implement
- Works with all clients

**Cons:**
- Less explicit than path versioning
- May confuse with regular query params

```python
@router.get("/users")
async def list_users(version: int = Query(1, ge=1, le=2)):
    if version == 2:
        return await list_users_v2()
    return await list_users_v1()
```

**Examples:**
- `GET /users?version=2`
- `GET /users?v=2`

#### Recommended Versioning Strategy

**Use URL path versioning** for major versions:
- `/api/v1/users`
- `/api/v2/users`

**Use header versioning** for minor/patch versions:
```
GET /api/v2/users
Headers:
  X-API-Version: 2.1
```

### 2.3 Namespace Conventions

#### Router File Organization

```
app/
├── routers/
│   ├── __init__.py          # Router aggregation
│   ├── v1/
│   │   ├── __init__.py     # V1 router
│   │   ├── users.py
│   │   ├── products.py
│   │   └── orders.py
│   ├── v2/
│   │   ├── __init__.py     # V2 router
│   │   ├── users.py
│   │   └── products.py
│   ├── users.py              # Unversioned (latest)
│   ├── products.py
│   └── orders.py
├── services/
├── repositories/
└── schemas/
```

#### Tag-Based Categorization

```python
# routers/users.py
from fastapi import APIRouter

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    responses={
        404: {"description": "User not found"},
        422: {"description": "Validation error"}
    }
)

@router.get("/", summary="List all users", description="Retrieve paginated user list")
async def list_users():
    pass

@router.post("/", summary="Create user", description="Create a new user account")
async def create_user():
    pass
```

### 2.4 Deprecation Strategies

#### Deprecate Old Endpoints

```python
from fastapi import APIRouter, status

router = APIRouter()

@router.get(
    "/users",
    deprecated=True,
    summary="[DEPRECATED] List users (use /api/v2/users)"
)
async def list_users_v1():
    # Old implementation
    pass

@router.get("/users", summary="List users (recommended)")
async def list_users_v2():
    # New implementation
    pass
```

#### Sunset Policy in Headers

```python
from fastapi import Response

@router.get("/users/v1")
async def list_users_v1():
    headers = {
        "Sunset": "2026-06-01",
        "Link": '</api/v2/users>; rel="successor-version"'
    }
    return Response(content=old_response, headers=headers)
```

#### Deprecation Response Format

```python
class DeprecationWarning(BaseModel):
    warning: str = "This endpoint is deprecated"
    deprecated_date: datetime
    sunset_date: datetime
    replacement_url: str

@router.get("/users/v1", deprecated=True)
async def list_users_v1():
    return {
        "data": old_response,
        "deprecation": DeprecationWarning(
            warning="This endpoint will be sunset",
            deprecated_date="2026-01-01",
            sunset_date="2026-06-01",
            replacement_url="/api/v2/users"
        )
    }
```

---

## 3. Request/Response Standards

### 3.1 Request Schema Patterns

#### Standard Request Model

```python
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    """Request model for creating a user"""
    
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Unique username"
    )
    
    email: EmailStr = Field(
        ...,
        description="User's email address"
    )
    
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Secure password (min 8 characters)"
    )
    
    full_name: Optional[str] = Field(
        None,
        max_length=100,
        description="User's full name"
    )
    
    @validator('username')
    def username_alphanumeric(cls, v):
        if not v.isalnum():
            raise ValueError('Username must be alphanumeric')
        return v
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "username": "john_doe",
                "email": "john@example.com",
                "password": "SecurePass123",
                "full_name": "John Doe"
            }]
        }
    }
```

#### Update/Patch Request Model

```python
class UserUpdate(BaseModel):
    """Request model for updating user (full update)"""
    
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, max_length=100)

class UserPatch(BaseModel):
    """Request model for partial user update"""
    
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, max_length=100)
    
    # Allow partial updates - at least one field must be provided
    @validator('*', pre=True)
    def at_least_one_field(cls, v):
        if not any(v.values()):
            raise ValueError('At least one field must be provided')
        return v
```

### 3.2 Response Schema Patterns

#### Standard Response Model

```python
class UserResponse(BaseModel):
    """Response model for user data"""
    
    id: int
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 123,
                "username": "john_doe",
                "email": "john@example.com",
                "full_name": "John Doe",
                "created_at": "2026-02-23T12:00:00Z",
                "updated_at": "2026-02-23T14:30:00Z"
            }]
        }
    }

class PaginatedUserResponse(BaseModel):
    """Paginated response for user list"""
    
    data: list[UserResponse]
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., ge=1, description="Current page number")
    per_page: int = Field(..., ge=1, le=100, description="Items per page")
    total_pages: int = Field(..., ge=1, description="Total number of pages")
```

#### Wrapped Response Pattern

```python
class APIResponse(BaseModel, Generic[T]):
    """Standard API response wrapper"""
    
    success: bool = True
    message: Optional[str] = None
    data: Optional[T] = None
    errors: Optional[list[str]] = None
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "success": True,
                "message": "Operation completed successfully",
                "data": {...},
                "errors": None
            }]
        }
    }

# Usage
@router.get("/users/{user_id}", response_model=APIResponse[UserResponse])
async def get_user(user_id: int):
    user = get_user_from_db(user_id)
    return APIResponse(
        success=True,
        message="User retrieved",
        data=user
    )
```

### 3.3 Error Response Standardization

#### Standard Error Response Model

```python
from typing import Optional, Dict, Any
from fastapi import HTTPException

class ErrorDetail(BaseModel):
    """Detailed error information"""
    
    field: Optional[str] = None
    message: str
    rejected_value: Optional[Any] = None
    type: Optional[str] = None
    
class ErrorResponse(BaseModel):
    """Standard error response format"""
    
    success: bool = False
    message: str
    error_code: str
    errors: Optional[list[ErrorDetail]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    path: str
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "success": False,
                "message": "Validation failed",
                "error_code": "VALIDATION_ERROR",
                "errors": [
                    {
                        "field": "email",
                        "message": "Invalid email format",
                        "rejected_value": "invalid-email",
                        "type": "value_error.email"
                    }
                ],
                "timestamp": "2026-02-23T12:00:00Z",
                "path": "/api/v1/users"
            }]
        }
    }
```

#### Custom Exception Handler

```python
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            message=str(exc.detail),
            error_code="HTTP_ERROR",
            path=str(request.url)
        ).model_dump()
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = [
        ErrorDetail(
            field=err['loc'][-1] if err['loc'] else None,
            message=err['msg'],
            rejected_value=err.get('input'),
            type=err['type']
        )
        for err in exc.errors()
    ]
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(
            message="Validation failed",
            error_code="VALIDATION_ERROR",
            errors=errors,
            path=str(request.url)
        ).model_dump()
    )
```

### 3.4 Pagination Response Format

#### Cursor-Based Pagination (Recommended)

```python
from pydantic import BaseModel
from typing import Generic, TypeVar, Optional

T = TypeVar('T')

class CursorPaginationResponse(BaseModel, Generic[T]):
    """Cursor-based pagination response"""
    
    data: list[T]
    next_cursor: Optional[str] = Field(
        None,
        description="Cursor for next page (null if last page)"
    )
    previous_cursor: Optional[str] = Field(
        None,
        description="Cursor for previous page (null if first page)"
    )
    has_next: bool = Field(
        ...,
        description="Whether there are more items"
    )
    limit: int = Field(
        ...,
        description="Number of items per page"
    )

@router.get("/users", response_model=CursorPaginationResponse[UserResponse])
async def list_users_cursor(
    cursor: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100)
):
    # Implement cursor-based pagination
    data, next_cursor, has_next = get_users_with_cursor(cursor, limit)
    
    return CursorPaginationResponse(
        data=data,
        next_cursor=next_cursor,
        previous_cursor=cursor,
        has_next=has_next,
        limit=limit
    )
```

#### Offset-Based Pagination (Simple)

```python
class OffsetPaginationResponse(BaseModel, Generic[T]):
    """Offset-based pagination response"""
    
    data: list[T]
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., ge=1, description="Current page")
    per_page: int = Field(..., ge=1, le=100, description="Items per page")
    total_pages: int = Field(
        ...,
        ge=1,
        description="Total number of pages"
    )

@router.get("/users", response_model=OffsetPaginationResponse[UserResponse])
async def list_users_offset(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100)
):
    offset = (page - 1) * per_page
    data, total = get_users_with_offset(offset, per_page)
    total_pages = (total + per_page - 1) // per_page
    
    return OffsetPaginationResponse(
        data=data,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages
    )
```

### 3.5 Filtering/Sorting/Field Selection

#### Filter Parameter Model

```python
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"

class UserFilterParams(BaseModel):
    """Parameters for filtering users"""
    
    username: Optional[str] = Field(None, description="Filter by username")
    email: Optional[str] = Field(None, description="Filter by email")
    is_active: Optional[bool] = Field(None, description="Filter by active status")
    created_after: Optional[datetime] = Field(None, description="Filter created after date")
    created_before: Optional[datetime] = Field(None, description="Filter created before date")
    sort_by: str = Field("created_at", description="Sort field")
    sort_order: SortOrder = Field(SortOrder.desc, description="Sort direction")
    
class UserFieldSelection(BaseModel):
    """Field selection for partial response"""
    
    fields: list[str] = Field(
        default=["id", "username", "email"],
        description="Fields to include in response"
    )

@router.get("/users")
async def list_users(
    filters: UserFilterParams = Depends(),
    fields: UserFieldSelection = Depends(),
    pagination: PaginationParams = Depends()
):
    # Apply filters, sorting, field selection, and pagination
    pass
```

---

## 4. HTTP Status Code Usage

### 4.1 Success Codes

#### 200 OK

```python
from fastapi import status

@router.get("/users/{user_id}", status_code=status.HTTP_200_OK)
async def get_user(user_id: int):
    user = get_user(user_id)
    return user  # Returns 200 OK by default
```

**Use when:**
- ✅ Resource retrieved successfully
- ✅ Request processed successfully
- ✅ Query completed successfully

#### 201 Created

```python
@router.post("/users", status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate):
    user = create_user_in_db(user_data)
    
    # Optional: Return Location header
    return JSONResponse(
        content=user.dict(),
        status_code=status.HTTP_201_CREATED,
        headers={"Location": f"/users/{user.id}"}
    )
```

**Use when:**
- ✅ Resource created successfully
- ✅ POST operation completed
- ✅ New resource URI available

#### 204 No Content

```python
@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    delete_user_from_db(user_id)
    return None  # No response body
```

**Use when:**
- ✅ Resource deleted successfully
- ✅ PUT/PATCH with no response needed
- ✅ Action completed with no return data

### 4.2 Client Error Codes

#### 400 Bad Request

```python
@router.post("/users")
async def create_user(user_data: UserCreate):
    if not user_data.username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username is required"
        )
    # Validation errors also return 400
```

**Use when:**
- ❌ Malformed syntax in request
- ❌ Missing required parameters
- ❌ Invalid request body

#### 401 Unauthorized

```python
from fastapi import Security, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

@router.get("/users/me")
async def get_current_user(credentials: Security = Depends(security)):
    user = authenticate_token(credentials.credentials)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return user
```

**Use when:**
- ❌ Missing or invalid authentication
- ❌ Token expired
- ❌ Authentication required

#### 403 Forbidden

```python
@router.get("/admin/users")
async def list_all_users(current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return list_all_users()
```

**Use when:**
- ❌ User authenticated but lacks permission
- ❌ Resource access denied
- ❌ Rate limit exceeded

#### 404 Not Found

```python
@router.get("/users/{user_id}")
async def get_user(user_id: int):
    user = get_user_from_db(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    return user
```

**Use when:**
- ❌ Resource not found
- ❌ Invalid URL
- ❌ Resource doesn't exist

#### 409 Conflict

```python
@router.post("/users")
async def create_user(user_data: UserCreate):
    if user_exists(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )
    return create_user(user_data)
```

**Use when:**
- ❌ Duplicate resource
- ❌ Conflict with current state
- ❌ Concurrent modification conflict

#### 422 Unprocessable Entity

```python
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "message": "Validation failed",
            "errors": exc.errors()
        }
    )
```

**Use when:**
- ❌ Well-formed request but semantic errors
- ❌ Business rule violations
- ❌ Validation errors (handled by FastAPI automatically)

### 4.3 Server Error Codes

#### 500 Internal Server Error

```python
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "Internal server error",
            "error_code": "INTERNAL_ERROR"
        }
    )
```

**Use when:**
- ❌ Unexpected server error
- ❌ Unhandled exception
- ❌ Database connection failure

#### 502 Bad Gateway

```python
@router.get("/external-data")
async def get_external_data():
    try:
        return await external_service.get_data()
    except ExternalServiceError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="External service unavailable"
        )
```

**Use when:**
- ❌ Invalid response from upstream server
- ❌ Upstream server timeout
- ❌ Gateway/proxy error

#### 503 Service Unavailable

```python
@router.get("/users")
async def list_users():
    if is_maintenance_mode():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service is under maintenance",
            headers={"Retry-After": "3600"}  # 1 hour
        )
    return get_users()
```

**Use when:**
- ❌ Service temporarily unavailable
- ❌ Maintenance mode
- ❌ Overloaded service

### 4.4 Custom Status Codes

```python
# Custom business-specific status codes
from fastapi import status

# Extending FastAPI status codes
class CustomStatus:
    """
    Custom status codes for specific business cases
    """
    DEPRECATED_API = 410  # API deprecated
    LOCKED_RESOURCE = 423  # Resource locked
    RATE_LIMITED = 429  # Rate limit exceeded (FastAPI has this)

@router.get("/legacy-endpoint", status_code=status.HTTP_410_GONE)
async def deprecated_endpoint():
    raise HTTPException(
        status_code=CustomStatus.DEPRECATED_API,
        detail="This endpoint is no longer available. Use /api/v2/endpoint"
    )
```

### 4.5 Status Code Reference Table

| Status Code | Meaning | Use Case | Example |
|-------------|---------|-----------|---------|
| 200 | OK | Successful GET, PUT, PATCH | GET /users/{id} |
| 201 | Created | Successful POST | POST /users |
| 204 | No Content | Successful DELETE | DELETE /users/{id} |
| 400 | Bad Request | Invalid input | POST /users (invalid email) |
| 401 | Unauthorized | Missing auth | GET /users (no token) |
| 403 | Forbidden | No permission | DELETE /admin/users (non-admin) |
| 404 | Not Found | Resource missing | GET /users/999 |
| 409 | Conflict | Duplicate resource | POST /users (email exists) |
| 422 | Unprocessable Entity | Validation error | POST /users (invalid data) |
| 500 | Internal Server Error | Unhandled error | Any endpoint crash |
| 502 | Bad Gateway | Upstream error | GET /external-data |
| 503 | Service Unavailable | Maintenance | Any endpoint (downtime) |

---

## 5. FastAPI Router Patterns

### 5.1 APIRouter Configuration

#### Basic Router Setup

```python
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from typing import List
from datetime import datetime

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        404: {"model": ErrorResponse, "description": "Not found"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Server error"}
    }
)

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

@router.get(
    "/",
    response_model=List[UserResponse],
    summary="List all users",
    description="Retrieve a paginated list of users with optional filtering",
    responses={
        200: {
            "description": "Successful response",
            "content": {
                "application/json": {
                    "example": {
                        "data": [
                            {
                                "id": 1,
                                "username": "john_doe",
                                "email": "john@example.com",
                                "created_at": "2026-02-23T12:00:00Z"
                            }
                        ],
                        "total": 100,
                        "page": 1,
                        "per_page": 20
                    }
                }
            }
        }
    }
)
async def list_users():
    users = get_users_from_db()
    return users
```

#### Advanced Router Configuration

```python
from fastapi import APIRouter, Depends
from fastapi.middleware import Middleware
from typing import Optional

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(verify_api_key)],  # Apply to all routes
    include_in_schema=True,  # Include in OpenAPI docs
    default_response_class=JSONResponse,
    deprecated=False
)

# Router-level dependencies
def verify_api_key(api_key: Optional[str] = Header(None)):
    if api_key != os.getenv("API_KEY"):
        raise HTTPException(
            status_code=403,
            detail="Invalid API key"
        )
    return api_key

router.dependencies = [Depends(verify_api_key)]
```

### 5.2 Dependency Injection in Endpoints

#### Service Layer Injection

```python
# services/user_service.py
from typing import Protocol
from repositories.user_repository import UserRepository

class UserService(Protocol):
    def get_user(self, user_id: int) -> Optional[User]: ...
    def create_user(self, user_data: dict) -> User: ...
    def update_user(self, user_id: int, user_data: dict) -> User: ...

# dependencies.py
from sqlalchemy.orm import Session
from services.user_service import UserService
from repositories.user_repository import SQLAlchemyUserRepository

def get_db() -> Session:
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Dependency to get user service"""
    repo = SQLAlchemyUserRepository(db)
    return UserService(repo)

# routers/users.py
from fastapi import APIRouter, Depends, HTTPException
from dependencies import get_user_service, UserService
from schemas.user import UserCreate, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    """Create a new user"""
    try:
        user = user_service.create_user(user_data.dict())
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

#### Multiple Dependencies

```python
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/")
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
    order_service: OrderService = Depends(get_order_service),
    redis_client: Redis = Depends(get_redis)
):
    """
    Multiple dependencies:
    - current_user: Authentication
    - user_service: User business logic
    - order_service: Order business logic
    - redis_client: Caching
    """
    # Use all dependencies
    pass
```

#### Optional Dependencies

```python
from typing import Optional

@router.get("/users")
async def list_users(
    current_user: Optional[User] = Depends(get_optional_current_user),
    # user_service is always provided
    user_service: UserService = Depends(get_user_service)
):
    """
    Optional dependency:
    - current_user: May be None if not authenticated
    - user_service: Always provided
    """
    if current_user:
        # Return personalized results
        return user_service.list_for_user(current_user.id)
    else:
        # Return public results
        return user_service.list_public()
```

### 5.3 Background Tasks in Endpoints

#### Email Notification After Response

```python
from fastapi import APIRouter, BackgroundTasks, Depends

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", status_code=201)
async def create_user(
    user_data: UserCreate,
    background_tasks: BackgroundTasks,
    user_service: UserService = Depends(get_user_service)
):
    """Create user and send welcome email in background"""
    # Create user synchronously
    user = user_service.create_user(user_data.dict())
    
    # Add background task
    background_tasks.add_task(
        send_welcome_email,
        user.email,
        user.username
    )
    
    return user

async def send_welcome_email(email: str, username: str):
    """Background task to send email"""
    # SMTP or API call
    pass
```

#### Data Processing Background Task

```python
@router.post("/reports/generate")
async def generate_report(
    report_params: ReportCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    """Generate report asynchronously"""
    # Start report generation in background
    report_id = generate_report_id()
    
    background_tasks.add_task(
        process_report_generation,
        report_id,
        report_params.dict(),
        current_user.id
    )
    
    return {
        "report_id": report_id,
        "status": "processing",
        "message": "Report generation started"
    }

async def process_report_generation(
    report_id: int,
    params: dict,
    user_id: int
):
    """Heavy processing in background"""
    # Generate CSV/PDF
    # Save to storage
    # Send notification when complete
    pass
```

### 5.4 WebSocket Alongside REST

#### WebSocket Integration

```python
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket connection for real-time chat"""
    await websocket.accept()
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            # Process message
            response = process_chat_message(data)
            
            # Send back to client
            await websocket.send_json(response)
            
    except WebSocketDisconnect:
        print("Client disconnected")

@router.post("/message")
async def send_message(
    message: MessageCreate,
    message_service: MessageService = Depends(get_message_service)
):
    """REST endpoint to send message"""
    # Store message
    message = message_service.create(message.dict())
    
    # Broadcast to WebSocket clients
    await broadcast_to_websockets(message)
    
    return message
```

### 5.5 OpenAPI Documentation Standards

#### Custom OpenAPI Schema

```python
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

app = FastAPI()

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="My API",
        version="2.0.0",
        description="Production-ready FastAPI with comprehensive standards",
        routes=app.routes,
    )
    
    # Add custom metadata
    openapi_schema["info"]["x-logo"] = {
        "url": "https://example.com/logo.png",
        "altText": "My API Logo"
    }
    
    openapi_schema["info"]["contact"] = {
        "name": "API Support",
        "email": "support@example.com",
        "url": "https://example.com/support"
    }
    
    openapi_schema["info"]["license"] = {
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    }
    
    # Add custom tags
    openapi_schema["tags"] = [
        {
            "name": "Users",
            "description": "User management operations",
            "x-displayName": "👥 User Management"
        },
        {
            "name": "Products",
            "description": "Product catalog operations",
            "x-displayName": "📦 Product Catalog"
        }
    ]
    
    # Add servers
    openapi_schema["servers"] = [
        {
            "url": "http://localhost:8000/api/v1",
            "description": "Local development"
        },
        {
            "url": "https://api.example.com/v1",
            "description": "Production"
        }
    ]
    
    app.openapi_schema = openapi_schema
    return openapi_schema

app.openapi = custom_openapi
```

#### Security Schemes in OpenAPI

```python
from fastapi import FastAPI, Security
from fastapi.security import HTTPBearer, OAuth2PasswordBearer

app = FastAPI()

# Define security schemes
security_schemes = {
    "bearerAuth": {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT"
    },
    "oauth2": {
        "type": "oauth2",
        "flows": {
            "password": {
                "tokenUrl": "https://api.example.com/oauth/token",
                "scopes": {
                    "read:users": "Read user information",
                    "write:users": "Modify user information"
                }
            }
        }
    }
}

# Add to OpenAPI
@app.on_event("startup")
async def add_security_to_openapi():
    app.openapi_schema["components"] = {
        "securitySchemes": security_schemes
    }

# Use in endpoints
@router.get("/users")
async def list_users(
    credentials: HTTPAuthorizationCredentials = Security(HTTPBearer())
):
    pass
```

---

## 6. Endpoint Documentation

### 6.1 Docstring Standards

#### Google Style Docstrings

```python
@router.get("/users/{user_id}")
async def get_user(user_id: int):
    """
    Retrieve a single user by ID.
    
    This endpoint returns detailed user information including profile data
    and activity statistics. The user must exist in the system.
    
    Args:
        user_id (int): The unique identifier of the user.
            Must be a positive integer.
    
    Returns:
        UserResponse: User object with all fields including:
            - id: User ID
            - username: Username
            - email: Email address
            - created_at: Account creation timestamp
    
    Raises:
        HTTPException (404): If user with given ID doesn't exist
        HTTPException (403): If requester lacks permission to view user
    
    Example:
        Request:
            GET /api/v1/users/123
            
        Response (200):
            {
                "id": 123,
                "username": "john_doe",
                "email": "john@example.com",
                "created_at": "2026-02-23T12:00:00Z"
            }
    """
    user = get_user_from_db(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
```

#### NumPy Style Docstrings

```python
@router.post("/users")
async def create_user(user_data: UserCreate):
    """
    Create a new user account.
    
    Parameters
    ----------
    user_data : UserCreate
        User creation data containing:
        - username: str - Unique username (3-50 chars)
        - email: str - Valid email address
        - password: str - Secure password (min 8 chars)
        - full_name: str, optional - Full name
    
    Returns
    -------
    UserResponse
        Created user object with:
        - id: int - Generated user ID
        - username: str - Username
        - email: str - Email address
        - created_at: datetime - Creation timestamp
    
    Raises
    ------
    HTTPException
        400: If validation fails
        409: If email/username already exists
    
    Notes
    -----
    - Sends welcome email in background task
    - Returns 201 status with Location header
    - Default role is 'user'
    """
    user = create_user_in_db(user_data)
    return user
```

### 6.2 OpenAPI/Swagger Annotations

#### Comprehensive Endpoint Documentation

```python
from fastapi import APIRouter, status, Body
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/users", tags=["Users"])

@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    summary="Create user",
    description="""
    Creates a new user account with the provided information.
    
    **Authentication**: Required
    
    **Rate Limiting**: 10 requests per minute per IP
    
    **Validation Rules**:
    - Username: 3-50 alphanumeric characters, unique
    - Email: Valid email format, unique
    - Password: Minimum 8 characters, recommended mix of letters, numbers, symbols
    
    **Post-Creation**:
    - Welcome email sent automatically
    - Default role: 'user'
    - Account status: 'active'
    """,
    responses={
        201: {
            "description": "User created successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 123,
                        "username": "john_doe",
                        "email": "john@example.com",
                        "full_name": "John Doe",
                        "created_at": "2026-02-23T12:00:00Z"
                    }
                }
            },
            "headers": {
                "Location": {
                    "description": "URL of the created resource",
                    "schema": {"type": "string"}
                }
            }
        },
        400: {
            "description": "Bad request - validation failed",
            "content": {
                "application/json": {
                    "example": {
                        "success": false,
                        "message": "Validation error",
                        "error_code": "VALIDATION_ERROR",
                        "errors": [
                            {
                                "field": "email",
                                "message": "Invalid email format",
                                "type": "value_error.email"
                            }
                        ]
                    }
                }
            }
        },
        409: {
            "description": "Conflict - email or username already exists",
            "content": {
                "application/json": {
                    "example": {
                        "success": false,
                        "message": "User with this email already exists",
                        "error_code": "DUPLICATE_USER"
                    }
                }
            }
        }
    },
    operation_id="createUser",
    tags=["Users", "Authentication"],
    deprecated=False
)
async def create_user(
    user_data: UserCreate = Body(
        ...,
        description="User creation data",
        example={
            "username": "john_doe",
            "email": "john@example.com",
            "password": "SecurePass123!",
            "full_name": "John Doe"
        }
    )
):
    user = create_user_in_db(user_data)
    return user
```

#### Tag-Based Documentation

```python
from fastapi import FastAPI

app = FastAPI(
    title="My API",
    description="Production-ready FastAPI with comprehensive standards",
    version="2.0.0",
    openapi_tags=[
        {
            "name": "Users",
            "description": "Operations related to user management including creation, retrieval, update, and deletion.",
            "externalDocs": {
                "description": "Find out more about users",
                "url": "https://example.com/docs/users"
            }
        },
        {
            "name": "Products",
            "description": "Product catalog operations including browsing, filtering, and search."
        },
        {
            "name": "Orders",
            "description": "Order management for processing and tracking."
        },
        {
            "name": "Authentication",
            "description": "Login, registration, and token management."
        }
    ]
)
```

### 6.3 Example Request/Response

#### Request Examples in Pydantic

```python
class UserCreate(BaseModel):
    """Request model for creating a user"""
    
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Unique username",
        examples=["john_doe", "jane_smith"]
    )
    
    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["john@example.com", "jane@example.com"]
    )
    
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Secure password",
        examples=["SecurePass123!", "MyP@ssw0rd2026"]
    )
    
    full_name: Optional[str] = Field(
        None,
        max_length=100,
        description="User's full name",
        examples=["John Doe", "Jane Smith"]
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "password": "SecurePass123!",
                "full_name": "John Doe"
            }
        }
    }
```

#### Response Examples in Pydantic

```python
from typing import List
from datetime import datetime

class UserResponse(BaseModel):
    """Response model for user data"""
    
    id: int
    username: str
    email: EmailStr
    full_name: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 123,
                    "username": "john_doe",
                    "email": "john@example.com",
                    "full_name": "John Doe",
                    "created_at": "2026-02-23T12:00:00Z",
                    "updated_at": "2026-02-23T14:30:00Z"
                },
                {
                    "id": 124,
                    "username": "jane_smith",
                    "email": "jane@example.com",
                    "full_name": None,
                    "created_at": "2026-02-22T09:15:00Z",
                    "updated_at": None
                }
            ]
        }
    }

class UserListResponse(BaseModel):
    """Response model for user list"""
    
    data: List[UserResponse]
    total: int
    page: int
    per_page: int
    total_pages: int
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "data": [
                    {
                        "id": 123,
                        "username": "john_doe",
                        "email": "john@example.com",
                        "created_at": "2026-02-23T12:00:00Z"
                    }
                ],
                "total": 100,
                "page": 1,
                "per_page": 20,
                "total_pages": 5
            }
        }
    }
```

### 6.4 Error Documentation

#### Documenting Common Errors

```python
from fastapi import APIRouter, status

router = APIRouter(prefix="/users", tags=["Users"])

@router.get(
    "/{user_id}",
    responses={
        200: {
            "description": "User found successfully",
            "model": UserResponse
        },
        404: {
            "description": """
            User not found.
            
            **Possible causes:**
            - User ID doesn't exist
            - User was deleted
            - Incorrect ID format
            
            **Solution:** Verify the user ID is correct or list available users.
            """,
            "model": ErrorResponse
        },
        403: {
            "description": """
            Access forbidden.
            
            **Possible causes:**
            - User is private and requester lacks permission
            - Authentication token invalid or expired
            - Insufficient privileges
            
            **Solution:** Check authentication and user permissions.
            """,
            "model": ErrorResponse
        },
        422: {
            "description": """
            Validation error.
            
            **Common issues:**
            - Invalid email format
            - Password too short
            - Username contains invalid characters
            - Missing required fields
            
            **Validation rules:**
            - Username: 3-50 alphanumeric characters
            - Email: Valid email format
            - Password: Minimum 8 characters
            """,
            "model": ErrorResponse
        }
    }
)
async def get_user(user_id: int):
    pass
```

#### Error Response Examples

```python
class ErrorResponse(BaseModel):
    """Standard error response"""
    
    success: bool = False
    message: str
    error_code: str
    errors: Optional[list[ErrorDetail]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    path: str
    
    model_config = {
        "json_schema_extra": {
            "examples": {
                "validation_error": {
                    "success": False,
                    "message": "Validation failed",
                    "error_code": "VALIDATION_ERROR",
                    "timestamp": "2026-02-23T12:00:00Z",
                    "path": "/api/v1/users",
                    "errors": [
                        {
                            "field": "email",
                            "message": "Invalid email format",
                            "rejected_value": "invalid-email",
                            "type": "value_error.email"
                        },
                        {
                            "field": "password",
                            "message": "ensure this value has at least 8 characters",
                            "rejected_value": "short",
                            "type": "value_error.any_str.min_length"
                        }
                    ]
                },
                "not_found": {
                    "success": False,
                    "message": "User with id 999 not found",
                    "error_code": "NOT_FOUND",
                    "timestamp": "2026-02-23T12:00:00Z",
                    "path": "/api/v1/users/999",
                    "errors": None
                },
                "unauthorized": {
                    "success": False,
                    "message": "Invalid or expired authentication token",
                    "error_code": "UNAUTHORIZED",
                    "timestamp": "2026-02-23T12:00:00Z",
                    "path": "/api/v1/users",
                    "errors": None
                }
            }
        }
    }
```

---

## 7. Code Examples

### 7.1 Complete Router Example

#### Users Router with All Standards

```python
# routers/users.py
"""
Users router with comprehensive API standards.

Implements:
- RESTful resource naming
- Proper HTTP method usage
- Request/Response validation
- Error handling
- Pagination
- Filtering and sorting
- OpenAPI documentation
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field, validator
from sqlalchemy.orm import Session
from typing import Optional, List, Generic, TypeVar
from datetime import datetime
import logging

from services.user_service import UserService
from dependencies import get_db, get_user_service
from schemas.user import UserCreate, UserUpdate, UserPatch, UserResponse
from schemas.pagination import PaginatedResponse, PaginationParams
from schemas.errors import ErrorResponse, ErrorDetail

# Setup logging
logger = logging.getLogger(__name__)

# Security
security = HTTPBearer()

# Create router
router = APIRouter(
    prefix="/users",
    tags=["Users"],
    responses={
        400: {"model": ErrorResponse, "description": "Bad request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Not found"},
        409: {"model": ErrorResponse, "description": "Conflict"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Server error"}
    }
)

# Request models
class UserFilterParams(BaseModel):
    """Parameters for filtering and sorting users"""
    
    username: Optional[str] = Field(None, description="Filter by username (contains)")
    email: Optional[EmailStr] = Field(None, description="Filter by email (exact match)")
    is_active: Optional[bool] = Field(None, description="Filter by active status")
    sort_by: str = Field("created_at", description="Sort field: created_at, username, email")
    sort_order: str = Field("desc", description="Sort order: asc, desc")

# Endpoints

@router.get(
    "/",
    response_model=PaginatedResponse[UserResponse],
    summary="List users",
    description="""
    Retrieve a paginated list of users with optional filtering and sorting.
    
    **Authentication**: Optional (public users if not authenticated)
    
    **Query Parameters:**
    - page: Page number (default: 1)
    - per_page: Items per page (default: 20, max: 100)
    - username: Filter by username (partial match)
    - email: Filter by email (exact match)
    - is_active: Filter by active status
    - sort_by: Sort field (default: created_at)
    - sort_order: Sort direction (default: desc)
    
    **Response:** Paginated list of users with metadata
    """,
    responses={
        200: {
            "description": "Successful response with paginated user list",
            "model": PaginatedResponse[UserResponse]
        },
        401: {
            "description": "Authentication required for filtered results",
            "model": ErrorResponse
        }
    },
    operation_id="listUsers"
)
async def list_users(
    filters: UserFilterParams = Depends(),
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db),
    user_service: UserService = Depends(get_user_service),
    auth: Optional[HTTPAuthorizationCredentials] = Depends(security)
):
    """
    List users with filtering, sorting, and pagination.
    
    Args:
        filters: Filter parameters
        pagination: Pagination parameters
        db: Database session
        user_service: User service
        auth: Optional authentication credentials
    
    Returns:
        PaginatedResponse[UserResponse]: Paginated user list
    
    Raises:
        HTTPException (401): If authentication required but not provided
    """
    try:
        # Apply filters and sorting
        users, total = user_service.list_users(
            filters=filters.dict(exclude_none=True),
            pagination=pagination,
            authenticated=auth is not None
        )
        
        return PaginatedResponse(
            data=users,
            total=total,
            page=pagination.page,
            per_page=pagination.per_page,
            total_pages=(total + pagination.per_page - 1) // pagination.per_page
        )
        
    except ValueError as e:
        logger.error(f"Validation error in list_users: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in list_users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create user",
    description="""
    Create a new user account with the provided information.
    
    **Authentication**: Required
    
    **Rate Limiting**: 10 requests per minute per IP
    
    **Validation Rules:**
    - Username: 3-50 alphanumeric characters, unique
    - Email: Valid email format, unique
    - Password: Minimum 8 characters
    
    **Post-Creation:**
    - Welcome email sent automatically
    - Default role: 'user'
    
    **Response:** Created user object with Location header
    """,
    responses={
        201: {
            "description": "User created successfully",
            "headers": {
                "Location": {"description": "URL of created user"}
            }
        },
        400: {"model": ErrorResponse, "description": "Validation error"},
        409: {"model": ErrorResponse, "description": "User already exists"}
    },
    operation_id="createUser"
)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(get_user_service)
):
    """
    Create a new user.
    
    Args:
        user_data: User creation data
        db: Database session
        user_service: User service
    
    Returns:
        UserResponse: Created user object
    
    Raises:
        HTTPException (400): If validation fails
        HTTPException (409): If user already exists
    """
    try:
        # Check for duplicate
        if user_service.user_exists(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"User with email {user_data.email} already exists",
                error_code="DUPLICATE_USER"
            )
        
        # Create user
        user = user_service.create_user(user_data.dict())
        
        logger.info(f"User created: {user.id}")
        
        return user
        
    except ValueError as e:
        logger.error(f"Validation error in create_user: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
            error_code="VALIDATION_ERROR"
        )
    except Exception as e:
        logger.error(f"Unexpected error in create_user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user",
    description="""
    Retrieve a single user by ID.
    
    **Authentication**: Optional (public data only)
    
    **Response:** User object with all public fields
    
    **Error Codes:**
    - 404: User not found
    - 403: Forbidden (if requesting private user data)
    """,
    responses={
        403: {"model": ErrorResponse, "description": "Access forbidden"},
        404: {"model": ErrorResponse, "description": "User not found"}
    },
    operation_id="getUser"
)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(get_user_service)
):
    """
    Get user by ID.
    
    Args:
        user_id: User ID
        db: Database session
        user_service: User service
    
    Returns:
        UserResponse: User object
    
    Raises:
        HTTPException (404): If user not found
    """
    user = user_service.get_user(user_id)
    
    if not user:
        logger.warning(f"User not found: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
            error_code="NOT_FOUND"
        )
    
    return user

@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="""
    Partially update user information.
    
    **Authentication**: Required (own account or admin)
    
    **Fields:** All fields optional (username, email, full_name)
    
    **Response:** Updated user object
    """,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        403: {"model": ErrorResponse, "description": "Access forbidden"},
        404: {"model": ErrorResponse, "description": "User not found"}
    },
    operation_id="updateUser"
)
async def update_user(
    user_id: int,
    user_data: UserPatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Partially update user.
    
    Args:
        user_id: User ID to update
        user_data: Partial user data
        db: Database session
        current_user: Authenticated user
        user_service: User service
    
    Returns:
        UserResponse: Updated user object
    
    Raises:
        HTTPException (403): If no permission
        HTTPException (404): If user not found
    """
    # Check permission
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user",
            error_code="FORBIDDEN"
        )
    
    # Update user
    user = user_service.update_user(user_id, user_data.dict(exclude_unset=True))
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
            error_code="NOT_FOUND"
        )
    
    return user

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="""
    Delete a user account.
    
    **Authentication**: Required (own account or admin)
    
    **Response:** 204 No Content
    
    **Error Codes:**
    - 403: Forbidden (not your account)
    - 404: User not found
    """,
    responses={
        403: {"model": ErrorResponse, "description": "Access forbidden"},
        404: {"model": ErrorResponse, "description": "User not found"}
    },
    operation_id="deleteUser"
)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Delete user.
    
    Args:
        user_id: User ID to delete
        db: Database session
        current_user: Authenticated user
        user_service: User service
    
    Returns:
        None (204 No Content)
    
    Raises:
        HTTPException (403): If no permission
        HTTPException (404): If user not found
    """
    # Check permission
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this user",
            error_code="FORBIDDEN"
        )
    
    # Delete user
    success = user_service.delete_user(user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
            error_code="NOT_FOUND"
        )
    
    logger.info(f"User deleted: {user_id}")
    
    return None
```

### 7.2 Application Setup

#### Main App Configuration

```python
# main.py
"""
Main FastAPI application with router aggregation and configuration.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException
from contextlib import asynccontextmanager
import logging

from routers import v1_router, v2_router
from routers.errors import error_handlers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="My API",
    description="Production-ready FastAPI with comprehensive standards",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(v1_router, prefix="/api/v1")
app.include_router(v2_router, prefix="/api/v2")

# Add exception handlers
app.add_exception_handler(HTTPException, error_handlers.http_exception_handler)
app.add_exception_handler(RequestValidationError, error_handlers.validation_exception_handler)
app.add_exception_handler(Exception, error_handlers.general_exception_handler)

# Startup and shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    # Startup
    logger.info("Starting application...")
    # Initialize database
    # Connect to Redis
    # Initialize connections
    yield
    # Shutdown
    logger.info("Shutting down application...")
    # Close connections
    # Cleanup resources

app.router.lifespan_context = lifespan

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check for load balancers"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "My API",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
```

---

## Summary

This comprehensive API endpoint standards guide covers:

### ✅ RESTful API Design Principles
- Resource naming conventions (nouns, plural, kebab-case)
- HTTP method semantics (GET, POST, PUT, PATCH, DELETE)
- URL structure patterns (hierarchical, consistent)
- Query parameter conventions (filtering, sorting, pagination, field selection)
- Request/Response body standards (Pydantic models, validation)

### ✅ Endpoint Organization
- Router grouping strategies (domain-based, function-based)
- Versioning approaches (URL path, header, query)
- Namespace conventions (file structure, tags)
- Deprecation strategies (Sunset policy, response format)

### ✅ Request/Response Standards
- Request schema patterns (create, update, patch)
- Response schema patterns (standard, paginated, wrapped)
- Error response standardization (consistent format, detailed errors)
- Pagination response format (cursor-based, offset-based)
- Filtering/Sorting/Field selection (parameter models)

### ✅ HTTP Status Code Usage
- Success codes (200, 201, 204)
- Client error codes (400, 401, 403, 404, 409, 422)
- Server error codes (500, 502, 503)
- Custom status codes (deprecation, business-specific)

### ✅ FastAPI Router Patterns
- APIRouter configuration (prefix, tags, dependencies, responses)
- Dependency injection (service layer, multiple, optional)
- Background tasks (email notifications, data processing)
- WebSocket alongside REST (real-time communication)
- OpenAPI documentation standards (custom schema, security schemes)

### ✅ Endpoint Documentation
- Docstring standards (Google, NumPy style)
- OpenAPI/Swagger annotations (comprehensive descriptions, examples)
- Example request/response (Pydantic models with examples)
- Error documentation (common errors, detailed explanations)

### Key Takeaways

1. **Consistency**: Follow consistent naming and structure patterns
2. **Documentation**: Comprehensive OpenAPI docs with examples
3. **Error Handling**: Standardized error responses with helpful messages
4. **Type Safety**: Use Pydantic models for validation
5. **HTTP Semantics**: Correct status codes and methods
6. **Maintainability**: Modular router structure with dependency injection
7. **Scalability**: Versioning strategy for evolution
8. **Developer Experience**: Clear conventions, predictable API behavior

---

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [RESTful API Design](https://restfulapi.net/)
- [OpenAPI Specification](https://swagger.io/specification/)
- [Microsoft API Design Best Practices](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
- [Auth0 FastAPI Best Practices](https://auth0.com/blog/fastapi-best-practices/)

---

**Document Version:** 1.0.0  
**Last Updated:** 2026-02-23  
**Maintained by:** Development Team

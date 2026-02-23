# Pydantic v2 모델 설계

> Pydantic v2를 활용한 타입 안전 데이터 모델링

## 개요

Pydantic v2는 Rust로 재작성되어 v1 대비 5-50배 빠른 성능을 제공합니다.

## 기본 모델

### 1. BaseModel

```python
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from uuid import UUID

class UserBase(BaseModel):
    """사용자 기본 모델"""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        str_min_length=1,
        validate_assignment=True,
        extra="forbid"
    )
    
    email: str = Field(..., pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")
    username: str = Field(..., min_length=3, max_length=50)
    full_name: str | None = Field(None, max_length=100)

class UserCreate(UserBase):
    """사용자 생성 모델"""
    password: str = Field(..., min_length=8, max_length=100)

class User(UserBase):
    """사용자 응답 모델"""
    id: UUID
    is_active: bool = True
    created_at: datetime
    updated_at: datetime | None = None
```

### 2. Field 검증

```python
from pydantic import Field, field_validator
import re

class Product(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = Field(None, max_length=2000)
    price: float = Field(..., gt=0, description="상품 가격 (0보다 커야 함)")
    quantity: int = Field(default=0, ge=0)
    sku: str = Field(..., pattern=r"^[A-Z]{3}-\d{4}$")
    
    @field_validator("price")
    @classmethod
    def validate_price(cls, v: float) -> float:
        # 소수점 2자리로 반올림
        return round(v, 2)
```

### 3. 중첩 모델

```python
class Address(BaseModel):
    street: str
    city: str
    country: str
    postal_code: str

class Company(BaseModel):
    name: str
    address: Address

class UserWithCompany(BaseModel):
    username: str
    company: Company | None = None

# JSON에서 생성
user = UserWithCompany(**{
    "username": "john",
    "company": {
        "name": "Acme Corp",
        "address": {
            "street": "123 Main St",
            "city": "Seoul",
            "country": "Korea",
            "postal_code": "12345"
        }
    }
})
```

## 고급 패턴

### 1. 모델 상속과 믹스인

```python
from typing import ClassVar

class TimestampMixin(BaseModel):
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = None

class IdMixin(BaseModel):
    id: UUID = Field(default_factory=uuid4)

class SoftDeleteMixin(BaseModel):
    is_deleted: bool = False
    deleted_at: datetime | None = None

class User(IdMixin, TimestampMixin, BaseModel):
    username: str
    email: str
```

### 2. RootModel (리스트/딕셔너리)

```python
from pydantic import RootModel

# 리스트 모델
class UserList(RootModel[list[User]]):
    pass

users = UserList([
    {"id": "uuid1", "username": "user1", "email": "user1@example.com"},
    {"id": "uuid2", "username": "user2", "email": "user2@example.com"}
])

# 딕셔너리 모델
class UserDict(RootModel[dict[str, User]]):
    pass

user_dict = UserDict({
    "user1": {"id": "uuid1", "username": "user1", "email": "user1@example.com"}
})
```

### 3. 동적 모델 생성

```python
from pydantic import create_model

# 동적 모델 생성
DynamicModel = create_model(
    "DynamicModel",
    name=(str, ...),
    age=(int, 18),
    __config__=ConfigDict(extra="forbid")
)
```

### 4. Discriminated Union

```python
from typing import Literal, Annotated
from pydantic import Discriminator

class Cat(BaseModel):
    pet_type: Literal["cat"]
    meows: int

class Dog(BaseModel):
    pet_type: Literal["dog"]
    barks: float

Pet = Annotated[Cat | Dog, Discriminator("pet_type")]

class Owner(BaseModel):
    name: str
    pet: Pet

# 자동으로 올바른 모델로 파싱
owner = Owner(name="John", pet={"pet_type": "cat", "meows": 5})
# owner.pet은 Cat 인스턴스
```

## 검증 (Validation)

### 1. field_validator

```python
from pydantic import field_validator, ValidationInfo

class UserCreate(BaseModel):
    username: str
    password: str
    confirm_password: str
    
    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not v.isalnum():
            raise ValueError("must be alphanumeric")
        return v.lower()
    
    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info: ValidationInfo) -> str:
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("passwords do not match")
        return v
```

### 2. model_validator

```python
from pydantic import model_validator

class Booking(BaseModel):
    check_in: date
    check_out: date
    
    @model_validator(mode="after")
    def check_dates(self) -> "Booking":
        if self.check_out <= self.check_in:
            raise ValueError("check_out must be after check_in")
        return self
```

### 3. 커스텀 타입

```python
from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema

class PhoneNumber(str):
    @classmethod
    def __get_pydantic_core_schema__(
        cls, source_type: Any, handler: GetCoreSchemaHandler
    ) -> core_schema.CoreSchema:
        return core_schema.with_info_plain_validator_function(
            cls.validate,
            serialization=core_schema.plain_serializer_function_ser_schema(str)
        )
    
    @classmethod
    def validate(cls, v: Any, info: core_schema.ValidationInfo) -> "PhoneNumber":
        if not isinstance(v, str):
            raise TypeError("string required")
        
        # 전화번호 형식 검증
        cleaned = re.sub(r"[^\d+]", "", v)
        if not re.match(r"^\+?\d{10,15}$", cleaned):
            raise ValueError("invalid phone number format")
        
        return cls(cleaned)

class Contact(BaseModel):
    phone: PhoneNumber
```

## 직렬화 (Serialization)

### 1. model_dump

```python
class User(BaseModel):
    id: UUID
    name: str
    email: str
    password_hash: str
    
    def model_dump_public(self) -> dict:
        return self.model_dump(
            exclude={"password_hash"},
            mode="json"
        )

user = User(...)
user.model_dump()  # 모든 필드
user.model_dump(exclude={"password_hash"})  # 제외
user.model_dump(include={"id", "name"})  # 포함만
user.model_dump_json()  # JSON 문자열
```

### 2. 커스텀 직렬화

```python
from pydantic import field_serializer

class Event(BaseModel):
    start_time: datetime
    end_time: datetime
    
    @field_serializer("start_time", "end_time")
    def serialize_datetime(self, dt: datetime, _info) -> str:
        return dt.isoformat()
```

## FastAPI 통합

### 1. 요청/응답 모델

```python
from fastapi import FastAPI

app = FastAPI()

class ItemCreate(BaseModel):
    name: str
    price: float

class Item(ItemCreate):
    id: int
    
    class Config:
        from_attributes = True  # ORM 호환

@app.post("/items", response_model=Item)
async def create_item(item: ItemCreate):
    # item은 이미 검증됨
    return {"id": 1, **item.model_dump()}
```

### 2. 응답 모델 계층

```python
class ItemBase(BaseModel):
    name: str
    price: float

class ItemCreate(ItemBase):
    pass

class ItemUpdate(BaseModel):
    name: str | None = None
    price: float | None = None

class ItemInDB(ItemBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class ItemResponse(ItemBase):
    id: int
```

## 모범 사례

### ✅ DO

```python
# 검증 로직을 모델에 캡슐화
class EmailAddress(BaseModel):
    value: str = Field(..., pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")

# 재사용 가능한 믹스인
class TimestampMixin(BaseModel):
    created_at: datetime = Field(default_factory=datetime.utcnow)

# 명확한 응답 모델
class UserResponse(BaseModel):
    id: UUID
    username: str
```

### ❌ DON'T

```python
# 검증 없이 dict 사용
@app.post("/users")
async def create_user(user: dict):  # Bad
    pass

# 과도한 중첩
class VeryDeeplyNestedModel(BaseModel):
    level1: Level1  # 피하세요
    
# 과도한 검증
class OverValidatedModel(BaseModel):
    field: str = Field(..., min_length=1, max_length=10, pattern="...")
    # 추가 검증을 엔드포인트나 서비스에서 수행
```

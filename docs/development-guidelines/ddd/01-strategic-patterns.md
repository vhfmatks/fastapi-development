# DDD 전략 패턴 (Strategic Patterns)

> 복잡한 도메인을 관리 가능한 단위로 분할하는 전략적 패턴

## 개요

DDD 전략 패턴은 시스템의 큰 그림을 정의하고 경계를 명확히 하는 데 중점을 둡니다. 이는 아키텍처 수준에서의 결정 사항으로 프로젝트 전체에 영향을 미칩니다.

## 1. Bounded Context (바운디드 컨텍스트)

### 개념

Bounded Context는 도메인 모델이 적용되는 특정 경계입니다. 각 컨텍스트 내에서는 용어와 규칙이 일관되며, 외부와는 명확한 인터페이스를 통해 통신합니다.

### 구현 원칙

```python
# 컨텍스트 식별: 고유한 용어와 규칙을 가진 영역

class BoundedContext:
    """Bounded Context의 기본 구조"""
    
    def __init__(self, name: str, responsibilities: set[str]):
        self.name = name
        self.responsibilities = responsibilities
        self.aggregates: dict[str, AggregateRoot] = {}
        self.domain_services: list[DomainService] = []
    
    def add_aggregate(self, aggregate: AggregateRoot) -> None:
        self.aggregates[aggregate.__name__] = aggregate
    
    def add_service(self, service: DomainService) -> None:
        self.domain_services.append(service)
```

### FastAPI에서의 컨텍스트 구분

```python
# app/domain/contexts/user/context.py
class UserContext(BoundedContext):
    """사용자 관리를 위한 Bounded Context"""
    
    def __init__(self):
        super().__init__(
            name="UserContext",
            responsibilities={
                "사용자 등록",
                "사용자 인증",
                "프로필 관리",
                "비밀번호 재설정"
            }
        )
        self.aggregates = [User, UserProfile]
        self.services = [UserRegistrationService, AuthenticationService]

# app/domain/contexts/order/context.py
class OrderContext(BoundedContext):
    """주문 관리를 위한 Bounded Context"""
    
    def __init__(self):
        super().__init__(
            name="OrderContext",
            responsibilities={
                "주문 생성",
                "주문 상태 관리",
                "결제 처리",
                "배송 추적"
            }
        )
        self.aggregates = [Order, OrderItem]
        self.services = [OrderCreationService, PaymentService]

# app/domain/contexts/inventory/context.py
class InventoryContext(BoundedContext):
    """재고 관리를 위한 Bounded Context"""
    
    def __init__(self):
        super().__init__(
            name="InventoryContext",
            responsibilities={
                "재고 추적",
                "재고 충전",
                "재고 예약",
                "알림 발송"
            }
        )
        self.aggregates = [Product, Stock]
        self.services = [InventoryService, RestockService]
```

### 컨텍스트 간 통신

```python
# app/domain/contexts/order/integration/user_client.py
from abc import ABC, abstractmethod

class UserClient(ABC):
    """User Context와 통신하기 위한 인터페이스"""
    
    @abstractmethod
    async def get_customer(self, customer_id: UUID) -> CustomerInfo:
        """고객 정보 조회 (DTO 사용)"""
        pass
    
    @abstractmethod
    async def notify_order_created(self, customer_id: UUID, order_id: UUID) -> None:
        """주문 생성 알림"""
        pass

# app/infrastructure/external_services/http_user_client.py
class HttpUserClient(UserClient):
    """HTTP를 통한 User Context 통신 구현"""
    
    def __init__(self, base_url: str, http_client: AsyncClient):
        self.base_url = base_url
        self.http_client = http_client
    
    async def get_customer(self, customer_id: UUID) -> CustomerInfo:
        response = await self.http_client.get(
            f"{self.base_url}/customers/{customer_id}"
        )
        data = response.json()
        return CustomerInfo(
            id=data["id"],
            name=data["name"],
            email=data["email"],
            tier=CustomerTier(data["tier"])
        )
```

## 2. Context Map (컨텍스트 맵)

### 개념

Context Map은 Bounded Context 간의 관계를 시각화하고 문서화합니다. 어떤 컨텍스트가 어떤 컨텍스트와 통신하는지, 어떤 패턴을 사용하는지 정의합니다.

### 관계 패턴

| 패턴 | 설명 | 사용 시점 |
|------|------|-----------|
| **OHS (Open Host Service)** | 공개 API를 통해 다른 컨텍스트와 통신 | 범용 서비스 제공 시 |
| **ACL (Anti-Corruption Layer)** | 외부 시스템의 변화로부터 보호 | 레거시 시스템 통합 시 |
| **PL (Partnership)** | 두 컨텍스트가 공동 목표 달성을 위해 협력 | 긴밀한 통합 필요 시 |
| **CF (Conformist)** | 다른 컨텍스트의 모델을 그대로 수용 | 주도권이 없을 때 |
| **U (Upstream/Downstream)** | 한쪽이 다른쪽에 의존하는 단방향 관계 | 의존성 방향성 명확화 |

### Context Map 구현 예시

```python
# app/domain/context_map.py
from enum import Enum
from dataclasses import dataclass
from typing import Optional

class ContextRelationshipType(Enum):
    OHS = "open_host_service"
    ACL = "anti_corruption_layer"
    PARTNERSHIP = "partnership"
    CONFORMIST = "conformist"
    UPSTREAM_DOWNSTREAM = "upstream_downstream"

@dataclass(frozen=True)
class ContextRelationship:
    source: str  # Bounded Context 이름
    target: str  # 다른 Bounded Context 이름
    relationship_type: ContextRelationshipType
    description: str
    implementation: Optional[str] = None  # "REST API", "Message Queue" 등

class ContextMap:
    def __init__(self):
        self.relationships: list[ContextRelationship] = []
        self.contexts: list[BoundedContext] = []
    
    def add_context(self, context: BoundedContext) -> None:
        self.contexts.append(context)
    
    def add_relationship(
        self,
        source: str,
        target: str,
        relationship_type: ContextRelationshipType,
        description: str,
        implementation: Optional[str] = None
    ) -> None:
        relationship = ContextRelationship(
            source=source,
            target=target,
            relationship_type=relationship_type,
            description=description,
            implementation=implementation
        )
        self.relationships.append(relationship)
    
    def visualize(self) -> str:
        """Mermaid 다이어그램 생성"""
        lines = ["graph LR"]
        
        for rel in self.relationships:
            label = f"{rel.relationship_type.value}\\n({rel.implementation or ''})" if rel.implementation else rel.relationship_type.value
            lines.append(f"  {rel.source} -->|{label}| {rel.target}")
        
        return "\n".join(lines)

# 사용 예시
context_map = ContextMap()

# 컨텍스트 등록
context_map.add_context(UserContext())
context_map.add_context(OrderContext())
context_map.add_context(InventoryContext())
context_map.add_context(NotificationContext())

# 관계 정의
context_map.add_relationship(
    source="OrderContext",
    target="UserContext",
    relationship_type=ContextRelationshipType.UPSTREAM_DOWNSTREAM,
    description="주문 시 고객 정보 조회",
    implementation="REST API (gRPC)"
)

context_map.add_relationship(
    source="OrderContext",
    target="InventoryContext",
    relationship_type=ContextRelationshipType.ACL,
    description="재고 확인 및 예약 (레거시 시스템)",
    implementation="Message Queue (RabbitMQ)"
)

context_map.add_relationship(
    source="OrderContext",
    target="NotificationContext",
    relationship_type=ContextRelationshipType.UPSTREAM_DOWNSTREAM,
    description="주문 상태 변경 알림",
    implementation="Kafka"
)
```

### Mermaid 다이어그램 출력

```mermaid
graph LR
  OrderContext -->|upstream_downstream| UserContext
  OrderContext -->|anti_corruption_layer| InventoryContext
  OrderContext -->|upstream_downstream| NotificationContext
```

## 3. Ubiquitous Language (보편 언어)

### 개념

보편 언어는 도메인 전문가와 개발자가 사용하는 공통 언어입니다. 코드, 문서, 회의에서 동일한 용어를 사용하여 오해를 방지합니다.

### 용어 사전 구현

```python
# app/domain/shared/terminology.py
from dataclasses import dataclass
from typing import Dict

@dataclass(frozen=True)
class TermDefinition:
    term: str
    synonyms: list[str]
    domain: str  # 어느 컨텍스트에 속하는지
    definition: str
    examples: list[str]
    anti_patterns: list[str]  # 피해야 할 용어

class UbiquitousLanguage:
    def __init__(self):
        self.terms: Dict[str, TermDefinition] = {}
    
    def add_term(self, definition: TermDefinition) -> None:
        self.terms[definition.term.lower()] = definition
    
    def validate_code_terminology(self, code: str) -> list[str]:
        """코드가 보편 언어를 따르는지 검증"""
        issues = []
        
        for term, definition in self.terms.items():
            for anti_pattern in definition.anti_patterns:
                if anti_pattern.lower() in code.lower():
                    issues.append(
                        f"'{anti_pattern}' 대신 '{definition.term}' 사용하세요 "
                        f"({definition.domain})"
                    )
        
        return issues
    
    def get_preferred_term(self, variant: str) -> str:
        """변형 용어에 대한 올바른 용어 반환"""
        for term, definition in self.terms.items():
            if variant.lower() in [synonym.lower() for synonym in definition.synonyms]:
                return definition.term
        return variant

# 용어 사전 정의
ubiquitous_language = UbiquitousLanguage()

ubiquitous_language.add_term(TermDefinition(
    term="Customer",
    synonyms=["고객", "client", "user"],
    domain="UserContext",
    definition="서비스를 이용하는 개인 또는 조직",
    examples=[
        "Customer 등록",
        "Customer 정보 수정",
        "Customer 등급 변경"
    ],
    anti_patterns=["client", "user"]  # UserContext에서는 Customer 사용
))

ubiquitous_language.add_term(TermDefinition(
    term="Order",
    synonyms=["주문", "purchase"],
    domain="OrderContext",
    definition="고객이 상품을 구매하는 비즈니스 트랜잭션",
    examples=[
        "Order 생성",
        "Order 취소",
        "Order 상태 확인"
    ],
    anti_patterns=["purchase", "transaction"]
))

ubiquitous_language.add_term(TermDefinition(
    term="Stock",
    synonyms=["재고", "inventory"],
    domain="InventoryContext",
    definition="판매 가능한 상품 수량",
    examples=[
        "Stock 확인",
        "Stock 충전",
        "Stock 부족 알림"
    ],
    anti_patterns=["inventory"]
))
```

### 코드 검증 도구

```python
# app/tools/terminology_checker.py
import ast
from pathlib import Path

class TerminologyChecker(ast.NodeVisitor):
    def __init__(self, ubiquitous_language: UbiquitousLanguage):
        self.ubiquitous_language = ubiquitous_language
        self.issues: list[tuple[str, int, str]] = []  # (file, line, issue)
    
    def visit_Name(self, node: ast.Name):
        """변수/함수/클래스 이름 검사"""
        if node.id in self.ubiquitous_language.terms:
            term_def = self.ubiquitous_language.terms[node.id]
            for anti_pattern in term_def.anti_patterns:
                if anti_pattern in node.id:
                    self.issues.append((
                        self.current_file,
                        node.lineno,
                        f"'{node.id}' 대신 '{term_def.term}' 사용"
                    ))
        self.generic_visit(node)
    
    def check_file(self, file_path: Path) -> None:
        self.current_file = str(file_path)
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()
        
        tree = ast.parse(source)
        self.visit(tree)

def check_project_terminology(
    project_root: Path,
    ubiquitous_language: UbiquitousLanguage
) -> list[tuple[str, int, str]]:
    checker = TerminologyChecker(ubiquitous_language)
    
    for py_file in project_root.rglob("*.py"):
        if "__pycache__" not in str(py_file):
            checker.check_file(py_file)
    
    return checker.issues

# 사용 예시
issues = check_project_terminology(Path("app/domain"), ubiquitous_language)

if issues:
    print("용어 검사 결과:")
    for file, line, issue in issues:
        print(f"  {file}:{line} - {issue}")
else:
    print("모든 파일이 보편 언어를 따르고 있습니다!")
```

## 4. Core Domain, Supporting, Generic

### 도메인 모델 분류

```python
# app/domain/classification.py
from enum import Enum

class DomainImportance(Enum):
    """도메인 모델의 중요도 분류"""
    CORE = "core"           # 핵심 비즈니스 가치를 담당
    SUPPORTING = "supporting"  # 핵심 기능을 지원
    GENERIC = "generic"       # 범용 기능 (인증, 로깅 등)

@dataclass
class DomainModelMetadata:
    name: str
    context: str
    importance: DomainImportance
    description: str
    team_responsibility: str  # 담당 팀

# 도메인 모델 등록
domain_models = [
    DomainModelMetadata(
        name="Order",
        context="OrderContext",
        importance=DomainImportance.CORE,
        description="핵심 비즈니스 트랜잭션",
        team_responsibility="Order Team"
    ),
    DomainModelMetadata(
        name="User",
        context="UserContext",
        importance=DomainImportance.CORE,
        description="고객 정보 관리",
        team_responsibility="User Team"
    ),
    DomainModelMetadata(
        name="EmailService",
        context="NotificationContext",
        importance=DomainImportance.GENERIC,
        description="이메일 발송 (범용 서비스)",
        team_responsibility="Infrastructure Team"
    ),
    DomainModelMetadata(
        name="PaymentGateway",
        context="OrderContext",
        importance=DomainImportance.SUPPORTING,
        description="결제 처리 (외부 PG 연동)",
        team_responsibility="Order Team + Finance Team"
    )
]

def get_core_domains() -> list[str]:
    """핵심 도메인 목록 반환"""
    return [
        model.name for model in domain_models
        if model.importance == DomainImportance.CORE
    ]

def allocate_development_resources(
    available_teams: list[str]
) -> dict[str, list[str]]:
    """팀에 따른 도메인 개발 책임 할당"""
    allocation = {}
    
    for team in available_teams:
        allocation[team] = [
            model.name for model in domain_models
            if team in model.team_responsibility
        ]
    
    return allocation
```

## 모범 사례

### ✅ DO

```python
# 1. 명확한 경계 유지
class OrderContext:
    # Order 관련만 책임짐
    # User에 직접 접근하지 않고 인터페이스 사용

# 2. 보편 언어 사용
class Customer:  # ❌ User 아님
    """고객 (UserContext의 용어)"""
    pass

# 3. Context Map 문서화
context_map.add_relationship(
    source="OrderContext",
    target="InventoryContext",
    relationship_type=ContextRelationshipType.ACL,
    description="재고 시스템과 통합"
)
```

### ❌ DON'T

```python
# 1. 컨텍스트 간 직접 DB 접근
class OrderService:
    async def create_order(self, data):
        # Bad: 직접 DB로 다른 컨텍스트 접근
        user = await self.db.query(User).where(User.id == data.user_id).first()
        # Bad: 리포지토리나 API 사용해야 함

# 2. 용어 혼용
class User:
    def register_client(self, client_data):  # Bad: Customer 사용해야 함
        pass

# 3. 경계 없는 거대한 컨텍스트
class AppContext:  # Bad: 너무 큼, 분할 필요
    # 사용자, 주문, 재고, 결제, 알림 모두 포함
    pass
```

## 실전 적용

### 1단계: 컨텍스트 식별

```python
# 비즈니스 분석을 통해 Bounded Context 식별
bounded_contexts = [
    "User Management",
    "Order Processing",
    "Inventory Management",
    "Payment Processing",
    "Shipping & Delivery",
    "Customer Support",
    "Analytics & Reporting"
]
```

### 2단계: 관계 정의

```python
# 컨텍스트 간 통신 필요성 분석
communications = [
    ("Order Processing", "User Management", "customer info"),
    ("Order Processing", "Inventory Management", "stock check"),
    ("Order Processing", "Payment Processing", "payment"),
    ("Order Processing", "Shipping & Delivery", "shipping info"),
    ("Shipping & Delivery", "Inventory Management", "stock update"),
]
```

### 3단계: 용어 사전 작성

```python
# 각 컨텍스트별 용어 정의
user_context_terms = ["Customer", "Account", "Profile", "Preferences"]
order_context_terms = ["Order", "OrderItem", "Cart", "Checkout"]
inventory_context_terms = ["Product", "Stock", "Warehouse", "Restock"]
```

### 4단계: 아키텍처 적용

```python
# 정의한 컨텍스트를 실제 코드 구조로 적용
app/
└── domain/
    └── contexts/
        ├── user/
        ├── order/
        ├── inventory/
        └── payment/
```

## 요약

| 개념 | 핵심 목적 | FastAPI 구현 |
|------|-----------|--------------|
| **Bounded Context** | 도메인 경계 명시 | `domain/contexts/{context}/` 구조 |
| **Context Map** | 컨텍스트 관계 시각화 | `ContextMap` 클래스 + Mermaid |
| **Ubiquitous Language** | 용어 표준화 | `TerminologyChecker` + 용어 사전 |
| **Core/Supporting/Generic** | 개발 우선순위 결정 | 도메인 모델 분류 시스템 |

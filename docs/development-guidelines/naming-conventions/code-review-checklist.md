# Naming Conventions Code Review Checklist

Comprehensive checklist for reviewing naming consistency across the entire FastAPI project.

---

## Table of Contents

1. [Review Process](#review-process)
2. [Python Naming Checklist](#python-naming-checklist)
3. [FastAPI Naming Checklist](#fastapi-naming-checklist)
4. [Database Naming Checklist](#database-naming-checklist)
5. [API Endpoint Checklist](#api-endpoint-checklist)
6. [Consistency Checklist](#consistency-checklist)
7. [Automated Review Tools](#automated-review-tools)

---

## Review Process

### Pre-Review Preparation

1. **Open Relevant Documents**
   - [ ] [Python Naming Guide](./python-naming.md)
   - [ ] [FastAPI Naming Guide](./fastapi-naming.md)
   - [ ] [Database Naming Guide](./database-naming.md)
   - [ ] [Terminology Glossary](./terminology-glossary.md)
   - [ ] [Compound Words Guide](./compound-words.md)

2. **Set Review Context**
   - [ ] Understand the PR/feature being reviewed
   - [ ] Identify affected modules/areas
   - [ ] Note any new domain terms introduced

3. **Review Strategy**
   - [ ] Automated tools first (ruff, mypy)
   - [ ] Manual review of naming patterns
   - [ ] Consistency check across contexts
   - [ ] Documentation updates verification

---

## Python Naming Checklist

### Variable Naming

- [ ] **snake_case**: All variables use snake_case?
  ```python
  # ✅ GOOD
  user_name = "John"
  max_retry_count = 3
  is_authenticated = True
  
  # ❌ BAD
  userName = "John"  # camelCase
  max = 3  # Too short
  auth = True  # Not descriptive
  ```

- [ ] **Boolean Predicates**: Use `is_`, `has_`, `can_` prefixes?
  ```python
  # ✅ GOOD
  is_active = True
  has_permission = False
  can_edit = True
  
  # ❌ BAD
  active = True  # Missing "is_"
  permission = False  # Missing "has_"
  edit = True  # Missing "can_"
  ```

- [ ] **Collections**: Plural names for lists/dicts?
  ```python
  # ✅ GOOD
  users = [user1, user2, user3]
  order_items = ["item1", "item2"]
  
  # ❌ BAD
  user = [user1, user2]  # Singular for collection
  items = ["item1"]  # Unclear what items
  ```

- [ ] **No Abbreviations**: Full words, not cryptic abbreviations?
  ```python
  # ✅ GOOD
  user_name = "John"
  email_address = "user@example.com"
  
  # ❌ BAD
  usr_nm = "John"  # Abbreviated
  email = "user@example.com"  # Ambiguous: address or domain?
  ```

### Function Naming

- [ ] **Verb_Noun**: Functions use `verb_noun` snake_case?
  ```python
  # ✅ GOOD
  def get_user_by_id(user_id: int) -> User:
      pass
  
  def create_user_account(username: str, email: str) -> User:
      pass
  
  # ❌ BAD
  def getUserById(user_id: int):  # camelCase
      pass
  
  def userAccountCreate(username, email):  # Noun-verb, wrong order
      pass
  ```

- [ ] **Action Verbs**: Descriptive verbs, not generic ones?
  ```python
  # ✅ GOOD
  def validate_email_address(email: str) -> bool:
      pass
  
  def calculate_total_amount(items: list) -> float:
      pass
  
  # ❌ BAD
  def process(data):  # Too generic
      pass
  
  def handle(email):  # What kind of handling?
      pass
  ```

- [ ] **Boolean Returns**: Predicate form for boolean-returning functions?
  ```python
  # ✅ GOOD
  def is_admin(user: User) -> bool:
      return user.role == "admin"
  
  def has_permission(user: User, resource: str) -> bool:
      return resource in user.permissions
  
  # ❌ BAD
  def admin(user: User) -> bool:  # Should be is_admin
      return user.role == "admin"
  
  def permission(user: User, resource: str) -> bool:  # Should be has_permission
      return resource in user.permissions
  ```

### Class Naming

- [ ] **PascalCase**: Classes use PascalCase nouns?
  ```python
  # ✅ GOOD
  class UserService:
      pass
  
  class UserRepository:
      pass
  
  class EmailValidator:
      pass
  
  # ❌ BAD
  class userService:  # camelCase
      pass
  
  class user_repository:  # snake_case
      pass
  
  class Validating:  # Verb/participle, should be noun
      pass
  ```

- [ ] **Descriptive Suffixes**: Appropriate suffixes for classes?
  ```python
  # ✅ GOOD
  class UserService:  # Business logic
      pass
  
  class UserRepository:  # Data access
      pass
  
  class UserCreateSchema:  # Pydantic model
      pass
  
  class UserNotFoundException:  # Exception
      pass
  
  # ❌ BAD
  class User:  # What does this class do?
      pass
  
  class UserHandler:  # Vague
      pass
  class UserStuff:  # Too informal
      pass
  ```

### Constant Naming

- [ ] **UPPER_SNAKE_CASE**: Constants use uppercase snake_case?
  ```python
  # ✅ GOOD
  MAX_RETRY_COUNT = 3
  DEFAULT_TIMEOUT = 30
  API_BASE_URL = "https://api.example.com"
  
  # ❌ BAD
  max_retry_count = 3  # Wrong case
  MAX_RETRY = 3  # Too short
  APIURL = "https://api.example.com"  # Missing underscores
  ```

- [ ] **No Magic Numbers**: Named constants instead of magic numbers?
  ```python
  # ✅ GOOD
  for attempt in range(MAX_RETRY_COUNT):
      if attempt == MAX_RETRY_COUNT - 1:
          raise Exception("Max retries exceeded")
  
  # ❌ BAD
  for attempt in range(3):  # Magic number
      if attempt == 2:  # Magic number
          raise Exception("Max retries exceeded")
  ```

### Private/Protected Members

- [ ] **_prefix for Protected**: Single underscore for internal use?
  ```python
  # ✅ GOOD
  class UserService:
      def __init__(self, repository):
          self._repository = repository  # Protected
          self._cache = {}  # Internal
  
      def _validate_user(self, user: User) -> bool:
          return user.is_active
  
  # ❌ BAD
  class UserService:
      def __init__(self, repository):
          self.repository = repository  # Not marked as protected
          self.cache = {}  # Not marked as internal
  ```

---

## FastAPI Naming Checklist

### Router and File Naming

- [ ] **Router Files**: Plural nouns, snake_case?
  ```
  # ✅ GOOD
  routers/users.py
  routers/orders.py
  routers/auth.py
  
  # ❌ BAD
  routers/user.py  # Singular
  routers/UserRouter.py  # PascalCase
  routers/user-routes.py  # hyphen
  ```

- [ ] **Router Instances**: Descriptive names?
  ```python
  # ✅ GOOD
  user_router = APIRouter(prefix="/users")
  order_router = APIRouter(prefix="/orders")
  
  # ❌ BAD
  router1 = APIRouter()  # What does router1 do?
  user_api = APIRouter()  # api is redundant
  r = APIRouter()  # Too short
  ```

### Endpoint Function Naming

- [ ] **CRUD Pattern**: Standard CRUD naming?
  ```python
  # ✅ GOOD
  @router.get("/users/")
  def get_users():  # Collection
      pass
  
  @router.get("/users/{user_id}")
  def get_user(user_id: int):  # Single item
      pass
  
  @router.post("/users/")
  def create_user():  # Create action
      pass
  
  @router.put("/users/{user_id}")
  def update_user(user_id: int):  # Update action
      pass
  
  @router.delete("/users/{user_id}")
  def delete_user(user_id: int):  # Delete action
      pass
  
  # ❌ BAD
  @router.get("/users/")
  def users():  # Missing action
      pass
  
  @router.get("/users/{user_id}")
  def single_user(user_id: int):  # Not get_user
      pass
  ```

- [ ] **Action Endpoints**: Verb-noun for non-CRUD actions?
  ```python
  # ✅ GOOD
  @router.post("/users/{user_id}/activate")
  def activate_user(user_id: int):
      pass
  
  @router.post("/orders/{order_id}/cancel")
  def cancel_order(order_id: int):
      pass
  
  # ❌ BAD
  @router.post("/users/{user_id}/activation")  # Noun, not verb
  def user_activation(user_id: int):
      pass
  ```

### URL Path Naming

- [ ] **kebab-case URLs**: URL paths use kebab-case?
  ```python
  # ✅ GOOD
  @router.get("/users/")
  @router.get("/order-items/")
  @router.get("/user-profiles/")
  
  # ❌ BAD
  @router.get("/Users/")  # PascalCase
  @router.get("/userProfiles/")  # camelCase
  @router.get("/user_profiles/")  # snake_case in URL
  ```

- [ ] **Plural Resources**: Collections are plural?
  ```python
  # ✅ GOOD
  @router.get("/users/")  # Plural
  @router.get("/orders/")  # Plural
  @router.get("/products/")  # Plural
  
  # ❌ BAD
  @router.get("/user/")  # Singular
  @router.get("/order/")  # Singular
  @router.get("/product/")  # Singular
  ```

- [ ] **Path Parameters**: Descriptive parameter names?
  ```python
  # ✅ GOOD
  @router.get("/users/{user_id}")
  def get_user(user_id: int):  # Clear reference
      pass
  
  # ❌ BAD
  @router.get("/users/{id}")
  def get_user(id: int):  # What kind of ID?
      pass
  
  @router.get("/orders/{oid}")  # Cryptic abbreviation
  def get_order(oid: int):
      pass
  ```

### Pydantic Schema Naming

- [ ] **Action + Schema**: Schemas have descriptive suffixes?
  ```python
  # ✅ GOOD
  class UserCreateSchema(BaseModel):
      pass
  
  class UserUpdateSchema(BaseModel):
      pass
  
  class UserResponseSchema(BaseModel):
      pass
  
  # ❌ BAD
  class UserSchema(BaseModel):  # For create or update?
      pass
  
  class UserInput(BaseModel):  # What input?
      pass
  
  class UserData(BaseModel):  # Too generic
      pass
  ```

---

## Database Naming Checklist

### Table Naming

- [ ] **Plural snake_case**: Tables are plural and snake_case?
  ```sql
  -- ✅ GOOD
  CREATE TABLE users (
      id SERIAL PRIMARY KEY
  );
  
  CREATE TABLE order_items (
      id SERIAL PRIMARY KEY
  );
  
  -- ❌ BAD
  CREATE TABLE User (  -- Singular, PascalCase
      id SERIAL PRIMARY KEY
  );
  
  CREATE TABLE user_order (  -- Missing plural
      id SERIAL PRIMARY KEY
  );
  ```

- [ ] **Junction Tables**: Both nouns plural, alphabetical?
  ```sql
  -- ✅ GOOD
  CREATE TABLE order_items (
      order_id INTEGER REFERENCES orders(id),
      item_id INTEGER REFERENCES items(id),
      PRIMARY KEY (order_id, item_id)
  );
  
  CREATE TABLE user_roles (
      user_id INTEGER REFERENCES users(id),
      role_id INTEGER REFERENCES roles(id),
      PRIMARY KEY (user_id, role_id)
  );
  
  -- ❌ BAD
  CREATE TABLE order_item (  -- Missing plural
      order_id INTEGER REFERENCES orders(id),
      item_id INTEGER REFERENCES items(id)
  );
  ```

### Column Naming

- [ ] **snake_case Columns**: All columns use snake_case?
  ```sql
  -- ✅ GOOD
  CREATE TABLE users (
      id SERIAL PRIMARY KEY,
      username VARCHAR(50),
      email_address VARCHAR(255),
      created_at TIMESTAMP
  );
  
  -- ❌ BAD
  CREATE TABLE users (
      id SERIAL PRIMARY KEY,
      userName VARCHAR(50),  -- camelCase
      email VARCHAR(255),  -- Ambiguous
      created TIMESTAMP  -- Missing _at
  );
  ```

- [ ] **Foreign Keys**: `{table}_id` pattern?
  ```sql
  -- ✅ GOOD
  CREATE TABLE orders (
      id SERIAL PRIMARY KEY,
      user_id INTEGER NOT NULL REFERENCES users(id)
  );
  
  -- ❌ BAD
  CREATE TABLE orders (
      id SERIAL PRIMARY KEY,
      uid INTEGER NOT NULL REFERENCES users(id),  -- Cryptic
      oid INTEGER NOT NULL REFERENCES orders(id)  -- Cryptic
  );
  ```

- [ ] **Boolean Prefixes**: `is_` or `has_` for booleans?
  ```sql
  -- ✅ GOOD
  CREATE TABLE users (
      id SERIAL PRIMARY KEY,
      is_active BOOLEAN,
      is_verified BOOLEAN,
      has_discount BOOLEAN
  );
  
  -- ❌ BAD
  CREATE TABLE users (
      id SERIAL PRIMARY KEY,
      active BOOLEAN,  -- Missing is_
      verified BOOLEAN,  -- Missing is_
      discount BOOLEAN  -- Has discount or is discounted?
  );
  ```

- [ ] **Timestamp Suffixes**: `{event}_at` for timestamps?
  ```sql
  -- ✅ GOOD
  CREATE TABLE orders (
      id SERIAL PRIMARY KEY,
      created_at TIMESTAMP,
      updated_at TIMESTAMP,
      shipped_at TIMESTAMP
  );
  
  -- ❌ BAD
  CREATE TABLE orders (
      id SERIAL PRIMARY KEY,
      created TIMESTAMP,  -- Missing _at
      updated TIMESTAMP,  -- Missing _at
      shipped TIMESTAMP  -- Missing _at
  );
  ```

### Index and Constraint Naming

- [ ] **Index Pattern**: `idx_{table}_{column}`?
  ```sql
  -- ✅ GOOD
  CREATE INDEX idx_users_email ON users(email);
  CREATE INDEX idx_orders_user_id ON orders(user_id);
  
  -- ❌ BAD
  CREATE INDEX email_index ON users(email);  -- What table?
  CREATE INDEX idx1 ON users(username);  -- Unclear
  ```

- [ ] **Foreign Key Pattern**: `fk_{table}_{column}_ref_{ref_table}`?
  ```sql
  -- ✅ GOOD
  CREATE TABLE orders (
      id SERIAL PRIMARY KEY,
      user_id INTEGER NOT NULL,
      CONSTRAINT fk_orders_user_id_ref_users 
          FOREIGN KEY (user_id) REFERENCES users(id)
  );
  
  -- ❌ BAD
  CREATE TABLE orders (
      id SERIAL PRIMARY KEY,
      user_id INTEGER NOT NULL,
      CONSTRAINT fk_user_id FOREIGN KEY (user_id) REFERENCES users(id)  -- Unclear
  );
  ```

---

## API Endpoint Checklist

### REST Compliance

- [ ] **HTTP Methods**: Correct HTTP method for action?
  - GET → Retrieve (noun)
  - POST → Create (verb+noun)
  - PUT → Replace (verb+noun)
  - PATCH → Partial update (verb+noun)
  - DELETE → Remove (verb+noun)

- [ ] **Resource Nouns**: Endpoints are nouns, not verbs?
  ```python
  # ✅ GOOD
  @router.get("/users/")  # Noun: users
  @router.get("/orders/")  # Noun: orders
  
  # ❌ BAD
  @router.get("/getUsers/")  # Verb in URL
  @router.get("/getAllOrders/")  # Verb in URL
  ```

- [ ] **Status Codes**: Appropriate HTTP status codes?
  - 200 OK - Successful retrieval
  - 201 Created - Successful creation
  - 204 No Content - Successful deletion
  - 400 Bad Request - Validation error
  - 401 Unauthorized - Authentication required
  - 403 Forbidden - Permission denied
  - 404 Not Found - Resource not found
  - 409 Conflict - Duplicate resource
  - 500 Internal Server Error - Server error

### Response Structure

- [ ] **Consistent Structure**: Responses follow standard format?
  ```json
  // ✅ GOOD
  {
    "success": true,
    "data": {"id": 123, "name": "John"},
    "message": "User created successfully"
  }
  
  // ❌ BAD
  {
    "id": 123,
    "name": "John"
  }
  ```

- [ ] **snake_case JSON**: JSON fields use snake_case?
  ```json
  // ✅ GOOD
  {
    "user_account_id": 123,
    "email_address": "user@example.com",
    "order_status": "pending"
  }
  
  // ❌ BAD
  {
    "userAccountId": 123,  // camelCase
    "emailAddress": "user@example.com",
    "order-status": "pending"  // kebab-case
  }
  ```

---

## Consistency Checklist

### Cross-Context Consistency

- [ ] **Python ↔ Database**: Names match between Python and DB?
  ```python
  # Python
  class User(Base):
      __tablename__ = "users"  # ✅ Matches table name
      id = Column(Integer, primary_key=True)
      email_address = Column(String)  # ✅ Matches column name
  ```

- [ ] **Python ↔ API**: Names match between Python and API?
  ```python
  # Python
  class UserResponseSchema(BaseModel):
      user_account_id: int  # ✅ Matches JSON field
  
  # API Response
  {
    "user_account_id": 123  # ✅ Matches schema
  }
  ```

- [ ] **Database ↔ API**: Names match between DB and API?
  ```sql
  -- Database
  CREATE TABLE order_items (
      order_id INTEGER,
      product_id INTEGER
  );
  ```
  ```python
  # API
  @router.get("/order-items/")  # ✅ Matches table name
  def get_order_items():
      pass
  ```

### Terminology Consistency

- [ ] **Ubiquitous Language**: Terms match glossary?
  - Check [Terminology Glossary](./terminology-glossary.md)
  - Use "user" not "customer/client"
  - Use "order" not "purchase/transaction"

- [ ] **Compound Words**: Consistent compound word handling?
  - Check [Compound Words Guide](./compound-words.md)
  - Use `user_account` not `userAccount` or `user_account` vs `userAccount`
  - Use `order_status` not `orderStatus` in Python

- [ ] **No Synonyms**: No mixing of synonyms for same concept?
  - Choose ONE term and use it everywhere
  - "user" vs "customer" → pick ONE
  - "account" vs "profile" → use correctly

### Naming Pattern Consistency

- [ ] **Singular/Plural**: Consistent use of singular vs plural?
  ```python
  # ✅ GOOD: Consistent
  user = get_user()  # Single
  users = get_users()  # Plural
  
  # ❌ BAD: Inconsistent
  user = get_user()  # Single
  user_list = get_user()  # Should be plural
  ```

- [ ] **Prefixes/Suffixes**: Consistent use of prefixes and suffixes?
  ```python
  # ✅ GOOD: Consistent
  is_active = True
  is_verified = True
  is_admin = True
  
  # ❌ BAD: Inconsistent
  is_active = True
  verified = True  # Missing is_
  admin_flag = True  # Wrong pattern
  ```

---

## Automated Review Tools

### Ruff Configuration

```toml
# pyproject.toml
[tool.ruff]
# Enable naming convention checks
select = ["N"]

# Specific naming rules
[tool.ruff.lint.flake8-typing-imports]
strict-typed = True

[tool.ruff.lint.pycodestyle]
max-doc-length = 100
```

### Flake8-Naming Configuration

```bash
# Install
pip install flake8-naming

# Configuration (setup.cfg)
[flake8]
max-line-length = 100
extend-ignore = N802,N806,N803
```

### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    hooks:
      - id: ruff
        args: [--select=N]  # Only check naming
  
  - repo: local
    hooks:
      - id: check-naming-consistency
        name: Check Naming Consistency
        entry: python scripts/check_naming_consistency.py
        language: system
        files: \.py$
```

### Custom Naming Linter

```python
# scripts/check_naming_consistency.py
import re
import ast
from pathlib import Path

class NamingConsistencyChecker(ast.NodeVisitor):
    def __init__(self):
        self.violations = []
    
    def visit_Name(self, node):
        # Check for camelCase in Python
        if re.match(r'^[a-z]+[A-Z][a-z]+$', node.id):
            self.violations.append(
                f"Line {node.lineno}: camelCase found: {node.id}"
            )
        self.generic_visit(node)

def check_file(filepath):
    with open(filepath) as f:
        tree = ast.parse(f.read())
        checker = NamingConsistencyChecker()
        checker.visit(tree)
        return checker.violations

if __name__ == "__main__":
    violations = []
    for py_file in Path("app").rglob("*.py"):
        violations.extend(check_file(py_file))
    
    for violation in violations:
        print(violation)
    
    if violations:
        exit(1)
```

---

## Quick Reference Summary

### Common Violations

| Category | Violation | Correct Form |
|----------|------------|---------------|
| **Python** | `userName` | `user_name` |
| **Python** | `getUser()` | `get_user()` |
| **FastAPI** | `/Users/` | `/users/` |
| **FastAPI** | `/userProfiles/` | `/user-profiles/` |
| **Database** | `UserName` | `username` |
| **Database** | `user_profiles` table | `user_profiles` (OK) |
| **JSON** | `{"userId": 123}` | `{"user_id": 123}` |
| **Boolean** | `active` | `is_active` |
| **Constant** | `max_retry` | `MAX_RETRY` |

### Review Priority

1. **High Priority** - Block merge
   - Naming consistency violations
   - Reserved SQL keywords
   - Security-sensitive names exposed

2. **Medium Priority** - Fix before next PR
   - Minor inconsistencies
   - Less common patterns
   - Documentation mismatches

3. **Low Priority** - Technical debt
   - Optimize for future consistency
   - Historical naming patterns
   - Non-critical deviations

---

## References

- [Python Naming Guide](./python-naming.md)
- [FastAPI Naming Guide](./fastapi-naming.md)
- [Database Naming Guide](./database-naming.md)
- [Terminology Glossary](./terminology-glossary.md)
- [Compound Words Guide](./compound-words.md)

---

**Last Updated**: 2026-02-23  
**Version**: 1.0.0  
**Maintained By**: Development Team

# Compound Words Management Guide

Comprehensive guide for managing compound words, hyphenation, and word separation across different contexts.

---

## Table of Contents

1. [Compound Word Decision Matrix](#compound-word-decision-matrix)
2. [Context-Specific Rules](#context-specific-rules)
3. [Common Compound Words](#common-compound-words)
4. [Abbreviation vs Full Word](#abbreviation-vs-full-word)
5. [Domain-Specific Compounds](#domain-specific-compounds)
6. [Validation Checklist](#validation-checklist)

---

## Compound Word Decision Matrix

### The Golden Rule

> **Consistency over perfection** - Pick a rule and stick to it across the entire codebase.

### Decision Flowchart

```
Is the term widely accepted as a single word?
│
├─ Yes → Use single word
│   Examples: email, website, database
│
└─ No → Is it two or more words joined?
    │
    ├─ Yes → Use snake_case in code, kebab-case in URLs
    │   Examples: user_account, order_status, email_address
    │
    └─ No → Use separate words in natural language
        Examples: "user account", "order status"
```

### Context Rules Matrix

| Context | Rule | Example |
|----------|-------|---------|
| **Python Code** | snake_case | `user_account`, `order_status` |
| **JavaScript/TypeScript** | camelCase | `userAccount`, `orderStatus` |
| **Database (Tables)** | snake_case (plural) | `user_accounts`, `order_statuses` |
| **Database (Columns)** | snake_case | `user_account_id`, `order_status` |
| **URL Paths** | kebab-case | `/user-accounts`, `/order-statuses` |
| **JSON Fields** | snake_case | `{"user_account_id": 123}` |
| **Environment Variables** | UPPER_SNAKE_CASE | `USER_ACCOUNT_ID=123` |
| **Documentation** | Space-separated | "User Account", "Order Status" |

---

## Context-Specific Rules

### Python/FastAPI Context

```python
# ✅ GOOD: snake_case for compound words
class UserAccount(BaseModel):
    """Represents a user account."""
    id: int
    username: str
    email_address: str

def get_user_account(user_id: int) -> UserAccount:
    """Retrieve user account by ID."""
    pass

# ❌ BAD: Wrong case for Python
class userAccount(BaseModel):  # camelCase
    pass

def get-user-account(user_id: int):  # kebab-case
    pass

def GetUserAccount(user_id: int):  # PascalCase
    pass
```

### API/URL Context

```python
# ✅ GOOD: kebab-case in URLs
@router.get("/user-accounts/")
def get_user_accounts():
    pass

@router.get("/user-accounts/{account_id}")
def get_user_account(account_id: int):
    pass

@router.get("/order-statuses/")
def get_order_statuses():
    pass

# ❌ BAD: Wrong case for URLs
@router.get("/userAccounts/")  # camelCase
def get_user_accounts():
    pass

@router.get("/user_accounts/")  # snake_case
def get_user_accounts():
    pass

@router.get("/useraccounts/")  # concatenated
def get_user_accounts():
    pass
```

### Database Context

```sql
-- ✅ GOOD: snake_case for tables and columns
CREATE TABLE user_accounts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    email_address VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_statuses (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

-- ❌ BAD: Wrong case for database
CREATE TABLE UserAccounts (  -- PascalCase
    id SERIAL PRIMARY KEY
);

CREATE TABLE userAccounts (  -- camelCase
    id SERIAL PRIMARY KEY
);

CREATE TABLE useraccounts (  -- concatenated
    id SERIAL PRIMARY KEY
);
```

### JSON Context

```python
# ✅ GOOD: snake_case in JSON
{
    "user_account_id": 123,
    "email_address": "user@example.com",
    "order_status": "pending"
}

# ❌ BAD: Other cases in JSON
{
    "userAccountId": 123,  # camelCase
    "emailAddress": "user@example.com",
    "order-status": "pending"  # kebab-case
}
```

### JavaScript/TypeScript Context

```typescript
// ✅ GOOD: camelCase in JS/TS
interface UserAccount {
    id: number;
    emailAddress: string;
    orderStatus: string;
}

const getUserAccount = (userId: number): UserAccount => {
    return fetchUser(userId);
};

// ❌ BAD: Wrong case for JS/TS
interface user_account {  // snake_case
    id: number;
    email_address: string;
}

const get_user_account = (user_id: number): UserAccount => {  // snake_case
    return fetch_user(user_id);
};
```

### Documentation Context

```markdown
# ✅ GOOD: Space-separated in prose

The User Account represents a person's access credentials.
When creating a new User Account, provide an Email Address.
The Order Status indicates the current state of the order.

# ❌ BAD: Code-style in prose

The UserAccount represents a person's access credentials.
When creating a new UserAccount, provide an EmailAddress.
The OrderStatus indicates the current state of the order.
```

---

## Common Compound Words

### Always Use Single Word (No Separation)

| Term | Reason | Examples |
|-------|---------|-----------|
| **email** | Widely accepted as single word | `email`, `email_address`, `send_email()` |
| **website** | Standard single word | `website`, `website_url` |
| **database** | Standard single word | `database`, `database_url` |
| **username** | Common as single word | `username`, `username_validator` |
| **password** | Common as single word | `password`, `password_hash` |
| **login** | Common as single word (verb) | `login`, `login_attempt` |
| **logout** | Common as single word (verb) | `logout`, `logout_time` |
| **online** | Standard single word | `online_status`, `is_online` |
| **offline** | Standard single word | `offline_status`, `is_offline` |
| **dashboard** | Standard single word | `dashboard`, `dashboard_view` |

### Always Use Separated Words (Never Compound)

| Term | Reason | Examples |
|-------|---------|-----------|
| **user account** | Two distinct concepts | `user_account` (code), "User Account" (docs) |
| **order status** | Two distinct concepts | `order_status` (code), "Order Status" (docs) |
| **shopping cart** | Three-word compound | `shopping_cart` (code), "Shopping Cart" (docs) |
| **order item** | Two distinct concepts | `order_item` (code), "Order Item" (docs) |
| **product category** | Two distinct concepts | `product_category` (code), "Product Category" (docs) |
| **email address** | Two distinct concepts | `email_address` (code), "Email Address" (docs) |
| **phone number** | Two distinct concepts | `phone_number` (code), "Phone Number" (docs) |
| **zip code** | Two distinct concepts | `zip_code` (code), "Zip Code" (docs) |
| **date of birth** | Three-word phrase | `date_of_birth` (code), "Date of Birth" (docs) |
| **order history** | Two distinct concepts | `order_history` (code), "Order History" (docs) |

### Context-Dependent (Decision Required)

| Term | Use Single Word When | Use Separated When |
|-------|-------------------|-------------------|
| **profile** | User's public info (`user_profile`) | Social network profile (docs: "User profile") |
| **account** | System record (`user_account`) | Financial account (docs: "Bank account") |
| **notification** | System alert (`send_notification()`) | Documented event (docs: "Send notification") |
| **session** | Auth session (`user_session`) | Meeting/training session (docs: "Training session") |
| **message** | Chat/email (`message`, `send_message()`) | Documented content (docs: "User message") |

---

## Abbreviation vs Full Word

### Never Abbreviate in User-Facing Terms

| Abbreviation | Full Word | Why |
|--------------|------------|-----|
| `usr` | `user` | Too cryptic |
| `acct` | `account` | Ambiguous (accounting?) |
| `pwd` | `password` | Could be "print working directory" |
| `msg` | `message` | Too informal |
| `req` | `request` | Ambiguous (requirement?) |
| `res` | `response` | Could be "resource" |
| `auth` | `authentication` | Use full word in code/docs |
| `config` | `configuration` | Acceptable in code, full word in docs |
| `info` | `information` | Acceptable in code, full word in docs |

### Common Acronyms (Can Use in All Caps)

| Acronym | Meaning | Usage Examples |
|----------|---------|----------------|
| **ID** | Identifier | `user_id`, `order_id` |
| **API** | Application Programming Interface | `api_url`, `api_version` |
| **URL** | Uniform Resource Locator | `website_url`, `redirect_url` |
| **HTTP** | Hypertext Transfer Protocol | `http_status`, `http_method` |
| **JSON** | JavaScript Object Notation | `json_response`, `json_data` |
| **XML** | Extensible Markup Language | `xml_response`, `xml_data` |
| **CSV** | Comma-Separated Values | `csv_file`, `csv_export` |
| **PDF** | Portable Document Format | `pdf_file`, `pdf_export` |
| **JWT** | JSON Web Token | `jwt_token`, `jwt_secret` |
| **OTP** | One-Time Password | `otp_code`, `otp_secret` |

### Domain-Specific Acronyms

| Acronym | Domain | Meaning | Usage Examples |
|----------|---------|---------|----------------|
| **SKU** | E-commerce | Stock Keeping Unit | `sku_code`, `product_sku` |
| **PO** | E-commerce | Purchase Order | `po_number`, `create_po()` |
| **SKU** | Inventory | Stock Keeping Unit | `sku_id`, `sku_quantity` |
| **BOM** | Manufacturing | Bill of Materials | `bom_items`, `product_bom` |
| **SLA** | Services | Service Level Agreement | `sla_target`, `sla_breach` |
| **ROI** | Business | Return on Investment | `roi_calculation`, `roi_percentage` |
| **KPI** | Business | Key Performance Indicator | `kpi_dashboard`, `kpi_report` |

---

## Domain-Specific Compounds

### E-Commerce Domain

| Compound Term | Code Form | API Form | Documentation |
|---------------|------------|-----------|----------------|
| shopping cart | `shopping_cart` | `/shopping-carts` | "Shopping Cart" |
| order status | `order_status` | `/order-statuses` | "Order Status" |
| product category | `product_category` | `/product-categories` | "Product Category" |
| order item | `order_item` | `/order-items` | "Order Item" |
| payment method | `payment_method` | `/payment-methods` | "Payment Method" |
| shipping address | `shipping_address` | `/shipping-addresses` | "Shipping Address" |
| billing address | `billing_address` | `/billing-addresses` | "Billing Address" |

### User Management Domain

| Compound Term | Code Form | API Form | Documentation |
|---------------|------------|-----------|----------------|
| user account | `user_account` | `/user-accounts` | "User Account" |
| login attempt | `login_attempt` | `/login-attempts` | "Login Attempt" |
| email address | `email_address` | `/email-addresses` | "Email Address" |
| phone number | `phone_number` | `/phone-numbers` | "Phone Number" |
| date of birth | `date_of_birth` | `/dates-of-birth` | "Date of Birth" |
| profile picture | `profile_picture` | `/profile-pictures` | "Profile Picture" |

### Content Management Domain

| Compound Term | Code Form | API Form | Documentation |
|---------------|------------|-----------|----------------|
| blog post | `blog_post` | `/blog-posts` | "Blog Post" |
| comment thread | `comment_thread` | `/comment-threads` | "Comment Thread" |
| page view | `page_view` | `/page-views` | "Page View" |
| search result | `search_result` | `/search-results` | "Search Result" |
| content type | `content_type` | `/content-types` | "Content Type" |

---

## Validation Checklist

### Code Review Checklist

- [ ] **Python Variables**: snake_case for compounds?
- [ ] **Functions**: snake_case for compounds?
- [ ] **Classes**: PascalCase, compounds not separated?
- [ ] **URLs**: kebab-case for compounds?
- [ ] **JSON**: snake_case for compounds?
- [ ] **Database**: snake_case for tables and columns?
- [ ] **Documentation**: Space-separated compounds?
- [ ] **Abbreviations**: Only common acronyms used?
- [ ] **Acronyms**: All caps (ID, API, URL)?

### Automated Validation

#### Ruff Check for Compound Words

```toml
# pyproject.toml
[tool.ruff]
# Enable naming conventions
select = ["N"]

# Configuration
[tool.ruff.lint.flake8-typing-imports]
strict-typed = True
```

#### Flake8-naming Configuration

```bash
# Install flake8-naming for PEP 8 naming checks
pip install flake8-naming

# Run checks
flake8 --select=N app/
```

#### Custom Linter Rule (Python Example)

```python
# custom_linter.py
import re
import ast

class CompoundWordChecker(ast.NodeVisitor):
    def __init__(self):
        self.violations = []
    
    def visit_Name(self, node):
        if re.match(r'^[a-z]+[A-Z][a-z]+$', node.id):
            self.violations.append(
                f"Potential camelCase found: {node.id} at line {node.lineno}"
            )
        self.generic_visit(node)

# Usage
with open('app/main.py') as f:
    tree = ast.parse(f.read())
    checker = CompoundWordChecker()
    checker.visit(tree)
    for violation in checker.violations:
        print(violation)
```

### Pre-commit Hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    hooks:
      - id: ruff
        args: [--select=N]  # Only check naming
  
  - repo: local
    hooks:
      - id: check-compound-words
        name: Check Compound Words
        entry: python scripts/check_compound_words.py
        language: system
```

---

## Quick Reference Card

### Decision Quick Reference

```
I need to name this:
│
├─ In Python code? → snake_case (user_account)
│
├─ In URL? → kebab-case (/user-accounts)
│
├─ In JSON? → snake_case ({"user_account_id": 123})
│
├─ In Database? → snake_case (user_accounts table)
│
├─ In JS/TS? → camelCase (userAccount)
│
└─ In Documentation? → Space-separated ("User Account")
```

### Common Patterns

| Context | Pattern | Examples |
|----------|----------|-----------|
| **Python** | `{word}_{word}` | `user_account`, `order_status` |
| **Database Table** | `{word}_{word}s` (plural) | `user_accounts`, `order_statuses` |
| **URL Path** | `/{word}-{word}s` (kebab) | `/user-accounts`, `/order-statuses` |
| **JSON Field** | `{"word_word": value}` | `{"user_account_id": 123}` |
| **Environment Var** | `{WORD}_{WORD}` | `USER_ACCOUNT_ID=123` |
| **TypeScript** | `wordWord` (camelCase) | `userAccount`, `orderStatus` |

### Compound Word List

| Always Single | Always Compound |
|---------------|-----------------|
| email | user_account |
| website | order_status |
| database | shopping_cart |
| username | email_address |
| password | phone_number |
| login | date_of_birth |
| logout | order_item |
| online | product_category |
| offline | payment_method |
| dashboard | shipping_address |
| API | billing_address |
| URL | profile_picture |
| ID | login_attempt |
| HTTP | user_account |
| JSON | order_item |
| XML | product_category |
| CSV | email_address |
| PDF | phone_number |
| JWT | zip_code |
| OTP | order_history |

---

## References

- [PEP 8: Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [Google Style Guide: General Naming Rules](https://google.github.io/styleguide/pyguide.html#383-naming)
- [REST API Naming Conventions](https://restfulapi.net/resource-naming/)
- [PostgreSQL Naming Conventions](https://wiki.postgresql.org/wiki/Don't_Do_This)

---

**Last Updated**: 2026-02-23  
**Version**: 1.0.0  
**Maintained By**: Development Team

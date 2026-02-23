# Variable Naming Guide - Comprehensive Reference

Quick reference for naming conventions across the FastAPI backend project.

## 📋 Quick Reference

| Type | Convention | Example |
|------|-------------|---------|
| Variables | `snake_case` | `user_account_id` |
| Functions | `verb_noun` (snake_case) | `get_user_account()` |
| Classes | `PascalCase` | `UserAccountService` |
| Constants | `SCREAMING_SNAKE_CASE` | `MAX_RETRY_COUNT` |

## 🏷️ Domain-Specific Patterns

### User Domain
```python
user_account_id = 123
email_address = "user@example.com"
username = "johndoe"
password_hash = "hashed_value"
```

### Order Domain
```python
order_item_id = 456
order_total_amount = 99.99
shipping_address = "123 Main St"
billing_address = "123 Main St"
```

### Authentication
```python
access_token = "jwt_token"
refresh_token = "refresh_token"
login_attempt_count = 3
```

## ✅ Approved Abbreviations

| Abbrev | Full | Context |
|---------|-------|---------|
| `id` | identifier | Entity IDs |
| `url` | uniform resource locator | Web addresses |
| `api` | application programming interface | API endpoints |
| `db` | database | Local variables only |
| `jwt` | JSON web token | JWT tokens |

## 🚫 Forbidden Abbreviations

| Abbr | Alternative | Why |
|------|-------------|-----|
| `usr` | `user` | Too short |
| `pwd` | `password` | Security word |
| `msg` | `message` | Ambiguous |
| `info` | `user_info` | Too generic |
| `data` | `user_data` | Too generic |

## 🔧 Usage

```bash
# Validate naming
python scripts/validate_naming.py src/

# Auto-fix
ruff check src/ --fix
ruff format src/

# Pre-commit
pre-commit run --all-files
```

## 📚 Full Documentation

See [VARIABLE_NAMING_STANDARDIZATION.md](VARIABLE_NAMING_STANDARDIZATION.md) for complete guide.

---

**Version:** 1.0.0

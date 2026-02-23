# Variable Naming Standardization System

Comprehensive system for ensuring consistent naming across the FastAPI backend project.

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Full Naming Standards](VARIABLE_NAMING_STANDARDIZATION.md) | Complete naming convention documentation with rules, examples, and decision trees |
| [Quick Start Guide](NAMING_SYSTEM_README.md) | Getting started with the naming system |
| [Terminology Database](../../config/terminology_database.yaml) | Official terminology, abbreviations, and compound words |

## 🚀 Quick Start

### 1. Install Tools

```bash
pip install ruff black mypy pylint pyyaml pre-commit
pre-commit install
```

### 2. Run Validation

```bash
# Validate entire project
python scripts/validate_naming.py src/

# Validate specific file
python scripts/validate_naming.py src/models/user.py

# Verbose output
python scripts/validate_naming.py src/ --verbose
```

### 3. Auto-Fix Issues

```bash
ruff check src/ --fix
ruff format src/
black src/
```

## 📖 Core Naming Rules

### Python Naming Conventions

| Type | Convention | Example |
|------|-------------|---------|
| Variables | `snake_case` | `user_account_id` |
| Functions | `snake_case` | `get_user_account()` |
| Classes | `PascalCase` | `UserAccount` |
| Constants | `SCREAMING_SNAKE_CASE` | `MAX_RETRY_COUNT` |
| Private | `_snake_case` | `_internal_method` |

### Domain-Specific Examples

**User Domain:**
- `user_account` - User account entity
- `email_address` - User's email
- `username` - Login username
- `password_hash` - Hashed password

**Order Domain:**
- `order_item` - Order line item
- `order_total_amount` - Order total
- `shipping_address` - Shipping destination
- `billing_address` - Billing address

**Authentication:**
- `access_token` - JWT access token
- `refresh_token` - Refresh token
- `login_attempt` - Login attempt

## 🚫 Forbidden vs Approved Abbreviations

### Forbidden Abbreviations

| Abbreviation | Alternative | Reason |
|--------------|-------------|---------|
| `usr` | `user` | Too short, unclear |
| `pwd` | `password` | Security word should be full |
| `msg` | `message` | Ambiguous, logging only |
| `info` | `user_info`, `order_info` | Too generic |
| `data` | `user_data`, `order_data` | Too generic |

### Approved Abbreviations

| Abbreviation | Full Word | Context | Example |
|--------------|-----------|---------|---------|
| `id` | identifier | Entity IDs | `user_id` |
| `url` | uniform resource locator | Web addresses | `api_url` |
| `api` | application programming interface | API endpoints | `api_endpoint` |
| `db` | database | Local variables only | `db_connection` |
| `jwt` | JSON web token | JWT tokens | `jwt_token` |

## 🔧 Tools & Integration

### Validation Tools

- **Custom Validator:** `scripts/validate_naming.py`
- **Ruff:** Naming convention linter
- **Pylint:** Additional static analysis
- **Black:** Code formatter

### CI/CD Integration

- **GitHub Actions:** `.github/workflows/naming-validation.yml`
- **Pre-commit:** `.pre-commit-config.yaml`

### IDE Integration

- **VS Code:** `.vscode/settings.json`
- **PyCharm:** Ruff, Black, mypy plugins

## 📝 Code Review Checklist

- [ ] Variable names are descriptive and self-documenting
- [ ] Functions use verb-noun pattern
- [ ] Classes use PascalCase
- [ ] No forbidden abbreviations
- [ ] No generic names (`data`, `info`, `result`)

## 🎯 Success Criteria

- ✅ All validation checks pass
- ✅ Code reviews show consistent naming
- ✅ New team members understand code quickly
- ✅ No naming-related bugs
- ✅ Terminology database is current

## 📞 Support

- **Slack:** #development-team
- **Email:** dev-team@example.com
- **Documentation:** See sidebar for full guides

---

**Version:** 1.0.0  
**Last Updated:** 2025-02-23  
**Maintainer:** Development Team

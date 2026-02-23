# Database Naming Conventions

Comprehensive database naming conventions for tables, columns, indexes, constraints, and relationships in PostgreSQL.

---

## Table of Contents

1. [Core Principles](#core-principles)
2. [Table Naming](#table-naming)
3. [Column Naming](#column-naming)
4. [Index Naming](#index-naming)
5. [Constraint Naming](#constraint-naming)
6. [Relationship Naming](#relationship-naming)
7. [View Naming](#view-naming)
8. [Stored Procedure Naming](#stored-procedure-naming)
9. [Migration Naming](#migration-naming)
10. [PostgreSQL-Specific Conventions](#postgresql-specific-conventions)

---

## Core Principles

### The Golden Rules

1. **Snake_case everywhere**: Tables, columns, indexes - all snake_case
2. **Plural tables, singular relationships**: Users table, user_id column
3. **No abbreviations**: Write `user_account`, not `usr_acct`
4. **No reserved words**: Avoid `user`, `order`, `group` (SQL keywords)
5. **Consistent prefixes**: Use prefixes to group related objects

### Common Anti-Patterns

| ❌ Bad | ✅ Good | Why? |
|--------|---------|-------|
| `User` | `users` | Tables should be plural |
| `userProfile` | `user_profiles` | Use snake_case |
| `usr_acct` | `user_accounts` | No abbreviations |
| `group` | `user_groups` | Reserved word |
| `UserEmail` | `user_emails` | Snake_case, not PascalCase |

---

## Table Naming

### Standard Tables

```sql
-- ✅ GOOD: Plural, snake_case, descriptive
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    status VARCHAR(50) NOT NULL,
    total DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL,
    price DECIMAL(10, 2) NOT NULL
);

-- ❌ BAD: Wrong forms or conventions
CREATE TABLE User (  -- Singular, PascalCase
    id SERIAL PRIMARY KEY,
    UserName VARCHAR(50)  -- camelCase
);

CREATE TABLE usr  -- Abbreviation
(
    id SERIAL PRIMARY KEY
);

CREATE TABLE user_order  -- Missing plural
(
    id SERIAL PRIMARY KEY
);
```

### Junction/Association Tables

```sql
-- ✅ GOOD: Both nouns plural, alphabetical order
CREATE TABLE order_items (
    order_id INTEGER REFERENCES orders(id),
    item_id INTEGER REFERENCES items(id),
    quantity INTEGER NOT NULL,
    PRIMARY KEY (order_id, item_id)
);

CREATE TABLE user_roles (
    user_id INTEGER REFERENCES users(id),
    role_id INTEGER REFERENCES roles(id),
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, role_id)
);

CREATE TABLE product_categories (
    product_id INTEGER REFERENCES products(id),
    category_id INTEGER REFERENCES categories(id),
    PRIMARY KEY (product_id, category_id)
);

-- ❌ BAD: Wrong junction table naming
CREATE TABLE order_item (  -- Missing plural
    order_id INTEGER REFERENCES orders(id),
    item_id INTEGER REFERENCES items(id),
    PRIMARY KEY (order_id, item_id)
);

CREATE TABLE user_role (  -- Missing plural
    user_id INTEGER REFERENCES users(id),
    role_id INTEGER REFERENCES roles(id),
    PRIMARY KEY (user_id, role_id)
);
```

### Prefixes for Table Groups

```sql
-- ✅ GOOD: Group related tables with prefixes
-- Authentication tables
CREATE TABLE auth_users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE auth_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES auth_users(id),
    token VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE auth_permissions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- Notification tables
CREATE TABLE notif_templates (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    subject VARCHAR(255) NOT NULL
);

CREATE TABLE notif_logs (
    id SERIAL PRIMARY KEY,
    template_id INTEGER REFERENCES notif_templates(id),
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ❌ BAD: No grouping or unclear grouping
CREATE TABLE users (  -- What kind of users?
    id SERIAL PRIMARY KEY
);

CREATE TABLE sessions (  -- Ambiguous
    id SERIAL PRIMARY KEY
);
```

---

## Column Naming

### Standard Columns

```sql
-- ✅ GOOD: snake_case, descriptive, no abbreviations
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email_address VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ❌ BAD: Wrong case or abbreviations
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    userName VARCHAR(50),  -- camelCase
    email VARCHAR(255),  -- Ambiguous: address or domain?
    fName VARCHAR(100),  -- Abbreviation
    lName VARCHAR(100),  -- Abbreviation
    active BOOLEAN,  -- Missing is_ prefix for booleans
    created TIMESTAMP  -- Missing _at suffix for timestamps
);
```

### Primary Keys

```sql
-- ✅ GOOD: Simple `id` for single-column PK
CREATE TABLE users (
    id SERIAL PRIMARY KEY,  -- Simple and clear
    username VARCHAR(50) NOT NULL
);

-- ✅ GOOD: Composite key has descriptive name
CREATE TABLE user_roles (
    user_id INTEGER REFERENCES users(id),
    role_id INTEGER REFERENCES roles(id),
    PRIMARY KEY (user_id, role_id)  -- Both columns clear
);

-- ❌ BAD: Unclear primary key names
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,  -- Redundant table name
    username VARCHAR(50) NOT NULL
);
```

### Foreign Keys

```sql
-- ✅ GOOD: `{table}_id` pattern
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),  -- Clear reference
    status VARCHAR(50) NOT NULL
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),  -- Clear reference
    product_id INTEGER NOT NULL REFERENCES products(id),  -- Clear reference
    quantity INTEGER NOT NULL
);

-- ❌ BAD: Unclear foreign key names
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    uid INTEGER NOT NULL REFERENCES users(id),  -- What is uid?
    oid INTEGER NOT NULL REFERENCES orders(id),  -- What is oid?
    status VARCHAR(50) NOT NULL
);
```

### Boolean Columns

```sql
-- ✅ GOOD: `is_` or `has_` prefix for booleans
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,  -- Clear boolean
    is_verified BOOLEAN DEFAULT FALSE,  -- Clear boolean
    has_discount BOOLEAN DEFAULT FALSE  -- Clear boolean
);

-- ❌ BAD: Non-predicate booleans
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    active BOOLEAN DEFAULT TRUE,  -- Ambiguous
    verified BOOLEAN DEFAULT FALSE,  -- Ambiguous
    discount BOOLEAN DEFAULT FALSE  -- Has discount or is discounted?
);
```

### Timestamp Columns

```sql
-- ✅ GOOD: `{event}_at` for timestamps
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- Creation time
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- Last update
    shipped_at TIMESTAMP,  -- Shipment time
    delivered_at TIMESTAMP  -- Delivery time
);

CREATE TABLE email_logs (
    id SERIAL PRIMARY KEY,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- When sent
    opened_at TIMESTAMP,  -- When opened
    clicked_at TIMESTAMP  -- When clicked
);

-- ❌ BAD: Unclear timestamp names
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- What created?
    updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- What updated?
    shipped TIMESTAMP,  -- Missing _at
    delivered TIMESTAMP  -- Missing _at
);
```

### Status/State Columns

```sql
-- ✅ GOOD: `status` or `{entity}_status` columns
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    status VARCHAR(50) NOT NULL,  -- General status
    payment_status VARCHAR(50),  -- Payment-specific
    shipping_status VARCHAR(50),  -- Shipping-specific
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ❌ BAD: Unclear status columns
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    state VARCHAR(50),  -- What state?
    current_status VARCHAR(50),  -- Redundant "current"
    order_status VARCHAR(50)  -- Redundant table name
);
```

### Count/Amount Columns

```sql
-- ✅ GOOD: Clear quantity/count columns
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    quantity_in_stock INTEGER DEFAULT 0,  -- Current stock
    quantity_on_order INTEGER DEFAULT 0,  -- Ordered but not received
    view_count INTEGER DEFAULT 0,  -- How many times viewed
    purchase_count INTEGER DEFAULT 0  -- How many times purchased
);

-- ❌ BAD: Unclear count columns
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    qty INTEGER DEFAULT 0,  -- Abbreviation
    stock INTEGER DEFAULT 0,  -- What about stock?
    views INTEGER DEFAULT 0  -- Viewed by whom?
);
```

---

## Index Naming

### Standard Indexes

```sql
-- ✅ GOOD: `idx_{table}_{column(s)}`
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_created_at ON orders(created_at);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);

-- Composite indexes
CREATE INDEX idx_users_email_username ON users(email, username);
CREATE INDEX idx_orders_user_status ON orders(user_id, status);

-- ❌ BAD: Unclear index names
CREATE INDEX email_index ON users(email);  -- What table?
CREATE INDEX idx1 ON users(username);  -- What does idx1 mean?
CREATE INDEX users_idx ON orders(user_id);  -- Wrong table name
```

### Unique Indexes

```sql
-- ✅ GOOD: `uidx_{table}_{column(s)}`
CREATE UNIQUE INDEX uidx_users_email ON users(email);
CREATE UNIQUE INDEX uidx_users_username ON users(username);
CREATE UNIQUE INDEX uidx_order_items_composite ON order_items(order_id, product_id);

-- ❌ BAD: Not clearly unique
CREATE INDEX idx_users_email ON users(email) UNIQUE;  -- UNIQUE at end
CREATE INDEX unique_email ON users(email);  -- Not following convention
```

### Full-Text Indexes

```sql
-- ✅ GOOD: `ftidx_{table}_{column(s)}`
CREATE INDEX ftidx_posts_title_body ON posts USING gin(to_tsvector('english', title, body));
CREATE INDEX ftidx_articles_content ON articles USING gin(to_tsvector('english', content));

-- ❌ BAD: Unclear full-text index
CREATE INDEX search_title ON posts USING gin(to_tsvector('english', title));
CREATE INDEX fts_posts ON posts USING gin(to_tsvector('english', title, body));
```

### Partial Indexes

```sql
-- ✅ GOOD: `idx_{table}_{column(s)}_{condition}`
CREATE INDEX idx_orders_active_status ON orders(status) WHERE status IN ('pending', 'processing');
CREATE INDEX idx_users_active ON users(created_at) WHERE is_active = TRUE;
CREATE INDEX idx_email_logs_unread ON email_logs(created_at) WHERE is_read = FALSE;

-- ❌ BAD: Unclear partial index
CREATE INDEX idx_orders_status ON orders(status) WHERE status = 'active';
CREATE INDEX active_users ON users(created_at) WHERE is_active = TRUE;
```

---

## Constraint Naming

### Primary Key Constraints

```sql
-- ✅ GOOD: `pk_{table}`
CREATE TABLE users (
    id SERIAL PRIMARY KEY,  -- PostgreSQL auto-generates: users_pkey
    username VARCHAR(50) NOT NULL
);

-- Explicit naming (when needed)
ALTER TABLE users ADD CONSTRAINT pk_users PRIMARY KEY (id);

-- ❌ BAD: Unclear PK names
ALTER TABLE users ADD CONSTRAINT user_pk PRIMARY KEY (id);
ALTER TABLE users ADD CONSTRAINT users_primary PRIMARY KEY (id);
```

### Foreign Key Constraints

```sql
-- ✅ GOOD: `fk_{table}_{column}_ref_{ref_table}`
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    CONSTRAINT fk_orders_user_id_ref_users 
        FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    CONSTRAINT fk_order_items_order_id_ref_orders
        FOREIGN KEY (order_id) REFERENCES orders(id),
    CONSTRAINT fk_order_items_product_id_ref_products
        FOREIGN KEY (product_id) REFERENCES products(id)
);

-- ❌ BAD: Unclear FK names
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    CONSTRAINT fk_user_id FOREIGN KEY (user_id) REFERENCES users(id)  -- What table?
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    CONSTRAINT orders_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id)  -- Auto-generated style
);
```

### Unique Constraints

```sql
-- ✅ GOOD: `uq_{table}_{column(s)}`
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(255) NOT NULL,
    CONSTRAINT uq_users_username UNIQUE (username),
    CONSTRAINT uq_users_email UNIQUE (email)
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    CONSTRAINT uq_order_items_order_product UNIQUE (order_id, product_id)
);

-- ❌ BAD: Unclear unique constraints
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(255) NOT NULL,
    CONSTRAINT unique_username UNIQUE (username),  -- What table?
    CONSTRAINT email_unique UNIQUE (email)  -- Inconsistent order
);
```

### Check Constraints

```sql
-- ✅ GOOD: `ck_{table}_{condition}`
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    total DECIMAL(10, 2) NOT NULL,
    status VARCHAR(50) NOT NULL,
    CONSTRAINT ck_orders_total_positive CHECK (total > 0),
    CONSTRAINT ck_orders_status_valid CHECK (status IN ('pending', 'paid', 'shipped', 'delivered'))
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    age INTEGER,
    email VARCHAR(255) NOT NULL,
    CONSTRAINT ck_users_age_adult CHECK (age >= 18),
    CONSTRAINT ck_users_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

-- ❌ BAD: Unclear check constraints
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    total DECIMAL(10, 2) NOT NULL,
    CONSTRAINT positive_total CHECK (total > 0),  -- What table?
    CONSTRAINT valid_status CHECK (status IN ('pending', 'paid'))  -- What table?
);
```

---

## Relationship Naming

### Self-Referencing Tables

```sql
-- ✅ GOOD: Clear relationship columns
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    manager_id INTEGER REFERENCES users(id),  -- Self-reference
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Organizational hierarchy
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department_id INTEGER REFERENCES departments(id),
    supervisor_id INTEGER REFERENCES employees(id),  -- Self-reference
    hire_date DATE NOT NULL
);

-- ❌ BAD: Unclear self-references
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    parent_id INTEGER REFERENCES users(id),  -- Parent of what?
    reports_to INTEGER REFERENCES users(id)  -- Vague
);
```

### Polymorphic Relationships

```sql
-- ✅ GOOD: Clear polymorphic patterns
CREATE TABLE comments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    commentable_type VARCHAR(50) NOT NULL,  -- What can be commented?
    commentable_id INTEGER NOT NULL,  -- ID of the entity
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Alternative: Specific relationship tables
CREATE TABLE user_posts (
    user_id INTEGER REFERENCES users(id),
    post_id INTEGER REFERENCES posts(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, post_id)
);

CREATE TABLE user_comments (
    user_id INTEGER REFERENCES users(id),
    comment_id INTEGER REFERENCES comments(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, comment_id)
);

-- ❌ BAD: Unclear polymorphic naming
CREATE TABLE comments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    target_type VARCHAR(50) NOT NULL,  -- What is target?
    target_id INTEGER NOT NULL,  -- Target of what?
    content TEXT NOT NULL
);
```

---

## View Naming

### Standard Views

```sql
-- ✅ GOOD: `v_{table_or_purpose}`
CREATE VIEW v_active_users AS
SELECT id, username, email
FROM users
WHERE is_active = TRUE;

CREATE VIEW v_order_summary AS
SELECT 
    o.id,
    o.user_id,
    u.username,
    o.status,
    o.total,
    COUNT(oi.id) AS item_count
FROM orders o
JOIN users u ON o.user_id = u.id
LEFT JOIN order_items oi ON o.id = oi.order_id
GROUP BY o.id, o.user_id, u.username, o.status, o.total;

-- ❌ BAD: Unclear view names
CREATE VIEW active_users AS  -- Missing prefix
SELECT id, username, email
FROM users
WHERE is_active = TRUE;

CREATE VIEW view_orders AS  -- Redundant "view"
SELECT id, user_id, status, total
FROM orders;
```

### Materialized Views

```sql
-- ✅ GOOD: `mv_{table_or_purpose}`
CREATE MATERIALIZED VIEW mv_user_statistics AS
SELECT 
    user_id,
    COUNT(*) AS total_orders,
    SUM(total) AS total_spent
FROM orders
GROUP BY user_id
WITH DATA;

CREATE INDEX idx_mv_user_statistics_user_id ON mv_user_statistics(user_id);

-- Refresh materialized view
REFRESH MATERIALIZED VIEW mv_user_statistics;

-- ❌ BAD: Unclear materialized view names
CREATE MATERIALIZED VIEW user_stats AS  -- Missing prefix
SELECT user_id, COUNT(*), SUM(total)
FROM orders
GROUP BY user_id;
```

---

## Stored Procedure Naming

### Functions

```sql
-- ✅ GOOD: `fn_{action}_{entity}` or `fn_{entity}_{action}`
CREATE OR REPLACE FUNCTION fn_get_user_by_email(email VARCHAR(255))
RETURNS TABLE (
    id INTEGER,
    username VARCHAR(50),
    email VARCHAR(255)
) AS $$
BEGIN
    RETURN QUERY
    SELECT id, username, email
    FROM users
    WHERE email = $1;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION fn_calculate_order_total(order_id INTEGER)
RETURNS DECIMAL(10, 2) AS $$
DECLARE
    total DECIMAL(10, 2);
BEGIN
    SELECT SUM(price * quantity) INTO total
    FROM order_items
    WHERE order_id = $1;
    RETURN total;
END;
$$ LANGUAGE plpgsql;

-- ❌ BAD: Unclear function names
CREATE OR REPLACE FUNCTION get_user(email VARCHAR(255))
RETURNS ...  -- Get one or many?
    pass

CREATE OR REPLACE FUNCTION calc_total(order_id INTEGER)
RETURNS ...  -- Abbreviation
    pass

CREATE OR REPLACE FUNCTION order_total(order_id INTEGER)
RETURNS ...  -- Ambiguous: get or calculate?
    pass
```

---

## Migration Naming

### Alembic Migrations

```python
# ✅ GOOD: Descriptive migration names
# alembic/versions/001_create_users_table.py
"""create users table

Revision ID: 001
Revises: 
Create Date: 2026-02-23 10:00:00
"""
revision = '001_create_users_table'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('username', sa.String(50), nullable=False),
        sa.Column('email', sa.String(255), nullable=False)
    )

def downgrade():
    op.drop_table('users')

# alembic/versions/002_add_email_index_to_users.py
"""add email index to users

Revision ID: 002
Revises: 001_create_users_table
"""
revision = '002_add_email_index_to_users'
down_revision = '001_create_users_table'

def upgrade():
    op.create_index('idx_users_email', 'users', ['email'])

def downgrade():
    op.drop_index('idx_users_email', 'users')

# ❌ BAD: Unclear migration names
# alembic/versions/001_initial.py  # Too vague
"""initial migration"""

# alembic/versions/002_changes.py  # What changes?
"""some changes"""
```

---

## PostgreSQL-Specific Conventions

### Enum Types

```sql
-- ✅ GOOD: Descriptive enum names and values
CREATE TYPE order_status AS ENUM (
    'pending',
    'processing',
    'shipped',
    'delivered',
    'cancelled'
);

CREATE TYPE user_role AS ENUM (
    'admin',
    'moderator',
    'user'
);

-- Usage
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    status order_status NOT NULL DEFAULT 'pending'
);

-- ❌ BAD: Unclear enum names
CREATE TYPE status AS ENUM (  -- What status?
    'active',
    'inactive'
);

CREATE TYPE user_status AS ENUM (  -- Ambiguous
    'admin',
    'user'
);
```

### JSONB Columns

```sql
-- ✅ GOOD: Descriptive JSONB columns
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    preferences JSONB,  -- User preferences
    metadata JSONB  -- Additional metadata
);

-- Index on JSONB data
CREATE INDEX idx_users_preferences ON users USING gin(preferences);

-- ❌ BAD: Unclear JSONB columns
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    data JSONB,  -- What data?
    json JSONB  -- Non-descriptive name
);
```

---

## Code Review Checklist for Database Naming

- [ ] **Tables**: Plural nouns, snake_case?
- [ ] **Junction Tables**: Both nouns plural, alphabetical?
- [ ] **Columns**: snake_case, descriptive?
- [ ] **Primary Keys**: Simple `id` for single-column?
- [ ] **Foreign Keys**: `{table}_id` pattern?
- [ ] **Booleans**: `is_` or `has_` prefix?
- [ ] **Timestamps**: `{event}_at` suffix?
- [ ] **Indexes**: `idx_{table}_{column}` pattern?
- [ ] **Unique Indexes**: `uidx_{table}_{column}` pattern?
- [ ] **Foreign Key Constraints**: `fk_{table}_{column}_ref_{ref_table}` pattern?
- [ ] **Unique Constraints**: `uq_{table}_{column}` pattern?
- [ ] **Check Constraints**: `ck_{table}_{condition}` pattern?
- [ ] **Views**: `v_` or `mv_` prefix?
- [ ] **Functions**: `fn_{action}_{entity}` pattern?

---

## Quick Reference

| Category | Convention | Example |
|-----------|-------------|---------|
| Tables | `snake_case` (plural) | `users`, `order_items` |
| Primary Key | `id` | `id SERIAL PRIMARY KEY` |
| Foreign Key | `{table}_id` | `user_id`, `order_id` |
| Boolean | `is_` or `has_` | `is_active`, `has_discount` |
| Timestamp | `{event}_at` | `created_at`, `shipped_at` |
| Status | `status` | `order_status` |
| Count | `count` suffix | `view_count`, `purchase_count` |
| Index | `idx_{table}_{col}` | `idx_users_email` |
| Unique Index | `uidx_{table}_{col}` | `uidx_users_username` |
| FK Constraint | `fk_{tbl}_{col}_ref_{ref}` | `fk_orders_user_id_ref_users` |
| Unique Constraint | `uq_{table}_{col}` | `uq_users_email` |
| Check Constraint | `ck_{table}_{cond}` | `ck_orders_total_positive` |
| View | `v_{purpose}` | `v_active_users` |
| Materialized View | `mv_{purpose}` | `mv_user_statistics` |
| Function | `fn_{action}_{entity}` | `fn_get_user_by_email` |
| Enum | `entity_status` or `entity_role` | `order_status`, `user_role` |

---

## References

- [PostgreSQL Naming Conventions](https://wiki.postgresql.org/wiki/Don't_Do_This)
- [SQL Naming Conventions](https://www.sqlstyle.guide/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

---

**Last Updated**: 2026-02-23  
**Version**: 1.0.0  
**Based on**: PostgreSQL 15+, SQLAlchemy 2.0+

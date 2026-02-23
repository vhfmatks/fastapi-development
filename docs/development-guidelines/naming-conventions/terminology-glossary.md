# Terminology Glossary & Database

Standardized terminology for consistent vocabulary across the entire project following Ubiquitous Language principles.

---

## Table of Contents

1. [Ubiquitous Language Principles](#ubiquitous-language-principles)
2. [Domain Terms](#domain-terms)
3. [Business Processes](#business-processes)
4. [Status/State Terms](#statusstate-terms)
5. [User Roles & Permissions](#user-roles--permissions)
6. [Technical Terms](#technical-terms)
7. [Action Verbs](#action-verbs)
8. [Measurement & Metrics](#measurement--metrics)
9. [Term Management Process](#term-management-process)
10. [Compound Word Standards](#compound-word-standards)

---

## Ubiquitous Language Principles

### What is Ubiquitous Language?

**Ubiquitous Language** is a shared vocabulary used consistently across:
- Code (classes, functions, variables)
- Database (tables, columns)
- API (endpoints, response models)
- Documentation (README, technical docs)
- Team communication (meetings, discussions)

### Core Principles

1. **Single Source of Truth**: Each term has ONE meaning across all contexts
2. **Business-First**: Terms reflect domain concepts, not technical implementation
3. **Developer-Agnostic**: Business stakeholders understand the same terms as developers
4. **Consistent Usage**: Same term always refers to same concept

### Anti-Patterns to Avoid

| ❌ Anti-Pattern | ✅ Correct Pattern | Why? |
|-----------------|------------------|-------|
| "user" sometimes = person, sometimes = account | "person" (human), "account" (system record) | Ambiguous |
| "client" and "customer" used interchangeably | Choose ONE and use it | Confusion |
| "login" sometimes = process, sometimes = endpoint | "login" (action), "auth endpoint" (API) | Mixed contexts |

---

## Domain Terms

### User & Account

| Term | Definition | Usage | Synonyms to Avoid |
|-------|------------|-------|------------------|
| **User** | A person with access to the system | `User`, `user_id` | `customer`, `client`, `member` |
| **Account** | System record of a user's profile and settings | `Account`, `account_id` | `user record`, `profile` |
| **Profile** | Public information about a user | `UserProfile`, `user_profile` | `bio`, `about` |
| **Credentials** | Login information (username/password) | `Credentials`, `user_credentials` | `login info`, `auth data` |

### Order & Payment

| Term | Definition | Usage | Synonyms to Avoid |
|-------|------------|-------|------------------|
| **Order** | A purchase transaction | `Order`, `order_id` | `purchase`, `transaction` (be specific) |
| **Order Item** | Individual product within an order | `OrderItem`, `order_item_id` | `line item`, `product` |
| **Cart** | Temporary collection before checkout | `ShoppingCart`, `cart_id` | `basket`, `bag` |
| **Payment** | Monetary transaction for order | `Payment`, `payment_id` | `transaction`, `charge` |
| **Refund** | Return of payment | `Refund`, `refund_id` | `return payment`, `reversal` |

### Product & Catalog

| Term | Definition | Usage | Synonyms to Avoid |
|-------|------------|-------|------------------|
| **Product** | Sellable item | `Product`, `product_id` | `item`, `good`, `merchandise` |
| **Variant** | Product variation (size, color) | `ProductVariant`, `variant_id` | `option`, `choice` |
| **Category** | Product grouping | `Category`, `category_id` | `group`, `section`, `type` |
| **Inventory** | Available product quantity | `Inventory`, `inventory_level` | `stock`, `quantity` (context matters) |

---

## Business Processes

### Authentication & Authorization

| Term | Definition | API Example | Code Example |
|-------|------------|--------------|--------------|
| **Register** | Create new user account | `POST /auth/register` | `register_user()` |
| **Login** | Authenticate user credentials | `POST /auth/login` | `login_user()` |
| **Logout** | End user session | `POST /auth/logout` | `logout_user()` |
| **Verify** | Confirm email or phone | `POST /auth/verify` | `verify_email()` |
| **Reset** | Initiate password reset | `POST /auth/reset-password` | `reset_password()` |
| **Recover** | Complete password reset | `POST /auth/recover-password` | `recover_password()` |
| **Refresh** | Get new access token | `POST /auth/refresh` | `refresh_token()` |

### Order Lifecycle

| Term | Definition | API Example | Code Example |
|-------|------------|--------------|--------------|
| **Create** | Initialize new order | `POST /orders/` | `create_order()` |
| **Cancel** | Terminate order before fulfillment | `POST /orders/{id}/cancel` | `cancel_order()` |
| **Process** | Prepare order for shipment | `POST /orders/{id}/process` | `process_order()` |
| **Ship** | Dispatch order to customer | `POST /orders/{id}/ship` | `ship_order()` |
| **Deliver** | Confirm order receipt | `POST /orders/{id}/deliver` | `deliver_order()` |
| **Return** | Customer returns items | `POST /orders/{id}/return` | `return_order()` |

---

## Status/State Terms

### User Status

| Status | Definition | Next Valid States |
|--------|------------|------------------|
| **pending** | User registration not verified | `active`, `rejected` |
| **active** | User can access system | `suspended`, `deleted` |
| **suspended** | User temporarily disabled | `active`, `deleted` |
| **deleted** | User marked for deletion | None (terminal) |

### Order Status

| Status | Definition | Next Valid States |
|--------|------------|------------------|
| **draft** | Order not yet submitted | `pending`, `cancelled` |
| **pending** | Order awaiting processing | `processing`, `cancelled` |
| **processing** | Order being prepared | `shipped`, `cancelled` |
| **shipped** | Order dispatched | `delivered`, `failed` |
| **delivered** | Order received by customer | `returned` |
| **cancelled** | Order terminated | None (terminal) |
| **failed** | Shipping failed | `shipped`, `cancelled` |

### Payment Status

| Status | Definition | Next Valid States |
|--------|------------|------------------|
| **pending** | Payment not yet processed | `processing`, `failed` |
| **processing** | Payment being validated | `completed`, `failed` |
| **completed** | Payment successful | `refunded` |
| **failed** | Payment declined | `pending`, `cancelled` |
| **refunded** | Payment returned to customer | None (terminal) |

---

## User Roles & Permissions

### Standard Roles

| Role | Level | Permissions |
|------|-------|--------------|
| **admin** | Highest | Full system access, manage users, manage settings |
| **moderator** | High | Moderate content, moderate users |
| **user** | Standard | Create orders, manage own profile |
| **guest** | Lowest | View public content only |

### Permission Format

Use `{resource}_{action}` format:

| Permission | Description |
|------------|-------------|
| `users_read` | View user profiles |
| `users_write` | Edit own profile |
| `users_admin` | Manage all users |
| `orders_read` | View orders |
| `orders_write` | Create orders |
| `orders_admin` | Manage all orders |
| `products_read` | View products |
| `products_write` | Manage products |

---

## Technical Terms

### API Response Structure

| Field | Type | Description | Example |
|--------|------|-------------|---------|
| **success** | boolean | Overall operation result | `true`, `false` |
| **data** | object/array | Primary response data | `{"id": 123}` |
| **error** | string/null | Error message if failed | `"User not found"` |
| **message** | string | Informational message | `"Order created successfully"` |
| **pagination** | object | Pagination metadata | `{"total": 100, "page": 1}` |

### Pagination Terms

| Term | Type | Description |
|------|------|-------------|
| **total** | integer | Total number of items |
| **page** | integer | Current page number (1-indexed) |
| **page_size** | integer | Items per page |
| **total_pages** | integer | Total number of pages |
| **has_next** | boolean | Has more pages after current |
| **has_prev** | boolean | Has pages before current |

---

## Action Verbs

### CRUD Standard

| HTTP Method | Verb | Object | Function Name |
|-------------|------|--------|---------------|
| GET | get | Collection | `get_users()` |
| GET | get | Single item | `get_user()` |
| POST | create | Resource | `create_user()` |
| PUT | replace | Resource | `replace_user()` |
| PATCH | update | Resource | `update_user()` |
| DELETE | delete | Resource | `delete_user()` |

### Business Actions

| Verb | Object | Meaning | Function Name |
|------|--------|---------|---------------|
| activate | user/account | Enable access | `activate_user()` |
| deactivate | user/account | Disable access | `deactivate_user()` |
| archive | resource | Mark as inactive | `archive_order()` |
| restore | resource | Unmark as inactive | `restore_order()` |
| expire | session/token | Mark as invalid | `expire_token()` |
| revoke | permission | Remove access | `revoke_permission()` |
| grant | permission | Add access | `grant_permission()` |

---

## Measurement & Metrics

### Time Metrics

| Metric | Unit | Description |
|--------|--------|-------------|
| **created_at** | timestamp | When entity was created |
| **updated_at** | timestamp | When entity was last modified |
| **deleted_at** | timestamp | When entity was soft deleted |
| **expires_at** | timestamp | When entity becomes invalid |
| **accessed_at** | timestamp | When entity was last accessed |
| **duration** | seconds/milliseconds | Time taken for operation |
| **latency** | milliseconds | Request processing time |

### Count Metrics

| Metric | Type | Description |
|--------|------|-------------|
| **count** | integer | Total number of items |
| **total_count** | integer | Sum of all counts |
| **filtered_count** | integer | Count after filters applied |
| **page_count** | integer | Count on current page |
| **daily_count** | integer | Count in 24-hour period |
| **monthly_count** | integer | Count in 30-day period |

### Financial Metrics

| Metric | Unit | Description |
|--------|--------|-------------|
| **subtotal** | decimal | Sum before tax/shipping |
| **tax_amount** | decimal | Tax calculation |
| **shipping_cost** | decimal | Shipping fee |
| **discount_amount** | decimal | Discount applied |
| **total** | decimal | Final amount |
| **currency** | string | Currency code (USD, EUR) |

---

## Term Management Process

### Adding New Terms

**When to add a term:**
1. New domain concept introduced
2. Existing term proves ambiguous
3. Stakeholders request clarification

**Process:**
```mermaid
graph LR
    A[Identify Need] --> B[Propose Term]
    B --> C[Team Review]
    C --> D{Consensus?}
    D -->|Yes| E[Add to Glossary]
    D -->|No| F[Revise]
    F --> B
    E --> G[Update Code/API]
    G --> H[Update Documentation]
```

**Documentation Template:**
```markdown
### [Term Name]

- **Definition**: [Clear, concise definition]
- **Context**: [Where this term applies]
- **Examples**: [Code examples showing usage]
- **Related Terms**: [Links to related glossary entries]
- **See Also**: [External references if applicable]
```

### Updating Terms

**When to update a term:**
1. Definition proves insufficient
2. Context expands
3. Ambiguity detected

**Versioning:**
- Keep changelog at bottom of glossary
- Format: `[YYYY-MM-DD] Updated [term]: [reason]`

### Deprecated Terms

**Deprecation Process:**
1. Mark as `@deprecated` in glossary
2. Add migration note (what to use instead)
3. Schedule cleanup date (typically 6 months)
4. Archive to separate `deprecated-terms.md`

**Example:**
```markdown
### @deprecated: Customer

**Definition**: Former term for [User]

**Replaced By**: [User](#user--account)

**Migration Date**: 2026-08-01

**Reason**: "Customer" implies commercial relationship, "User" is more general
```

---

## Compound Word Standards

### Always Compound (No Hyphen)

| Term | Code | Database | API |
|-------|-------|----------|-----|
| user account | `user_account` | `user_accounts` | `/user-accounts` |
| email address | `email_address` | `email_addresses` | `/email-addresses` |
| shopping cart | `shopping_cart` | `shopping_carts` | `/shopping-carts` |
| order item | `order_item` | `order_items` | `/order-items` |

### Always Separate with Hyphen

| Term | Code | Database | API |
|-------|-------|----------|-----|
| user profile | `user_profile` | `user_profiles` | `/user-profiles` |
| order status | `order_status` | `order_status` | `/order-statuses` |
| login attempt | `login_attempt` | `login_attempts` | `/login-attempts` |

### Context-Dependent Decisions

| Term | Context | Form | Example |
|-------|----------|-------|---------|
| **user_id** | Database/API | Underscore | `user_id` |
| **user ID** | Documentation | Space | "User ID" |
| **userId** | JavaScript | camelCase | `userId` |
| **user-id** | URL Path | Kebab-case | `/users/{user-id}` |

---

## Quick Reference Card

### Common Confusions

| ❌ Confusing | ✅ Clear | Context |
|--------------|-----------|----------|
| user/client/customer | **user** | Person accessing system |
| account/profile | **account** (system), **profile** (public) | System record vs. public info |
| order/purchase/transaction | **order** (standard) | Buying something |
| cancel/terminate/stop | **cancel** (order) | Ending order |
| delete/remove | **delete** (permanent), **remove** (from list) | Action type |

### Naming Decision Tree

```
What are we naming?
│
├─ Person using system → user
├─ Record in database → user_account or account
├─ Public information → profile
├─ Something to buy → product
├─ Something you created → order
├─ List of items → cart
├─ Money paid → payment
├─ Money returned → refund
├─ Permission → permission or role
├─ Error → exception (code) or error (user message)
└─ Status/State → status (business) or state (technical)
```

---

## Change Log

### 2026-02-23
- Initial terminology glossary created
- Defined ubiquitous language principles
- Standardized domain terms (user, order, product)
- Documented status/state transitions
- Added term management process

---

## References

- [Domain-Driven Design - Eric Evans](https://domainlanguage.com/ddd/)
- [Ubiquitous Language - Martin Fowler](https://martinfowler.com/bliki/UbiquitousLanguage.html)
- [REST API Naming Guide](https://restfulapi.net/resource-naming/)

---

**Last Updated**: 2026-02-23  
**Version**: 1.0.0  
**Maintained By**: Development Team

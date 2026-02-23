# 명명 규칙 및 용어 표준화 가이드

프로젝트 전반의 명명 규칙과 용어 표준화를 위한 포괄적인 가이드 문서입니다.

---

## 문서 구성

| 파일 | 설명 | 상태 |
|------|------|------|
| [**Python 명명 규칙**](./python-naming.md) | PEP 8 기반 Python 명명 규칙 (변수, 함수, 클래스 등) | ✅ 필수 |
| [**FastAPI 명명 규칙**](./fastapi-naming.md) | FastAPI/REST API 명명 패턴 (라우터, 엔드포인트, 의존성 등) | ✅ 필수 |
| [**Database 명명 규칙**](./database-naming.md) | 데이터베이스 객체 명명 (테이블, 컬럼, 인덱스 등) | ✅ 필수 |
| [**용어집 (Glossary)**](./terminology-glossary.md) | 프로젝트 용어 표준화 데이터베이스 | ✅ 필수 |
| [**합성어 관리**](./compound-words.md) | 합성어 처리 가이드 (snake_case vs camelCase 결정 매트릭스) | ✅ 필수 |
| [**코드 리뷰 체크리스트**](./code-review-checklist.md) | 명명 규칙 검증을 위한 포괄적 체크리스트 | ✅ 필수 |

---

## 빠른 참조 (Quick Reference)

### 명명 규칙 요약

| 대상 | 규칙 | 예시 | 잘못된 예시 |
|------|------|------|------------|
| **Python 변수/함수** | `snake_case` | `user_name`, `get_user_by_id()` | `userName`, `getUserById()` |
| **Python 클래스** | `PascalCase` | `UserService`, `UserRepository` | `userService`, `user_repository` |
| **Python 상수** | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT`, `API_BASE_URL` | `max_retry`, `apiUrl` |
| **Python 불리언** | `is_`, `has_`, `can_` | `is_active`, `has_permission` | `active`, `permission` |
| **URL 경로** | `kebab-case` (복수형) | `/users/`, `/order-items/` | `/Users/`, `/orderItems/` |
| **JSON 필드** | `snake_case` | `{"user_name": "john"}` | `{"userName": "john"}` |
| **테이블명** | `snake_case` (복수형) | `users`, `order_items` | `User`, `user_order` |
| **컬럼명** | `snake_case` | `created_at`, `user_id` | `createdAt`, `userId` |
| **인덱스명** | `idx_{table}_{column}` | `idx_users_email` | `email_index`, `idx1` |
| **FK 제약조건** | `fk_{table}_{col}_ref_{ref}` | `fk_orders_user_id_ref_users` | `fk_user_id` |

---

## 핵심 원칙 (Core Principles)

### 1. 의도 명확성 (Intent-Revealing Names)
- 이름을 보고 무엇을 하는지 알 수 있어야 함
- 주석이 필요하다면 이름이 나쁜 것
- **예시**:
  ```python
  # ✅ GOOD
  def get_user_by_id(user_id: int) -> User:
      """명확한 의도"""
      pass
  
  # ❌ BAD
  def get_data(id: int):  # 너무 일반적
      pass
  ```

### 2. 일관성 (Consistency)
- 같은 개념은 항상 같은 용어 사용
- 동의어(synonym) 혼용 금지
- **예시**:
  ```
  ✅ GOOD: "user"로 통일
  - user_account, user_id, get_user()
  
  ❌ BAD: 혼용
  - user_account, customer_id, get_client()
  ```

### 3. 문맥 적합성 (Context-Aware)
- 각 컨텍스트에 맞는 명명 규칙 사용
  - Python 코드: `snake_case`
  - URL 경로: `kebab-case`
  - JSON: `snake_case`
  - JavaScript: `camelCase`
  - 데이터베이스: `snake_case`

### 4. 압어 줄이기 (No Abbreviations)
- 널리 알려진 약어(ID, API, URL) 외에는 약어 금지
- 전체 단어 사용
- **예시**:
  ```python
  # ✅ GOOD
  user_name = "John"
  email_address = "user@example.com"
  
  # ❌ BAD
  usr_nm = "John"
  email = "user@example.com"  # 모호함
  ```

---

## Ubiquitous Language (보편 언어)

### 정의
팀 전체가 동일하게 사용하는 용어 집합

### 적용 범위
- **코드**: 클래스, 함수, 변수 이름
- **데이터베이스**: 테이블, 컬럼 이름
- **API**: 엔드포인트, 응답 모델
- **문서**: README, 기술 문서
- **팀 커뮤니케이션**: 회의, 토론

### 예시

| 도메인 개념 | 일관된 용어 | 혼용 금지 |
|------------|-------------|-----------|
| 시스템 사용자 | `user` | customer, client, member |
| 시스템 기록 | `account` | user record, profile |
| 공개 정보 | `profile` | bio, about |
| 구매 트랜잭션 | `order` | purchase, transaction |
| 결제 | `payment` | transaction, charge |
| 환불 | `refund` | return payment |
| 권한 | `permission` | right, access |
| 역할 | `role` | group, level |

---

## 합성어 결정 매트릭스 (Compound Word Decision Matrix)

### 결정 흐름도

```
용어가 단어로 널리 인정됩니까?
│
├─ 예 → 단일 단어 사용
│   예: email, website, database
│
└─ 아니오 → 2개 이상 단어가 연결됩니까?
    │
    ├─ 예 → 코드에서 snake_case, URL에서 kebab-case
    │   예: user_account, order_status, email_address
    │
    └─ 아니오 → 자연어에서 공백으로 분리
        예: "user account", "order status"
```

### 문맥별 규칙

| 컨텍스트 | 규칙 | 예시 |
|----------|-------|------|
| **Python 코드** | `snake_case` | `user_account`, `order_status` |
| **JavaScript/TypeScript** | `camelCase` | `userAccount`, `orderStatus` |
| **데이터베이스 (테이블)** | `snake_case` (복수) | `user_accounts`, `order_statuses` |
| **데이터베이스 (컬럼)** | `snake_case` | `user_account_id`, `order_status` |
| **URL 경로** | `kebab-case` | `/user-accounts`, `/order-statuses` |
| **JSON 필드** | `snake_case` | `{"user_account_id": 123}` |
| **환경변수** | `UPPER_SNAKE_CASE` | `USER_ACCOUNT_ID=123` |
| **문서** | 공백 분리 | "User Account", "Order Status" |

---

## 상태/상태 용어 (Status/State Terms)

### 사용자 상태

| 상태 | 정의 | 다음 유효 상태 |
|------|------|----------------|
| **pending** | 사용자 등록 미인증 | `active`, `rejected` |
| **active** | 사용자 시스템 접근 가능 | `suspended`, `deleted` |
| **suspended** | 사용자 일시 비활성 | `active`, `deleted` |
| **deleted** | 사용자 삭제 마크 | 없음 (최종) |

### 주문 상태

| 상태 | 정의 | 다음 유효 상태 |
|------|------|----------------|
| **draft** | 주문 미제출 | `pending`, `cancelled` |
| **pending** | 주문 대기 중 | `processing`, `cancelled` |
| **processing** | 주문 처리 중 | `shipped`, `cancelled` |
| **shipped** | 주문 배송 중 | `delivered`, `failed` |
| **delivered** | 주문 배송 완료 | `returned` |
| **cancelled** | 주문 취소됨 | 없음 (최종) |
| **failed** | 배송 실패 | `shipped`, `cancelled` |

---

## 자동화 도구 (Automated Tools)

### 린팅 & 포맷팅

```bash
# Ruff (권장) - 빠르고 현대적인 Python 린터
pip install ruff
ruff check app/ --select N  # 명명 규칙만 체크
ruff format app/  # 자동 포맷팅

# Flake8-naming - PEP 8 명명 체크
pip install flake8-naming
flake8 --select=N app/
```

### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    hooks:
      - id: ruff
        args: [--select=N]  # 명명 규칙만 체크
      - id: ruff-format  # 자동 포맷팅
```

---

## 용어 관리 프로세스 (Term Management Process)

### 새 용어 추가

1. 새 도메인 개념 도입
2. 기존 용어 모호성 확인
3. 이해관계자 검토
4. **[용어집]**에 추가
5. 코드/API 업데이트
6. 문서 업데이트

### 용어 업데이트

1. 정의 불충분 확인
2. 문맥 확장
3. 모호성 감지
4. 용어집 업데이트
5. 변경 로그 기록

---

## 적용 범위 (Scope of Application)

이 가이드는 다음에 적용됩니다:

- ✅ **Python 소스 코드** (`.py`)
- ✅ **SQL 스크립트 및 마이그레이션**
- ✅ **API 설계** (URL, 요청/응답 스키마)
- ✅ **데이터베이스 스키마 설계** (테이블, 컬럼, 인덱스)
- ✅ **설정 파일** (JSON, YAML, `.env`)
- ✅ **문서화** (README, API 문서)
- ✅ **팀 커뮤니케이션** (회의, 슬랙, 코드 리뷰)

---

## 코드 리뷰 프로세스

### 1단계: 자동화 도구 실행

```bash
# 린팅
ruff check app/ --select N

# 포맷팅
ruff format app/

# 타입 체킹
mypy app/
```

### 2단계: 수동 검증

- [ ] [Python 명명 규칙](./python-naming.md) 준수
- [ ] [FastAPI 명명 규칙](./fastapi-naming.md) 준수
- [ ] [Database 명명 규칙](./database-naming.md) 준수
- [ ] [용어집](./terminology-glossary.md) 용어 일치
- [ ] [합성어 가이드](./compound-words.md) 합성어 처리 일치

### 3단계: 일관성 검증

- [ ] Python ↔ Database 명명 일치
- [ ] Python ↔ API 명명 일치
- [ ] Database ↔ API 명명 일치
- [ ] 용어 일관성 (동의어 금지)
- [ ] 합성어 처리 일관성

---

## 빠른 시작 체크리스트 (Quick Start Checklist)

### 신규 개발 시

- [ ] [Python 명명 규칙](./python-naming.md) 숙지
- [ ] [FastAPI 명명 규칙](./fastapi-naming.md) 숙지
- [ ] [용어집](./terminology-glossary.md) 참조
- [ ] [합성어 가이드](./compound-words.md) 참조
- [ ] Ruff 린터 설치 (`pip install ruff`)

### 코드 작성 시

- [ ] 변수/함수: snake_case 사용
- [ ] 클래스: PascalCase 사용
- [ ] 상수: UPPER_SNAKE_CASE 사용
- [ ] 불리언: is_/has_/can_ 접두사 사용
- [ ] URL: kebab-case 사용
- [ ] JSON: snake_case 사용

### PR 제출 전

- [ ] `ruff check app/ --select N` 통과
- [ ] `ruff format app/` 적용
- [ ] 용어집 일치성 검증
- [ ] 합성어 처리 일치성 검증
- [ ] 문서 업데이트 여부 확인

---

## 관련 자료 (References)

### 공식 문서

- [PEP 8: Python Style Guide](https://peps.python.org/pep-0008/)
- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [OpenAPI Specification](https://swagger.io/specification/)
- [PostgreSQL Naming Conventions](https://wiki.postgresql.org/wiki/Don't_Do_This)

### 서적

- **Domain-Driven Design** - Eric Evans
- **Clean Architecture** - Robert C. Martin
- **Building Microservices** - Sam Newman

### 오픈소스 예제

- [fastapi-naming-conventions](https://github.com/tiangolo/fastapi)
- [sql-naming-conventions](https://www.sqlstyle.guide/)

---

## 버전 정보 (Version Information)

| 항목 | 값 |
|------|-----|
| **생성일** | 2026-02-23 |
| **버전** | 1.0.0 |
| **기반** | PEP 8, FastAPI 0.100+, PostgreSQL 15+, Python 3.11+ |
| **작성자** | Development Team |

---

## 기여 가이드 (Contributing Guidelines)

새로운 명명 규칙이나 용어 추가 시:

1. 해당 가이드 문서 업데이트
2. [용어집](./terminology-glossary.md)에 새 용어 추가 (필요 시)
3. 코드 예시 포함
4. 한국어로 작성하되, 기술 용어는 영어 병기
5. 본 README.md의 목차 업데이트
6. PR 전 [코드 리뷰 체크리스트](./code-review-checklist.md) 사용

---

## FAQ (자주 묻는 질문)

### Q1: user vs customer vs client 중 무엇을 사용해야 하나요?
**A**: 시스템 사용자는 항상 `user`를 사용합니다. 상업적 관계(고객)을 표현해야 한다면 별도로 정의하고 용어집에 추가하세요.

### Q2: snake_case vs camelCase 중 무엇을 선택해야 하나요?
**A**: 컨텍스트에 따라 다릅니다.
- Python/Database/JSON → `snake_case`
- JavaScript/TypeScript → `camelCase`
- URL → `kebab-case`

### Q3: 합성어(user_account)를 한 단어로 써도 되나요?
**A**: 일반적으로 아닙니다. email, website 같이 널리 인정된 단어만 단일 단어로 사용합니다. 자세한 내용은 [합성어 가이드](./compound-words.md)를 참조하세요.

### Q4: 약어를 사용해도 되나요?
**A**: 널리 알려진 약어(ID, API, URL, JSON, JWT 등)만 사용합니다. usr, pwd, msg 같은 약어는 피하세요.

---

## 용어 색인 (Terminology Index)

### A - C
- account (계정)
- admin (관리자)
- API (Application Programming Interface)
- authentication (인증)
- authorization (인가)

### D - F
- database (데이터베이스)
- dashboard (대시보드)
- email (이메일)
- foreign key (외래 키)

### I - O
- index (인덱스)
- item (항목)
- JWT (JSON Web Token)
- login (로그인)
- logout (로그아웃)
- order (주문)

### P - Z
- password (비밀번호)
- permission (권한)
- product (제품)
- profile (프로필)
- role (역할)
- schema (스키마)
- user (사용자)

---

**Last Updated**: 2026-02-23  
**Version**: 1.0.0  
**Maintained By**: Development Team

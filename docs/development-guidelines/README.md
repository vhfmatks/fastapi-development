# FastAPI Backend Software Development Methodology

> 일관된 품질의 코드를 작성하기 위한 종합 개발 방법론 가이드

## 개요

본 가이드는 FastAPI 기반 백엔드 프로젝트에서 **누가, 언제, 어디서 개발해도 동일한 품질의 코드**를 작성할 수 있도록 하는 포괄적인 소프트웨어 개발 방법론을 제공합니다.

---

## 📚 문서 구조

### 1. 아키텍처 및 설계 원칙

| 문서 | 설명 | 상태 |
|------|------|------|
| [**SOLID 원칙**](./architecture/solid-principles.md) | Python/FastAPI에 적용한 SOLID 원칙과 코드 예시 | ✅ 필수 |
| [**클린 아키텍처**](./architecture/clean-architecture.md) | FastAPI 클린 아키텍처 구현 가이드 | ✅ 필수 |
| [**계층형 아키텍처**](./architecture/layered-architecture.md) | Presentation-Business-Data 레이어 분리 | ✅ 필수 |
| [**헥사고날 아키텍처**](./architecture/hexagonal-architecture.md) | Ports and Adapters 패턴 | 📖 심화 |

### 2. 개발 방법론

| 문서 | 설명 | 상태 |
|------|------|------|
| [**TDD (Test-Driven Development)**](./tdd/README.md) | Red-Green-Refactor 사이클, pytest 패턴 | ✅ 필수 |
| [**DDD (Domain-Driven Design)**](./ddd/README.md) | Bounded Context, 전술 패턴, 리포지토리 | ✅ 필수 |
| [**Code Quality Principles**](./code-quality-principles.md) | Reusability, Readability, Extensibility | ✅ 필수 |

### 3. FastAPI 패턴

| 문서 | 설명 | 상태 |
|------|------|------|
| [**프로젝트 구조**](./fastapi-patterns/02-project-structure.md) | 대규모 애플리케이션 폴더 구조 | ✅ 필수 |
| [**의존성 주입**](./fastapi-patterns/03-dependency-injection.md) | Depends() 패턴, 서비스 계층 | ✅ 필수 |
| [**에러 핸들링**](./fastapi-patterns/05-error-handling.md) | 예외 처리, 커스텀 예외 | ✅ 필수 |
| [**미들웨어**](./fastapi-patterns/04-middleware.md) | 요청/응답 처리, 로깅 | ✅ 필수 |
| [**보안**](./fastapi-patterns/10-security.md) | JWT, OAuth2, CORS | ✅ 필수 |

### 4. 품질 강제화

| 문서 | 설명 | 상태 |
|------|------|------|
| [**코드 품질 도구**](./quality-enforcement/tools.md) | Ruff, mypy, Black, pre-commit | ✅ 필수 |
| [**CI/CD 품질 게이트**](./quality-enforcement/ci-cd-gates.md) | GitHub Actions, 자동화된 품질 검사 | ✅ 필수 |
| [**아키텍처 테스트**](./quality-enforcement/architecture-tests.md) | 계층 의존성 검증, 피트니스 함수 | 📖 심화 |

### 5. 명명 및 용어

| 문서 | 설명 | 상태 |
|------|------|------|
| [**명명 규칙**](./naming-conventions/README.md) | PEP 8, snake_case/camelCase 가이드 | ✅ 필수 |
| [**용어집**](./naming-conventions/terminology-glossary.md) | 도메인 용어 표준화 | ✅ 필수 |
| [**합성어 관리**](./naming-conventions/compound-words.md) | 단어 조합 규칙 | ✅ 필수 |

---

## 🎯 핵심 원칙

### 1. Reusability (재사용성)
- 제네릭 리포지토리/서비스 패턴
- 믹스인과 컴포지션
- 데코레이터 패턴
- 설정 기반 동작

### 2. Readability (가독성)
- 자가 문서화 코드
- 타입 힌트 활용
- 일관된 명명 규칙
- 명확한 에러 메시지

### 3. Extensibility (확장성)
- 전략 패턴
- 팩토리 패턴
- 플러그인 아키텍처
- OCP 준수

---

## 📋 필수 도구 체인

### 린팅 & 포맷팅
```toml
# pyproject.toml
[tool.ruff]
select = ["E", "F", "W", "I", "N", "UP", "B", "C4", "SIM"]
line-length = 88
target-version = "py311"

[tool.black]
line-length = 88
target-version = ["py311"]

[tool.isort]
profile = "black"
```

### 타입 체킹
```toml
[tool.mypy]
python_version = "3.11"
strict = true
warn_return_any = true
warn_unused_ignores = true
```

### 테스트
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
addopts = "--cov=app --cov-fail-under=80"
```

### Pre-commit Hooks
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    hooks:
      - id: ruff
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    hooks:
      - id: mypy
```

---

## 🚀 빠른 시작 체크리스트

### 신규 프로젝트 설정

- [ ] 프로젝트 구조 생성 (FastAPI 표준)
- [ ] pyproject.toml 설정 (Ruff, mypy, pytest)
- [ ] pre-commit hooks 설치
- [ ] CI/CD 파이프라인 구성
- [ ] 용어집 (terminology-glossary.md) 생성
- [ ] 테스트 커버리지 게이트 설정 (80%+)

### 코드 작성 시

- [ ] TDD 사이클 준수 (Red → Green → Refactor)
- [ ] SOLID 원칙 검증
- [ ] 명명 규칙 준수
- [ ] 타입 힌트 작성
- [ ] 단위 테스트 작성
- [ ] 통합 테스트 작성

### PR 제출 전

- [ ] `ruff check .` 통과
- [ ] `mypy .` 통과
- [ ] `pytest --cov` 80%+ 달성
- [ ] 아키텍처 의존성 규칙 준수
- [ ] 코드 리뷰 체크리스트 완료

---

## 🏗️ 프로젝트 구조 템플릿

```
app/
├── domain/                    # 도메인 레이어 (DDD)
│   ├── shared/
│   │   ├── base.py
│   │   ├── value_objects.py
│   │   └── events.py
│   └── contexts/
│       ├── user/
│       │   ├── entities.py
│       │   ├── value_objects.py
│       │   ├── repositories.py    # 인터페이스
│       │   └── services.py
│       └── order/
│
├── application/              # 애플리케이션 레이어
│   ├── commands/
│   ├── queries/
│   └── handlers/
│
├── infrastructure/           # 인프라 레이어
│   ├── persistence/
│   │   ├── models/          # SQLAlchemy 모델
│   │   └── repositories/    # 리포지토리 구현
│   ├── external/
│   └── messaging/
│
├── presentation/             # 프레젠테이션 레이어
│   ├── api/
│   │   ├── v1/
│   │   │   ├── routers/
│   │   │   ├── dependencies.py
│   │   │   └── schemas.py
│   │   └── middleware/
│   └── websockets/
│
├── core/                     # 공통 유틸리티
│   ├── config.py
│   ├── security.py
│   └── exceptions.py
│
└── main.py                   # 진입점
```

---

## 📖 학습 경로

### 초급 (필수)
1. [프로젝트 구조](./fastapi-patterns/02-project-structure.md) 이해
2. [의존성 주입](./fastapi-patterns/03-dependency-injection.md) 패턴 학습
3. [TDD 기본](./tdd/00-quick-reference.md) 실습
4. [명명 규칙](./naming-conventions/README.md) 숙지

### 중급 (권장)
1. [SOLID 원칙](./architecture/solid-principles.md) 적용
2. [DDD 전술 패턴](./ddd/02-tactical-patterns.md) 구현
3. [에러 핸들링](./fastapi-patterns/05-error-handling.md) 패턴
4. [코드 품질 도구](./quality-enforcement/tools.md) 설정

### 고급 (심화)
1. [클린 아키텍처](./architecture/clean-architecture.md) 마이그레이션
2. [CQRS 패턴](./ddd/09-cqrs-pattern.md) 구현
3. [아키텍처 테스트](./quality-enforcement/architecture-tests.md) 작성
4. [헥사고날 아키텍처](./architecture/hexagonal-architecture.md) 적용

---

## 🔗 관련 자료

### 공식 문서
- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [Python PEP 8](https://peps.python.org/pep-0008/)
- [pytest 문서](https://docs.pytest.org/)

### 서적
- **Domain-Driven Design** - Eric Evans
- **Clean Architecture** - Robert C. Martin
- **Test-Driven Development** - Kent Beck

### 오픈소스 예제
- [fastapi-clean-example](https://github.com/ivan-borovets/fastapi-clean-example)
- [fastapi-todo-ddd](https://github.com/AdamHavlicek/fastapi-todo-ddd)
- [FastAPI-boilerplate](https://github.com/benavlabs/fastapi-boilerplate)

---

## 📝 버전 정보

| 항목 | 값 |
|------|-----|
| 생성일 | 2026-02-23 |
| 버전 | 1.0.0 |
| 기반 | FastAPI 0.100+, Python 3.11+ |
| 작성자 | Development Team |

---

## 🤝 기여 가이드

새로운 가이드라인 추가 시:
1. 해당 도메인 폴더에 마크다운 파일 생성
2. 본 README.md의 목차에 링크 추가
3. 코드 예시는 실제 실행 가능한 코드로 작성
4. 한국어로 작성하되, 기술 용어는 영어 병기

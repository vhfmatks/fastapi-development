# TDD Quick Reference Guide

## TL;DR - 핵심 요약

### TDD 3단계 (Red-Green-Refactor)

```
1. RED: 실패하는 테스트 작성
2. GREEN: 테스트 통과를 위한 최소 코드 작성
3. REFACTOR: 코드 개선 (테스트는 계속 통과해야 함)
```

### 필수 패키지

```bash
pip install pytest pytest-asyncio pytest-cov pytest-mock httpx factory-boy faker
```

### pytest 설정 (pyproject.toml)

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
asyncio_mode = "auto"
addopts = "-v --tb=short --strict-markers"
markers = [
    "unit: Unit tests",
    "integration: Integration tests",
    "e2e: End-to-end tests",
    "slow: Slow running tests"
]
```

### FastAPI TestClient 기본 패턴

```python
from fastapi.testclient import TestClient
from myapp.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
```

### 테스트 커버리지 실행

```bash
pytest --cov=app --cov-report=html --cov-report=term
```

### 테스트 파일 구조

```
project/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── routers/
│   ├── services/
│   └── models/
└── tests/
    ├── __init__.py
    ├── conftest.py          # 공유 fixtures
    ├── unit/
    │   ├── test_services.py
    │   └── test_models.py
    ├── integration/
    │   └── test_api.py
    └── e2e/
        └── test_user_flow.py
```

## 문서 목차

1. [TDD 사이클 심층 이해](./01-tdd-cycle.md)
2. [pytest 고급 기능](./02-pytest-advanced.md)
3. [FastAPI 테스팅 도구](./03-fastapi-testing.md)
4. [단위 테스트 패턴](./04-unit-tests.md)
5. [통합 테스트 패턴](./05-integration-tests.md)
6. [E2E 테스트 패턴](./06-e2e-tests.md)
7. [Mock과 Fixture 활용](./07-mocks-fixtures.md)
8. [테스트 커버리지](./08-test-coverage.md)
9. [테스트 데이터 관리](./09-test-data.md)
10. [TDD와 DDD 통합](./10-tdd-ddd.md)

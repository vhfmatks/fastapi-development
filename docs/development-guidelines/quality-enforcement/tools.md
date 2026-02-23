# 코드 품질 강제화 도구 가이드

> 누가, 언제, 어디서 개발해도 동일한 품질의 코드를 작성할 수 있도록 하는 자동화 도구 체인

## 목차

1. [개요](#개요)
2. [린팅 도구](#1-린팅-도구)
3. [포맷팅 도구](#2-포맷팅-도구)
4. [타입 체킹](#3-타입-체킹)
5. [Pre-commit Hooks](#4-pre-commit-hooks)
6. [CI/CD 품질 게이트](#5-cicd-품질-게이트)
7. [보안 스캐닝](#6-보안-스캐닝)
8. [복잡도 분석](#7-복잡도-분석)
9. [완전한 설정 예시](#8-완전한-설정-예시)

---

## 개요

### 품질 강제화 계층 구조

```
┌─────────────────────────────────────────────────────────────┐
│                      CI/CD Pipeline                          │
│  (자동화된 품질 게이트, 배포 차단)                             │
├─────────────────────────────────────────────────────────────┤
│                    Pre-commit Hooks                          │
│  (커밋 전 자동 검사)                                         │
├─────────────────────────────────────────────────────────────┤
│                      IDE/Editor                              │
│  (실시간 린팅, 포맷팅)                                       │
├─────────────────────────────────────────────────────────────┤
│                    Code Review                               │
│  (사람에 의한 검토)                                          │
└─────────────────────────────────────────────────────────────┘
```

### 도구 체인 개요

| 카테고리 | 도구 | 목적 |
|----------|------|------|
| 린팅 | Ruff, Pylint | 코드 품질, 스타일 검사 |
| 포맷팅 | Black, isort | 코드 포맷 표준화 |
| 타입 체킹 | mypy, pyright | 정적 타입 검사 |
| 보안 | Bandit, Safety | 보안 취약점 탐지 |
| 복잡도 | radon, mccabe | 코드 복잡도 분석 |
| 테스트 커버리지 | pytest-cov | 테스트 커버리지 측정 |

---

## 1. 린팅 도구

### Ruff (권장)

Ruff는 Rust로 작성된 초고속 Python 린터로, Flake8, isort, pydocstyle 등을 대체합니다.

```toml
# pyproject.toml
[tool.ruff]
# 대상 Python 버전
target-version = "py311"

# 한 줄 최대 길이
line-length = 88

# 검사할 디렉토리
src = ["app", "tests"]

# 제외할 파일/디렉토리
exclude = [
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "__pycache__",
    "migrations",
    "*.egg-info",
]

# 활성화할 규칙
[tool.ruff.lint]
select = [
    # 기본 규칙
    "E",      # pycodestyle errors
    "W",      # pycodestyle warnings
    "F",      # pyflakes
    "I",      # isort
    "N",      # pep8-naming
    "UP",     # pyupgrade
    
    # 코드 품질
    "B",      # flake8-bugbear (버그 패턴)
    "C4",     # flake8-comprehensions
    "SIM",    # flake8-simplify
    "TCH",    # flake8-type-checking
    "PTH",    # flake8-use-pathlib
    "ERA",    # eradicate (주석 처리된 코드 제거)
    "TRY",    # tryceratops (예외 처리)
    "RUF",    # Ruff 자체 규칙
    
    # 보안
    "S",      # flake8-bandit (보안)
    "YTT",    # flake8-2020
    
    # 성능
    "PERF",   # Perflint
    
    # 문서화
    "D",      # pydocstyle
]

# 비활성화할 규칙
ignore = [
    "D100",   # missing docstring in public module
    "D104",   # missing docstring in public package
    "D107",   # missing docstring in __init__
    "S101",   # use of assert detected (테스트에서 필요)
    "B008",   # do not perform function calls in argument defaults
    "TRY003", # long exception messages
]

# 규칙별 설정
[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101", "D", "PLR2004"]  # 테스트 파일에서는 assert 허용
"__init__.py" = ["F401"]  # 미사용 import 허용

[tool.ruff.lint.isort]
known-first-party = ["app"]
force-single-line = false
lines-after-imports = 2

[tool.ruff.lint.pydocstyle]
convention = "google"  # 또는 "numpy", "pep257"

[tool.ruff.lint.pep8-naming]
# Pydantic Validator 허용
classmethod-decorators = ["classmethod", "pydantic.validator"]
```

### 실행 명령어

```bash
# 검사만 수행
ruff check .

# 자동 수정
ruff check . --fix

# 특정 규칙만 검사
ruff check . --select E,F

# 규칙 설명 보기
ruff rule E501
```

### Pylint (선택적 사용)

```toml
# pyproject.toml
[tool.pylint.main]
ignore = ["migrations", "tests"]
jobs = 0  # 자동으로 CPU 코어 수만큼 병렬 처리

[tool.pylint.messages_control]
disable = [
    "C0114",  # missing-module-docstring
    "C0115",  # missing-class-docstring
    "C0116",  # missing-function-docstring
    "R0903",  # too-few-public-methods
    "W0212",  # protected-access
]

[tool.pylint.format]
max-line-length = 88

[tool.pylint.basic]
good-names = ["i", "j", "k", "ex", "id", "_", "db"]
```

---

## 2. 포맷팅 도구

### Black (필수)

```toml
# pyproject.toml
[tool.black]
line-length = 88
target-version = ["py311"]
include = '\.pyi?$'
exclude = '''
/(
    \.git
    | \.mypy_cache
    | \.pytest_cache
    | \.ruff_cache
    | \.venv
    | venv
    | __pycache__
    | migrations
)/
'''
```

### isort (import 정렬)

```toml
# pyproject.toml
[tool.isort]
profile = "black"
line_length = 88
multi_line_output = 3
include_trailing_comma = true
force_grid_wrap = 0
use_parentheses = true
ensure_newline_before_comments = true
skip_gitignore = true
skip = [".venv", "venv", "migrations"]
known_first_party = ["app"]
sections = ["FUTURE", "STDLIB", "THIRDPARTY", "FIRSTPARTY", "LOCALFOLDER"]
```

### 실행 명령어

```bash
# Black 실행
black .
black . --check  # 검사만
black . --diff   # 변경사항 표시

# isort 실행
isort .
isort . --check-only  # 검사만
isort . --diff        # 변경사항 표시
```

---

## 3. 타입 체킹

### mypy (권장)

```toml
# pyproject.toml
[tool.mypy]
python_version = "3.11"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
disallow_untyped_decorators = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
follow_imports = "silent"
ignore_missing_imports = true

# 엄격 모드 (권장)
strict = true
strict_optional = true

# 플러그인
plugins = [
    "pydantic.mypy",
    "sqlalchemy.ext.mypy.plugin",
]

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false
```

### pyright (대안)

```json
// pyrightconfig.json
{
    "include": ["app"],
    "exclude": ["**/node_modules", "**/__pycache__", "migrations"],
    "ignore": [],
    "defineConstant": {},
    "stubPath": "",
    "venvPath": ".",
    "venv": ".venv",
    "extraPaths": [],
    "pythonVersion": "3.11",
    "pythonPlatform": "Linux",
    "executionEnvironments": [],
    "typeCheckingMode": "strict",
    "reportMissingImports": true,
    "reportMissingTypeStubs": false,
    "reportUnusedImport": "warning",
    "reportUnusedClass": "warning",
    "reportUnusedFunction": "warning",
    "reportUnusedVariable": "warning",
    "reportDuplicateImport": "warning"
}
```

### 실행 명령어

```bash
# mypy 실행
mypy app/
mypy app/ --strict
mypy app/ --ignore-missing-imports

# pyright 실행
pyright
pyright --verifytypes app
```

---

## 4. Pre-commit Hooks

### .pre-commit-config.yaml

```yaml
# .pre-commit-config.yaml
default_stages: [pre-commit]
default_language_version:
  python: python3.11

repos:
  # 일반적인 검사
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
        args: [--unsafe]
      - id: check-toml
      - id: check-json
      - id: check-added-large-files
        args: ['--maxkb=500']
      - id: check-merge-conflict
      - id: check-case-conflict
      - id: detect-private-key
      - id: debug-statements

  # Ruff (린팅 + 포맷팅)
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.9
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format

  # mypy 타입 체킹
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.8.0
    hooks:
      - id: mypy
        args: [--config-file=pyproject.toml]
        additional_dependencies:
          - pydantic>=2.0
          - sqlalchemy>=2.0
          - fastapi>=0.100
        pass_filenames: false
        entry: mypy app tests

  # 보안 검사
  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.6
    hooks:
      - id: bandit
        args: ["-c", "pyproject.toml"]
        additional_dependencies: ["bandit[toml]"]

  # 의존성 보안 검사
  - repo: https://github.com/Lucas-C/pre-commit-hooks-safety
    rev: v1.3.3
    hooks:
      - id: python-safety-dependencies-check
        files: pyproject.toml

  # 비밀번호 검사
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.4.0
    hooks:
      - id: detect-secrets
        args: ['--baseline', '.secrets.baseline']
        exclude: package.lock.json

# CI에서도 실행
ci:
  autofix_commit_msg: |
    [pre-commit.ci] auto fixes from pre-commit.com hooks
    for more information, see https://pre-commit.ci
  autofix_prs: true
  autoupdate_branch: ''
  autoupdate_commit_msg: '[pre-commit.ci] pre-commit autoupdate'
  autoupdate_schedule: weekly
  skip: []
  submodules: false
```

### 설치 및 실행

```bash
# 설치
pip install pre-commit
pre-commit install

# 전체 파일 검사
pre-commit run --all-files

# 특정 파일만 검사
pre-commit run --files app/main.py

# 수동 업데이트
pre-commit autoupdate
```

---

## 5. CI/CD 품질 게이트

### GitHub Actions

```yaml
# .github/workflows/quality.yml
name: Code Quality

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  lint:
    name: Linting
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"
      
      - name: Install dependencies
        run: |
          pip install -U pip
          pip install ruff black isort mypy
      
      - name: Run Ruff
        run: ruff check . --output-format=github
      
      - name: Run Black
        run: black . --check
      
      - name: Run isort
        run: isort . --check-only

  type-check:
    name: Type Checking
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"
      
      - name: Install dependencies
        run: |
          pip install -U pip
          pip install mypy pydantic sqlalchemy fastapi
          pip install -r requirements.txt
      
      - name: Run mypy
        run: mypy app --strict

  test:
    name: Tests & Coverage
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"
      
      - name: Install dependencies
        run: |
          pip install -U pip
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-asyncio
      
      - name: Run tests with coverage
        run: |
          pytest tests/ \
            --cov=app \
            --cov-report=xml \
            --cov-report=term-missing \
            --cov-fail-under=80
      
      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage.xml
          fail_ci_if_error: true

  security:
    name: Security Scan
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      
      - name: Install dependencies
        run: pip install bandit safety
      
      - name: Run Bandit
        run: bandit -r app -c pyproject.toml
      
      - name: Run Safety
        run: safety check --full-report

  complexity:
    name: Code Complexity
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      
      - name: Install radon
        run: pip install radon
      
      - name: Check cyclomatic complexity
        run: |
          radon cc app -a -nc --total-average
          # 복잡도가 10 이상인 함수/메서드가 없어야 함
          if [ $(radon cc app -nc -s | grep -c "F \|M ") -gt 0 ]; then
            echo "Found functions with high complexity!"
            exit 1
          fi
```

### 품질 게이트 기준

```yaml
# 품질 게이트 설정
quality_gates:
  coverage:
    minimum: 80
    target: 90
  
  complexity:
    max_cyclomatic: 10
    max_cognitive: 15
    max_maintainability_index: 65
  
  security:
    max_high_vulnerabilities: 0
    max_medium_vulnerabilities: 0
  
  duplication:
    max_duplicate_lines: 3
  
  linting:
    max_issues: 0
```

---

## 6. 보안 스캐닝

### Bandit

```toml
# pyproject.toml
[tool.bandit]
exclude_dirs = ["tests", "migrations"]
skips = ["B101"]  # assert 사용 허용 (테스트용)
```

```bash
# 실행
bandit -r app
bandit -r app -f json -o security-report.json
```

### Safety

```bash
# 의존성 취약점 검사
pip install safety
safety check
safety check --full-report
safety check -r requirements.txt
```

### Trivy (컨테이너 보안)

```yaml
# .github/workflows/security.yml
- name: Run Trivy vulnerability scanner
  uses: aquasecurity/trivy-action@master
  with:
    image-ref: 'myapp:latest'
    format: 'sarif'
    output: 'trivy-results.sarif'
    severity: 'CRITICAL,HIGH'
```

---

## 7. 복잡도 분석

### Radon

```bash
# 설치
pip install radon

# 순환 복잡도 분석
radon cc app -a

# 인지 복잡도 분석
radon cc app -s

# 유지보수성 지수
radon mi app -s

# 원시 메트릭
radon raw app -s
```

### 복잡도 기준

| 지표 | 허용 범위 | 경고 | 실패 |
|------|-----------|------|------|
| 순환 복잡도 | 1-5 | 6-10 | >10 |
| 인지 복잡도 | 1-10 | 11-15 | >15 |
| 유지보수성 지수 | 65-100 | 50-65 | <50 |
| 함수 길이 | <50줄 | 50-100줄 | >100줄 |
| 클래스 크기 | <300줄 | 300-500줄 | >500줄 |

### Xenon (CI용)

```bash
# 설치
pip install xenon

# CI에서 복잡도 검사
xenon --max-absolute B --max-modules B --max-average A app
```

---

## 8. 완전한 설정 예시

### pyproject.toml (통합)

```toml
[project]
name = "fastapi-backend"
version = "1.0.0"
requires-python = ">=3.11"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

# ============== RUFF ==============
[tool.ruff]
target-version = "py311"
line-length = 88
src = ["app"]

[tool.ruff.lint]
select = [
    "E", "W", "F", "I", "N", "UP", 
    "B", "C4", "SIM", "TCH", "PTH", 
    "ERA", "TRY", "RUF", "S", "PERF"
]
ignore = ["D100", "D104", "D107", "S101", "B008", "TRY003"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101", "D"]
"__init__.py" = ["F401"]

[tool.ruff.lint.isort]
known-first-party = ["app"]

# ============== BLACK ==============
[tool.black]
line-length = 88
target-version = ["py311"]

# ============== ISORT ==============
[tool.isort]
profile = "black"
line_length = 88
known_first_party = ["app"]

# ============== MYPY ==============
[tool.mypy]
python_version = "3.11"
strict = true
ignore_missing_imports = true
plugins = ["pydantic.mypy", "sqlalchemy.ext.mypy.plugin"]

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false

# ============== PYTEST ==============
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_functions = ["test_*"]
asyncio_mode = "auto"
addopts = [
    "-v",
    "--tb=short",
    "--strict-markers",
    "--cov=app",
    "--cov-fail-under=80",
    "--cov-report=term-missing",
    "--cov-report=html",
]
markers = [
    "unit: Unit tests",
    "integration: Integration tests",
    "e2e: End-to-end tests",
    "slow: Slow tests",
]

# ============== COVERAGE ==============
[tool.coverage.run]
source = ["app"]
omit = ["*/tests/*", "*/migrations/*"]
branch = true

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise NotImplementedError",
    "if __name__ == .__main__.:",
    "if TYPE_CHECKING:",
    "@abstractmethod",
]
fail_under = 80
show_missing = true

# ============== BANDIT ==============
[tool.bandit]
exclude_dirs = ["tests", "migrations"]
skips = ["B101"]
```

### Makefile

```makefile
# Makefile
.PHONY: install lint format test coverage security clean

install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	pre-commit install

lint:
	ruff check .
	mypy app --strict

format:
	ruff check . --fix
	ruff format .
	isort .

test:
	pytest tests/ -v

coverage:
	pytest tests/ \
		--cov=app \
		--cov-report=html \
		--cov-report=term-missing \
		--cov-fail-under=80

security:
	bandit -r app -c pyproject.toml
	safety check --full-report

complexity:
	radon cc app -a -nc
	radon mi app -s

pre-commit:
	pre-commit run --all-files

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	rm -rf htmlcov .coverage coverage.xml

# CI용
ci: lint test coverage security
```

### requirements-dev.txt

```txt
# requirements-dev.txt
# 린팅
ruff>=0.1.9
pylint>=3.0.0

# 포맷팅
black>=24.1.0
isort>=5.13.0

# 타입 체킹
mypy>=1.8.0
pyright>=1.1.350

# 테스트
pytest>=7.4.0
pytest-asyncio>=0.23.0
pytest-cov>=4.1.0
pytest-mock>=3.12.0
factory-boy>=3.3.0
faker>=22.0.0
httpx>=0.26.0

# 보안
bandit>=1.7.6
safety>=3.0.0
detect-secrets>=1.4.0

# 복잡도
radon>=6.0.0
xenon>=0.9.0

# Pre-commit
pre-commit>=3.6.0

# 문서화
mkdocs>=1.5.0
mkdocs-material>=9.5.0
```

---

## 요약 체크리스트

### 프로젝트 설정 시

- [ ] pyproject.toml에 모든 도구 설정
- [ ] pre-commit hooks 설치 및 설정
- [ ] CI/CD 파이프라인에 품질 게이트 추가
- [ ] Makefile에 품질 명령어 추가
- [ ] requirements-dev.txt에 개발 의존성 추가

### 커밋 전

- [ ] `make lint` 통과
- [ ] `make test` 통과
- [ ] `make coverage` 80%+ 달성
- [ ] `make security` 취약점 0개

### PR 제출 전

- [ ] 모든 CI 체크 통과
- [ ] 코드 리뷰 요청
- [ ] 문서 업데이트 (필요시)

---

## 버전 정보

| 항목 | 값 |
|------|-----|
| 생성일 | 2026-02-23 |
| 버전 | 1.0.0 |
| 기반 | Python 3.11+, Ruff, mypy, pytest |

# Code Quality Enforcement Toolchain for Python/FastAPI Projects

A comprehensive guide to enforcing code quality standards automatically, ensuring consistent quality regardless of developer.

## Table of Contents

1. [Linting Tools](#1-linting-tools)
2. [Formatting Tools](#2-formatting-tools)
3. [Type Checking](#3-type-checking)
4. [Pre-commit Hooks](#4-pre-commit-hooks-setup)
5. [CI/CD Quality Gates](#5-cicd-quality-gates)
6. [Code Complexity Metrics](#6-code-complexity-metrics)
7. [Architecture Fitness Functions](#7-architecture-fitness-functions)
8. [Dependency Analysis](#8-dependency-analysis)
9. [Security Scanning](#9-security-scanning)
10. [Documentation Generation](#10-documentation-generation)
11. [EditorConfig & IDE Settings](#11-editorconfig--ide-settings)
12. [Standardized Commands](#12-standardized-commands)

---

## 1. Linting Tools

### Ruff (Recommended - Fast & Comprehensive)

**Why Ruff:** Ruff is a blazing-fast Python linter, formatter, and code analyzer designed to replace Flake8, Black, isort, and more. It's written in Rust and runs 10-100x faster than Python-based tools.

#### Configuration (pyproject.toml)

```toml
[tool.ruff]
# Same line length as Black
line-length = 88
# Target Python version
target-version = "py311"
# Exclude common directories
exclude = [
    ".bzr",
    ".direnv",
    ".eggs",
    ".git",
    ".git-rewrite",
    ".hg",
    ".ipynb_checkpoints",
    ".mypy_cache",
    ".nox",
    ".pants.d",
    ".pyenv",
    ".pytest_cache",
    ".ruff_cache",
    ".svn",
    ".tox",
    ".venv",
    ".vscode",
    "__pycache__",
    "_build",
    "buck-out",
    "build",
    "dist",
    "node_modules",
    "venv",
]

[tool.ruff.lint]
# Select rule categories
select = [
    "E",   # pycodestyle errors
    "W",   # pycodestyle warnings
    "F",   # Pyflakes
    "I",   # isort
    "B",   # flake8-bugbear
    "C4",  # flake8-comprehensions
    "UP",  # pyupgrade
    "ARG",  # flake8-unused-arguments
    "SIM",  # flake8-simplify
    "TCH",  # flake8-type-checking
    "PTH",  # Use pathlib
    "RET",  # flake8-return
    "RUF",  # Ruff-specific rules
]

# Ignore specific rules (e.g., E501 handled by Black)
ignore = [
    "E501",  # Line too long (handled by Black)
]

# Allow autofix
fix = true

[tool.ruff.lint.per-file-ignores]
# Specific ignores for test files
"tests/*" = ["S101"]  # Allow assert in tests

[tool.ruff.lint.isort]
# isort configuration (import sorting)
known-first-party = ["yourapp"]
lines-after-imports = 2

[tool.ruff.format]
# Ruff formatter (Black-compatible)
quote-style = "double"
indent-style = "space"
skip-magic-trailing-comma = false
line-ending = "auto"
```

### Pylint (Optional - Advanced Static Analysis)

**Why Pylint:** Deep static analysis with architectural and design checks. Good for catching complex issues.

#### Configuration (.pylintrc)

```ini
[MASTER]
# Load FastAPI plugin for API-specific rules
load-plugins = pylint_fastapi_plugin

[MESSAGES CONTROL]
# Enable/disable checks
disable = [
    "C0111",  # Missing docstring (optional)
    "R0903",  # Too few public methods (optional)
]

# Enable FastAPI-specific checks
enable = [
    "fastapi-router-response-model",
    "fastapi-router-summary",
    "fastapi-router-operation-id",
    "fastapi-router-description",
    "fastapi-query-params-docs",
]

[FORMAT]
# Max line length (same as Black)
max-line-length = 88

[BASIC]
# Good variable naming
good-names = ["i", "j", "k", "ex", "id", "_"]

[DESIGN]
# Maximum number of arguments for function / method
max-args = 7
# Maximum number of locals for function / method
max-locals = 15
# Maximum number of return / yield for function / method
max-returns = 6
# Maximum number of branch for function / method
max-branches = 12
# Maximum number of statements in function / method
max-statements = 50
# Maximum number of parents for a class
max-parents = 7
# Maximum number of attributes for a class
max-attributes = 7
# Minimum number of public methods for a class
min-public-methods = 2
# Maximum number of public methods for a class
max-public-methods = 20

[IMPORTS]
# Deprecated modules which should not be used
deprecated-modules = "regsub,TERMIOS,Bastion,rexec"

[SIMILARITIES]
# Minimum lines number of a similarity
min-similarity-lines = 4
# Ignore comments when computing similarities
ignore-comments = yes
# Ignore docstrings when computing similarities
ignore-docstrings = yes
# Ignore imports when computing similarities
ignore-imports = no
```

### Flake8 (Optional - Legacy)

If you prefer Flake8, it can be used with Ruff as a fallback.

```toml
[tool.flake8]
max-line-length = 88
extend-ignore = ["E203", "W503"]
exclude = [
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "build",
    "dist",
]
```

---

## 2. Formatting Tools

### Black (The Uncompromising Code Formatter)

**Why Black:** Enforces a consistent code style, eliminates style debates.

#### Configuration (pyproject.toml)

```toml
[tool.black]
line-length = 88
target-version = ['py311']
include = '\.pyi?$'
# Exclude common directories
exclude = '''
/(
    \.git
  | \.mypy_cache
  | \.ruff_cache
  | \.venv
  | venv
  | build
  | dist
)/
'''
# Don't normalize string quotes (optional)
skip-string-normalization = false
# Preview features (optional)
preview = false
```

### isort (Import Sorting)

**Why isort:** Keeps imports organized and consistent.

#### Configuration (pyproject.toml)

```toml
[tool.isort]
# Use Black-compatible profile
profile = "black"
line_length = 88
# Known first-party imports
known_first_party = ["yourapp"]
# Combine as imports
combine_as_imports = true
# Force grid style for multiple imports
force_grid_wrap = 0
# Use single quotes for strings
include_trailing_comma = true
# Force separate imports for each section
force_single_line = false
# Number of blank lines after imports
lines_after_imports = 2
# Lines between types and standard library imports
lines_between_types = 0
# Use pygments for syntax highlighting (optional)
color_output = true
```

---

## 3. Type Checking

### mypy (Standard Static Type Checker)

**Why mypy:** The de facto standard for Python type checking. Catches type errors before runtime.

#### Configuration (pyproject.toml)

```toml
[tool.mypy]
# Python version
python_version = "3.11"
# Enable strict mode (recommended for production)
strict = true
# Disallow untyped definitions
disallow_untyped_defs = true
# Disallow untyped calls
disallow_untyped_calls = true
# Warn about any returns
warn_return_any = true
# Warn about unused configs
warn_unused_configs = true
# Warn about unused ignores
warn_unused_ignores = true
# Disallow any generics
disallow_any_generics = true
# Disallow untyped decorators
disallow_untyped_decorators = true
# Check for untyped defs in stubs
check_untyped_defs = true
# Show error codes
show_error_codes = true
# Show column numbers
show_column_numbers = true
# Pretty error output
pretty = true
# Colored output
color_output = true
# Error summary
error_summary = true
# Warn about missing imports
warn_redundant_casts = true
# Follow imports for type checking
follow_imports = "normal"

# FastAPI-specific plugins
plugins = [
    "pydantic.mypy",
]

# Per-module overrides
[[tool.mypy.overrides]]
module = "tests.*"
# Allow untyped defs in tests
disallow_untyped_defs = false

[[tool.mypy.overrides]]
module = "yourapp.*"
# Stricter for app code
strict_optional = true

# Ignore specific errors
[[tool.mypy.overrides]]
module = "third_party_module"
ignore_missing_imports = true
```

### pyright (Microsoft's Fast Type Checker)

**Why pyright:** Faster than mypy, better inference, excellent VS Code integration.

#### Configuration (pyproject.toml)

```toml
[tool.pyright]
# Python version
pythonVersion = "3.11"
# Type checking mode (strict, basic, off)
typeCheckingMode = "strict"
# Report private usage
reportPrivateUsage = "warning"
# Report property type mismatch
reportPropertyTypeMismatch = "error"
# Report function calls
reportCallInDefaultInitializer = "error"
# Report missing imports
reportMissingImports = "error"
# Report missing type stubs
reportMissingTypeStubs = "error"
# Report unknown argument types
reportUnknownArgumentType = "error"
# Report unknown member access
reportUnknownMemberType = "error"
# Report unknown variable types
reportUnknownVariableType = "error"
# Report unknown parameter types
reportUnknownParameterType = "error"
# Use library stubs
useLibraryCodeForTypes = true
# Exclude directories
exclude = [
    "node_modules",
    ".git",
    "__pycache__",
]
```

### Type Checking Best Practices

1. **Start with strict mode** - Enforce it from day one
2. **Use Pydantic for FastAPI** - Automatic type validation
3. **Add type hints to all functions** - No excuses
4. **Use `typing_extensions`** - For modern type features
5. **Enable plugins** - pydantic.mypy, fastapi
6. **Gradually increase strictness** - Start with `warn_return_any`, move to `strict`

---

## 4. Pre-commit Hooks Setup

### Complete .pre-commit-config.yaml

```yaml
# .pre-commit-config.yaml
ci:
  autofix_prs: true
  autoupdate_schedule: monthly

repos:
  # General hooks
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-toml
      - id: check-json
      - id: check-merge-conflict
      - id: check-added-large-files
        args: ['--maxkb=1000']
      - id: debug-statements
        exclude: ^tests/
      - id: check-ast
      - id: check-case-conflict
      - id: check-docstring-first
      - id: detect-private-key

  # Ruff (linting + formatting)
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.7.1
    hooks:
      - id: ruff
        name: Ruff Linter
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format
        name: Ruff Formatter

  # Black (alternative formatter)
  - repo: https://github.com/psf/black-pre-commit-mirror
    rev: 24.4.2
    hooks:
      - id: black
        args: [--line-length=88]

  # isort (import sorting - if not using Ruff)
  - repo: https://github.com/PyCQA/isort
    rev: 5.13.2
    hooks:
      - id: isort
        args: ["--profile", "black"]

  # mypy (type checking)
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.10.0
    hooks:
      - id: mypy
        additional_dependencies:
          - pydantic>=2.0
          - types-requests
          - types-PyYAML
        args: [--strict, --ignore-missing-imports]

  # Bandit (security scanning)
  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.10
    hooks:
      - id: bandit
        args: [-c, pyproject.toml, -r, .]
        additional_dependencies: ['bandit[toml]']
        pass_filenames: false

  # Safety (dependency vulnerability scanning)
  - repo: https://github.com/Lucas-C/pre-commit-hooks-safety
    rev: v1.3.3
    hooks:
      - id: python-safety-dependencies-check

  # EditorConfig checker
  - repo: https://github.com/editorconfig-checker/editorconfig-checker.python
    rev: 3.0.3
    hooks:
      - id: editorconfig-checker
        exclude_types: [markdown]

  # Markdown linting
  - repo: https://github.com/igorshubovych/markdownlint-cli
    rev: v0.39.0
    hooks:
      - id: markdownlint
        args: [--fix]

  # YAMLLint
  - repo: https://github.com/adrienverge/yamllint
    rev: v1.35.1
    hooks:
      - id: yamllint
        args: [--strict]

  # ShellCheck (for shell scripts)
  - repo: https://github.com/shellcheck-py/shellcheck-py
    rev: v0.10.0.1
    hooks:
      - id: shellcheck

  # Trailing whitespace in YAML/JSON
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: mixed-line-ending
      - id: fix-byte-order-marker
```

### Hook Execution Order

Pre-commit hooks run in the order they appear in the config file. Recommended order:

1. **Fast checks** (trailing whitespace, end-of-file, syntax)
2. **Linting** (Ruff check, Black, isort)
3. **Type checking** (mypy)
4. **Security** (Bandit, Safety)
5. **Complex/Slow checks** (tests, full scans)

### Performance Optimization

```yaml
# Use stages to run some hooks only on commit, others on push
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.7.1
    hooks:
      - id: ruff
        stages: [pre-commit]  # Fast, run on every commit
      - id: ruff-format
        stages: [pre-commit]

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.10.0
    hooks:
      - id: mypy
        stages: [pre-commit, pre-push]  # Slower, run on push too
```

---

## 5. CI/CD Quality Gates

### GitHub Actions Workflow

```yaml
# .github/workflows/quality.yml
name: Code Quality

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install uv (fast package installer)
        uses: astral-sh/setup-uv@v1
        with:
          version: "latest"

      - name: Install dependencies
        run: |
          uv pip install ruff black isort mypy bandit safety

      - name: Run Ruff (lint)
        run: |
          ruff check . --output-format=github

      - name: Run Ruff (format check)
        run: |
          ruff format --check .

      - name: Run Black (format check)
        run: |
          black --check .

      - name: Run mypy (type check)
        run: |
          mypy . --strict

      - name: Run Bandit (security)
        run: |
          bandit -r . -f json -o bandit-report.json || true
        continue-on-error: true

      - name: Upload Bandit report
        uses: actions/upload-artifact@v4
        with:
          name: bandit-report
          path: bandit-report.json

      - name: Run Safety (dependency check)
        run: |
          safety check --json || true
        continue-on-error: true

      - name: Comment PR with quality results
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const bandit = JSON.parse(fs.readFileSync('bandit-report.json', 'utf8'));
            // Comment on PR
```

### GitLab CI Pipeline

```yaml
# .gitlab-ci.yml
stages:
  - quality
  - test
  - security

variables:
  PIP_CACHE_DIR: "$CI_PROJECT_DIR/.cache/pip"

cache:
  paths:
    - .cache/pip
    - venv/

before_script:
  - python -m venv venv
  - source venv/bin/activate
  - pip install --upgrade pip
  - pip install ruff black isort mypy bandit safety

lint:
  stage: quality
  script:
    - ruff check . --output-format=gitlab
    - ruff format --check .
    - black --check .
  allow_failure: false

type-check:
  stage: quality
  script:
    - mypy . --strict
  allow_failure: false

security-scan:
  stage: security
  script:
    - bandit -r . -f json -o bandit-report.json || true
    - safety check --json || true
  artifacts:
    paths:
      - bandit-report.json
    reports:
      sast: bandit-report.json
  allow_failure: true

complexity-check:
  stage: quality
  script:
    - pip install radon
    - radon cc . -a -s --min B
  allow_failure: false
```

### Quality Gate Enforcement

**Blocking Checks (must pass):**
- Ruff linting (E, W, F rules)
- Black formatting
- mypy strict mode
- Unit tests
- Complexity thresholds

**Non-blocking Checks (warnings):**
- Ruff warnings (B, SIM rules)
- Security findings (review required)
- Complexity warnings (refactor suggested)

### Quality Metrics Dashboard

```yaml
# Add SonarQube or CodeClimate integration
sonarqube:
  stage: quality
  image: sonarsource/sonar-scanner-cli
  script:
    - sonar-scanner
      -Dsonar.projectKey=${CI_PROJECT_NAME}
      -Dsonar.sources=.
      -Dsonar.host.url=${SONAR_HOST}
      -Dsonar.login=${SONAR_TOKEN}
  allow_failure: true
```

---

## 6. Code Complexity Metrics

### Radon (Cyclomatic Complexity)

**Why Radon:** Measures code complexity, identifies hard-to-maintain code.

#### Installation

```bash
pip install radon
```

#### Configuration (pyproject.toml)

```toml
[tool.radon]
# Minimum complexity grade
min_complexity = "B"
# Exclude directories
exclude_dirs = ["tests", "venv", "__pycache__"]

[tool.radon.cc]
# Cyclomatic complexity thresholds
average = "B"
total_complexity = "C"
blocks = "B"
rank = True

[tool.radon.mi]
# Maintainability Index thresholds
min_mi = "B"
multi = True
show = True
```

#### Usage

```bash
# Analyze cyclomatic complexity
radon cc . -a -s --min B

# Generate HTML report
radon cc . -a -s --min B --html -o radon-report/

# Check maintainability index
radon mi . -s --min B

# Generate raw metrics
radon raw . -s
```

### Complexity Thresholds

| Grade | Complexity | Description |
|-------|-------------|-------------|
| A | 1-5 | Low risk, simple |
| B | 6-10 | Low risk, well-structured |
| C | 11-20 | Moderate risk, moderate complexity |
| D | 21-50 | High risk, high complexity |
| E | 51+ | Very high risk, refactor needed |

### Integration with CI/CD

```yaml
# GitHub Actions step
- name: Check complexity
  run: |
    pip install radon
    radon cc . -a -s --min B --fail-under=10
```

### Lizard (Additional Metrics)

```bash
pip install lizard
lizard . --CCN 15  # Max complexity 15
```

### Wily (Complexity Tracking)

```bash
pip install wily
wily build .
wily report .
```

---

## 7. Architecture Fitness Functions

### Python Architecture Validation

**Tools:**
- `archery` - Dependency validation
- `pydeps` - Visualize dependencies
- `import-linter` - Enforce import rules

#### Dependency Rules (archery)

```toml
# .archery.toml
[archery]
# Root packages
root_packages = ["yourapp"]

[archery.rules]
# No imports from test code in src
"src.* -> tests.*" = "forbidden"

# No circular dependencies
"yourapp.services.* -> yourapp.services.*" = "forbidden"

# Enforce layering (DDD)
"yourapp.domain.* -> yourapp.application.*" = "forbidden"
"yourapp.infrastructure.* -> yourapp.domain.*" = "allowed"
"yourapp.presentation.* -> yourapp.application.*" = "allowed"

# No infrastructure in domain layer
"yourapp.domain.* -> yourapp.infrastructure.*" = "forbidden"
```

#### Usage

```bash
pip install archery
archery validate
```

### Layer Dependency Enforcement (Custom Script)

```python
# scripts/check_architecture.py
import ast
import sys
from pathlib import Path

ALLOWED_IMPORTS = {
    "domain": [],
    "application": ["domain"],
    "infrastructure": ["domain"],
    "presentation": ["application"],
}

def check_imports(file_path):
    with open(file_path) as f:
        tree = ast.parse(f.read())
    
    module = get_module_name(file_path)
    layer = get_layer(module)
    
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imported = node.module
            imported_layer = get_layer(imported)
            if imported_layer not in ALLOWED_IMPORTS.get(layer, []):
                print(f"❌ {file_path}: Invalid import {imported}")
                return False
    
    return True

if __name__ == "__main__":
    sys.exit(0 if all(check_imports(f) for f in Path("src").rglob("*.py")) else 1)
```

### CI/CD Integration

```yaml
- name: Check architecture
  run: |
    pip install archery
    archery validate || exit 1
```

---

## 8. Dependency Analysis

### pip-audit (Vulnerability Scanning)

```bash
pip install pip-audit
pip-audit --desc --format json
```

### pipdeptree (Dependency Tree)

```bash
pip install pipdeptree
pipdeptree --json > deps.json
pipdeptree --graph-output > deps.dot
```

### Poetry Integration

```bash
# Check for outdated dependencies
poetry update --dry-run

# Show dependency tree
poetry show --tree

# Export requirements
poetry export -f requirements.txt
```

### License Compliance (pip-licenses)

```bash
pip install pip-licenses
pip-licenses --format=markdown --output-file=THIRD-PARTY.md
```

### Dependency Renovate (Auto-updates)

```json
// renovate.json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": [
    "config:base"
  ],
  "python": {
    "versioning": "pep440"
  },
  "schedule": ["every weekend"],
  "labels": ["dependencies"]
}
```

---

## 9. Security Scanning

### Bandit (Python Security Linter)

**Why Bandit:** Finds common security issues in Python code.

#### Configuration (.bandit)

```toml
[bandit]
# Exclude directories
exclude_dirs = ['/tests', '/venv', '/.venv']
# Skip tests for asserts
skips = ['B101']
# Confidence level: low, medium, high
confidence = 'medium'
# Severity level: low, medium, high
severity = 'medium'
```

#### Usage

```bash
bandit -r . -c .bandit
bandit -r . -f json -o bandit-report.json
```

### Safety (Dependency Vulnerability Scanner)

```bash
safety check --json
safety check --full-report
```

### Snyk (Advanced Security Scanning)

```bash
npm install -g snyk
snyk auth $SNYK_TOKEN
snyk test --file=requirements.txt
```

### Pre-commit Integration (already covered in section 4)

```yaml
- repo: https://github.com/PyCQA/bandit
  rev: 1.7.10
  hooks:
    - id: bandit
      args: [-c, pyproject.toml]
```

### Security Best Practices

1. **Fix high-severity issues** - Must pass CI
2. **Review medium-severity issues** - Can be warnings
3. **Regular dependency updates** - Weekly or monthly
4. **Secrets scanning** - Use git-secrets or trufflehog
5. **SAST integration** - SonarQube, CodeClimate

### Secret Scanning (trufflehog)

```bash
pip install truffleHog
trufflehog --json --entropy=True .
```

---

## 10. Documentation Generation

### MkDocs (Modern Static Site Generator)

**Why MkDocs:** Fast, simple, great for API docs with Material theme.

#### Configuration (mkdocs.yml)

```yaml
# mkdocs.yml
site_name: Your Project
site_url: https://yourproject.com
site_description: Project documentation
site_author: Your Name

# Theme
theme:
  name: material
  palette:
    - scheme: default
      primary: indigo
      accent: indigo
      toggle:
        icon: material/brightness-7
        name: Switch to dark mode
    - scheme: slate
      primary: indigo
      accent: indigo
      toggle:
        icon: material/brightness-4
        name: Switch to light mode
  
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.expand
    - navigation.top
    - search.suggest
    - search.highlight
    - content.code.copy

# Extensions
markdown_extensions:
  - pymdownx.highlight
  - pymdownx.superfences
  - pymdownx.tabbed
  - pymdownx.emoji
  - admonition
  - toc:
      permalink: true

# Navigation
nav:
  - Home: index.md
  - Getting Started:
      - Installation: installation.md
      - Quick Start: quickstart.md
  - API Reference:
      - Models: api/models.md
      - Endpoints: api/endpoints.md
  - Development:
      - Contributing: contributing.md
      - Architecture: architecture.md

# Plugins
plugins:
  - search
  - mkdocstrings:
      default_handler: python
      handlers:
        python:
          options:
            docstring_style: numpy
```

#### Auto-documentation from Docstrings

```bash
pip install mkdocs-material mkdocstrings[python]
mkdocs build
```

### Sphinx (Traditional Documentation)

**Why Sphinx:** Mature, extensible, great for large projects.

#### Configuration (conf.py)

```python
# docs/conf.py
project = 'Your Project'
copyright = '2025, Your Name'
author = 'Your Name'

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.napoleon',
    'sphinx.ext.viewcode',
    'sphinx.ext.intersphinx',
    'sphinx_autodoc_typehints',
]

# Add paths to modules
sys.path.insert(0, os.path.abspath('..'))

# Autodoc settings
autodoc_default_options = {
    'members': True,
    'member-order': 'bysource',
    'special-members': '__init__',
    'undoc-members': True,
    'exclude-members': '__weakref__'
}

# Napoleon for Google/NumPy style docstrings
napoleon_google_docstring = True
napoleon_numpy_docstring = True

# Theme
html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']
```

#### Build Documentation

```bash
pip install sphinx sphinx-rtd-theme
sphinx-apidoc -o docs/api src/yourapp
cd docs
make html
```

### FastAPI Auto-documentation

FastAPI provides built-in OpenAPI documentation at `/docs`. Extend it with:

```python
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

app = FastAPI()

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Custom API",
        version="1.0.0",
        description="API Description",
        routes=app.routes,
    )
    openapi_schema["info"]["x-logo"] = {
        "url": "https://example.com/logo.png"
    }
    app.openapi_schema = openapi_schema
    return openapi_schema

app.openapi = custom_openapi
```

### Documentation CI/CD Check

```yaml
- name: Build documentation
  run: |
    pip install mkdocs-material mkdocstrings[python]
    mkdocs build

- name: Check documentation links
  run: |
    mkdocs build -q
```

---

## 11. EditorConfig & IDE Settings

### EditorConfig (.editorconfig)

```ini
# .editorconfig
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 4

[*.py]
indent_size = 4
max_line_length = 88

[*.md]
trim_trailing_whitespace = false

[*.{yml,yaml}]
indent_size = 2

[Makefile]
indent_style = tab

[*.{js,ts,jsx,tsx}]
indent_size = 2
```

### VSCode Settings (.vscode/settings.json)

```json
{
  // Editor settings
  "editor.formatOnSave": true,
  "editor.renderWhitespace": "all",
  "editor.rulers": [88],
  "editor.codeActionsOnSave": {
    "source.fixAll": "explicit",
    "source.organizeImports": "always"
  },
  "editor.defaultFormatter": "ms-python.black-formatter",
  
  // Python settings
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter",
    "editor.formatOnSave": true,
    "editor.rulers": [88]
  },
  
  "python.formatting.provider": "black",
  "python.formatting.blackArgs": [
    "--line-length",
    "88",
    "--target-version",
    "py311"
  ],
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": false,  // Using Ruff instead
  "python.linting.mypyEnabled": true,
  "python.linting.mypyArgs": [
    "--strict",
    "--ignore-missing-imports"
  ],
  "python.analysis.typeCheckingMode": "strict",
  "python.analysis.extraPaths": [
    "./src",
    "./tests"
  ],
  
  // File exclusions
  "files.exclude": {
    "**/__pycache__": true,
    "**/.pytest_cache": true,
    "**/.mypy_cache": true,
    "**/.ruff_cache": true
  },
  
  // Extensions
  "extensions.recommendedExtensions": [
    "ms-python.python",
    "ms-python.black-formatter",
    "ms-python.mypy-type-checker",
    "charliermarsh.ruff"
  ]
}
```

### VSCode Extensions (settings.json)

```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.vscode-pylance",
    "ms-python.black-formatter",
    "charliermarsh.ruff",
    "tamasfe.even-better-toml",
    "redhat.vscode-yaml",
    "DavidAnson.vscode-markdownlint"
  ]
}
```

### PyCharm Settings (.idea)

PyCharm can import these settings:
- **Code Style**: Import from EditorConfig or Black
- **Inspections**: Enable mypy, Pylint
- **Actions**: Configure Ruff as external tool

**Settings → Tools → External Tools:**
- Name: Ruff
- Program: `$ProjectFileDir$/venv/bin/ruff`
- Arguments: `check $FilePath$`

### IDE Configuration Sync

Ensure consistency across team by committing:
- `.editorconfig`
- `.vscode/settings.json`
- `.idea/codeStyleSettings.xml` (for PyCharm)

---

## 12. Standardized Commands

### Makefile (Traditional)

```makefile
# Makefile
.PHONY: help install lint format type-check test clean dev-deps

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies
	pip install -e ".[dev]"

dev-deps: ## Install development dependencies
	pip install ruff black isort mypy bandit safety pytest pytest-cov

lint: ## Run all linters
	ruff check .
	bandit -r . -f json || true

format: ## Format code with Black and Ruff
	black .
	ruff format .

format-check: ## Check formatting
	black --check .
	ruff format --check .

type-check: ## Run mypy
	mypy . --strict

test: ## Run tests
	pytest tests/ -v

test-cov: ## Run tests with coverage
	pytest tests/ --cov=src --cov-report=html --cov-report=term

clean: ## Clean cache files
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +

check: lint format-check type-check test ## Run all checks
	@echo "✅ All checks passed!"

ci: ## Run CI checks
	make lint
	make format-check
	make type-check
	make test-cov

dev: ## Start development server
	uvicorn yourapp.main:app --reload
```

### Justfile (Modern Alternative)

**Why Just:** Better syntax, shell-independent, faster than Make.

```makefile
# Justfile
default: help

help:
    @just --list

# Install dependencies
install:
    pip install -e ".[dev]"

# Install development tools
dev-deps:
    pip install ruff black isort mypy bandit safety pytest pytest-cov

# Run all linters
lint:
    ruff check .
    bandit -r . -f json || true

# Format code
format:
    black .
    ruff format .

# Check formatting
format-check:
    black --check .
    ruff format --check .

# Type checking
type-check:
    mypy . --strict

# Run tests
test:
    pytest tests/ -v

# Run tests with coverage
test-cov:
    pytest tests/ --cov=src --cov-report=html --cov-report=term

# Clean cache
clean:
    rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache *.egg-info

# Run all checks
check: lint format-check type-check test

# Run CI checks
ci: lint format-check type-check test-cov

# Start development server
dev:
    uvicorn yourapp.main:app --reload
```

### Command Naming Conventions

| Command | Purpose | Example |
|----------|---------|---------|
| `make help` | Show available commands | `make help` |
| `make lint` | Run linters | `make lint` |
| `make format` | Format code | `make format` |
| `make format-check` | Check formatting | `make format-check` |
| `make type-check` | Type checking | `make type-check` |
| `make test` | Run tests | `make test` |
| `make test-cov` | Tests with coverage | `make test-cov` |
| `make clean` | Clean artifacts | `make clean` |
| `make check` | Run all checks | `make check` |
| `make ci` | CI checks | `make ci` |
| `make dev` | Dev server | `make dev` |

### Task Runner: Poe the Poet

```toml
[tool.poe.tasks]
lint = "ruff check ."
format = "black . && ruff format ."
format-check = "black --check . && ruff format --check ."
type-check = "mypy . --strict"
test = "pytest tests/ -v"
test-cov = "pytest tests/ --cov=src --cov-report=html"
clean = "rm -rf **/__pycache__ **/.pytest_cache **/.mypy_cache"
check = ["lint", "format-check", "type-check", "test"]
ci = ["lint", "format-check", "type-check", "test-cov"]
```

---

## Enforcement Workflow Summary

### Local Development Flow

```
1. Write code
2. Run: make format (auto-fix style)
3. Run: make lint (auto-fix issues)
4. Run: make type-check (fix type errors)
5. Run: make test (ensure functionality)
6. Run: pre-commit hooks (final check)
7. Commit
```

### CI/CD Pipeline Flow

```
1. Checkout code
2. Install dependencies
3. Run linters (blocking)
4. Check formatting (blocking)
5. Type checking (blocking)
6. Security scan (non-blocking warning)
7. Complexity check (warning)
8. Run tests (blocking)
9. Generate coverage report
10. Build documentation
11. Create quality metrics report
```

### Quality Gates

| Stage | Blocking | Action on Failure |
|--------|-----------|-------------------|
| Ruff lint (E, W, F) | ✅ | Block commit |
| Black formatting | ✅ | Block commit |
| mypy strict | ✅ | Block commit |
| Unit tests | ✅ | Block PR |
| Security scan | ⚠️ | Review required |
| Complexity | ⚠️ | Refactor suggested |
| Coverage < 80% | ✅ | Block PR |

---

## Best Practices

### For Teams

1. **Single Source of Truth** - All configs in `pyproject.toml`
2. **Automate Everything** - Pre-commit hooks prevent human error
3. **Fail Fast** - Block on serious issues immediately
4. **Gradual Enforcement** - Start strict, relax only when justified
5. **Regular Updates** - Keep tools and dependencies updated
6. **Documentation** - Document why rules exist
7. **Review False Positives** - Document in `.bandit`, `.mypy.ini`
8. **Quality Metrics** - Track trends over time

### For New Projects

1. **Start Strict** - Enable strict mode from day one
2. **Use Templates** - Copy this configuration
3. **Set Up CI/CD** - Before writing code
4. **Document Architecture** - Write README, CONTRIBUTING.md
5. **Enable All Checks** - Don't disable anything initially

### For Legacy Projects

1. **Gradual Migration** - Enable checks one at a time
2. **Ignore Existing Issues** - Use per-file ignores
3. **Fix Before Adding** - Fix issues in files you touch
4. **Technical Debt** - Track improvements needed
5. **Set Deadlines** - Plan to reach full compliance

---

## References

- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [Black Documentation](https://black.readthedocs.io/)
- [mypy Documentation](https://mypy.readthedocs.io/)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [Pre-commit Hooks](https://pre-commit.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MkDocs Material](https://squidfunk.github.io/mkdocs-material/)

---

## Quick Start Commands

```bash
# Install all tools
pip install ruff black isort mypy bandit safety pre-commit

# Set up pre-commit
pre-commit install

# Copy configuration files
cp pyproject.toml.example pyproject.toml
cp .pre-commit-config.yaml.example .pre-commit-config.yaml

# Run all checks
make check

# Format code
make format

# Run tests
make test
```

---

**Maintained by:** Development Team
**Last Updated:** 2025-02-23
**Version:** 1.0.0

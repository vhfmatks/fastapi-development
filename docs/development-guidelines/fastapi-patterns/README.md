# FastAPI 모범 사례 가이드

> FastAPI 0.100+ 버전 기반 고품질 백엔드 개발을 위한 종합 가이드

## 목차

1. [FastAPI 0.100+ 새로운 기능](./01-new-features.md)
2. [프로젝트 구조](./02-project-structure.md)
3. [의존성 주입 (Dependency Injection)](./03-dependency-injection.md)
4. [미들웨어 및 인터셉터](./04-middleware.md)
5. [에러 처리 및 예외 핸들링](./05-error-handling.md)
6. [비동기 처리 (async/await)](./06-async-patterns.md)
7. [Pydantic v2 모델 설계](./07-pydantic-models.md)
8. [라우팅 및 API 설계](./08-routing-api-design.md)
9. [데이터베이스 연결 패턴](./09-database-patterns.md)
10. [보안 모범 사례](./10-security.md)

## 핵심 원칙

### Reusability (재사용성)
- 의존성 주입을 통한 컴포넌트 재사용
- 범용 유틸리티 함수 작성
- 설정 외부화 (Environment Variables)

### Readability (가독성)
- 명확한 명명 규칙 준수
- 타입 힌트 필수 사용
- 문서화 문자열 (Docstring) 작성

### Extensibility (확장성)
- 계층형 아키텍처 적용
- 인터페이스 기반 설계
- 플러그인 패턴 활용

## 빠른 시작

```python
from fastapi import FastAPI, Depends
from pydantic import BaseModel

app = FastAPI(
    title="My API",
    description="API Description",
    version="1.0.0"
)

class Item(BaseModel):
    name: str
    price: float

@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}
```

## 관련 문서

- [TDD 가이드](../tdd/README.md)
- [DDD 가이드](../ddd/README.md)
- [명명 규칙](../naming-conventions/README.md)
- [아키텍처 패턴](../architecture/README.md)
- [품질 강제화](../quality-enforcement/README.md)

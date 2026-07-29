# 02. State 관리 방식

> 01번 문서에서 State가 "그래프가 들고 다니는 배낭"이라고 했는데, 여러 노드가 동시에
> 이 배낭에 물건을 넣으려고 하면 어떻게 될까? 이 문서에서 다룹니다.

## 문제 상황

`is-this-code-okay` 프로젝트를 떠올려보면, 보안/확장성/비용/유지보수 체커 4개가
**동시에(병렬로)** 실행됩니다. 그런데 이 4개가 전부 같은 State를 받아서, 각자 자기 결과를
채워 넣어야 하죠.

```python
class CodeCheckState(TypedDict):
    code: str
    security_issues: List[str]
    scalability_issues: List[str]
    cost_issues: List[str]
    maintainability_issues: List[str]
```

여기서 궁금한 점: 보안 체커가 `security_issues`를 채우고, 동시에 비용 체커가
`cost_issues`를 채우면 — 이 둘의 결과가 서로 덮어쓰기 되지 않고 잘 합쳐질까?

## Reducer 개념

LangGraph의 State는 기본적으로 **"마지막에 반환한 값으로 덮어쓰기"**가 기본 동작입니다.
그런데 서로 다른 키(`security_issues`, `cost_issues`)를 각자 채우는 거라면 문제가 없어요.
각 노드가 자기 담당 키만 반환하니까, 자연스럽게 병합됩니다.

**문제가 생기는 경우**는 여러 노드가 **같은 키**를 동시에 업데이트하려 할 때입니다.
예를 들어 모든 체커가 공통으로 `all_issues: List[str]`이라는 하나의 리스트에
자기 결과를 추가하고 싶다면, 그냥 반환값으로는 서로 덮어써버려서 마지막에 실행된
노드의 결과만 남게 됩니다.

이때 필요한 게 **`Annotated` + reducer 함수**입니다.

```python
from typing import Annotated
import operator

class CodeCheckState(TypedDict):
    code: str
    all_issues: Annotated[List[str], operator.add]  # 리스트를 이어붙이는 reducer
```

`operator.add`를 reducer로 지정하면, 여러 노드가 각자 `{"all_issues": ["보안 문제 A"]}`
처럼 반환해도 LangGraph가 알아서 리스트를 이어붙여줍니다. 덮어쓰기가 아니라 누적이
되는 거죠.

## 우리 프로젝트에는 어떤 방식이 맞을까

두 가지 설계를 놓고 비교해봤습니다.

| 방식 | 장점 | 단점 |
|---|---|---|
| A. 체커별로 별도 키 (`security_issues`, `cost_issues`, ...) | 각 체커 결과를 개별적으로 추적/디버깅하기 쉬움 | 종합 노드에서 4개 키를 일일이 합치는 코드 필요 |
| B. 공통 키 하나(`all_issues`) + reducer로 누적 | 종합 노드가 단순해짐 | 어떤 체커가 어떤 이슈를 냈는지 구분이 안 됨 |

**결론적으로 A(체커별 별도 키)를 선택**했습니다. 이유는, 나중에 "쉬운 말 번역 노드"에서
카테고리별로 다르게 설명해야 하기 때문입니다. (예: 보안 문제는 "위험" 톤으로, 유지보수
문제는 "참고" 톤으로) 이슈가 어느 체커에서 나왔는지 구분이 안 되면 이 작업이 불가능해요.

대신 각 이슈 항목 자체에 카테고리 태그를 넣는 절충안도 고려했지만, 지금 단계에서는
단순함을 위해 A안으로 갑니다. 나중에 카테고리가 더 늘어나면 재검토할 수 있습니다.

## 최소 동작 코드

```python
from typing import TypedDict, List
from langgraph.graph import StateGraph, START, END

class CodeCheckState(TypedDict):
    code: str
    security_issues: List[str]
    cost_issues: List[str]
    scalability_issues: List[str]
    maintainability_issues: List[str]

def check_security(state: CodeCheckState) -> dict:
    # 자기 담당 키만 반환 -> 다른 노드의 키와 충돌 없음
    return {"security_issues": ["예시: API 키가 코드에 그대로 노출됨"]}

def check_cost(state: CodeCheckState) -> dict:
    return {"cost_issues": ["예시: 매 요청마다 비싼 모델을 호출하는 구조"]}

# ... scalability, maintainability도 동일한 패턴
```

각 노드는 **자기 담당 키만 딕셔너리로 반환**하면 됩니다. State 전체를 반환할 필요는
없고, 업데이트하고 싶은 부분만 반환하면 LangGraph가 나머지는 그대로 유지한 채
병합해줍니다.

## 헷갈렸던 부분 (트러블슈팅 메모)

- (완료) 병렬 노드가 실제로 "동시에" 도는 건지, 그냥 순서대로 빠르게 도는 건지 실행 로그
  찍어서 확인해볼 것

- (예정) 노드가 아무 키도 반환하지 않고 실수로 빈 딕셔너리 `{}`를 반환하면 어떻게 되는지
  테스트 필요

## 다음 문서
- [03. 조건부 분기 (Conditional Edges)](./03-conditional-edges.md) — 심각도에 따라
  다른 경로로 보내는 법

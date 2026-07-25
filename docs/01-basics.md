# 01. LangGraph 기본 개념

> 이 문서는 "Is This Code Okay?" 프로젝트를 만들기 위해 LangGraph를 공부하며 정리한 내용입니다.
> 공식 문서를 그대로 옮기지 않고, 제가 이해한 방식과 비유로 다시 풀었습니다.

## 왜 LangGraph인가?

LangChain만으로 에이전트를 만들면 보통 이런 흐름입니다.

```
입력 → LLM 판단 → 도구 실행 → 답변
```

이건 사실상 "직선(체인)"이에요. 그런데 실제로 필요한 로직은 직선이 아닌 경우가 많습니다.

- "보안 체크 결과가 심각하면 → 다른 경로로 보낸다"
- "여러 체커를 동시에 돌리고 → 결과를 한 곳에 모은다"
- "판단이 애매하면 → 사람에게 물어보고 → 다시 이어간다"

이런 **분기, 병렬, 순환(재시도)** 구조는 직선형 체인으로 억지로 구현하면 코드가 if문 지옥이 됩니다.
LangGraph는 이걸 처음부터 **그래프(노드 + 엣지)** 구조로 설계하게 해줘서, 복잡한 흐름을 명확하게 표현할 수 있게 해줍니다.

## 핵심 3요소

### 1) State (상태)

그래프 전체를 관통하며 공유되는 데이터입니다. 쉽게 말하면 "이 그래프가 실행되는 동안 계속 들고 다니는 배낭"이라고 생각하면 됩니다.

Vibe Code Checker라면 이런 모양일 겁니다.

```python
from typing import TypedDict, List

class CodeCheckState(TypedDict):
    code: str                    # 분석할 코드 원문
    security_issues: List[str]   # 보안 체커가 채워 넣음
    scalability_issues: List[str]
    cost_issues: List[str]
    final_report: str            # 마지막에 종합된 결과
```

각 노드는 이 State를 받아서, 자기 역할만큼 State를 채우거나 업데이트하고 다음으로 넘깁니다.

### 2) Node (노드)

**"State를 입력받아서, 뭔가 하고, State를 업데이트해서 반환하는 함수"** 하나하나가 노드입니다.

```python
def check_security(state: CodeCheckState) -> CodeCheckState:
    # LLM에게 "이 코드에서 보안 문제 찾아줘" 요청
    issues = ask_llm_for_security_issues(state["code"])
    return {"security_issues": issues}
```

노드는 LLM 호출일 수도 있고, 그냥 파이썬 함수(정규식 체크 등)일 수도 있습니다. LangGraph 입장에서는 다 똑같이 "State를 받아 State를 돌려주는 노드"일 뿐입니다.

### 3) Edge (엣지)

노드와 노드를 잇는 화살표입니다. "이 노드 다음엔 저 노드로 간다"를 정의합니다.

- **일반 엣지**: 무조건 다음 노드로 이동
- **조건부 엣지(Conditional Edge)**: State 내용을 보고 다음에 어디로 갈지 함수가 결정 (03번 문서에서 자세히 다룰 예정)

## 전체 그림 (Vibe Code Checker 기준)

```mermaid
graph TD
    A[START: 코드 입력] --> B[보안 체커]
    A --> C[확장성 체커]
    A --> D[비용 체커]
    B --> E[결과 종합 노드]
    C --> E
    D --> E
    E --> F[쉬운 말로 번역 노드]
    F --> G[END: 리포트 출력]
```

이렇게 그려보니, "왜 체인이 아니라 그래프가 필요한가"가 확실해집니다. 보안/확장성/비용 체커는 서로 관련 없이 **동시에** 돌아야 하고(병렬), 그 다음에야 한 곳(종합 노드)으로 모여야 하니까요.

## 최소 동작 코드 (뼈대만)

```python
from langgraph.graph import StateGraph, START, END

graph = StateGraph(CodeCheckState)

graph.add_node("security", check_security)
graph.add_node("scalability", check_scalability)
graph.add_node("cost", check_cost)
graph.add_node("summarize", summarize_results)

# START에서 3개 체커로 동시에 뻗어나감 (병렬)
graph.add_edge(START, "security")
graph.add_edge(START, "scalability")
graph.add_edge(START, "cost")

# 3개 체커가 모두 끝나면 summarize로 모임
graph.add_edge("security", "summarize")
graph.add_edge("scalability", "summarize")
graph.add_edge("cost", "summarize")

graph.add_edge("summarize", END)

app = graph.compile()
result = app.invoke({"code": "여기에 분석할 코드..."})
```

## 헷갈렸던 부분 (트러블슈팅 메모)

> 이 섹션은 계속 채워나갈 예정입니다. 막히는 부분이 생기면 여기 기록합니다.

- (예정) `add_edge`로 여러 노드를 같은 START에 연결하면 정말 병렬로 도는 건지, 아니면 순서대로 도는 건지 직접 실행해서 확인해볼 것
- (예정) State를 여러 노드가 동시에 업데이트할 때 충돌 안 나는지 (reducer 개념 확인 필요 → 02번 문서에서 다룰 예정)

## 다음 문서
- [02. State 관리 방식](./02-state-management.md) — 여러 체커가 동시에 State를 채울 때 어떻게 병합되는지

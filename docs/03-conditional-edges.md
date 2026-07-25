# 03. 조건부 분기 (Conditional Edges)

> State 안 내용을 보고 "다음에 어디로 갈지"를 코드가 직접 결정하게 만드는 방법입니다.

## 왜 필요한가

`is-this-code-okay`에서 우선순위 판단 노드가 끝난 뒤를 생각해봅시다.

- 심각한 보안 문제가 있으면 → "당장 고치세요" 강한 경고 리포트로 보내야 함
- 사소한 유지보수 이슈만 있으면 → "참고만 하세요" 톤의 가벼운 리포트로 보내야 함

이걸 하나의 노드 안에서 if문으로 처리할 수도 있지만, LangGraph에서는 이런 분기를
**그래프 구조 자체(Conditional Edge)로 표현**할 수 있습니다. 이렇게 하면 "이 서비스가
어떤 경로로 판단을 내리는지"가 코드를 안 열어봐도 그래프 그림만으로 보입니다.

## 기본 문법

```python
def route_by_severity(state: CodeCheckState) -> str:
    """State를 보고 다음 노드 이름을 문자열로 반환하는 함수"""
    if state["severity_score"] >= 8:
        return "urgent_report"
    elif state["severity_score"] >= 4:
        return "moderate_report"
    else:
        return "light_report"

graph.add_conditional_edges(
    "priority_check",       # 이 노드가 끝난 뒤
    route_by_severity,      # 이 함수의 반환값을 보고
    {
        "urgent_report": "urgent_report_node",
        "moderate_report": "moderate_report_node",
        "light_report": "light_report_node",
    }
)
```

일반 `add_edge`가 "A 다음엔 무조건 B"라면, `add_conditional_edges`는
"A 다음엔 이 함수가 결정한 곳으로"라는 차이입니다.

## 우리 프로젝트 적용 예시

```mermaid
graph TD
    A[우선순위 판단 노드] --> B{심각도 체크}
    B -->|8점 이상| C[긴급 리포트 노드]
    B -->|4~7점| D[보통 리포트 노드]
    B -->|3점 이하| E[가벼운 리포트 노드]
    C --> F[END]
    D --> F
    E --> F
```

이렇게 그려보니, "심각도"라는 하나의 판단 기준이 프로젝트 전체 흐름을 좌우한다는 게
명확해집니다. 그래서 이 "심각도를 어떻게 매길지"가 프로젝트에서 가장 중요한 설계
포인트라는 걸 이 다이어그램을 그리면서 깨달았습니다.

## 설계 의도: 왜 3단계로 나눴나

처음엔 "위험 / 안전" 2단계로만 나누려고 했는데, 실제로 창업가 입장에서 생각해보니
"지금 당장 멈추고 고쳐야 하는 것"과 "나중에 여유 있을 때 고쳐도 되는 것"을 구분해주는
게 훨씬 실용적이라고 판단해 3단계로 늘렸습니다. (2단계면 "위험"이 너무 넓은 범위를
담아서, 사소한 것도 다 "위험"으로 뜨면 사용자가 무뎌질 수 있다고 봤습니다.)

## 헷갈렸던 부분 (트러블슈팅 메모)

- (예정) 라우팅 함수가 셋 중 어디에도 해당 안 되는 값을 반환하면 어떻게 되는지
  (에러가 나는지, 기본 경로로 빠지는지) 확인 필요
- (예정) 조건부 엣지 안에서 LLM을 다시 호출해서 판단해야 하는 경우도 있을지 — 지금은
  단순 숫자 비교라 문제 없지만, 나중에 더 복잡한 판단이 필요해지면 어떻게 처리할지 고민

## 다음 문서
- [04. Checkpoint / Persistence](./04-persistence-checkpoint.md) — 대화나 분석
  이력을 기억하게 만드는 법

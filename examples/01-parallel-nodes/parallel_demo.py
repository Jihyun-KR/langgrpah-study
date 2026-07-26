"""
02번 문서(State 관리)와 06번 문서(Multi-agent)에서 다룬 개념을 직접 확인하는 실습.

목표: START에서 여러 노드로 동시에 뻗어나가면(add_edge(START, ...)를 여러 번),
실제로 "동시에" 실행되는지 눈으로 확인한다.

방법: 각 노드가 3초씩 걸리는 작업(LLM 호출을 흉내낸 time.sleep)을 하게 만들고,
전체 실행 시간을 잰다.
  - 순차 실행이라면: 3초 x 4개 = 약 12초
  - 병렬 실행이라면: 약 3초 (가장 오래 걸리는 노드 하나만큼만 걸림)
"""

import time
from typing import TypedDict, List, Annotated
import operator
from langgraph.graph import StateGraph, START, END


class CodeCheckState(TypedDict):
    code: str
    # 여러 노드가 같은 키에 결과를 "누적"할 때는 reducer(operator.add)가 필요하다.
    # (02-state-management.md 에서 다룬 내용)
    logs: Annotated[List[str], operator.add]


def fake_llm_call(checker_name: str, seconds: float = 3.0) -> None:
    """실제 LLM 호출 대신, 시간이 걸리는 작업을 흉내낸다."""
    print(f"  [{checker_name}] 시작 ({time.strftime('%H:%M:%S')})")
    time.sleep(seconds)
    print(f"  [{checker_name}] 종료 ({time.strftime('%H:%M:%S')})")


def check_security(state: CodeCheckState) -> dict:
    fake_llm_call("보안 체커")
    return {"logs": ["보안 체커 완료"]}


def check_scalability(state: CodeCheckState) -> dict:
    fake_llm_call("확장성 체커")
    return {"logs": ["확장성 체커 완료"]}


def check_cost(state: CodeCheckState) -> dict:
    fake_llm_call("비용 체커")
    return {"logs": ["비용 체커 완료"]}


def check_maintainability(state: CodeCheckState) -> dict:
    fake_llm_call("유지보수 체커")
    return {"logs": ["유지보수 체커 완료"]}


def summarize(state: CodeCheckState) -> dict:
    print(f"  [종합 노드] 모인 로그: {state['logs']}")
    return {}


def build_graph():
    graph = StateGraph(CodeCheckState)

    graph.add_node("security", check_security)
    graph.add_node("scalability", check_scalability)
    graph.add_node("cost", check_cost)
    graph.add_node("maintainability", check_maintainability)
    graph.add_node("summarize", summarize)

    # START에서 4개 체커로 동시에 뻗어나감
    graph.add_edge(START, "security")
    graph.add_edge(START, "scalability")
    graph.add_edge(START, "cost")
    graph.add_edge(START, "maintainability")

    # 4개 체커가 모두 끝나야 summarize로 넘어감 (fan-in)
    graph.add_edge("security", "summarize")
    graph.add_edge("scalability", "summarize")
    graph.add_edge("cost", "summarize")
    graph.add_edge("maintainability", "summarize")

    graph.add_edge("summarize", END)

    return graph.compile()


if __name__ == "__main__":
    app = build_graph()

    print("=== 실행 시작 ===")
    start_time = time.time()

    result = app.invoke({"code": "여기에 분석할 코드...", "logs": []})

    elapsed = time.time() - start_time
    print("=== 실행 종료 ===")
    print(f"\n총 소요 시간: {elapsed:.1f}초")
    print(f"최종 로그: {result['logs']}")
    print("\n[결론] 4개 노드가 각각 3초씩 걸리는데, 총 소요시간이 12초에 훨씬")
    print("      못 미친다면 -> 실제로 병렬(동시)로 실행된 것이다.")

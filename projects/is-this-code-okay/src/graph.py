"""
is-this-code-okay 전체 그래프

  START ─┬─ security_checker ───────┐
         ├─ scalability_checker ────┤
         ├─ cost_checker ───────────┼─▶ merge ──(문제 있음?)──▶ translate ─▶ prioritize ─▶ END
         └─ maintainability_checker ┘            └─(없음)──────▶ all_clear ──────────────▶ END

사용한 LangGraph 개념
  - State + 리듀서(operator.add): 병렬 체커 4개의 결과를 덮어쓰지 않고 이어붙임   (docs/02)
  - 병렬 노드(fan-out / fan-in): START에서 4갈래로 나갔다가 merge에서 합류      (examples/01)
  - Conditional Edges: 문제가 하나도 없으면 번역/우선순위를 건너뜀               (docs/03)
  - Structured Output: 모든 LLM 응답을 Pydantic 스키마로 강제                    (examples/02)
"""
import operator
from typing import Annotated, List, TypedDict

from langgraph.graph import END, START, StateGraph

from checkers import FOCUS, make_checker
from llm import structured_call
from schemas import TranslationResult

CATEGORY_KO = {"security": "보안", "scalability": "확장성", "cost": "비용", "maintainability": "유지보수"}
MAX_ISSUES = 12   # 번역 비용을 아끼려고, 심각한 순서로 최대 12개까지만 리포트에 담는다


class State(TypedDict, total=False):
    code: str
    raw_issues: Annotated[List[dict], operator.add]   # 병렬 체커 결과가 여기로 모인다
    issues: List[dict]                                 # 정리된 문제 목록
    verdict: str


# ---------------------------------------------------------------------------
# 합류 노드: 정렬 + 중복 제거
# ---------------------------------------------------------------------------
def merge(state: State):
    seen, merged = set(), []
    order = list(CATEGORY_KO)
    for i in sorted(state.get("raw_issues", []),
                    key=lambda x: (-x["severity"], order.index(x["category"]), x["title"])):
        key = i["title"].strip().lower()
        if key in seen:           # 두 체커가 같은 문제를 잡은 경우 한 번만 남김
            continue
        seen.add(key)
        merged.append(i)
    return {"issues": merged[:MAX_ISSUES]}


def has_issues(state: State) -> str:
    return "translate" if state["issues"] else "all_clear"


# ---------------------------------------------------------------------------
# 번역 노드: 기술 판단 → 비개발자의 말
# ---------------------------------------------------------------------------
TRANSLATE_PROMPT = """당신은 코딩을 모르는 1인 창업가 옆에 앉은 친절한 개발자 친구입니다.
아래는 다른 리뷰어가 찾은 '기술적인' 문제 목록입니다. 각 문제를 창업가가 이해할 수 있게 옮겨주세요.

규칙:
- 전문 용어를 쓰지 마세요. 꼭 필요하면 괄호 안에 한 번만 적으세요. 예: "남의 데이터를 몰래 볼 수 있는 구멍(SQL 인젝션)"
- explanation에는 일상 비유를 하나 넣으세요. 예: "집 열쇠를 현관문에 꽂아둔 채 외출하는 것과 같아요"
- ask_developer는 개발자나 AI 코딩 도구에 그대로 복사해 보낼 수 있는 한두 문장 요청으로 쓰세요.
- 문제 번호(index)는 입력과 똑같이 유지하세요.

--- 문제 목록 ---
{issues}
"""


def translate(state: State):
    listing = "\n".join(
        f"[{n}] ({CATEGORY_KO[i['category']]}, 심각도 {i['severity']}) {i['title']}\n"
        f"    근거: {i['evidence']}\n    설명: {i['detail']}"
        for n, i in enumerate(state["issues"]))
    result = structured_call(TranslationResult, TRANSLATE_PROMPT.format(issues=listing), demo_key="translate",
                             demo_ctx=state["issues"])
    plain = {p.index: p for p in result.issues}
    issues = []
    for n, i in enumerate(state["issues"]):
        p = plain.get(n)
        issues.append({**i,
                       "headline": p.headline if p else i["title"],
                       "explanation": p.explanation if p else i["detail"],
                       "ask_developer": p.ask_developer if p else "개발자에게 이 부분을 확인해달라고 요청하세요."})
    return {"issues": issues}


# ---------------------------------------------------------------------------
# 우선순위 노드: 창업가 관점 규칙 (LLM 없음)
# ---------------------------------------------------------------------------
# 개발자는 코드 스타일도 중요하게 보지만, 창업가에게 가장 급한 건 '보안 사고'와 '비용 폭탄'이다.
# 그래서 같은 심각도라도 보안·비용 문제에는 +1점을 더해 먼저 보이게 한다.
# 이 판단은 LLM에 맡기지 않고 규칙으로 고정했다. 같은 코드면 언제 돌려도 같은 순서가 나와야
# 사용자가 결과를 믿을 수 있기 때문이다.
FOUNDER_WEIGHT = {"security": 1, "cost": 1, "scalability": 0, "maintainability": 0}


def bucket_of(issue: dict) -> str:
    score = issue["severity"] + FOUNDER_WEIGHT[issue["category"]]
    return "now" if score >= 9 else "soon" if score >= 6 else "later"


def prioritize(state: State):
    issues = [{**i, "bucket": bucket_of(i)} for i in state["issues"]]
    rank = {"now": 0, "soon": 1, "later": 2}
    issues.sort(key=lambda i: (rank[i["bucket"]], -(i["severity"] + FOUNDER_WEIGHT[i["category"]])))
    buckets = {i["bucket"] for i in issues}
    verdict = ("stop" if "now" in buckets else "fix_soon" if "soon" in buckets else "ok")
    return {"issues": issues, "verdict": verdict}


def all_clear(state: State):
    return {"issues": [], "verdict": "ok"}


# ---------------------------------------------------------------------------
# 그래프 조립
# ---------------------------------------------------------------------------
def build_graph():
    g = StateGraph(State)
    for cat in FOCUS:
        g.add_node(f"{cat}_checker", make_checker(cat))
        g.add_edge(START, f"{cat}_checker")
        g.add_edge(f"{cat}_checker", "merge")
    g.add_node("merge", merge)
    g.add_node("translate", translate)
    g.add_node("prioritize", prioritize)
    g.add_node("all_clear", all_clear)
    g.add_conditional_edges("merge", has_issues, {"translate": "translate", "all_clear": "all_clear"})
    g.add_edge("translate", "prioritize")
    g.add_edge("prioritize", END)
    g.add_edge("all_clear", END)
    return g.compile()

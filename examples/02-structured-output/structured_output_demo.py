"""
03번 문서(조건부 분기)에서 "심각도 점수(severity)를 보고 다음 노드로 라우팅한다"고
했는데, 이게 가능하려면 LLM이 항상 정해진 형식으로 답해야 한다. 이 실습은 그 이유를
직접 체감해보기 위한 것이다.

API 키 없이 진행하기 위해, "LLM이 이렇게 답했다고 가정하자"는 가짜 응답을 만들어서
비교한다. 실제 프로젝트에서는 이 가짜 응답 자리에 진짜 Claude API 호출이 들어간다.
"""

from pydantic import BaseModel, Field, ValidationError
from typing import Literal


# ---------------------------------------------------------------------------
# 1단계: LLM이 "자유 텍스트"로 답한다고 가정했을 때 생기는 문제
# ---------------------------------------------------------------------------

print("=" * 60)
print("1단계: 자유 텍스트로 답하면 어떤 문제가 생기는가")
print("=" * 60)

# 실제로는 이 자리에 Claude API 응답이 들어온다. 지금은 "LLM이 이렇게 답했다"고
# 가정한 가짜 응답 3개를 만들어본다. 같은 걸 물어봐도 매번 표현이 달라질 수 있다는
# 걸 보여주기 위함이다.
fake_free_text_responses = [
    "이 코드는 보안상 심각한 문제가 있습니다. 심각도는 매우 높습니다(9점 정도).",
    "Severity: 8/10 - API 키가 노출되어 있어 위험합니다.",
    "위험도 높음. 즉시 조치 필요.",
]

for i, resp in enumerate(fake_free_text_responses, 1):
    print(f"\n[가짜 응답 {i}] {resp}")
    # 03번 문서의 라우팅 함수는 state["severity_score"] >= 8 같은 "숫자 비교"를 한다.
    # 그런데 위 응답에서 숫자만 뽑아내려면 어떻게 해야 할까?
    print("  -> 여기서 '심각도 숫자'만 안정적으로 뽑아내려면? "
          "정규식으로 억지로 파싱해야 하고, 3번째 응답처럼 숫자가 아예 없는")
    print("     경우도 있어서 코드가 매번 깨지기 쉽다.")


# ---------------------------------------------------------------------------
# 2단계: Pydantic으로 "이 형식으로만 답해야 한다"는 스키마를 정의
# ---------------------------------------------------------------------------

print("\n" + "=" * 60)
print("2단계: Pydantic으로 형식을 강제하면?")
print("=" * 60)


class CodeIssue(BaseModel):
    """LLM이 반드시 이 형식으로만 답하도록 강제하는 스키마"""
    category: Literal["security", "scalability", "cost", "maintainability"]
    description: str = Field(description="쉬운 말로 풀어쓴 문제 설명")
    severity: int = Field(ge=1, le=10, description="심각도 1~10점")


# 실제 프로젝트에서는 Claude API를 "이 스키마 그대로 JSON으로만 답해"라고 강제해서
# 호출하면, 아래와 같은 형태의 딕셔너리가 안정적으로 돌아온다.
# (langchain-anthropic의 with_structured_output() 이 이 역할을 해준다 - 나중에
# 진짜 API 연동할 때 다룰 예정)
fake_structured_responses = [
    {"category": "security", "description": "API 키가 코드에 그대로 노출됨", "severity": 9},
    {"category": "cost", "description": "매 요청마다 비싼 모델을 호출하는 구조", "severity": 6},
    # 아래는 일부러 잘못된 형식을 넣어서, 검증이 실제로 걸러내는지 확인
    {"category": "security", "description": "뭔가 위험함", "severity": "매우 높음"},  # severity가 숫자가 아님
]

for i, resp in enumerate(fake_structured_responses, 1):
    print(f"\n[구조화된 응답 {i}] {resp}")
    try:
        issue = CodeIssue(**resp)
        print(f"  -> 검증 통과! severity={issue.severity} (int) "
              f"-> 03번 문서의 'severity >= 8' 비교가 안전하게 가능")
    except ValidationError as e:
        print(f"  -> 검증 실패! LLM이 형식을 어겼다는 걸 여기서 바로 잡아냄:")
        for err in e.errors():
            print(f"     - {err['loc']}: {err['msg']}")


print("\n" + "=" * 60)
print("[결론] 자유 텍스트는 매번 파싱 로직을 새로 짜야 하고 깨지기 쉽지만,")
print("       Pydantic 스키마로 강제하면 '형식이 틀렸다'는 것 자체를 코드가")
print("       바로 감지해서, 잘못된 데이터가 다음 노드(조건부 분기)로")
print("       넘어가는 걸 막아준다.")
print("=" * 60)

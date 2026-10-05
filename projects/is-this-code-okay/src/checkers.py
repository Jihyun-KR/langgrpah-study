"""
4개 체커 (보안 / 확장성 / 비용 / 유지보수)

처음엔 security_checker.py 하나로 시작했는데, 체커가 4개가 되니 프롬프트만 다르고
나머지 코드는 똑같았다. 그래서 '관점별 프롬프트'만 따로 두고, 노드는 make_checker()로
찍어내는 구조로 바꿨다. 새 관점(예: 개인정보)을 추가할 때도 프롬프트 하나만 쓰면 된다.

체커는 '정확한 기술 판단'만 한다. 쉬운 말 번역은 translate 노드의 일이다.
"""
from llm import structured_call
from schemas import CheckerResult

COMMON = """당신은 시니어 개발자로서 코드 리뷰를 합니다. 아래 코드를 '{focus}' 관점에서만 점검하세요.
다른 관점의 문제는 다른 리뷰어가 보니 적지 마세요.

확인할 것:
{points}

규칙:
- 실제로 코드에 근거가 있는 문제만 적으세요. 추측으로 문제를 만들지 마세요.
- 심각도 기준: 9~10 = 사고가 나면 돈/데이터를 잃는 수준, 6~8 = 사용자가 늘면 곧 터질 문제,
  3~5 = 불편하지만 급하지 않음, 1~2 = 취향 차이
- 문제가 없으면 빈 목록을 반환하세요.

--- 분석할 코드 ---
{code}
"""

FOCUS = {
    "security": ("보안", """- API 키, 비밀번호, 토큰이 코드에 그대로 노출되어 있는지
- 사용자 입력이 검증 없이 DB 쿼리, 파일 경로, 명령어에 들어가는지 (인젝션)
- 인증/권한 확인 없이 결제, 삭제 같은 민감한 작업을 하는지
- 디버그 모드 등 운영 환경에서 위험한 설정이 켜져 있는지"""),
    "scalability": ("확장성", """- 반복문 안에서 DB 쿼리나 외부 API를 호출하는지 (N+1 문제)
- 요청마다 DB 연결을 새로 만들고 닫지 않는지
- 전체 데이터를 한 번에 메모리로 불러오는지 (페이지네이션 없음)
- 느린 외부 호출이 요청 처리를 막는지"""),
    "cost": ("비용", """- 요청마다 비싼 AI 모델이나 유료 API를 호출하는지
- 같은 질문에도 매번 새로 호출하는지 (캐시 없음)
- 한 사용자가 무제한으로 호출할 수 있는지 (사용량 제한 없음)
- 응답 길이(max_tokens) 등 과금 단위를 필요 이상으로 크게 잡았는지"""),
    "maintainability": ("유지보수", """- 실패했을 때의 처리(예외 처리)가 없어서 오류 원인을 알기 어려운지
- 같은 코드가 여러 곳에 복사되어 있는지
- 설정값(모델명, URL, 파일 경로)이 코드 곳곳에 박혀 있는지
- 함수가 너무 많은 일을 하거나 이름만 봐서는 역할을 알 수 없는지"""),
}


def make_checker(category: str):
    focus, points = FOCUS[category]

    def checker(state):
        prompt = COMMON.format(focus=focus, points=points, code=state["code"])
        result = structured_call(CheckerResult, prompt, demo_key=category)
        # 병렬 노드 결과를 operator.add 리듀서로 합치기 위해 '리스트'로 반환한다 (01번 실습 참고)
        return {"raw_issues": [{**i.model_dump(), "category": category} for i in result.issues]}

    checker.__name__ = f"{category}_checker"
    return checker

"""
is-this-code-okay 프로젝트의 첫 번째 진짜 체커.

is-this-code-okay/projects/README.md의 아키텍처에서 "보안 체커" 노드에 해당한다.
02-structured-output 실습에서 검증한 것처럼, Claude에게 자유 텍스트가 아니라
SecurityCheckResult 스키마 형식으로만 답하도록 강제한다.

실행 전 준비물:
  1. .env 파일에 ANTHROPIC_API_KEY=sk-ant-... 저장돼 있어야 함
  2. pip install langchain-anthropic python-dotenv pydantic
"""

import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from schemas import SecurityCheckResult

# .env 파일에서 ANTHROPIC_API_KEY를 읽어와 환경변수로 등록
load_dotenv()

SECURITY_CHECK_PROMPT = """당신은 코딩을 잘 모르는 1인 창업가를 돕는 보안 점검 도우미입니다.
아래 코드에서 보안 문제를 찾아주세요.

특히 이런 것들을 확인하세요:
- API 키, 비밀번호, 토큰이 코드에 그대로 노출되어 있는지
- 사용자 입력을 그대로 DB 쿼리에 넣어서 SQL 인젝션 위험이 있는지
- 인증/권한 체크 없이 민감한 작업을 하는 부분이 있는지

찾은 문제는 반드시:
- 전문 용어를 쓰지 말고, 초등학생도 이해할 수 있게 설명하세요
  (예: "SQL Injection 취약점"이 아니라 "누군가 이 부분을 이용해서
  데이터베이스 내용을 몰래 훔쳐보거나 망가뜨릴 수 있어요")
- 심각도(1~10점)를 매기세요
- 사용자가 코딩을 몰라도 취할 수 있는 다음 행동을 알려주세요
  (예: "개발자에게 '이 부분에 환경변수 처리가 안 돼있는데 확인해달라'고 물어보세요")

문제가 없다면 빈 목록을 반환하세요.

--- 분석할 코드 ---
{code}
"""


def check_security(code: str) -> SecurityCheckResult:
    """코드를 받아서 보안 문제를 진단하고, 정해진 스키마 형태로 결과를 반환한다."""

    llm = ChatAnthropic(
        model="claude-sonnet-4-5-20250929",  # 필요시 최신 모델명으로 교체
        temperature=0,  # 보안 진단은 창의성보다 일관성이 중요해서 0으로 설정
    )

    # with_structured_output: 응답이 SecurityCheckResult 형식을 벗어나면
    # 여기서 자동으로 에러가 나거나 재시도된다 (02번 실습에서 확인한 검증 원리)
    structured_llm = llm.with_structured_output(SecurityCheckResult)

    prompt = SECURITY_CHECK_PROMPT.format(code=code)
    result = structured_llm.invoke(prompt)

    return result


if __name__ == "__main__":
    # 테스트용 샘플 코드: 일부러 보안 문제(API 키 노출)를 심어둠
    sample_code = """
import requests

STRIPE_API_KEY = "sk_live_51H8x9Y2eZvKYlo2C..."  # 실제로는 여기에 진짜 키가 있었다고 가정

def charge_customer(amount, customer_email):
    response = requests.post(
        "https://api.stripe.com/v1/charges",
        headers={"Authorization": f"Bearer {STRIPE_API_KEY}"},
        data={"amount": amount, "email": customer_email}
    )
    return response.json()
"""

    print("=== 보안 체커 실행 중 ===")
    result = check_security(sample_code)

    if not result.issues:
        print("발견된 보안 문제가 없습니다.")
    else:
        for i, issue in enumerate(result.issues, 1):
            print(f"\n[문제 {i}] 심각도: {issue.severity}/10")
            print(f"설명: {issue.description}")
            print(f"다음 행동: {issue.next_action}")

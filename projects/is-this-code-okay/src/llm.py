"""
LLM 호출을 한 곳에 모아둔 파일.

- 실제 모드: Claude API + with_structured_output (02번 실습에서 검증한 방식)
- 데모 모드: API 키 없이도 그래프 전체 흐름을 확인할 수 있도록, 미리 적어둔 응답을 돌려준다.
  (포트폴리오 시연, 그래프 구조 테스트용. 실제 진단은 꼭 실제 모드로!)
"""
import os

from dotenv import load_dotenv

load_dotenv()

DEMO = os.getenv("DEMO_MODE", "0") == "1"
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929")


def structured_call(schema, prompt: str, demo_key: str, demo_ctx=None):
    """schema 형식으로만 답하도록 강제해서 LLM을 호출한다."""
    if DEMO:
        from demo_responses import DEMO_RESPONSES
        canned = DEMO_RESPONSES[demo_key]
        return schema.model_validate(canned(demo_ctx) if callable(canned) else canned)

    from langchain_anthropic import ChatAnthropic
    llm = ChatAnthropic(model=MODEL, temperature=0)   # 진단은 창의성보다 일관성이 중요
    return llm.with_structured_output(schema).invoke(prompt)

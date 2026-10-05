"""
02-structured-output 실습에서 검증했던 스키마를 실제 프로젝트용으로 옮겨온 것.
모든 노드가 이 형식으로만 답하도록 강제한다.

역할 분리 (README '설계 의도' 참고)
  - 체커 노드   : 정확한 '기술적 판단'만 한다 → TechnicalIssue
  - 번역 노드   : 그 판단을 비개발자의 말로 옮긴다 → PlainIssue
  - 우선순위 노드: 창업가 관점의 규칙으로 '언제 고칠지' 정한다 (LLM 없이 규칙 기반)
"""
from typing import List, Literal

from pydantic import BaseModel, Field

Category = Literal["security", "scalability", "cost", "maintainability"]
Bucket = Literal["now", "soon", "later"]


# ---------------------------------------------------------------------------
# 기존 보안 체커(security_checker.py)용 스키마 — 첫 데모 기록을 위해 그대로 둔다
# ---------------------------------------------------------------------------
class CodeIssue(BaseModel):
    """체커 하나가 발견한 문제 하나 (첫 데모 버전)"""
    description: str = Field(description="전문 용어 없이, 코딩을 모르는 사람도 이해할 수 있는 쉬운 말로 문제를 설명")
    severity: int = Field(ge=1, le=10, description="심각도 1~10점. 8점 이상은 '지금 당장 고쳐야 하는' 수준")
    next_action: str = Field(description="사용자(비개발자)가 다음에 뭘 하면 좋을지 구체적 행동 제안")


class SecurityCheckResult(BaseModel):
    issues: List[CodeIssue] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# 1단계: 체커 노드 출력 (기술적 판단)
# ---------------------------------------------------------------------------
class TechnicalIssue(BaseModel):
    title: str = Field(description="문제를 한 줄로 요약한 기술적 제목 (전문 용어 사용 가능)")
    evidence: str = Field(description="문제가 되는 코드 부분을 짧게 인용하거나 몇 번째 줄인지")
    detail: str = Field(description="왜 문제인지 기술적으로 정확하게 설명")
    severity: int = Field(ge=1, le=10, description="심각도 1~10점")


class CheckerResult(BaseModel):
    issues: List[TechnicalIssue] = Field(default_factory=list, description="발견한 문제. 없으면 빈 리스트")


# ---------------------------------------------------------------------------
# 2단계: 번역 노드 출력 (쉬운 말)
# ---------------------------------------------------------------------------
class PlainIssue(BaseModel):
    index: int = Field(description="입력으로 받은 문제 번호 그대로")
    headline: str = Field(description="비개발자가 한눈에 알아듣는 한 줄 제목")
    explanation: str = Field(description="전문 용어 없이, 일상 비유를 하나 넣어 2~3문장으로 설명")
    ask_developer: str = Field(description="개발자나 AI에게 그대로 복사해서 보낼 수 있는 요청 문장")


class TranslationResult(BaseModel):
    issues: List[PlainIssue]

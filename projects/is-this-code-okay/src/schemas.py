"""
02-structured-output 실습에서 검증했던 스키마를 실제 프로젝트용으로 옮겨온 것.
모든 체커(보안/비용/확장성/유지보수)가 이 형식으로만 답하도록 강제한다.
"""

from pydantic import BaseModel, Field
from typing import Literal, List


class CodeIssue(BaseModel):
    """체커 하나가 발견한 문제 하나"""
    description: str = Field(
        description="전문 용어 없이, 코딩을 모르는 사람도 이해할 수 있는 쉬운 말로 문제를 설명"
    )
    severity: int = Field(
        ge=1, le=10,
        description="심각도 1~10점. 8점 이상은 '지금 당장 고쳐야 하는' 수준"
    )
    next_action: str = Field(
        description="사용자(비개발자)가 다음에 뭘 하면 좋을지, 예를 들어 "
                    "'개발자에게 이렇게 물어보세요' 같은 구체적 행동 제안"
    )


class SecurityCheckResult(BaseModel):
    """보안 체커의 최종 출력 형식"""
    issues: List[CodeIssue] = Field(
        default_factory=list,
        description="발견된 보안 문제 목록. 문제가 없으면 빈 리스트"
    )

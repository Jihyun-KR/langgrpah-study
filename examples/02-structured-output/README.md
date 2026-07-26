# 02. 구조화된 출력 (Structured Output)

03번 문서(조건부 분기)에서 "심각도 점수를 보고 다음 노드로 라우팅한다"고 했는데,
이게 가능하려면 LLM 응답이 항상 예측 가능한 형식이어야 합니다. 이 실습에서 그
이유를 직접 확인했습니다.

API 키 없이 진행하기 위해, "LLM이 이렇게 답했다"는 가짜 응답을 만들어서 비교했습니다.

## 실행 방법

```bash
pip install pydantic
python structured_output_demo.py
```

## 실행 결과 요약

### 1단계: 자유 텍스트로 답하면?

```
[가짜 응답 1] 이 코드는 보안상 심각한 문제가 있습니다. 심각도는 매우 높습니다(9점 정도).
[가짜 응답 2] Severity: 8/10 - API 키가 노출되어 있어 위험합니다.
[가짜 응답 3] 위험도 높음. 즉시 조치 필요.
```

같은 질문에 대한 답인데도 표현 방식이 매번 다릅니다. 여기서 "심각도 숫자"만 뽑아내려면
정규식을 짜야 하는데, 3번째 응답처럼 숫자가 아예 없는 경우도 있어서 이 파싱 로직이
쉽게 깨집니다.

### 2단계: Pydantic으로 스키마를 강제하면?

```python
class CodeIssue(BaseModel):
    category: Literal["security", "scalability", "cost", "maintainability"]
    description: str
    severity: int = Field(ge=1, le=10)
```

```
[구조화된 응답 1] {'category': 'security', ..., 'severity': 9}
  -> 검증 통과! severity=9 (int)

[구조화된 응답 3] {'category': 'security', ..., 'severity': '매우 높음'}
  -> 검증 실패! LLM이 형식을 어겼다는 걸 여기서 바로 잡아냄:
     - ('severity',): Input should be a valid integer, unable to parse string as an integer
```

**핵심 확인 사항**: `severity`에 숫자가 아닌 문자열("매우 높음")을 일부러 넣어봤더니,
Pydantic이 이걸 바로 에러로 잡아냈습니다. 이게 없었다면 이 잘못된 값이 그대로
03번 문서의 조건부 분기 로직(`severity >= 8`)까지 넘어가서, 비교 자체가 터지거나
예상 못한 동작을 했을 겁니다.

## 여기서 배운 것

- **자유 텍스트 응답의 문제**: LLM이 "그럴듯하게" 답하긴 하지만, 매번 표현이
  달라서 안정적으로 값을 추출하기 어렵다. 실제 프로젝트에서 이 방식으로 갔다면
  "가끔 파싱이 안 되는 버그"에 계속 시달렸을 것 같다.
- **구조화된 출력의 역할**: 단순히 "깔끔하게 정리해준다"가 아니라, **"형식이 틀린
  데이터가 애초에 다음 단계로 못 넘어가게 막아주는 안전장치"**라는 걸 체감했다.
  이건 03번 문서(조건부 분기)의 신뢰성과 직결되는 부분이다.
- (실제 연동 시 확인할 것) 진짜 Claude API를 쓸 때는 `langchain-anthropic`의
  `with_structured_output()`을 쓰면 이 스키마를 자동으로 강제할 수 있다고 하는데,
  API 키를 발급받은 뒤 실제로 붙여보고 이 문서를 갱신할 예정.

## 다음 단계

이제 이론(01~06)과 필요한 실습(병렬 노드, 구조화된 출력)이 준비됐으니,
`projects/is-this-code-okay/src/`에서 실제 구현을 시작할 차례입니다.

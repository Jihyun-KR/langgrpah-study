# LangGraph Study

AI 기획자/예비 창업가 관점에서 LangGraph를 공부하며 정리한 저장소입니다.
이론 정리와, 실제로 제가 쓰려고 만드는 프로젝트를 함께 담고 있습니다.

## 왜 이 저장소를 만들었나

저는 개발자가 아니라 AI 기획을 하고 취업 / 창업준비생입니다. AI로 코드를 짜는 건 쉬워졌지만,
그 코드가 안전한지, 나중에 문제가 될지 판단할 지식은 없었습니다.
이 문제를 직접 풀어보면서 LangGraph도 함께 배우기로 했습니다.

## 학습 로드맵 (docs/)

| 순서 | 문서 | 상태 |
|---|---|---|
| 01 | [기본 개념 (StateGraph, Node, Edge)](./docs/01-basics.md) | ✅ |
| 02 | [State 관리 방식](./docs/02-state-management.md) | ✅ |
| 03 | [조건부 분기 (Conditional Edges)](./docs/03-conditional-edges.md) | ✅ |
| 04 | [Checkpoint / Persistence](./docs/04-persistence-checkpoint.md) | ✅ |
| 05 | [Human-in-the-loop](./docs/05-human-in-the-loop.md) | ✅ |
| 06 | [Multi-agent](./docs/06-multi-agent.md) | ✅ |

## 실습 코드 (examples/)

이론을 검증하기 위한 작은 코드 조각들입니다. 프로젝트에 실제로 쓰이는 개념 위주로 구성했습니다.

## 핵심 프로젝트 (projects/)

### [is-this-code-okay](./projects/is-this-code-okay/)

> "AI가 짜준 이 코드, 그대로 배포해도 되는 걸까?"

코딩을 잘 모르는 창업가/기획자가, AI가 생성한 코드를 보고 **위험 요소를 쉬운 말로 판단**할 수 있게
도와주는 도구입니다. 제가 실제로 사용하려고 만드는 프로젝트입니다.

자세한 기획 배경과 아키텍처는 [프로젝트 README](./projects/is-this-code-okay/README.md)에서 확인하세요.

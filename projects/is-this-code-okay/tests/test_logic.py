"""
LLM 없이 그래프의 '규칙' 부분만 검증하는 테스트.
실행: cd src && python -m pytest ../tests  (또는 python ../tests/test_logic.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import checkers  # noqa: E402
import graph  # noqa: E402
from schemas import CheckerResult  # noqa: E402


def issue(cat, sev, title="t"):
    return {"category": cat, "severity": sev, "title": title, "evidence": "", "detail": ""}


def test_merge_sorts_and_dedupes():
    out = graph.merge({"raw_issues": [issue("cost", 5, "A"), issue("security", 9, "B"), issue("scalability", 7, "b")]})
    assert [i["title"] for i in out["issues"]] == ["B", "A"]   # 'B'와 'b'는 같은 문제로 보고 하나만 남김


def test_founder_weight():
    # 같은 심각도 8이라도 보안은 '지금 당장', 유지보수는 '이번 달'
    assert graph.bucket_of(issue("security", 8)) == "now"
    assert graph.bucket_of(issue("maintainability", 8)) == "soon"
    assert graph.bucket_of(issue("maintainability", 4)) == "later"


def test_clean_code_skips_translation(monkeypatch=None):
    # 체커가 아무 문제도 못 찾으면 번역/우선순위를 건너뛰고 all_clear로 가야 한다
    checkers.structured_call = lambda schema, prompt, demo_key, demo_ctx=None: CheckerResult(issues=[])
    called = []
    graph.structured_call = lambda *a, **k: called.append(1)
    result = graph.build_graph().invoke({"code": "print('hello')"})
    assert result["verdict"] == "ok" and result["issues"] == [] and not called


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("✅", name)

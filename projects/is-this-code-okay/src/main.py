"""
사용법
  python main.py ../samples/payment_app.py           # 실제 진단 (.env에 ANTHROPIC_API_KEY 필요)
  DEMO_MODE=1 python main.py ../samples/payment_app.py   # API 키 없이 흐름 시연
결과는 화면에 출력되고, 같은 폴더에 report.md 로도 저장된다.
"""
import sys
from pathlib import Path

from graph import build_graph
from report import render


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = Path(sys.argv[1])
    code = path.read_text(encoding="utf-8")

    print("🔍 보안 · 확장성 · 비용 · 유지보수를 동시에 살펴보는 중...\n")
    result = build_graph().invoke({"code": code})
    md = render(result, path.name)
    Path("report.md").write_text(md, encoding="utf-8")
    print(md)
    print("\n📄 report.md 로 저장했어요.")


if __name__ == "__main__":
    main()

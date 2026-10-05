"""진단 결과를 비개발자가 읽기 쉬운 마크다운 리포트로 만든다."""
from graph import CATEGORY_KO

VERDICT = {
    "stop": "🛑 배포 전에 꼭 고쳐야 할 문제가 있어요",
    "fix_soon": "⚠️ 배포는 가능하지만, 이번 달 안에 고쳐주세요",
    "ok": "✅ 큰 문제는 보이지 않아요. 배포해도 괜찮아요",
}
BUCKET = {
    "now": ("🔴 지금 당장", "배포 전에 고치세요. 그대로 두면 돈이나 데이터를 잃을 수 있어요."),
    "soon": ("🟡 이번 달 안에", "사용자가 늘어나면 문제가 될 수 있어요."),
    "later": ("🟢 여유 있을 때", "급하진 않지만, 고쳐두면 나중에 편해요."),
}


def render(result: dict, filename: str = "코드") -> str:
    issues = result.get("issues", [])
    lines = [f"# 이 코드, 괜찮을까? — {filename}", "", f"## {VERDICT[result['verdict']]}", ""]
    if not issues:
        lines.append("보안·확장성·비용·유지보수 네 가지 관점에서 살펴봤고, 눈에 띄는 문제가 없었어요.")
        return "\n".join(lines)

    counts = {b: sum(1 for i in issues if i["bucket"] == b) for b in BUCKET}
    lines.append(" · ".join(f"{BUCKET[b][0]} {n}개" for b, n in counts.items() if n))
    for b, (title, desc) in BUCKET.items():
        group = [i for i in issues if i["bucket"] == b]
        if not group:
            continue
        lines += ["", f"## {title}", f"_{desc}_", ""]
        for i in group:
            lines += [
                f"### {i['headline']}",
                f"`{CATEGORY_KO[i['category']]}` `심각도 {i['severity']}/10`",
                "",
                i["explanation"],
                "",
                f"> 💬 **이렇게 요청해보세요:** {i['ask_developer']}",
                "",
                f"<details><summary>개발자용 상세</summary>\n\n**{i['title']}**  \n근거: `{i['evidence']}`  \n{i['detail']}\n</details>",
                "",
            ]
    return "\n".join(lines)

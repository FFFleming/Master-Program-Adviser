from __future__ import annotations

from .schemas import MatchResponse, ProgramMatch


def render_match(match: ProgramMatch) -> str:
    sections = [
        f"## {match.school} - {match.name}",
        f"- 类型：{match.category}",
        f"- 匹配度：{match.score}/100",
        f"- 课程方向：{'、'.join(match.course_tags)}",
        "",
        "### 匹配优势",
        "\n".join(f"- {item}" for item in match.matched_strengths),
        "",
        "### 能力差距",
        "\n".join(f"- {item}" for item in match.gaps),
        "",
        "### 申请风险",
        "\n".join(f"- {item}" for item in match.risks),
        "",
        "### 准备计划",
        "\n".join(f"- {item}" for item in match.plan),
    ]
    return "\n".join(sections)


def render_response(response: MatchResponse) -> str:
    body = ["# 硕士项目匹配分析报告", "", response.summary, ""]
    for match in response.matches:
        body.append(render_match(match))
        body.append("")
    return "\n".join(body).strip() + "\n"

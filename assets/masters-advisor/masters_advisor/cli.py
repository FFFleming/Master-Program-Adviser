from __future__ import annotations

import argparse
import json
from pathlib import Path

from .analyzer import score_program, summarize
from .report import render_response
from .schemas import ApplicantProfile, MatchResponse, ProgramCreate
from .store import ProgramStore
from .url_reader import safe_program_from_url


def load_profile(path: str | None) -> ApplicantProfile:
    if not path:
        return ApplicantProfile(
            major="电子工程",
            courses="机器学习、工程算法、数学与编程、电路分析、硬件设计",
            projects="Ramulator2 LLM 推理访存仿真、Python 自动化实验、Arduino 嵌入式项目",
            skills="Python, C, MATLAB, CAD, Vibe Coding, Linux 基础",
            language_score="IELTS 6.5",
            target_direction="AI 应用、AI 产品、数据分析",
            region_preference="UK",
            budget_preference="medium",
        )
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return ApplicantProfile(**data)


def load_program_file(path: str) -> list[ProgramCreate]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = [data]
    return [ProgramCreate(**item) for item in data]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze master's programs against an applicant profile.")
    parser.add_argument("--profile", help="JSON file containing applicant profile fields.")
    parser.add_argument("--program-file", action="append", default=[], help="JSON file containing one or more programs.")
    parser.add_argument("--program-url", action="append", default=[], help="Master program web page URL to fetch and analyze.")
    parser.add_argument("--region", default="unknown", help="Region value used for URL-created programs.")
    parser.add_argument("--tuition-level", default="medium", choices=["low", "medium", "high"], help="Tuition level used for URL-created programs.")
    parser.add_argument("--out", help="Write Markdown report to this path.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    profile = load_profile(args.profile)
    local_store = ProgramStore()

    for file_path in args.program_file:
        for program in load_program_file(file_path):
            local_store.add(program)

    for url in args.program_url:
        program, warning = safe_program_from_url(url, region=args.region, tuition_level=args.tuition_level)
        local_store.add(program)
        if warning:
            print(f"[warning] {url}: {warning}")

    matches = [score_program(program, profile) for program in local_store.programs.values()]
    matches.sort(key=lambda item: item.score, reverse=True)
    response = MatchResponse(matches=matches, summary=summarize(matches))
    report = render_response(response)

    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(report, encoding="utf-8")
    else:
        print(report)


if __name__ == "__main__":
    main()

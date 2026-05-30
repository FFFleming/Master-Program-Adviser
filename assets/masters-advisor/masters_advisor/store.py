from __future__ import annotations

import json
import os
from pathlib import Path
from uuid import uuid4

from .analyzer import TAG_NAMES, extract_tags
from .llm import summarize_program_with_llm
from .schemas import ProgramCreate, ProgramOut


DEFAULT_STORAGE_PATH = Path(__file__).resolve().parents[1] / "data" / "programs.json"


def default_storage_path() -> Path:
    configured = os.getenv("MASTERS_ADVISOR_PROGRAM_STORE")
    if configured:
        return Path(configured)
    return DEFAULT_STORAGE_PATH


class ProgramStore:
    def __init__(self, storage_path: str | Path | None = None) -> None:
        self.storage_path = Path(storage_path) if storage_path else default_storage_path()
        self.programs: dict[str, ProgramOut] = {}
        if not self.load():
            self.seed()

    def add(
        self,
        payload: ProgramCreate,
        program_id: str | None = None,
        use_llm: bool = False,
        persist: bool = True,
    ) -> ProgramOut:
        program_id = program_id or f"program-{uuid4().hex[:8]}"
        text = " ".join([payload.name, payload.courses, payload.requirements, payload.career_focus])
        tags = extract_tags(text)
        program = ProgramOut(id=program_id, course_tags=tags, summary=make_summary(payload, tags, use_llm), **payload.model_dump())
        self.programs[program_id] = program
        if persist:
            self.save()
        return program

    def replace(self, program_id: str, payload: ProgramCreate, use_llm: bool = False) -> ProgramOut:
        return self.add(payload, program_id=program_id, use_llm=use_llm)

    def find_duplicate(self, payload: ProgramCreate) -> ProgramOut | None:
        incoming_url = normalize(payload.source_url)
        incoming_identity = program_identity(payload.school, payload.name)
        for program in self.programs.values():
            if incoming_url and normalize(program.source_url) == incoming_url:
                return program
            if program_identity(program.school, program.name) == incoming_identity:
                return program
        return None

    def seed(self) -> None:
        if self.programs:
            return
        samples = [
            ProgramCreate(
                school="Imperial College London",
                name="AI Applications and Innovation",
                region="UK",
                tuition_level="high",
                courses="Machine Learning, AI product innovation, applied AI project, data analysis, responsible AI",
                requirements="Programming background, mathematics foundation, interest in AI applications",
                career_focus="AI product, applied machine learning, innovation project",
            ),
            ProgramCreate(
                school="University College London",
                name="Data Science and Machine Learning",
                region="UK",
                tuition_level="high",
                courses="Statistics, machine learning, deep learning, database, data mining, visualisation",
                requirements="Strong mathematics, Python, statistics and programming experience",
                career_focus="data scientist, ML engineer, analytics",
            ),
            ProgramCreate(
                school="University of Edinburgh",
                name="Computer Science",
                region="UK",
                tuition_level="medium",
                courses="Algorithms, operating systems, database, distributed systems, software engineering",
                requirements="Computer science foundation, programming, algorithms",
                career_focus="software engineer, systems engineer",
            ),
            ProgramCreate(
                school="King's College London",
                name="Robotics and Intelligent Systems",
                region="UK",
                tuition_level="medium",
                courses="Robotics, embedded systems, control, computer vision, machine learning",
                requirements="Engineering, mathematics, programming and hardware background",
                career_focus="robotics, intelligent hardware, autonomous systems",
            ),
        ]
        for sample in samples:
            self.add(sample, persist=False)
        self.save()

    def load(self) -> bool:
        if not self.storage_path.exists():
            return False
        try:
            raw = json.loads(self.storage_path.read_text(encoding="utf-8"))
            items = raw["programs"] if isinstance(raw, dict) else raw
            self.programs = {item["id"]: ProgramOut(**item) for item in items}
        except (OSError, KeyError, TypeError, ValueError):
            self.programs = {}
            return False
        return bool(self.programs)

    def save(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": 1,
            "programs": [program.model_dump() for program in self.programs.values()],
        }
        temp_path = self.storage_path.with_suffix(f"{self.storage_path.suffix}.tmp")
        temp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        temp_path.replace(self.storage_path)


def normalize(value: str) -> str:
    return " ".join(value.strip().lower().split())


def program_identity(school: str, name: str) -> str:
    return f"{normalize(school)}::{normalize(name)}"


def make_summary(payload: ProgramCreate, tags: list[str], use_llm: bool = False) -> str:
    labels = "、".join(TAG_NAMES.get(tag, tag) for tag in tags[:3])
    course_part = compact(payload.courses, 120)
    requirement_part = compact(payload.requirements, 90)
    career_part = compact(payload.career_focus, 70)
    pieces = [f"方向：{labels or 'AI 应用'}。", f"课程重点：{course_part}"]
    if requirement_part:
        pieces.append(f"申请要求：{requirement_part}")
    if career_part:
        pieces.append(f"职业导向：{career_part}")
    fallback = " ".join(pieces)
    if not use_llm:
        return fallback
    return summarize_program_with_llm(payload, tags, fallback)


def compact(text: str, limit: int) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit].rstrip() + "..."


store = ProgramStore()

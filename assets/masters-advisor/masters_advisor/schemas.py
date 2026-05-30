from __future__ import annotations

from pydantic import BaseModel, Field


class ProgramCreate(BaseModel):
    school: str = Field(min_length=2, max_length=120)
    name: str = Field(min_length=2, max_length=160)
    region: str = Field(default="UK", max_length=80)
    tuition_level: str = Field(default="medium", max_length=40)
    courses: str = Field(min_length=10)
    requirements: str = Field(min_length=10)
    career_focus: str = Field(default="", max_length=400)
    source_url: str = ""


class ProgramOut(ProgramCreate):
    id: str
    course_tags: list[str]
    summary: str = ""


class ApplicantProfile(BaseModel):
    major: str = Field(default="", max_length=120)
    courses: str = Field(default="")
    projects: str = Field(default="")
    skills: str = Field(default="")
    language_score: str = Field(default="")
    target_direction: str = Field(default="")
    region_preference: str = Field(default="")
    budget_preference: str = Field(default="")


class MatchRequest(BaseModel):
    profile: ApplicantProfile
    program_ids: list[str] = Field(default_factory=list)
    use_llm: bool = False


class ProgramMatch(BaseModel):
    program_id: str
    school: str
    name: str
    category: str
    score: int
    course_tags: list[str]
    matched_strengths: list[str]
    gaps: list[str]
    risks: list[str]
    plan: list[str]


class MatchResponse(BaseModel):
    matches: list[ProgramMatch]
    summary: str


class UrlProgramRequest(BaseModel):
    url: str = Field(min_length=8)
    region: str = "unknown"
    tuition_level: str = "medium"
    replace_existing: bool = False
    allow_fallback: bool = False
    use_llm: bool = False


class TextProgramRequest(BaseModel):
    school: str = Field(min_length=2, max_length=120)
    name: str = Field(min_length=2, max_length=160)
    region: str = "unknown"
    tuition_level: str = "medium"
    source_url: str = ""
    text: str = Field(min_length=30)
    replace_existing: bool = False
    use_llm: bool = False

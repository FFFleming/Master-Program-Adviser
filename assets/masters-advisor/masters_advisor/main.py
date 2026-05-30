from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .analyzer import score_program, summarize
from .llm import deepseek_config, llm_enabled, summarize_matches_with_llm
from .schemas import ApplicantProfile, MatchRequest, MatchResponse, ProgramCreate, ProgramOut, TextProgramRequest, UrlProgramRequest
from .store import store
from .url_reader import program_from_text, safe_program_from_url


app = FastAPI(title="Masters Advisor", version="0.1.0")
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/llm-status")
def llm_status() -> dict[str, str | bool]:
    config = deepseek_config()
    return {
        "enabled": llm_enabled(),
        "provider": "deepseek",
        "model": config["model"],
        "base_url": config["base_url"],
    }


@app.get("/api/programs")
def list_programs() -> list[ProgramOut]:
    return list(store.programs.values())


@app.post("/api/programs", status_code=201)
def create_program(payload: ProgramCreate) -> dict[str, ProgramOut]:
    duplicate = store.find_duplicate(payload)
    if duplicate:
        return {"program": store.replace(duplicate.id, payload)}
    return {"program": store.add(payload)}


@app.post("/api/programs/from-url", status_code=201)
def create_program_from_url(payload: UrlProgramRequest) -> dict[str, ProgramOut | str | bool | None]:
    program, warning = safe_program_from_url(
        payload.url,
        region=payload.region,
        tuition_level=payload.tuition_level,
        use_llm=payload.use_llm,
    )
    if warning and not payload.allow_fallback:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "url read failed",
                "warning": warning,
                "candidate": program.model_dump(),
            },
        )
    duplicate = store.find_duplicate(program)
    if duplicate and not payload.replace_existing:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "duplicate program",
                "existing": duplicate.model_dump(),
                "candidate": program.model_dump(),
                "warning": warning,
            },
        )
    if duplicate:
        return {"program": store.replace(duplicate.id, program, use_llm=payload.use_llm), "warning": warning, "replaced": True}
    return {"program": store.add(program, use_llm=payload.use_llm), "warning": warning, "replaced": False}


@app.post("/api/programs/from-text", status_code=201)
def create_program_from_text(payload: TextProgramRequest) -> dict[str, ProgramOut | bool]:
    program = program_from_text(
        school=payload.school,
        name=payload.name,
        text=payload.text,
        region=payload.region,
        tuition_level=payload.tuition_level,
        source_url=payload.source_url,
        use_llm=payload.use_llm,
    )
    duplicate = store.find_duplicate(program)
    if duplicate and not payload.replace_existing:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "duplicate program",
                "existing": duplicate.model_dump(),
                "candidate": program.model_dump(),
            },
        )
    if duplicate:
        return {"program": store.replace(duplicate.id, program, use_llm=payload.use_llm), "replaced": True}
    return {"program": store.add(program, use_llm=payload.use_llm), "replaced": False}


@app.post("/api/match")
def match_programs(payload: MatchRequest) -> MatchResponse:
    if profile_is_empty(payload.profile):
        return MatchResponse(matches=[], summary="请输入背景资料")
    selected_ids = payload.program_ids or list(store.programs.keys())
    missing = [program_id for program_id in selected_ids if program_id not in store.programs]
    if missing:
        raise HTTPException(status_code=404, detail=f"program not found: {missing[0]}")
    matches = [score_program(store.programs[program_id], payload.profile) for program_id in selected_ids]
    matches.sort(key=lambda item: item.score, reverse=True)
    fallback = summarize(matches)
    summary = summarize_matches_with_llm(payload.profile, matches, fallback) if payload.use_llm else fallback
    return MatchResponse(matches=matches, summary=summary)


def profile_is_empty(profile: ApplicantProfile) -> bool:
    return not any(
        [
            profile.major.strip(),
            profile.courses.strip(),
            profile.projects.strip(),
            profile.skills.strip(),
            profile.language_score.strip(),
            profile.target_direction.strip(),
            profile.region_preference.strip(),
            profile.budget_preference.strip(),
        ]
    )

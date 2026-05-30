from fastapi.testclient import TestClient

from masters_advisor.llm import extract_program_with_llm, parse_json_object, summarize_matches_with_llm, summarize_program_with_llm
from masters_advisor.main import app
from masters_advisor.schemas import ApplicantProfile, ProgramCreate, ProgramMatch


def test_parse_json_object_from_wrapped_text() -> None:
    data = parse_json_object('```json\n{"courses": "Machine learning"}\n```')
    assert data == {"courses": "Machine learning"}


def test_llm_status_endpoint_without_key() -> None:
    client = TestClient(app)
    response = client.get("/api/llm-status")
    assert response.status_code == 200
    data = response.json()
    assert data["provider"] == "deepseek"
    assert "enabled" in data


def test_program_extract_uses_cache(monkeypatch, tmp_path) -> None:
    calls = 0

    def fake_chat_completion(messages, *, json_mode=False, timeout=45):
        nonlocal calls
        calls += 1
        return '{"school":"Example University","name":"AI MSc","courses":"Machine learning modules","requirements":"Programming background","career_focus":"AI engineer"}'

    monkeypatch.setenv("MASTERS_ADVISOR_CACHE_DIR", str(tmp_path))
    monkeypatch.setattr("masters_advisor.llm.chat_completion", fake_chat_completion)

    first = extract_program_with_llm(
        school="Example University",
        name="AI MSc",
        text="Course content about machine learning and programming." * 20,
        region="UK",
        tuition_level="medium",
        source_url="https://example.edu/ai",
    )
    second = extract_program_with_llm(
        school="Example University",
        name="AI MSc",
        text="Course content about machine learning and programming." * 20,
        region="UK",
        tuition_level="medium",
        source_url="https://example.edu/ai",
    )

    assert first == second
    assert calls == 1


def test_summary_helpers_use_cache(monkeypatch, tmp_path) -> None:
    calls = 0

    def fake_chat_completion(messages, *, json_mode=False, timeout=45):
        nonlocal calls
        calls += 1
        return f"summary {calls}"

    monkeypatch.setenv("MASTERS_ADVISOR_CACHE_DIR", str(tmp_path))
    monkeypatch.setattr("masters_advisor.llm.chat_completion", fake_chat_completion)

    program = ProgramCreate(
        school="Example University",
        name="AI MSc",
        region="UK",
        courses="Machine learning modules",
        requirements="Programming background",
        career_focus="AI engineer",
    )
    first_program_summary = summarize_program_with_llm(program, ["ai_cs"], "fallback")
    second_program_summary = summarize_program_with_llm(program, ["ai_cs"], "fallback")

    profile = ApplicantProfile(major="Computer Science")
    matches = [
        ProgramMatch(
            program_id="program-1",
            school="Example University",
            name="AI MSc",
            category="匹配",
            score=88,
            course_tags=["AI / 计算机 / 软件"],
            matched_strengths=["编程基础"],
            gaps=["继续强化项目表达"],
            risks=["整体风险可控"],
            plan=["整理课程对应关系"],
        )
    ]
    first_match_summary = summarize_matches_with_llm(profile, matches, "fallback")
    second_match_summary = summarize_matches_with_llm(profile, matches, "fallback")

    assert first_program_summary == second_program_summary == "summary 1"
    assert first_match_summary == second_match_summary == "summary 2"
    assert calls == 2

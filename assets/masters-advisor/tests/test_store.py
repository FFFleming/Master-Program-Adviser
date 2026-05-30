from masters_advisor.schemas import ProgramCreate
from masters_advisor.store import ProgramStore


def test_duplicate_by_source_url_can_replace(tmp_path) -> None:
    store = ProgramStore(storage_path=tmp_path / "programs.json")
    original = ProgramCreate(
        school="Example University",
        name="Artificial Intelligence MSc",
        region="UK",
        courses="Machine learning and AI applications",
        requirements="Programming background required",
        career_focus="AI engineer",
        source_url="https://example.edu/ai",
    )
    created = store.add(original)

    updated = ProgramCreate(
        school="Example University",
        name="Artificial Intelligence MSc",
        region="UK",
        courses="Machine learning, data analysis and AI product projects",
        requirements="Python background required",
        career_focus="AI product and engineering",
        source_url="https://example.edu/ai",
    )

    duplicate = store.find_duplicate(updated)
    assert duplicate is not None
    assert duplicate.id == created.id

    replaced = store.replace(duplicate.id, updated)
    assert replaced.id == created.id
    assert len(store.programs) == 5
    assert "data analysis" in replaced.courses


def test_seed_and_default_add_do_not_call_llm(monkeypatch, tmp_path) -> None:
    calls = 0

    def fake_summary(payload, tags, fallback):
        nonlocal calls
        calls += 1
        return fallback

    monkeypatch.setattr("masters_advisor.store.summarize_program_with_llm", fake_summary)
    store = ProgramStore(storage_path=tmp_path / "programs.json")
    assert calls == 0

    store.add(
        ProgramCreate(
            school="Example University",
            name="Medical Ethics and Law MA",
            region="UK",
            courses="Medical ethics, law, policy and clinical practice",
            requirements="Bachelor degree and interest in healthcare ethics",
            career_focus="policy, healthcare, legal research",
        )
    )
    assert calls == 0


def test_add_can_use_llm_for_user_created_programs(monkeypatch, tmp_path) -> None:
    calls = 0

    def fake_summary(payload, tags, fallback):
        nonlocal calls
        calls += 1
        return "LLM summary"

    monkeypatch.setattr("masters_advisor.store.summarize_program_with_llm", fake_summary)
    store = ProgramStore(storage_path=tmp_path / "programs.json")
    program = store.add(
        ProgramCreate(
            school="Example University",
            name="Medical Ethics and Law MA",
            region="UK",
            courses="Medical ethics, law, policy and clinical practice",
            requirements="Bachelor degree and interest in healthcare ethics",
            career_focus="policy, healthcare, legal research",
        ),
        use_llm=True,
    )
    assert calls == 1
    assert program.summary == "LLM summary"


def test_program_store_persists_to_local_json(tmp_path) -> None:
    storage_path = tmp_path / "programs.json"
    store = ProgramStore(storage_path=storage_path)
    program = store.add(
        ProgramCreate(
            school="Example University",
            name="Human Computer Interaction MSc",
            region="UK",
            courses="Interaction design, user research, prototyping and usability testing",
            requirements="Bachelor degree and evidence of design or computing interest",
            career_focus="product design, UX research, AI product",
        )
    )

    reloaded = ProgramStore(storage_path=storage_path)

    assert program.id in reloaded.programs
    assert reloaded.programs[program.id].name == "Human Computer Interaction MSc"

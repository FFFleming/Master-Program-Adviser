from masters_advisor.schemas import ProgramCreate
from masters_advisor.store import ProgramStore


def test_duplicate_by_source_url_can_replace() -> None:
    store = ProgramStore()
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

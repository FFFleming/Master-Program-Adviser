from fastapi.testclient import TestClient

from masters_advisor.main import app


def test_create_program_from_manual_text() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/programs/from-text",
        json={
            "school": "University College London",
            "name": "Integrated Machine Learning Systems MSc",
            "region": "UK",
            "tuition_level": "high",
            "source_url": "https://example.edu/imls",
            "text": (
                "This programme includes machine learning systems, data processing systems, "
                "cloud computing, security, privacy, and a practical research project. "
                "Entry requirements include a technical background and programming experience. "
                "Graduates work in machine learning engineering and AI systems roles."
            ),
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["program"]["school"] == "University College London"
    assert "ai_cs" in data["program"]["course_tags"]

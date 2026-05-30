from fastapi.testclient import TestClient

from masters_advisor.main import app


def test_match_flow() -> None:
    client = TestClient(app)
    programs = client.get("/api/programs")
    assert programs.status_code == 200
    assert len(programs.json()) >= 2

    response = client.post(
        "/api/match",
        json={
            "profile": {
                "major": "电子工程",
                "courses": "机器学习 数学与编程 硬件设计",
                "projects": "Python 自动化实验 Ramulator2 LLM 推理仿真",
                "skills": "Python MATLAB C",
                "language_score": "IELTS 6.5",
                "target_direction": "AI 应用 数据分析",
                "region_preference": "UK",
                "budget_preference": "350000",
            }
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["matches"]
    assert data["matches"][0]["score"] > 50


def test_empty_profile_returns_prompt_message() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/match",
        json={
            "profile": {
                "major": "",
                "courses": "",
                "projects": "",
                "skills": "",
                "language_score": "",
                "target_direction": "",
                "region_preference": "",
                "budget_preference": "",
            }
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["summary"] == "请输入背景资料"
    assert data["matches"] == []

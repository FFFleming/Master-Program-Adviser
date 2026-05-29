---
name: masters-advisor-skill
description: Start and use a local Masters Advisor web app for postgraduate programme collection, classification, matching, and application planning. Use when the user wants to analyze master's programme links, compare programmes for different undergraduate backgrounds, build a programme library, or launch the adviser web page locally.
---

# Masters Advisor Skill

## Quick Start

Start the local web app from this skill directory:

```powershell
python scripts/start_masters_advisor.py
```

If `python` is not on PATH on Windows, use a known Python executable:

```powershell
py scripts/start_masters_advisor.py
```

The script creates `assets/masters-advisor/.venv` on first run, installs dependencies, starts FastAPI with Uvicorn, and prints a local URL such as:

```text
http://127.0.0.1:8040
```

Open that URL in the browser. In Codex Desktop, use the in-app browser when available.

## Workflow

1. Run `scripts/start_masters_advisor.py`.
2. Open the printed local URL.
3. Add programme pages by URL when the university page is readable.
4. If a page blocks scraping or returns thin content, use the manual text area in the web page and paste official course text.
5. Let the adviser classify programmes into broad postgraduate fields and generate summaries.
6. Fill in the applicant profile and run matching.
7. Use the generated gaps, risks, and preparation plan as draft application-planning material.

## App Capabilities

- Programme library with broad categories for different undergraduate backgrounds.
- URL ingestion with duplicate detection and replace confirmation.
- Manual official-text ingestion for pages that block scraping.
- Automatic programme summary generation.
- Matching against applicant profile, skills, projects, target direction, region, and budget.
- Local-only FastAPI service; no database is required.

## Category System

The app classifies programmes into broad master application categories:

- AI 应用 / 产品 / Agent
- AI / 计算机 / 软件
- 数据 / 统计 / 数学
- 工程 / 制造 / 工业
- 电子 / 硬件 / 机器人
- 医学 / 生命科学 / 健康
- 法律 / 伦理 / 公共政策
- 商业 / 管理 / 金融
- 社会科学 / 教育 / 心理
- 传媒 / 设计 / HCI
- 环境 / 能源 / 可持续
- 人文 / 语言 / 文化
- 跨学科 / 综合项目

For example, `Medical Ethics and Law MA` should classify primarily as `法律 / 伦理 / 公共政策`, with `医学 / 生命科学 / 健康` as a secondary tag.

## Useful Commands

Run tests for the bundled app:

```powershell
cd assets/masters-advisor
.\.venv\Scripts\python.exe -m pytest
```

Stop the last server started by the skill:

```powershell
python scripts/stop_masters_advisor.py
```

If port `8040` is occupied, the start script tries the next available port and prints the actual URL.

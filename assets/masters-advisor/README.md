# AI 驱动的硕士项目匹配与申请规划系统

这是一个本地运行的 AI Adviser / Workflow Tool，用来把硕士项目官网内容、课程设置、申请要求和个人背景转成结构化匹配结果。

它可以作为网页工具使用，也可以作为一个 skill-like 项目展示：读取项目链接或手动正文，整理本地项目库，再根据申请者背景生成匹配分析、风险点和准备计划。

## 运行

```powershell
cd E:\workspace\实习\masters-advisor
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m uvicorn masters_advisor.main:app --host 127.0.0.1 --port 8040
```

打开：

```text
http://127.0.0.1:8040/
```

## 本地项目库

项目库会保存到 `data/programs.json`。首次启动没有该文件时，会创建内置样例；之后通过链接读取或手动正文添加、覆盖的项目，都会写入这个本地 JSON 文件。

`data/` 已写入 `.gitignore`，不会上传到 GitHub。

## DeepSeek API

DeepSeek 是可选增强层。不配置 API key 时，系统会使用本地规则和关键词完成匹配；配置后，可以用于官网正文结构化抽取、项目 summary 和匹配总评。

在项目根目录创建 `.env.local`：

```text
DEEPSEEK_API_KEY=你的DeepSeek API Key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash
```

`.env.local` 已写入 `.gitignore`，不要上传到 GitHub。

## API

- `GET /health`
- `GET /api/llm-status`
- `GET /api/programs`
- `POST /api/programs`
- `POST /api/programs/from-url`
- `POST /api/programs/from-text`
- `POST /api/match`

## Skill-like 命令行工具

安装后会提供 `masters-advisor` 命令：

```powershell
.\.venv\Scripts\masters-advisor.exe --program-url "https://example.com/master-program" --region UK --out .\ranking\report.md
```

它会读取专业链接，提取页面标题、课程、申请要求、职业方向等文本片段，再结合个人背景生成 Markdown 分析报告。

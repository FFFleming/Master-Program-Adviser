# AI 驱动的硕士项目匹配与申请规划系统

这是一个本地 mock 版 AI 应用原型，用来演示如何把硕士项目介绍、课程内容、申请要求和个人背景转化为结构化匹配结果。

当前版本不调用真实大模型，先用规则和关键词完成最小闭环：

```text
项目资料 + 个人背景
-> 课程方向分析
-> 匹配度评分
-> 风险与能力差距
-> 申请准备计划
```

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

## API

- `GET /health`
- `GET /api/programs`
- `POST /api/programs`
- `POST /api/programs/from-url`
- `POST /api/match`

## Skill-like 命令行工具

安装后会提供 `masters-advisor` 命令：

```powershell
.\.venv\Scripts\masters-advisor.exe --program-url "https://example.com/master-program" --region UK --out .\ranking\report.md
```

它会读取专业链接，提取页面标题、课程、申请要求、职业方向等文本片段，再结合个人背景生成 Markdown 分析报告。

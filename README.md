# Master Program Adviser

一个面向硕士申请规划的本地 AI Adviser / Workflow Tool。它会启动一个本地网页，用来收集、分类和分析硕士项目，并根据申请者背景生成匹配建议。

## 核心能力

- 读取硕士项目官网链接，提取课程、申请要求和职业方向。
- 官网抓取失败时，支持手动粘贴官方课程正文。
- 自动检查项目库重复项，确认后覆盖旧项目。
- 按不同本科背景适用的大类整理项目库。
- 根据个人背景、课程、项目、技能、目标方向、地区和预算生成匹配分析。
- 可选接入 DeepSeek API，用于正文结构化抽取、项目 summary 和匹配总评。
- 对 LLM 调用做二阶段缓存，减少重复长文本输入和 API 成本。
- 使用时将会拉起一个网页，更便于使用。
- 可以存储不同的专业在本地。

## 大类体系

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

例如 KCL 的 `Medical Ethics and Law MA` 会被归到 `法律 / 伦理 / 公共政策`，并保留 `医学 / 生命科学 / 健康` 作为副标签。

## 启动网页

进入项目根目录后运行：

```powershell
python scripts/start_masters_advisor.py
```

如果 Windows 上没有 `python` 命令，可以试：

```powershell
py scripts/start_masters_advisor.py
```

首次启动会自动创建虚拟环境并安装依赖。启动成功后会输出类似：

```text
Masters Advisor started: http://127.0.0.1:8040
```

打开这个链接即可使用网页。如果 `8040` 被占用，脚本会自动寻找后续可用端口。

## 本地项目库

项目库会保存到 `assets/masters-advisor/data/programs.json`。

首次启动时，如果本地还没有这个文件，系统会写入几条内置样例；之后通过官网链接或手动正文添加、覆盖的项目，都会保存到这个 JSON 文件里。

## 预算档位

个人背景里的预算偏好使用人民币/年的数字输入，系统会自动归入以下档位：

- `≤ 250000`：低预算
- `250000 - 400000`：中等预算
- `400000 - 600000`：高预算
- `> 600000`：超高预算

匹配分析会根据这个档位判断项目费用是否可能超出申请者预期。

## DeepSeek API 配置

DeepSeek 是可选增强层，不配置 API key 也能使用本地规则版。

在 `assets/masters-advisor/.env.local` 中写入：

```text
DEEPSEEK_API_KEY=你的DeepSeek API Key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash
```

### LLM 使用

网页中有一个开关：`本次操作启用 DeepSeek 增强`。

- 默认不勾选，不会调用 DeepSeek。
- 没有配置 `DEEPSEEK_API_KEY` 时，开关会自动禁用。
- 配置 key 后，也必须手动勾选，当前这次读取或分析才会调用 LLM。

## 停止服务

```powershell
python scripts/stop_masters_advisor.py
```

## 本地开发与测试

```powershell
cd assets/masters-advisor
.\.venv\Scripts\python.exe -m pytest
```

## 目录结构

```text
Master-Program-Adviser/
├── SKILL.md
├── README.md
├── scripts/
│   ├── start_masters_advisor.py
│   └── stop_masters_advisor.py
└── assets/
    └── masters-advisor/
        ├── masters_advisor/
        ├── tests/
        ├── pyproject.toml
        └── README.md
```

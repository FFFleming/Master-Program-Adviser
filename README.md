# Masters Advisor Skill

一个可以上传到 GitHub 的 Codex Skill。它会启动一个本地网页，用来收集、分类和分析硕士项目，并根据申请者背景生成匹配建议。

## 它能做什么

- 读取硕士项目官网链接，提取课程、要求和职业方向。
- 官网抓取失败时，可以手动粘贴课程正文。
- 自动检查项目库重复项，确认后覆盖旧项目。
- 自动生成项目 summary。
- 按不同本科背景适用的大类整理项目库。
- 根据个人背景、课程、项目、技能、目标方向、地区和预算生成匹配分析。

## 目前的大类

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

## 安装到 Codex Skills

可以把这个仓库克隆到 Codex 的 skills 目录：

```powershell
cd $env:USERPROFILE\.codex\skills
git clone <你的 GitHub 仓库地址> masters-advisor-skill
```

也可以先放在任意目录里手动使用。

## 启动网页

进入 skill 目录后运行：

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

打开这个链接即可使用网页。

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
masters-advisor-skill/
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

## 说明

这个工具默认只在本地运行，不需要数据库。项目库目前是内存数据，适合做简历项目、演示、申请规划原型和继续扩展。

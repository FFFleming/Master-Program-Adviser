from __future__ import annotations

from .schemas import ApplicantProfile, ProgramMatch, ProgramOut


TAG_KEYWORDS = {
    "ai_product": [
        ("application", 6),
        ("applications", 6),
        ("应用", 6),
        ("product", 6),
        ("产品", 6),
        ("prototype", 5),
        ("applied", 5),
        ("assistant", 4),
        ("workflow", 4),
        ("agent", 4),
        ("rag", 4),
        ("llm", 5),
        ("generative ai", 5),
        ("chatbot", 5),
        ("automation", 4),
        ("innovation", 4),
    ],
    "ai_cs": [
        ("computer science", 8),
        ("software engineering", 7),
        ("artificial intelligence", 6),
        ("ai", 2),
        ("algorithm", 4),
        ("算法", 4),
        ("machine learning", 4),
        ("机器学习", 4),
        ("deep learning", 5),
        ("深度学习", 5),
        ("nlp", 4),
        ("natural language", 4),
        ("computer vision", 4),
        ("operating system", 5),
        ("操作系统", 5),
        ("network", 4),
        ("网络", 4),
        ("distributed", 5),
        ("cloud", 5),
        ("systems", 4),
        ("system", 3),
        ("architecture", 4),
        ("security", 3),
        ("privacy", 3),
        ("programming", 3),
        ("python", 2),
    ],
    "data_math": [
        ("data science", 6),
        ("data analysis", 5),
        ("数据分析", 5),
        ("statistics", 5),
        ("统计", 5),
        ("sql", 4),
        ("database", 4),
        ("数据库", 4),
        ("analytics", 5),
        ("visualisation", 4),
        ("visualization", 4),
        ("data", 2),
        ("数据", 2),
        ("mathematics", 5),
        ("maths", 5),
        ("数学", 5),
        ("probability", 4),
        ("optimization", 4),
        ("operational research", 5),
        ("econometrics", 5),
    ],
    "engineering": [
        ("engineering", 6),
        ("mechanical", 5),
        ("civil", 5),
        ("chemical engineering", 6),
        ("manufacturing", 5),
        ("industrial", 4),
        ("materials", 4),
        ("aerospace", 5),
        ("automotive", 4),
        ("工程", 6),
        ("机械", 5),
        ("土木", 5),
        ("制造", 5),
        ("材料", 4),
    ],
    "hardware_robotics": [
        ("robotics", 7),
        ("robot", 5),
        ("机器人", 7),
        ("embedded", 6),
        ("嵌入式", 6),
        ("control", 5),
        ("控制", 5),
        ("signal", 4),
        ("电子", 4),
        ("hardware", 5),
        ("autonomous", 4),
        ("electrical", 5),
        ("electronic", 5),
        ("semiconductor", 5),
        ("通信", 4),
    ],
    "health_life": [
        ("medicine", 7),
        ("medical", 7),
        ("clinical", 6),
        ("health", 6),
        ("healthcare", 6),
        ("public health", 7),
        ("biomedical", 6),
        ("biology", 5),
        ("biotechnology", 5),
        ("neuroscience", 5),
        ("pharmacy", 5),
        ("nursing", 5),
        ("医学", 7),
        ("医疗", 7),
        ("健康", 6),
        ("生命科学", 6),
        ("生物", 5),
    ],
    "law_policy_ethics": [
        ("law", 7),
        ("legal", 6),
        ("ethics", 7),
        ("ethical", 6),
        ("policy", 6),
        ("public policy", 7),
        ("governance", 5),
        ("regulation", 5),
        ("rights", 4),
        ("justice", 4),
        ("jurisprudence", 5),
        ("法律", 7),
        ("法学", 7),
        ("伦理", 7),
        ("政策", 6),
        ("治理", 5),
    ],
    "business_finance": [
        ("business", 5),
        ("management", 5),
        ("strategy", 5),
        ("finance", 5),
        ("commercial", 4),
        ("商业", 5),
        ("管理", 5),
        ("venture", 4),
        ("market", 3),
        ("accounting", 5),
        ("marketing", 5),
        ("entrepreneurship", 5),
        ("economics", 5),
        ("金融", 5),
        ("经济", 5),
    ],
    "social_education": [
        ("sociology", 6),
        ("social", 4),
        ("psychology", 6),
        ("education", 6),
        ("teaching", 5),
        ("development studies", 6),
        ("international relations", 6),
        ("politics", 5),
        ("anthropology", 5),
        ("社会", 5),
        ("心理", 6),
        ("教育", 6),
        ("国际关系", 6),
        ("政治", 5),
    ],
    "media_design": [
        ("media", 6),
        ("communication", 5),
        ("journalism", 6),
        ("design", 6),
        ("creative", 5),
        ("human-computer interaction", 7),
        ("hci", 7),
        ("ux", 5),
        ("user experience", 6),
        ("film", 4),
        ("传媒", 6),
        ("传播", 5),
        ("新闻", 6),
        ("设计", 6),
        ("交互", 5),
    ],
    "environment_energy": [
        ("environment", 6),
        ("environmental", 6),
        ("sustainability", 6),
        ("sustainable", 5),
        ("climate", 6),
        ("energy", 6),
        ("renewable", 5),
        ("ecology", 5),
        ("carbon", 4),
        ("环境", 6),
        ("可持续", 6),
        ("气候", 6),
        ("能源", 6),
        ("生态", 5),
    ],
    "humanities_language": [
        ("history", 6),
        ("philosophy", 6),
        ("literature", 6),
        ("language", 5),
        ("linguistics", 6),
        ("translation", 5),
        ("culture", 5),
        ("cultural", 5),
        ("art history", 6),
        ("classics", 5),
        ("历史", 6),
        ("哲学", 6),
        ("文学", 6),
        ("语言", 5),
        ("翻译", 5),
        ("文化", 5),
    ],
    "interdisciplinary": [
        ("interdisciplinary", 6),
        ("cross-disciplinary", 6),
        ("global", 3),
        ("research project", 3),
        ("综合", 4),
        ("跨学科", 6),
    ],
}

TAG_NAMES = {
    "ai_product": "AI 应用 / 产品 / Agent",
    "ai_cs": "AI / 计算机 / 软件",
    "data_math": "数据 / 统计 / 数学",
    "engineering": "工程 / 制造 / 工业",
    "hardware_robotics": "电子 / 硬件 / 机器人",
    "health_life": "医学 / 生命科学 / 健康",
    "law_policy_ethics": "法律 / 伦理 / 公共政策",
    "business_finance": "商业 / 管理 / 金融",
    "social_education": "社会科学 / 教育 / 心理",
    "media_design": "传媒 / 设计 / HCI",
    "environment_energy": "环境 / 能源 / 可持续",
    "humanities_language": "人文 / 语言 / 文化",
    "interdisciplinary": "跨学科 / 综合项目",
}

GAP_SUGGESTIONS = {
    "ai_product": "补充一个可演示的 AI 应用项目，并整理用户流程与产品动机。",
    "ai_cs": "补充编程、算法、机器学习或软件工程基础证据。",
    "data_math": "补充统计、SQL、数据分析和可视化项目。",
    "engineering": "补充工程设计、仿真、实验或制造相关项目表达。",
    "hardware_robotics": "强化电子、嵌入式、控制或机器人方向项目表达。",
    "health_life": "补充医学、生命科学或公共健康相关课程与动机说明。",
    "law_policy_ethics": "补充法律、伦理、政策分析或规范性写作材料。",
    "business_finance": "补充商业分析、金融、市场调研或案例分析材料。",
    "social_education": "补充社会研究、教育、心理或调研方法相关证据。",
    "media_design": "补充传播、设计、用户研究或作品集材料。",
    "environment_energy": "补充环境、能源、可持续发展或数据分析相关案例。",
    "humanities_language": "补充人文阅读、写作、语言能力或研究计划材料。",
    "interdisciplinary": "补充跨学科动机，并说明本科背景如何迁移到目标方向。",
}


def normalize(text: str) -> str:
    return text.lower()


def tag_scores(text: str) -> dict[str, int]:
    lower = normalize(text)
    scores: dict[str, int] = {}
    for tag, keywords in TAG_KEYWORDS.items():
        score = 0
        for keyword, weight in keywords:
            count = lower.count(keyword)
            if count:
                score += count * weight
        if score:
            scores[tag] = score
    return scores


def extract_tags(text: str) -> list[str]:
    scores = tag_scores(text)
    if not scores:
        return ["interdisciplinary"]
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    best_score = ranked[0][1]
    return [tag for tag, score in ranked if score >= max(3, best_score * 0.35)][:4]


def classify_match(score: int) -> str:
    if score >= 82:
        return "匹配"
    if score >= 68:
        return "冲刺"
    return "保底 / 需谨慎"


def budget_tier(value: str) -> str:
    cleaned = value.strip().replace(",", "").replace("，", "")
    if not cleaned:
        return ""
    try:
        amount = float(cleaned)
    except ValueError:
        return normalize(value)
    if amount <= 0:
        return ""
    if amount <= 250000:
        return "low"
    if amount <= 400000:
        return "medium"
    if amount <= 600000:
        return "high"
    return "very_high"


def score_program(program: ProgramOut, profile: ApplicantProfile) -> ProgramMatch:
    profile_text = " ".join([profile.major, profile.courses, profile.projects, profile.skills, profile.target_direction])
    profile_tags = set(extract_tags(profile_text))
    program_tags = set(program.course_tags)
    overlap = profile_tags & program_tags

    score = 45 + len(overlap) * 12
    if profile.region_preference and profile.region_preference.lower() in program.region.lower():
        score += 8
    if profile.target_direction:
        target_tags = set(extract_tags(profile.target_direction))
        score += len(target_tags & program_tags) * 8
    if "python" in normalize(profile.skills + " " + profile.projects):
        score += 7
    if "ielts" in normalize(profile.language_score) or "雅思" in profile.language_score:
        score += 4
    score = min(score, 96)

    matched = [TAG_NAMES[tag] for tag in sorted(overlap)]
    if "python" in normalize(profile.skills + " " + profile.projects):
        matched.append("具备 Python / 自动化基础")
    if not matched:
        matched.append("具备跨专业申请动机，但需要补充更直接的证据")

    missing_tags = sorted(program_tags - profile_tags)
    gaps = [GAP_SUGGESTIONS[tag] for tag in missing_tags[:4]]
    if not gaps:
        gaps = ["继续强化现有项目表达，并准备更具体的课程匹配材料。"]

    risks = []
    if "ai_cs" in program_tags and "ai_cs" not in profile_tags:
        risks.append("计算机、编程或软件工程证据不足，申请技术型项目时需要补强。")
    if "data_math" in program_tags and "data_math" not in profile_tags:
        risks.append("数据统计与 SQL 证据不足，申请 Data Science 类项目时需补强。")
    if "law_policy_ethics" in program_tags and "law_policy_ethics" not in profile_tags:
        risks.append("法律、伦理或政策写作背景不足，需要用课程、阅读或文书动机补足。")
    profile_budget_tier = budget_tier(profile.budget_preference)
    if program.tuition_level == "high" and profile_budget_tier in {"low", "medium"}:
        risks.append("费用偏好与项目成本可能不匹配。")
    if not risks:
        risks.append("整体风险可控，重点准备项目经历和动机说明。")

    plan = [
        "整理本科课程与目标项目课程的一一对应关系。",
        "选择 1-2 个最能证明目标方向的项目写入简历或作品集。",
        "准备 SOP 素材：转专业动机、已有基础、未来学习目标。",
    ]
    if missing_tags:
        plan.insert(0, gaps[0])

    return ProgramMatch(
        program_id=program.id,
        school=program.school,
        name=program.name,
        category=classify_match(score),
        score=score,
        course_tags=[TAG_NAMES[tag] for tag in sorted(program_tags)],
        matched_strengths=matched,
        gaps=gaps,
        risks=risks,
        plan=plan,
    )


def summarize(matches: list[ProgramMatch]) -> str:
    if not matches:
        return "暂无可分析项目。"
    top = max(matches, key=lambda item: item.score)
    return f"最推荐申请 {top.school} - {top.name}，当前匹配度 {top.score}/100，类型为“{top.category}”。"

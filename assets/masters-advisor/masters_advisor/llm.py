from __future__ import annotations

import json
import os
import re
from hashlib import sha256
from pathlib import Path
from typing import Any

import httpx
from pydantic import ValidationError

from .analyzer import TAG_NAMES
from .schemas import ApplicantProfile, ProgramCreate, ProgramMatch


DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-v4-flash"
PROMPT_VERSION = "2026-05-30-v2"


def app_root() -> Path:
    return Path(__file__).resolve().parents[1]


def read_env_value(name: str) -> str:
    value = os.getenv(name, "").strip()
    if value:
        return value
    for filename in [".env.local", ".env"]:
        path = app_root() / filename
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            key, sep, raw = line.partition("=")
            if sep and key.strip() == name:
                return raw.strip().strip('"').strip("'")
    return ""


def llm_enabled() -> bool:
    return bool(read_env_value("DEEPSEEK_API_KEY"))


def deepseek_config() -> dict[str, str]:
    return {
        "api_key": read_env_value("DEEPSEEK_API_KEY"),
        "base_url": read_env_value("DEEPSEEK_BASE_URL") or DEFAULT_BASE_URL,
        "model": read_env_value("DEEPSEEK_MODEL") or DEFAULT_MODEL,
    }


def cache_root() -> Path:
    configured = read_env_value("MASTERS_ADVISOR_CACHE_DIR")
    return Path(configured) if configured else app_root() / ".cache" / "llm"


def stable_key(namespace: str, payload: dict[str, Any]) -> str:
    raw = json.dumps(
        {
            "namespace": namespace,
            "prompt_version": PROMPT_VERSION,
            "model": deepseek_config()["model"],
            "payload": payload,
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    return sha256(raw.encode("utf-8")).hexdigest()


def cache_read(namespace: str, key: str) -> dict[str, Any] | None:
    path = cache_root() / namespace / f"{key}.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def cache_write(namespace: str, key: str, data: dict[str, Any]) -> None:
    path = cache_root() / namespace / f"{key}.json"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        return


def chat_completion(messages: list[dict[str, str]], *, json_mode: bool = False, timeout: float = 45) -> str | None:
    config = deepseek_config()
    if not config["api_key"]:
        return None

    payload: dict[str, Any] = {
        "model": config["model"],
        "messages": messages,
        "temperature": 0.2,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    try:
        with httpx.Client(timeout=timeout) as client:
            response = client.post(
                f"{config['base_url'].rstrip('/')}/chat/completions",
                headers={
                    "Authorization": f"Bearer {config['api_key']}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None


def parse_json_object(text: str | None) -> dict[str, Any] | None:
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.S)
        if not match:
            return None
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None


def extract_program_with_llm(
    *,
    school: str,
    name: str,
    text: str,
    region: str,
    tuition_level: str,
    source_url: str,
) -> ProgramCreate | None:
    source = " ".join(text.split())[:12000]
    key = stable_key(
        "program_extract",
        {
            "school": school,
            "name": name,
            "source_url": source_url,
            "source_hash": sha256(source.encode("utf-8")).hexdigest(),
        },
    )
    cached = cache_read("program_extract", key)
    if cached:
        try:
            return ProgramCreate(**cached)
        except ValidationError:
            pass

    content = chat_completion(
        [
            {
                "role": "system",
                "content": (
                    "你是硕士项目申请顾问。请从官网正文中抽取结构化字段，只返回 JSON。"
                    "不要编造官网没有的信息；如果某字段不清楚，请用正文中最接近的内容概括。"
                ),
            },
            {
                "role": "user",
                "content": (
                    "请抽取以下 JSON 字段：school, name, courses, requirements, career_focus。\n"
                    f"已知学校：{school}\n已知专业名：{name}\n官网正文：{source}"
                ),
            },
        ],
        json_mode=True,
    )
    data = parse_json_object(content)
    if not data:
        return None

    try:
        program = ProgramCreate(
            school=str(data.get("school") or school)[:120],
            name=str(data.get("name") or name)[:160],
            region=region,
            tuition_level=tuition_level,
            courses=str(data.get("courses") or "")[:1600],
            requirements=str(data.get("requirements") or "")[:1600],
            career_focus=str(data.get("career_focus") or "")[:390],
            source_url=source_url,
        )
        cache_write("program_extract", key, program.model_dump())
        return program
    except ValidationError:
        return None


def summarize_program_with_llm(payload: ProgramCreate, tags: list[str], fallback: str) -> str:
    labels = "、".join(TAG_NAMES.get(tag, tag) for tag in tags[:4])
    key = stable_key(
        "program_summary",
        {
            "program": payload.model_dump(),
            "tags": tags,
        },
    )
    cached = cache_read("program_summary", key)
    if cached and isinstance(cached.get("summary"), str):
        return cached["summary"]

    content = chat_completion(
        [
            {
                "role": "system",
                "content": "你是硕士申请规划产品中的项目摘要生成器。输出中文，简洁、具体、可读。",
            },
            {
                "role": "user",
                "content": (
                    "请基于以下结构化信息生成 120-180 字中文摘要，说明课程重点、适合人群和职业/申请价值。"
                    "不要使用列表。\n"
                    f"学校：{payload.school}\n专业：{payload.name}\n分类：{labels}\n"
                    f"课程：{payload.courses}\n申请要求：{payload.requirements}\n职业方向：{payload.career_focus}"
                ),
            },
        ],
    )
    if not content:
        return fallback
    summary = " ".join(content.split())[:260]
    cache_write("program_summary", key, {"summary": summary})
    return summary


def summarize_matches_with_llm(profile: ApplicantProfile, matches: list[ProgramMatch], fallback: str) -> str:
    top_matches = [
        {
            "school": item.school,
            "name": item.name,
            "score": item.score,
            "category": item.category,
            "course_tags": item.course_tags,
            "gaps": item.gaps[:2],
            "risks": item.risks[:2],
        }
        for item in matches[:3]
    ]
    key = stable_key(
        "match_summary",
        {
            "profile": profile.model_dump(),
            "top_matches": top_matches,
        },
    )
    cached = cache_read("match_summary", key)
    if cached and isinstance(cached.get("summary"), str):
        return cached["summary"]

    content = chat_completion(
        [
            {
                "role": "system",
                "content": "你是硕士申请规划 Adviser。请输出中文，给出具体、克制、可执行的匹配总评。",
            },
            {
                "role": "user",
                "content": (
                    "请根据申请者画像和前三个匹配结果，生成 120-200 字总评。"
                    "说明最推荐项目、原因、主要短板和下一步准备重点。\n"
                    f"申请者画像：{profile.model_dump()}\n匹配结果：{top_matches}"
                ),
            },
        ],
    )
    if not content:
        return fallback
    summary = " ".join(content.split())[:320]
    cache_write("match_summary", key, {"summary": summary})
    return summary

from __future__ import annotations

import re
import subprocess
import urllib.request
from html.parser import HTMLParser
from urllib.error import HTTPError as UrlLibHTTPError
from urllib.error import URLError
from urllib.parse import urlparse

import httpx
from pydantic import ValidationError

from .llm import extract_program_with_llm
from .schemas import ProgramCreate


class AntiBotPageError(httpx.HTTPError):
    """Raised when a site returns a browser verification page instead of course content."""


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.title_parts: list[str] = []
        self._in_title = False
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self._skip_depth:
            self._skip_depth -= 1
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        text = " ".join(data.split())
        if not text or self._skip_depth:
            return
        if self._in_title:
            self.title_parts.append(text)
        self.parts.append(text)

    @property
    def title(self) -> str:
        return " ".join(self.title_parts).strip()

    @property
    def text(self) -> str:
        return " ".join(self.parts).strip()


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9,zh-CN;q=0.7,zh;q=0.6",
}


def fetch_url_text(url: str, timeout: int = 60) -> tuple[str, str]:
    errors: list[str] = []
    saw_antibot = False
    strategies = [
        ("httpx-direct", lambda: fetch_with_httpx(url, timeout, trust_env=False)),
        ("httpx-env", lambda: fetch_with_httpx(url, timeout, trust_env=True)),
        ("urllib", lambda: fetch_with_urllib(url, timeout)),
        ("powershell", lambda: fetch_with_powershell(url, timeout)),
        ("curl", lambda: fetch_with_curl(url, timeout)),
    ]

    for name, strategy in strategies:
        try:
            html = strategy()
            if looks_like_antibot(html):
                saw_antibot = True
                errors.append(f"{name}: anti-bot page")
                continue
            title, text = extract_title_and_text(html)
            if len(text.strip()) >= 80:
                return title, text
            errors.append(f"{name}: page text too short")
        except AntiBotPageError:
            saw_antibot = True
            errors.append(f"{name}: anti-bot page")
        except Exception as exc:
            errors.append(f"{name}: {short_error(exc)}")

    if saw_antibot:
        raise AntiBotPageError("网站启用了 Cloudflare/浏览器验证，脚本无法直接读取正文")
    raise httpx.HTTPError("; ".join(errors[-3:]) or "all fetch strategies failed")


def fetch_with_httpx(url: str, timeout: int, trust_env: bool) -> str:
    with httpx.Client(follow_redirects=True, timeout=timeout, headers=HEADERS, trust_env=trust_env) as client:
        response = client.get(url)
        if looks_like_antibot(response.text):
            raise AntiBotPageError("anti-bot page")
        response.raise_for_status()
        return response.text


def fetch_with_urllib(url: str, timeout: int) -> str:
    request = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
            charset = response.headers.get_content_charset() or "utf-8"
        return raw.decode(charset, errors="ignore")
    except UrlLibHTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        if looks_like_antibot(body):
            raise AntiBotPageError("anti-bot page") from exc
        raise
    except URLError:
        raise


def fetch_with_powershell(url: str, timeout: int) -> str:
    escaped_url = url.replace("'", "''")
    command = [
        "powershell",
        "-NoProfile",
        "-Command",
        (
            f"$u='{escaped_url}'; "
            "$ProgressPreference='SilentlyContinue'; "
            "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12 -bor [Net.SecurityProtocolType]::Tls13; "
            "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; "
            "$headers=@{'User-Agent'='Mozilla/5.0'}; "
            "(Invoke-WebRequest -Uri $u -UseBasicParsing -DisableKeepAlive -Headers $headers -TimeoutSec "
            f"{timeout}).Content"
        ),
    ]
    completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=timeout + 5)
    if completed.returncode != 0:
        raise httpx.HTTPError(completed.stderr.strip() or "PowerShell fetch failed")
    return completed.stdout


def fetch_with_curl(url: str, timeout: int) -> str:
    command = [
        "curl.exe",
        "-L",
        "--silent",
        "--show-error",
        "--max-time",
        str(timeout),
        "-A",
        HEADERS["User-Agent"],
        url,
    ]
    completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=timeout + 5)
    if completed.returncode != 0:
        raise httpx.HTTPError(completed.stderr.strip() or "curl fetch failed")
    return completed.stdout


def looks_like_antibot(html: str) -> bool:
    lower = html.lower()
    return any(
        marker in lower
        for marker in [
            "just a moment",
            "enable javascript and cookies",
            "cf_chl",
            "challenge-platform",
            "cloudflare",
        ]
    )


def extract_title_and_text(html: str) -> tuple[str, str]:
    parser = TextExtractor()
    parser.feed(html)
    return parser.title, parser.text


def short_error(exc: Exception) -> str:
    text = str(exc).strip().splitlines()[0] if str(exc).strip() else type(exc).__name__
    return text[:180]


def name_from_url(url: str) -> str:
    parsed = urlparse(url)
    parts = [part for part in parsed.path.split("/") if part]
    if not parts:
        return parsed.netloc.replace("www.", "") or "Unknown Master Program"
    slug = parts[-1].replace("-", " ").replace("_", " ")
    words = [word.upper() if word.lower() in {"msc", "ma", "ai", "cs"} else word.capitalize() for word in slug.split()]
    return " ".join(words)[:120] or "Unknown Master Program"


def infer_school(url: str, title: str) -> str:
    host = urlparse(url).netloc.replace("www.", "")
    if title:
        chunk = re.split(r"[-|–—]", title)[-1].strip()
        if 2 <= len(chunk) <= 80 and "study" not in chunk.lower():
            return chunk
    if "kcl.ac.uk" in host:
        return "King's College London"
    if "imperial.ac.uk" in host:
        return "Imperial College London"
    if "ucl.ac.uk" in host:
        return "University College London"
    return host or "Unknown School"


def infer_program_name(title: str, text: str) -> str:
    candidates = [title]
    patterns = [
        r"(MSc[^|.\n]{3,100})",
        r"(Master[^|.\n]{3,100})",
        r"(Artificial Intelligence[^|.\n]{0,100})",
        r"(Data Science[^|.\n]{0,100})",
        r"(Integrated Machine Learning Systems[^|.\n]{0,100})",
        r"(Computer Science[^|.\n]{0,100})",
        r"(Computing[^|.\n]{0,100})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            candidates.append(match.group(1))
    for candidate in candidates:
        cleaned = re.split(r"[-|–—]", candidate)[0].strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        if 2 <= len(cleaned) <= 140 and "404" not in cleaned.lower():
            return cleaned
    return "Unknown Master Program"


def pick_section(text: str, keywords: list[str], fallback_length: int = 900) -> str:
    lower = text.lower()
    candidates: list[tuple[int, str]] = []
    noise_terms = ["navigation", "main menu", "search search", "press escape", "skip to"]
    for keyword in keywords:
        for match in re.finditer(re.escape(keyword.lower()), lower):
            index = match.start()
            start = max(0, index - 220)
            end = min(len(text), index + 700)
            window = text[start:end]
            window_lower = window.lower()
            score = sum(window_lower.count(item.lower()) for item in keywords) * 3
            score += sum(window_lower.count(item) for item in ["module", "study", "entry", "requirement", "career", "graduate", "credit"])
            if any(term in window_lower for term in noise_terms):
                score -= 8
            if index < 2000:
                score -= 3
            candidates.append((score, window))
    candidates.sort(key=lambda item: item[0], reverse=True)
    selected = [window for score, window in candidates[:2] if score > -4]
    joined = " ".join(selected)
    fallback = text[2000 : 2000 + fallback_length] if len(text) > 2000 else text[:fallback_length]
    cleaned = re.sub(r"\s+", " ", joined if joined else fallback).strip()
    return cleaned[:1400]


def program_from_url(url: str, region: str = "unknown", tuition_level: str = "medium", use_llm: bool = False) -> ProgramCreate:
    title, text = fetch_url_text(url)
    if "404" in title.lower() or "page not found" in text[:2000].lower():
        raise httpx.HTTPStatusError("Page content looks like 404", request=httpx.Request("GET", url), response=httpx.Response(404))
    school = infer_school(url, title)
    name = infer_program_name(title, text)
    courses = pick_section(text, ["course", "module", "curriculum", "structure", "课程", "模块"])
    requirements = pick_section(text, ["requirement", "entry", "admission", "apply", "申请", "要求"])
    career = pick_section(text, ["career", "employment", "graduate", "job", "就业", "职业"], fallback_length=500)
    heuristic = ProgramCreate(
        school=school,
        name=name,
        region=region,
        tuition_level=tuition_level,
        courses=courses,
        requirements=requirements,
        career_focus=career[:390],
        source_url=url,
    )
    if not use_llm:
        return heuristic
    return (
        extract_program_with_llm(
            school=heuristic.school,
            name=heuristic.name,
            text=text,
            region=region,
            tuition_level=tuition_level,
            source_url=url,
        )
        or heuristic
    )


def program_from_text(
    school: str,
    name: str,
    text: str,
    region: str = "unknown",
    tuition_level: str = "medium",
    source_url: str = "",
    use_llm: bool = False,
) -> ProgramCreate:
    courses = pick_section(text, ["course", "module", "curriculum", "structure", "课程", "模块"])
    requirements = pick_section(text, ["requirement", "entry", "admission", "apply", "申请", "要求"])
    career = pick_section(text, ["career", "employment", "graduate", "job", "就业", "职业"], fallback_length=500)
    heuristic = ProgramCreate(
        school=school,
        name=name,
        region=region,
        tuition_level=tuition_level,
        courses=courses,
        requirements=requirements,
        career_focus=career[:390],
        source_url=source_url,
    )
    if not use_llm:
        return heuristic
    return (
        extract_program_with_llm(
            school=heuristic.school,
            name=heuristic.name,
            text=text,
            region=region,
            tuition_level=tuition_level,
            source_url=source_url,
        )
        or heuristic
    )


def fallback_program_from_url(
    url: str,
    region: str = "unknown",
    tuition_level: str = "medium",
    reason: str = "页面读取失败",
) -> ProgramCreate:
    parsed = urlparse(url)
    school = parsed.netloc.replace("www.", "") or "Unknown School"
    if "kcl.ac.uk" in school:
        school = "King's College London"
    if "imperial.ac.uk" in school:
        school = "Imperial College London"
    if "ucl.ac.uk" in school:
        school = "University College London"
    name = name_from_url(url)
    hint = name.lower()
    if "data" in hint:
        courses = "Data analysis, statistics, machine learning, database, visualisation"
        career = "data analysis, data science, analytics"
    elif "computer" in hint or "computing" in hint or "software" in hint:
        courses = "Algorithms, software engineering, database, operating systems, computer systems"
        career = "software engineering, systems engineering"
    elif "robot" in hint:
        courses = "Robotics, embedded systems, control, computer vision, machine learning"
        career = "robotics, intelligent systems"
    else:
        courses = "Artificial intelligence, machine learning, AI applications, project work, data analysis"
        career = "AI applications, product innovation, applied machine learning"
    return ProgramCreate(
        school=school,
        name=name,
        region=region,
        tuition_level=tuition_level,
        courses=f"{courses}. 自动占位说明：{reason}，建议后续手动补充官网课程文本。",
        requirements="页面读取失败，暂未提取到真实申请要求；建议手动补充 entry requirements 或 admission requirements。",
        career_focus=career,
        source_url=url,
    )


def safe_program_from_url(
    url: str,
    region: str = "unknown",
    tuition_level: str = "medium",
    use_llm: bool = False,
) -> tuple[ProgramCreate, str | None]:
    try:
        return program_from_url(url, region=region, tuition_level=tuition_level, use_llm=use_llm), None
    except ValidationError as exc:
        reason = f"页面内容不足或字段解析失败: {exc.errors()[0]['msg']}"
        return fallback_program_from_url(url, region, tuition_level, reason), reason
    except AntiBotPageError as exc:
        reason = f"网站反爬/浏览器验证: {exc}"
        return fallback_program_from_url(url, region, tuition_level, reason), reason
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code if exc.response else "unknown"
        reason = f"HTTP {status}: 页面不存在或被官网重定向到错误页"
        return fallback_program_from_url(url, region, tuition_level, reason), reason
    except (httpx.HTTPError, TimeoutError, OSError, UnicodeError, UrlLibHTTPError, URLError) as exc:
        reason = f"{type(exc).__name__}: {short_error(exc)}"
        return fallback_program_from_url(url, region, tuition_level, reason), reason

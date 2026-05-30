const $ = (selector) => document.querySelector(selector);

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

function list(items) {
  return `<ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>`;
}

const TAG_LABELS = {
  ai_product: "AI 应用 / 产品 / Agent",
  ai_cs: "AI / 计算机 / 软件",
  data_math: "数据 / 统计 / 数学",
  engineering: "工程 / 制造 / 工业",
  hardware_robotics: "电子 / 硬件 / 机器人",
  health_life: "医学 / 生命科学 / 健康",
  law_policy_ethics: "法律 / 伦理 / 公共政策",
  business_finance: "商业 / 管理 / 金融",
  social_education: "社会科学 / 教育 / 心理",
  media_design: "传媒 / 设计 / HCI",
  environment_energy: "环境 / 能源 / 可持续",
  humanities_language: "人文 / 语言 / 文化",
  interdisciplinary: "跨学科 / 综合项目",
};

const BUDGET_TIERS = [
  { max: 250000, key: "low", label: "低预算", description: "25 万元以内 / 年" },
  { max: 400000, key: "medium", label: "中等预算", description: "25-40 万元 / 年" },
  { max: 600000, key: "high", label: "高预算", description: "40-60 万元 / 年" },
  { max: Infinity, key: "very_high", label: "超高预算", description: "60 万元以上 / 年" },
];

function classifyBudget(value) {
  const amount = Number(value);
  if (!Number.isFinite(amount) || amount <= 0) return null;
  return BUDGET_TIERS.find((tier) => amount <= tier.max);
}

function updateBudgetTier() {
  const tier = classifyBudget($("#budget").value);
  $("#budget-tier").textContent = tier
    ? `当前判断：${tier.label}（${tier.description}）`
    : "请输入年度预算，系统会自动判断预算档位。";
}

async function loadPrograms() {
  const programs = await api("/api/programs");
  $("#programs").innerHTML = renderProgramLibrary(programs);
}

async function loadLlmStatus() {
  try {
    const status = await api("/api/llm-status");
    $("#llm-status").textContent = status.enabled
      ? `DeepSeek 已配置：${status.model}。勾选开关后，本次读取或分析会使用 LLM 增强。`
      : "DeepSeek 未配置：当前只能使用本地规则引擎。";
    $("#use-llm").disabled = !status.enabled;
  } catch {
    $("#llm-status").textContent = "LLM 状态读取失败，当前按本地规则模式使用。";
    $("#use-llm").disabled = true;
  }
}

function renderProgramLibrary(programs) {
  if (!programs.length) {
    return `<p class="muted">项目库还是空的。</p>`;
  }
  const grouped = groupPrograms(programs);
  const order = [
    "ai_product",
    "ai_cs",
    "data_math",
    "engineering",
    "hardware_robotics",
    "health_life",
    "law_policy_ethics",
    "business_finance",
    "social_education",
    "media_design",
    "environment_energy",
    "humanities_language",
    "interdisciplinary",
  ];
  return order
    .filter((tag) => grouped[tag]?.length)
    .map((tag) => `
      <details class="program-group">
        <summary>
          <strong>${TAG_LABELS[tag] || tag}</strong>
          <span>${grouped[tag].length} 个项目</span>
        </summary>
        <div class="group-items">
          ${grouped[tag].map(renderProgramCard).join("")}
        </div>
      </details>
    `).join("");
}

function groupPrograms(programs) {
  const grouped = {};
  programs.forEach((program) => {
    const primary = program.course_tags?.[0] || "interdisciplinary";
    grouped[primary] ||= [];
    grouped[primary].push(program);
  });
  return grouped;
}

function renderProgramCard(program) {
  return `
    <article class="card">
      <strong>${program.school} · ${program.name}</strong>
      <div class="card-meta">
        <span class="badge">${program.region}</span>
        ${program.course_tags.map((tag) => `<span class="badge">${TAG_LABELS[tag] || tag}</span>`).join("")}
      </div>
      <p>${program.summary || program.courses}</p>
      <details class="program-detail">
        <summary>展开原始内容</summary>
        <div><b>课程内容</b><p>${program.courses}</p></div>
        <div><b>申请要求</b><p>${program.requirements}</p></div>
        <div><b>职业方向</b><p>${program.career_focus || "暂无"}</p></div>
      </details>
    </article>
  `;
}

async function submitProgramUrl({ replaceExisting = false, allowFallback = false } = {}) {
  return fetch("/api/programs/from-url", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      url: $("#program-url").value,
      region: $("#url-region").value || "unknown",
      tuition_level: "medium",
      replace_existing: replaceExisting,
      allow_fallback: allowFallback,
      use_llm: $("#use-llm").checked,
    }),
  });
}

async function readJson(response) {
  try {
    return await response.json();
  } catch {
    return {};
  }
}

async function handleDuplicate(response, data, retry) {
  if (response.status !== 409) return { response, data, stopped: false };
  const detail = data.detail;
  const existing = detail.existing;
  const candidate = detail.candidate;
  const shouldReplace = window.confirm(
    `项目库里已经存在：${existing.school} · ${existing.name}\n\n新读取到的是：${candidate.school} · ${candidate.name}\n\n是否覆盖旧项目？`
  );
  if (!shouldReplace) {
    return { response, data, stopped: true, message: "已取消添加，项目库保持不变。" };
  }
  const nextResponse = await retry();
  return { response: nextResponse, data: await readJson(nextResponse), stopped: false };
}

$("#url-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("#url-message").textContent = "正在读取页面，会依次尝试多种抓取方式，部分学校官网可能需要 20-60 秒...";

  try {
    let response = await submitProgramUrl();
    let data = await readJson(response);

    if (response.status === 422) {
      const detail = data.detail;
      const candidate = detail.candidate;
      const shouldAddFallback = window.confirm(
        `没有读到官网正文：${detail.warning}\n\n系统可以先加入一个占位项目：${candidate.school} · ${candidate.name}\n\n是否仍然加入占位项目？`
      );
      if (!shouldAddFallback) {
        $("#url-message").textContent = "已取消添加。这个网站可能需要浏览器验证，建议使用下面的“手动添加正文”。";
        return;
      }
      response = await submitProgramUrl({ allowFallback: true });
      data = await readJson(response);
    }

    const duplicate = await handleDuplicate(response, data, () => submitProgramUrl({ replaceExisting: true, allowFallback: true }));
    if (duplicate.stopped) {
      $("#url-message").textContent = duplicate.message;
      return;
    }
    response = duplicate.response;
    data = duplicate.data;

    if (!response.ok) throw new Error(JSON.stringify(data));
    $("#url-message").textContent = data.warning
      ? `已${data.replaced ? "覆盖" : "加入"}占位项目：${data.program.school} · ${data.program.name}。链接读取警告：${data.warning}`
      : `已${data.replaced ? "覆盖" : "成功读取并加入"}：${data.program.school} · ${data.program.name}`;
    await loadPrograms();
  } catch (error) {
    $("#url-message").textContent = `读取失败：${error.message}`;
  }
});

$("#manual-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("#manual-message").textContent = "正在解析正文...";
  const payload = {
    school: $("#manual-school").value,
    name: $("#manual-name").value,
    region: $("#manual-region").value || "unknown",
    tuition_level: $("#manual-tuition").value,
    source_url: $("#manual-url").value,
    text: $("#manual-text").value,
    replace_existing: false,
    use_llm: $("#use-llm").checked,
  };

  try {
    let response = await fetch("/api/programs/from-text", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    let data = await readJson(response);

    const duplicate = await handleDuplicate(response, data, () => fetch("/api/programs/from-text", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...payload, replace_existing: true }),
    }));
    if (duplicate.stopped) {
      $("#manual-message").textContent = duplicate.message;
      return;
    }
    response = duplicate.response;
    data = duplicate.data;

    if (!response.ok) throw new Error(JSON.stringify(data));
    $("#manual-message").textContent = `已${data.replaced ? "覆盖" : "加入"}：${data.program.school} · ${data.program.name}`;
    await loadPrograms();
  } catch (error) {
    $("#manual-message").textContent = `添加失败：${error.message}`;
  }
});

$("#profile-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const profile = {
    major: $("#major").value,
    courses: $("#courses").value,
    projects: $("#projects").value,
    skills: $("#skills").value,
    language_score: $("#language").value,
    target_direction: $("#target").value,
    region_preference: $("#region").value,
    budget_preference: $("#budget").value,
  };
  if (Object.values(profile).every((value) => !value.trim())) {
    $("#summary").textContent = "请输入背景资料";
    $("#matches").innerHTML = "";
    return;
  }
  $("#summary").textContent = "分析中...";
  const payload = {
    profile,
    use_llm: $("#use-llm").checked,
  };
  const data = await api("/api/match", { method: "POST", body: JSON.stringify(payload) });
  $("#summary").textContent = data.summary;
  $("#matches").innerHTML = data.matches.map((match) => `
    <article class="card">
      <strong>${match.school} · ${match.name}</strong>
      <span class="badge">${match.category}</span>
      <span class="badge">${match.score}/100</span>
      <div>课程方向：${match.course_tags.join("、")}</div>
      <div><b>匹配优势</b>${list(match.matched_strengths)}</div>
      <div><b>能力差距</b>${list(match.gaps)}</div>
      <div><b>申请风险</b>${list(match.risks)}</div>
      <div><b>准备计划</b>${list(match.plan)}</div>
    </article>
  `).join("");
});

loadPrograms().catch(() => {
  $("#programs").textContent = "项目库读取失败。";
});
loadLlmStatus();
$("#budget").addEventListener("input", updateBudgetTier);
updateBudgetTier();

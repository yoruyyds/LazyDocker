/* LazyDocker Control - Modern SPA Frontend */
(() => {
  "use strict";

  const ICONS = {
    overview: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect width="7" height="7" x="3" y="3" rx="1.5"/><rect width="7" height="7" x="14" y="3" rx="1.5"/><rect width="7" height="7" x="14" y="14" rx="1.5"/><rect width="7" height="7" x="3" y="14" rx="1.5"/></svg>`,
    categories: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>`,
    monitor: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/></svg>`,
    ops: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>`,
    settings: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></svg>`,
    pin: `<svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/></svg>`,
    pinOutline: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/></svg>`,
    play: `<svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><polygon points="6 3 20 12 6 21 6 3"/></svg>`,
    stop: `<svg width="11" height="11" viewBox="0 0 24 24" fill="currentColor"><rect x="4" y="4" width="16" height="16" rx="2.5"/></svg>`,
    restart: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></svg>`,
    grid: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/></svg>`,
    list: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="8" x2="21" y1="6" y2="6"/><line x1="8" x2="21" y1="12" y2="12"/><line x1="8" x2="21" y1="18" y2="18"/><line x1="3" x2="3.01" y1="6" y2="6"/><line x1="3" x2="3.01" y1="12" y2="12"/><line x1="3" x2="3.01" y1="18" y2="18"/></svg>`,
    ext: `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7"/><path d="M7 7h10v10"/></svg>`,
    chevron: `<svg class="cat-chevron" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>`,
    copy: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>`,
    terminal: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/></svg>`,
    shield: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg>`,
    steth: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M11 2v2"/><path d="M5 2v2"/><path d="M5 3H4a2 2 0 0 0-2 2v4a6 6 0 0 0 12 0V5a2 2 0 0 0-2-2h-1"/><path d="M8 15a6 6 0 0 0 12 0v-3"/><circle cx="20" cy="10" r="2"/></svg>`,
    rocket: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/></svg>`,
    download: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>`,
    alert: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>`,
  };

  const NAV_META = {
    overview: { label: "总览", title: "容器总览", desc: "实时查看与控制所有本地容器" },
    categories: { label: "分类视图", title: "分类视图", desc: "按业务分类分组浏览与快捷操作" },
    monitor: { label: "实时监控", title: "实时监控", desc: "CPU 与内存占用排行及资源明细" },
    ops: { label: "运维工具", title: "运维工具", desc: "更新检测、批量启动、问题诊断与挂载安全" },
    settings: { label: "配置管理", title: "配置管理", desc: "拖拽调整顺序、自定义名称与分类" },
  };

  const state = {
    view: localStorage.getItem("ld_view") || "overview",
    layout: localStorage.getItem("ld_layout") || "grid",
    theme: localStorage.getItem("ld_theme") || "light",
    statusFilter: "all",
    categoryFilter: "__all__",
    sortBy: "default",
    search: "",
    navOrder: ["overview", "categories", "monitor", "ops", "settings"],
    collapsedCategories: new Set(),
    data: null,
    busyIds: new Set(),
    cpuHistory: [],
    memHistory: [],
    lastUpdatedText: "同步中…",
    autoRefreshTimer: null,
    opsTab: "updates",
    opsResults: { updates: null, diagnose: null, mounts: null, batch: null },
    opsLoading: { updates: false, diagnose: false, mounts: false, batch: false },
    drawer: {
      open: false,
      id: null,
      tab: "overview",
      detail: null,
      logs: "",
      logTail: 200,
      logFilter: "",
      logAutoTimer: null,
      diagnosis: null,
      loading: false,
    },
    confirmCallback: null,
    dockerOk: true,
    dockerVersion: "",
    backendTag: "",
  };

  const $ = (sel, root = document) => root.querySelector(sel);
  const esc = (str) =>
    String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  const fmtMem = (mb) => (mb >= 1024 ? `${(mb / 1024).toFixed(2)} GB` : `${Math.round(mb)} MB`);

  function applyTheme(theme) {
    state.theme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", state.theme);
    localStorage.setItem("ld_theme", state.theme);
  }

  function toast(message, type = "success") {
    const stack = $("#toastStack");
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.innerHTML = `<span class="toast-dot"></span><span>${esc(message)}</span>`;
    stack.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateY(8px)";
      el.style.transition = "all 0.18s ease";
      setTimeout(() => el.remove(), 200);
    }, 3000);
  }

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
      ...opts,
    });
    const text = await res.text();
    let json = null;
    try { json = text ? JSON.parse(text) : null; } catch {}
    if (!res.ok) {
      throw new Error((json && (json.detail || json.message)) || `请求失败 (${res.status})`);
    }
    return json;
  }

  function openConfirm({ title, desc, okText = "确认", danger = true, onConfirm }) {
    $("#confirmTitle").textContent = title;
    $("#confirmDesc").textContent = desc;
    $("#confirmIcon").innerHTML = ICONS.alert;
    const okBtn = $("#confirmOkBtn");
    okBtn.textContent = okText;
    okBtn.className = danger ? "btn btn-danger" : "btn btn-primary";
    state.confirmCallback = onConfirm;
    $("#confirmBackdrop").classList.add("open");
  }

  function closeConfirm() {
    $("#confirmBackdrop").classList.remove("open");
    state.confirmCallback = null;
  }

  function copyText(text, label = "已复制") {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(text).then(() => toast(label, "info")).catch(() => {});
    }
  }

  function statusLabel(status) {
    if (status === "running") return "运行中";
    if (status === "restarting") return "重启中";
    return "已停止";
  }

  function statusClass(status) {
    if (status === "running") return "running";
    if (status === "restarting") return "restarting";
    return "stopped";
  }

  function sparklineSvg(values, color, gradId) {
    if (!values.length) return "";
    const pts = values.length === 1 ? [values[0], values[0]] : values;
    const rawMax = Math.max(...pts);
    const rawMin = Math.min(...pts);
    const w = 98, h = 32, pad = 5;
    let coords;
    let lastX = w - 2, lastY = h * 0.56;
    if (rawMax - rawMin < Math.max(0.05, rawMax * 0.01)) {
      const midY = h * 0.56;
      lastY = midY;
      coords = pts.map((_, i) => {
        const x = 2 + (i / (pts.length - 1)) * (w - 4);
        return `${x.toFixed(1)},${midY.toFixed(1)}`;
      });
    } else {
      const span = rawMax - rawMin;
      coords = pts.map((v, i) => {
        const x = 2 + (i / (pts.length - 1)) * (w - 4);
        const y = h - pad - ((v - rawMin) / span) * (h - pad * 2);
        if (i === pts.length - 1) { lastX = x; lastY = y; }
        return `${x.toFixed(1)},${y.toFixed(1)}`;
      });
    }
    const id = gradId || `sg_${Math.random().toString(36).slice(2, 7)}`;
    const area = `2,${h} ${coords.join(" ")} ${w - 2},${h}`;
    return `<svg class="sparkline" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none">
      <defs>
        <linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="${color}" stop-opacity="0.28"/>
          <stop offset="100%" stop-color="${color}" stop-opacity="0.01"/>
        </linearGradient>
      </defs>
      <polygon points="${area}" fill="url(#${id})"/>
      <polyline points="${coords.join(" ")}" fill="none" stroke="${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="${lastX.toFixed(1)}" cy="${lastY.toFixed(1)}" r="4.5" fill="${color}" fill-opacity="0.22"/>
      <circle cx="${lastX.toFixed(1)}" cy="${lastY.toFixed(1)}" r="2.3" fill="${color}"/>
    </svg>`;
  }

  function renderPortsHtml(c, max = 3) {
    if (c.web_ports && c.web_ports.length) {
      const shown = c.web_ports.slice(0, max);
      const extra = c.web_ports.length - shown.length;
      const pills = shown.map(
        (p) => `<a class="port-pill" href="http://localhost:${p}" target="_blank" rel="noopener" title="在新标签页打开 localhost:${p}" onclick="event.stopPropagation()">${p} ${ICONS.ext}</a>`
      );
      if (extra > 0) {
        pills.push(`<span class="port-muted" title="更多端口: ${esc(c.web_ports.slice(max).join(", "))}">+${extra}</span>`);
      }
      return `<div class="ports-row">${pills.join("")}</div>`;
    }
    if (c.only_db_ports) {
      return `<div class="ports-row"><span class="port-muted" title="数据库内部端口: ${esc(c.all_ports.join(", "))}">内部服务 · DB</span></div>`;
    }
    return `<div class="ports-row"><span class="port-muted">内部服务 · 无端口</span></div>`;
  }

  function renderNav() {
    const navEl = $("#navList");
    const summary = state.data?.summary;
    navEl.innerHTML = state.navOrder
      .filter((id) => NAV_META[id])
      .map((id) => {
        const meta = NAV_META[id];
        let badge = "";
        if (summary) {
          if (id === "overview") badge = `<span class="nav-badge">${summary.running}/${summary.total}</span>`;
          else if (id === "categories") badge = `<span class="nav-badge">${summary.categories_count}</span>`;
          else if (id === "monitor") badge = `<span class="nav-badge">${summary.running}</span>`;
          else if (id === "ops" && summary.stopped > 0) badge = `<span class="nav-badge">${summary.stopped}</span>`;
        }
        return `<button class="nav-item ${state.view === id ? "active" : ""}" data-nav="${id}">
          ${ICONS[id]}<span>${meta.label}</span>${badge}
        </button>`;
      })
      .join("");
  }

  function updateHeader() {
    const meta = NAV_META[state.view] || NAV_META.overview;
    $("#pageTitle").textContent = meta.title;
    const s = state.data?.summary;
    if (s) {
      $("#pageSubtitle").textContent = `${meta.desc} · ${state.lastUpdatedText}`;
    } else {
      $("#pageSubtitle").textContent = meta.desc;
    }
    const pill = $("#dockerStatusPill");
    if (state.dockerOk) {
      const ver = state.dockerVersion ? `v${state.dockerVersion}` : "正常运行";
      const engine = state.backendTag ? `<span style="margin-left:auto;font-size:10px;opacity:0.65;font-family:var(--font-mono)">${esc(state.backendTag)}</span>` : "";
      pill.innerHTML = `<span class="status-dot running"></span><span class="docker-pill-text">Docker ${esc(ver)}</span>${engine}`;
    } else {
      pill.innerHTML = `<span class="status-dot stopped"></span><span class="docker-pill-text">Docker 未连接</span>`;
    }
  }

  function getFilteredContainers() {
    const list = state.data?.containers || [];
    const q = state.search.trim().toLowerCase();
    let result = list.filter((c) => {
      if (state.statusFilter === "running" && c.status !== "running") return false;
      if (state.statusFilter === "stopped" && c.status === "running") return false;
      if (state.statusFilter === "restarting" && c.status !== "restarting") return false;
      if (state.statusFilter === "pinned" && !c.pinned) return false;
      if (state.categoryFilter !== "__all__" && c.category !== state.categoryFilter) return false;
      if (q) {
        const hay = `${c.name} ${c.display_name} ${c.image} ${c.category} ${(c.all_ports || []).join(" ")}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    switch (state.sortBy) {
      case "name":
        result = [...result].sort((a, b) => a.display_name.localeCompare(b.display_name, "zh-CN"));
        break;
      case "cpu":
        result = [...result].sort((a, b) => (b.stats?.cpu_percent ?? -1) - (a.stats?.cpu_percent ?? -1));
        break;
      case "mem":
        result = [...result].sort((a, b) => (b.stats?.mem_usage_mb ?? -1) - (a.stats?.mem_usage_mb ?? -1));
        break;
      case "status":
        const rank = { running: 0, restarting: 1, exited: 2, created: 3 };
        result = [...result].sort((a, b) => (rank[a.status] ?? 9) - (rank[b.status] ?? 9) || a.display_name.localeCompare(b.display_name));
        break;
      default:
        result = [...result].sort((a, b) => (a.pinned === b.pinned ? 0 : a.pinned ? -1 : 1) || a.sort_order - b.sort_order || a.display_name.localeCompare(b.display_name, "zh-CN"));
    }
    return result;
  }

  function renderKpiBar() {
    const s = state.data?.summary;
    if (!s) return "";
    const runPct = s.total ? Math.round((s.running / s.total) * 100) : 0;
    const stopSub = s.restarting > 0 ? `含 ${s.restarting} 个重启中` : "已退出或未启动";
    const stopCalm = s.restarting > 0 ? "" : "is-calm";
    return `<div class="kpi-grid">
      <div class="kpi-card kpi-running">
        <div class="kpi-top">
          <span>运行中容器</span>
          <span class="kpi-icon-badge green"><span class="status-dot running" style="width:7px;height:7px"></span></span>
        </div>
        <div class="kpi-value-row"><span class="kpi-value">${s.running}</span><span class="kpi-unit">/ ${s.total}</span></div>
        <div class="kpi-bar"><div class="kpi-bar-fill green" style="width:${runPct}%"></div></div>
        <div class="kpi-foot"><span>在线率 ${runPct}%</span><span>${s.stats_count} 个已采集</span></div>
      </div>
      <div class="kpi-card kpi-stopped ${stopCalm}">
        <div class="kpi-top">
          <span>已停止容器</span>
          <span class="kpi-icon-badge ${s.restarting ? "amber" : "gray"}"><span class="status-dot ${s.restarting ? "restarting" : "stopped"}" style="width:7px;height:7px"></span></span>
        </div>
        <div class="kpi-value-row"><span class="kpi-value">${s.stopped + s.restarting}</span><span class="kpi-unit">个</span></div>
        <div class="kpi-foot"><span>${stopSub}</span><span>${s.categories_count} 个分类</span></div>
      </div>
      <div class="kpi-card kpi-cpu">
        <div class="kpi-top"><span>总 CPU 占用</span><span style="font-size:11px;color:var(--accent);font-weight:600">LIVE</span></div>
        <div class="kpi-main-row">
          <div class="kpi-value-row"><span class="kpi-value">${s.total_cpu.toFixed(1)}</span><span class="kpi-unit">%</span></div>
          ${sparklineSvg(state.cpuHistory, "var(--accent)", "gradCpu")}
        </div>
        <div class="kpi-foot"><span>${s.running} 个运行容器合计</span></div>
      </div>
      <div class="kpi-card kpi-mem">
        <div class="kpi-top"><span>总内存占用</span><span style="font-size:11px;color:var(--violet);font-weight:600">RAM</span></div>
        <div class="kpi-main-row">
          <div class="kpi-value-row"><span class="kpi-value">${s.total_mem_mb >= 1024 ? (s.total_mem_mb / 1024).toFixed(2) : Math.round(s.total_mem_mb)}</span><span class="kpi-unit">${s.total_mem_mb >= 1024 ? "GB" : "MB"}</span></div>
          ${sparklineSvg(state.memHistory, "var(--violet)", "gradMem")}
        </div>
        <div class="kpi-foot"><span>实时内存使用总量</span></div>
      </div>
    </div>`;
  }

  function renderFilterToolbar(filteredCount) {
    const s = state.data?.summary || { total: 0, running: 0, stopped: 0, restarting: 0 };
    const cats = state.data?.categories || [];
    const pinnedCount = (state.data?.containers || []).filter((c) => c.pinned).length;
    const tabs = [
      { id: "all", label: "全部", count: s.total },
      { id: "running", label: "运行中", count: s.running },
      { id: "stopped", label: "已停止", count: s.stopped + s.restarting },
      { id: "pinned", label: "置顶", count: pinnedCount },
    ];
    return `<div class="toolbar">
      <div class="toolbar-left">
        <div class="pill-group" role="tablist">
          ${tabs.map((t) => `<button class="pill-tab ${state.statusFilter === t.id ? "active" : ""}" data-status-filter="${t.id}">${t.label}<span class="pill-count">${t.count}</span></button>`).join("")}
        </div>
        <select class="ghost-select" id="catFilterSelect" aria-label="分类筛选">
          <option value="__all__">全部分类 (${cats.length})</option>
          ${cats.map((cat) => `<option value="${esc(cat.name)}" ${state.categoryFilter === cat.name ? "selected" : ""}>${esc(cat.name)} (${cat.running}/${cat.total})</option>`).join("")}
        </select>
        ${(state.search || state.statusFilter !== "all" || state.categoryFilter !== "__all__")
          ? `<button class="btn btn-ghost btn-sm" id="clearFiltersBtn">清除筛选 (${filteredCount})</button>`
          : ""}
      </div>
      <div class="toolbar-right">
        <select class="ghost-select" id="sortSelect" aria-label="排序方式">
          <option value="default" ${state.sortBy === "default" ? "selected" : ""}>置顶 / 默认排序</option>
          <option value="name" ${state.sortBy === "name" ? "selected" : ""}>按名称 A-Z</option>
          <option value="cpu" ${state.sortBy === "cpu" ? "selected" : ""}>按 CPU 降序</option>
          <option value="mem" ${state.sortBy === "mem" ? "selected" : ""}>按内存降序</option>
          <option value="status" ${state.sortBy === "status" ? "selected" : ""}>按状态排序</option>
        </select>
        <div class="pill-group">
          <button class="pill-tab ${state.layout === "grid" ? "active" : ""}" data-layout="grid" title="卡片网格">${ICONS.grid} 网格</button>
          <button class="pill-tab ${state.layout === "list" ? "active" : ""}" data-layout="list" title="高密度列表">${ICONS.list} 列表</button>
        </div>
      </div>
    </div>`;
  }

  function renderCard(c) {
    const busy = state.busyIds.has(c.id);
    const sc = statusClass(c.status);
    const statsHtml = c.stats
      ? `<div class="card-stats">
           <span class="mini-metric">CPU ${c.stats.cpu_percent.toFixed(1)}% <span class="mini-bar"><span style="width:${Math.min(c.stats.cpu_percent, 100)}%"></span></span></span>
           <span class="mini-metric">内存 ${fmtMem(c.stats.mem_usage_mb)}</span>
         </div>`
      : `<div class="card-stats"><span>${c.status === "running" ? "正在采集指标…" : c.display_name !== c.name ? `真实名: ${esc(c.name)}` : `ID: ${c.short_id}`}</span></div>`;

    const actionBtns = c.status === "running" || c.status === "restarting"
      ? `<button class="btn btn-secondary btn-sm" data-action="restart" data-id="${c.id}" ${busy ? "disabled" : ""} title="重启容器">${ICONS.restart}<span>重启</span></button>
         <button class="btn btn-danger-soft btn-sm" data-action="stop" data-id="${c.id}" ${busy ? "disabled" : ""} title="停止容器（Shift+点击免确认）">${ICONS.stop}<span>停止</span></button>`
      : `<button class="btn btn-primary btn-sm" data-action="start" data-id="${c.id}" ${busy ? "disabled" : ""} title="启动容器">${ICONS.play}<span>启动</span></button>`;

    return `<article class="container-card is-${sc} ${c.pinned ? "is-pinned" : ""}" data-card-id="${c.id}">
      <div class="card-head">
        <div class="card-title-wrap" data-open-drawer="${c.id}" title="点击查看详情与日志：${esc(c.display_name)}">
          <span class="status-dot ${sc}"></span>
          <span class="card-title">${esc(c.display_name)}</span>
        </div>
        <button class="pin-btn ${c.pinned ? "pinned" : ""}" data-action="pin" data-id="${c.id}" title="${c.pinned ? "取消置顶" : "置顶容器"}">
          ${c.pinned ? ICONS.pin : ICONS.pinOutline}
        </button>
        <span class="status-pill ${sc}">${statusLabel(c.status)}</span>
      </div>
      <div class="card-meta">
        <span class="cat-chip">${esc(c.category)}</span>
        <span class="image-text" title="${esc(c.image)}">${esc(c.image)}</span>
      </div>
      ${renderPortsHtml(c, 3)}
      ${statsHtml}
      <div class="card-foot">
        <button class="btn btn-ghost btn-sm" data-open-drawer="${c.id}" data-drawer-tab="logs" title="查看实时日志">${ICONS.terminal} 日志</button>
        <div class="card-actions">${actionBtns}</div>
      </div>
    </article>`;
  }

  function renderTable(list) {
    return `<div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>状态 / 容器名称</th>
            <th>分类</th>
            <th>访问端口</th>
            <th>CPU / 内存</th>
            <th style="text-align:right">操作</th>
          </tr>
        </thead>
        <tbody>
          ${list.map((c) => {
            const busy = state.busyIds.has(c.id);
            const sc = statusClass(c.status);
            const statsText = c.stats
              ? `<span style="font-family:var(--font-mono);font-size:12px">${c.stats.cpu_percent.toFixed(1)}% <span style="color:var(--text-muted)">/ ${fmtMem(c.stats.mem_usage_mb)}</span></span>`
              : `<span style="color:var(--text-muted);font-size:12px">${c.status === "running" ? "采集中" : "—"}</span>`;
            const btns = c.status === "running" || c.status === "restarting"
              ? `<button class="btn btn-secondary btn-sm" data-action="restart" data-id="${c.id}" ${busy ? "disabled" : ""} title="重启">${ICONS.restart}</button>
                 <button class="btn btn-danger-soft btn-sm" data-action="stop" data-id="${c.id}" ${busy ? "disabled" : ""} title="停止">${ICONS.stop} 停止</button>`
              : `<button class="btn btn-primary btn-sm" data-action="start" data-id="${c.id}" ${busy ? "disabled" : ""} title="启动">${ICONS.play} 启动</button>`;
            return `<tr class="row-${sc}">
              <td>
                <div class="cell-name" data-open-drawer="${c.id}">
                  <span class="status-dot ${sc}"></span>
                  <div style="min-width:0">
                    <div class="cell-title">${c.pinned ? `<span style="color:var(--accent);margin-right:3px">•</span>` : ""}${esc(c.display_name)}</div>
                    <div class="cell-sub" title="${esc(c.image)}">${esc(c.image)}</div>
                  </div>
                </div>
              </td>
              <td><span class="cat-chip">${esc(c.category)}</span></td>
              <td>${renderPortsHtml(c, 3)}</td>
              <td>${statsText}</td>
              <td>
                <div class="cell-actions">
                  <button class="pin-btn ${c.pinned ? "pinned" : ""}" data-action="pin" data-id="${c.id}" title="${c.pinned ? "取消置顶" : "置顶"}">${c.pinned ? ICONS.pin : ICONS.pinOutline}</button>
                  <button class="btn btn-ghost btn-sm" data-open-drawer="${c.id}" data-drawer-tab="logs" title="实时日志">${ICONS.terminal}</button>
                  ${btns}
                </div>
              </td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>
    </div>`;
  }

  function renderOverview() {
    const filtered = getFilteredContainers();
    const body = filtered.length
      ? (state.layout === "list"
          ? renderTable(filtered)
          : `<div class="cards-grid">${filtered.map(renderCard).join("")}</div>`)
      : `<div class="empty-state">
           <h3>没有匹配的容器</h3>
           <p>尝试调整搜索关键词、状态或分类筛选条件。</p>
           <button class="btn btn-secondary" id="emptyClearBtn">重置筛选</button>
         </div>`;
    return `${renderKpiBar()}${renderFilterToolbar(filtered.length)}${body}`;
  }

  function renderCategoriesView() {
    const filtered = getFilteredContainers();
    const map = new Map();
    for (const c of filtered) {
      if (!map.has(c.category)) map.set(c.category, []);
      map.get(c.category).push(c);
    }
    const orderedCats = [...map.entries()].sort((a, b) => {
      const oa = a[1][0]?.category_order ?? 999;
      const ob = b[1][0]?.category_order ?? 999;
      return oa - ob || a[0].localeCompare(b[0], "zh-CN");
    });

    const sections = orderedCats.length
      ? orderedCats.map(([cat, list]) => {
          const runN = list.filter((x) => x.status === "running").length;
          const collapsed = state.collapsedCategories.has(cat);
          const inner = state.layout === "list"
            ? renderTable(list)
            : `<div class="cards-grid">${list.map(renderCard).join("")}</div>`;
          return `<section class="cat-section ${collapsed ? "collapsed" : ""}">
            <div class="cat-header" data-toggle-cat="${esc(cat)}">
              <div class="cat-header-left">
                ${ICONS.chevron}
                <span>${esc(cat)}</span>
                <span class="nav-badge">${runN}/${list.length} 运行中</span>
              </div>
              <span style="font-size:12px;color:var(--text-muted)">点击折叠/展开</span>
            </div>
            <div class="cat-body">${inner}</div>
          </section>`;
        }).join("")
      : `<div class="empty-state"><h3>暂无匹配的分类或容器</h3><p>请清除筛选后重试。</p></div>`;

    return `${renderFilterToolbar(filtered.length)}${sections}`;
  }

  function renderMonitorView() {
    const running = (state.data?.containers || []).filter((c) => c.status === "running");
    if (!running.length) {
      return `${renderKpiBar()}<div class="empty-state"><h3>当前没有运行中的容器</h3><p>启动容器后即可在这里查看实时 CPU 与内存占用排行。</p></div>`;
    }
    const withStats = running.filter((c) => c.stats);
    const cpuTop = [...withStats].sort((a, b) => b.stats.cpu_percent - a.stats.cpu_percent).slice(0, 5);
    const memTop = [...withStats].sort((a, b) => b.stats.mem_percent - a.stats.mem_percent).slice(0, 5);
    const allSorted = [...withStats].sort((a, b) => (b.stats.cpu_percent + b.stats.mem_percent) - (a.stats.cpu_percent + a.stats.mem_percent));

    const barCls = (v) => (v > 80 ? "red" : v > 50 ? "amber" : "green");

    return `${renderKpiBar()}
      <div class="monitor-top-grid">
        <div class="panel-card">
          <div class="panel-title"><span>CPU 使用率 TOP 5</span><button class="btn btn-ghost btn-sm" id="forceStatsBtn">${ICONS.restart} 立即采样</button></div>
          ${cpuTop.map((c, i) => `
            <div class="rank-item">
              <div class="rank-row"><span class="rank-name">${i + 1}. ${esc(c.display_name)}</span><span class="rank-val">${c.stats.cpu_percent.toFixed(1)}%</span></div>
              <div class="progress-track"><div class="progress-fill ${barCls(c.stats.cpu_percent)}" style="width:${Math.min(c.stats.cpu_percent, 100)}%"></div></div>
            </div>`).join("") || `<div style="color:var(--text-muted);font-size:13px">正在采样…</div>`}
        </div>
        <div class="panel-card">
          <div class="panel-title"><span>内存使用率 TOP 5</span><span style="font-size:12px;color:var(--text-muted);font-weight:400">共 ${withStats.length} 个采样</span></div>
          ${memTop.map((c, i) => `
            <div class="rank-item">
              <div class="rank-row"><span class="rank-name">${i + 1}. ${esc(c.display_name)}</span><span class="rank-val">${c.stats.mem_percent.toFixed(1)}% · ${fmtMem(c.stats.mem_usage_mb)}</span></div>
              <div class="progress-track"><div class="progress-fill ${barCls(c.stats.mem_percent)}" style="width:${Math.min(c.stats.mem_percent, 100)}%"></div></div>
            </div>`).join("") || `<div style="color:var(--text-muted);font-size:13px">正在采样…</div>`}
        </div>
      </div>
      <div class="table-wrap">
        <table class="data-table">
          <thead><tr><th>容器</th><th>CPU %</th><th style="width:160px">CPU 负载</th><th>内存用量</th><th style="width:160px">内存占比</th><th>限制</th></tr></thead>
          <tbody>
            ${allSorted.map((c) => `<tr>
              <td><div class="cell-name" data-open-drawer="${c.id}"><span class="status-dot running"></span><span class="cell-title">${esc(c.display_name)}</span></div></td>
              <td style="font-family:var(--font-mono)">${c.stats.cpu_percent.toFixed(2)}%</td>
              <td><div class="progress-track"><div class="progress-fill ${barCls(c.stats.cpu_percent)}" style="width:${Math.min(c.stats.cpu_percent, 100)}%"></div></div></td>
              <td style="font-family:var(--font-mono)">${fmtMem(c.stats.mem_usage_mb)}</td>
              <td><div class="progress-track"><div class="progress-fill ${barCls(c.stats.mem_percent)}" style="width:${Math.min(c.stats.mem_percent, 100)}%"></div></div></td>
              <td style="font-family:var(--font-mono);color:var(--text-muted)">${fmtMem(c.stats.mem_limit_mb)}</td>
            </tr>`).join("")}
          </tbody>
        </table>
      </div>`;
  }

  function renderOpsView() {
    const stoppedExited = (state.data?.containers || []).filter((c) => c.status === "exited");
    const r = state.opsResults;
    const ld = state.opsLoading;

    let resultHtml = "";
    if (state.opsTab === "updates") {
      if (ld.updates) resultHtml = `<div class="panel-card">正在检查容器镜像更新…</div>`;
      else if (!r.updates) resultHtml = `<div class="empty-state"><h3>尚未检查更新</h3><p>点击上方「快速检查」比较本地镜像，或「完整检查」拉取最新官方镜像。</p></div>`;
      else {
        const up = r.updates;
        const latest = up.containers.filter((x) => x.is_latest === true).length;
        const outdated = up.containers.filter((x) => x.is_latest === false).length;
        const unknown = up.containers.filter((x) => x.is_latest === null).length;
        resultHtml = `<div class="panel-card">
          <div class="panel-title">
            <span>镜像更新检查结果（${up.check_type === "full" ? "已拉取官方镜像" : "基于本地镜像"} · 耗时 ${up.elapsed_time}s）</span>
            <button class="btn btn-secondary btn-sm" id="openUpdaterBtn">打开外部更新工具</button>
          </div>
          <div class="card-stats" style="margin-bottom:12px">
            <span class="status-pill running">最新 ${latest}</span>
            <span class="status-pill restarting">可更新 ${outdated}</span>
            <span class="status-pill stopped">未知 ${unknown}</span>
          </div>
          ${up.pull_errors?.length ? up.pull_errors.map((e) => `<div class="alert-item warn"><div class="alert-body">${esc(e)}</div></div>`).join("") : ""}
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>容器</th><th>当前镜像</th><th>镜像 ID</th><th>版本状态</th></tr></thead>
              <tbody>
                ${up.containers.map((item) => `<tr>
                  <td><strong>${esc(item.name)}</strong></td>
                  <td style="font-family:var(--font-mono);font-size:12px">${esc(item.current_tag)}</td>
                  <td style="font-family:var(--font-mono);font-size:12px;color:var(--text-muted)">${esc(item.current_id)}</td>
                  <td>${item.is_latest === true ? `<span class="status-pill running">最新</span>` : item.is_latest === false ? `<span class="status-pill restarting">可更新</span>` : `<span class="status-pill stopped">未知</span>`}</td>
                </tr>`).join("")}
              </tbody>
            </table>
          </div>
        </div>`;
      }
    } else if (state.opsTab === "diagnose") {
      if (ld.diagnose) resultHtml = `<div class="panel-card">正在扫描端口冲突、重启循环与无端口容器…</div>`;
      else if (!r.diagnose) resultHtml = `<div class="empty-state"><h3>尚未运行问题诊断</h3><p>点击上方「开始诊断」检查所有容器的健康风险。</p></div>`;
      else {
        const d = r.diagnose;
        const totalIssues = d.restarting.length + d.no_ports.length + d.port_conflicts.length;
        resultHtml = `<div class="panel-card">
          <div class="panel-title"><span>诊断报告</span><span class="status-pill ${totalIssues ? "restarting" : "running"}">${totalIssues ? `发现 ${totalIssues} 项提示` : "全部正常"}</span></div>
          ${d.restarting.map((x) => `<div class="alert-item danger">
            <div class="alert-head"><span>持续重启: ${esc(x.name)}</span><button class="btn btn-secondary btn-sm" data-open-drawer="${x.id}" data-drawer-tab="logs">查看日志</button></div>
            <div class="alert-body">${esc(x.diagnosis)} ${x.solution?.length ? `· 建议: ${esc(x.solution.join("；"))}` : ""}</div>
          </div>`).join("")}
          ${d.port_conflicts.map((x) => `<div class="alert-item danger">
            <div class="alert-head"><span>端口冲突: ${esc(x.port)}</span></div>
            <div class="alert-body">被多个容器同时使用: ${esc(x.containers.join("、"))}</div>
          </div>`).join("")}
          ${d.no_ports.map((x) => `<div class="alert-item warn">
            <div class="alert-head"><span>无外部端口映射: ${esc(x.name)}</span></div>
            <div class="alert-body">内部暴露端口: ${esc(x.exposed_ports.join(", "))}</div>
          </div>`).join("")}
          ${!totalIssues ? `<div class="alert-item success"><div class="alert-body">未发现重启循环、端口冲突或异常无端口服务。</div></div>` : ""}
        </div>`;
      }
    } else if (state.opsTab === "mounts") {
      if (ld.mounts) resultHtml = `<div class="panel-card">正在检查所有容器的数据挂载配置…</div>`;
      else if (!r.mounts) resultHtml = `<div class="empty-state"><h3>尚未检查数据挂载</h3><p>点击上方「检查挂载」识别可能存在数据丢失风险的容器。</p></div>`;
      else {
        const m = r.mounts;
        resultHtml = `<div class="panel-card">
          <div class="panel-title"><span>数据挂载安全报告（耗时 ${m.elapsed_time}s）</span>
            <div style="display:flex;gap:6px">
              <span class="status-pill ${m.problems.length ? "restarting" : "running"}">问题 ${m.problems.length}</span>
              <span class="status-pill stopped">警告 ${m.warnings.length}</span>
              <span class="status-pill running">正常 ${m.safe.length}</span>
            </div>
          </div>
          ${m.problems.map((x) => `<div class="alert-item danger">
            <div class="alert-head"><span>${esc(x.name)}</span><button class="btn btn-danger-soft btn-sm" data-fix-mount="${esc(x.name)}">自动修复挂载</button></div>
            <div class="alert-body">${esc(x.message)} ${x.path ? `<code>${esc(x.path)}</code>` : ""}</div>
          </div>`).join("")}
          ${m.warnings.map((x) => `<div class="alert-item warn">
            <div class="alert-head"><span>${esc(x.name)}</span><button class="btn btn-secondary btn-sm" data-fix-mount="${esc(x.name)}">添加数据卷</button></div>
            <div class="alert-body">${esc(x.message)}</div>
          </div>`).join("")}
          ${m.stateless.length ? `<div class="alert-item"><div class="alert-head"><span>无状态容器 (${m.stateless.length})</span></div><div class="alert-body">${esc(m.stateless.map((x) => x.name).join("、"))}</div></div>` : ""}
          ${m.safe.length ? `<div class="alert-item success"><div class="alert-head"><span>挂载正常 (${m.safe.length})</span></div><div class="alert-body">${esc(m.safe.map((x) => x.name).join("、"))}</div></div>` : ""}
        </div>`;
      }
    } else if (state.opsTab === "batch") {
      if (ld.batch) resultHtml = `<div class="panel-card">正在批量启动停止的容器…</div>`;
      else if (!r.batch) resultHtml = `<div class="empty-state"><h3>当前有 ${stoppedExited.length} 个已退出的容器</h3><p>${stoppedExited.length ? esc(stoppedExited.map((c) => c.display_name).join("、")) : "所有容器均处于运行状态。"}</p></div>`;
      else {
        const b = r.batch;
        resultHtml = `<div class="panel-card">
          <div class="panel-title"><span>批量启动完成</span><span class="status-pill running">成功 ${b.succeeded.length} / ${b.total}</span></div>
          ${b.succeeded.length ? `<div class="alert-item success"><div class="alert-body">已启动: ${esc(b.succeeded.join("、"))}</div></div>` : ""}
          ${b.failed.map((f) => `<div class="alert-item danger"><div class="alert-head"><span>${esc(f.name)}</span></div><div class="alert-body">${esc(f.error)}</div></div>`).join("")}
        </div>`;
      }
    }

    return `<div class="ops-grid">
      <div class="ops-card">
        <div class="ops-icon">${ICONS.download}</div>
        <h3>容器更新检查</h3>
        <p>比对本地或官方最新镜像 ID，快速识别可升级容器。</p>
        <div class="ops-btn-row">
          <button class="btn btn-secondary btn-sm" id="opsQuickUpdateBtn" ${ld.updates ? "disabled" : ""}>快速检查</button>
          <button class="btn btn-primary btn-sm" id="opsFullUpdateBtn" ${ld.updates ? "disabled" : ""}>完整检查</button>
        </div>
      </div>
      <div class="ops-card">
        <div class="ops-icon green">${ICONS.rocket}</div>
        <h3>批量启动停止容器</h3>
        <p>当前检测到 ${stoppedExited.length} 个已退出（exited）的容器。</p>
        <div class="ops-btn-row">
          <button class="btn btn-primary btn-sm" id="opsBatchStartBtn" ${ld.batch || !stoppedExited.length ? "disabled" : ""}>一键启动全部</button>
        </div>
      </div>
      <div class="ops-card">
        <div class="ops-icon amber">${ICONS.steth}</div>
        <h3>容器问题诊断</h3>
        <p>检测持续重启、端口冲突及无外部端口映射的服务。</p>
        <div class="ops-btn-row">
          <button class="btn btn-secondary btn-sm" id="opsDiagnoseBtn" ${ld.diagnose ? "disabled" : ""}>开始诊断</button>
        </div>
      </div>
      <div class="ops-card">
        <div class="ops-icon red">${ICONS.shield}</div>
        <h3>数据挂载安全检查</h3>
        <p>扫描危险挂载路径与缺失宿主机目录，防止数据丢失。</p>
        <div class="ops-btn-row">
          <button class="btn btn-secondary btn-sm" id="opsMountsBtn" ${ld.mounts ? "disabled" : ""}>检查挂载</button>
        </div>
      </div>
    </div>
    <div class="pill-group" style="margin-bottom:14px">
      ${[
        ["updates", "更新检查"],
        ["batch", "批量启动"],
        ["diagnose", "问题诊断"],
        ["mounts", "挂载安全"],
      ].map(([id, label]) => `<button class="pill-tab ${state.opsTab === id ? "active" : ""}" data-ops-tab="${id}">${label}</button>`).join("")}
    </div>
    ${resultHtml}`;
  }

  function renderSettingsView() {
    const cats = state.data?.categories || [];
    const containers = state.data?.containers || [];
    const q = state.search.trim().toLowerCase();
    const filtered = q
      ? containers.filter((c) => `${c.name} ${c.display_name} ${c.category}`.toLowerCase().includes(q))
      : containers;

    return `<div class="settings-grid">
      <div class="panel-card">
        <div class="panel-title"><span>分类显示顺序</span><span style="font-size:12px;color:var(--text-muted);font-weight:400">拖拽排序自动保存</span></div>
        <div class="drag-list" id="catDragList">
          ${cats.map((cat, idx) => `<div class="drag-item" draggable="true" data-drag-cat="${esc(cat.name)}">
            <span class="drag-handle">⋮⋮</span>
            <span>${esc(cat.name)}</span>
            <span class="drag-meta">${cat.running}/${cat.total} · #${idx + 1}</span>
          </div>`).join("")}
        </div>
      </div>
      <div class="panel-card">
        <div class="panel-title"><span>左侧导航顺序</span><button class="btn btn-ghost btn-sm" id="resetNavOrderBtn">恢复默认</button></div>
        <div class="drag-list" id="navDragList">
          ${state.navOrder.map((id, idx) => `<div class="drag-item" draggable="true" data-drag-nav="${id}">
            <span class="drag-handle">⋮⋮</span>
            <span>${NAV_META[id]?.label || id}</span>
            <span class="drag-meta">#${idx + 1}</span>
          </div>`).join("")}
        </div>
      </div>
    </div>

    <div class="panel-card">
      <div class="panel-title"><span>容器自定义配置</span><span style="font-size:12px;color:var(--text-muted);font-weight:400">点击任意行也可打开抽屉编辑 · 共 ${filtered.length} 个</span></div>
      <div class="table-wrap" style="box-shadow:none">
        <table class="data-table">
          <thead><tr><th>容器</th><th>显示名称</th><th>分类</th><th style="width:90px">排序号</th><th>置顶</th><th style="text-align:right">操作</th></tr></thead>
          <tbody>
            ${filtered.map((c) => `<tr>
              <td><div style="font-weight:600">${esc(c.name)}</div><div class="cell-sub">${c.short_id}</div></td>
              <td><input class="inline-input" style="width:160px" data-cfg-name="${c.id}" value="${esc(c.display_name)}" /></td>
              <td>
                <select class="inline-input" style="width:155px" data-cfg-cat="${c.id}">
                  ${(state.data?.all_known_categories || []).map((cat) => `<option value="${esc(cat)}" ${c.category === cat ? "selected" : ""}>${esc(cat)}</option>`).join("")}
                </select>
              </td>
              <td><input type="number" min="0" max="999" class="inline-input" style="width:74px" data-cfg-order="${c.id}" value="${c.sort_order}" /></td>
              <td><input type="checkbox" data-cfg-pin="${c.id}" ${c.pinned ? "checked" : ""} /></td>
              <td style="text-align:right;white-space:nowrap">
                <button class="btn btn-primary btn-sm" data-save-cfg="${c.id}">保存</button>
                ${c.has_custom_config ? `<button class="btn btn-ghost btn-sm" data-reset-cfg="${c.id}">重置</button>` : ""}
              </td>
            </tr>`).join("")}
          </tbody>
        </table>
      </div>
    </div>`;
  }

  function renderMain() {
    renderNav();
    updateHeader();
    if (!state.data) return;

    const main = $("#mainContent");
    if (state.view === "categories") main.innerHTML = renderCategoriesView();
    else if (state.view === "monitor") main.innerHTML = renderMonitorView();
    else if (state.view === "ops") main.innerHTML = renderOpsView();
    else if (state.view === "settings") {
      main.innerHTML = renderSettingsView();
      bindDragList($("#catDragList"), "cat");
      bindDragList($("#navDragList"), "nav");
    } else main.innerHTML = renderOverview();
  }

  function bindDragList(container, type) {
    if (!container) return;
    let dragging = null;
    container.querySelectorAll(".drag-item").forEach((item) => {
      item.addEventListener("dragstart", () => {
        dragging = item;
        item.classList.add("dragging");
      });
      item.addEventListener("dragend", async () => {
        item.classList.remove("dragging");
        container.querySelectorAll(".drag-item").forEach((el) => el.classList.remove("drag-over"));
        dragging = null;
        if (type === "cat") {
          const orders = {};
          [...container.querySelectorAll(".drag-item")].forEach((el, idx) => {
            orders[el.dataset.dragCat] = (idx + 1) * 10;
          });
          await api("/api/categories/order", { method: "PUT", body: JSON.stringify({ orders }) });
          toast("分类顺序已保存");
          await loadContainers(false);
        } else {
          const order = [...container.querySelectorAll(".drag-item")].map((el) => el.dataset.dragNav);
          state.navOrder = order;
          await api("/api/nav/order", { method: "PUT", body: JSON.stringify({ order }) });
          toast("导航顺序已保存");
          renderNav();
        }
      });
      item.addEventListener("dragover", (e) => {
        e.preventDefault();
        if (!dragging || dragging === item) return;
        const rect = item.getBoundingClientRect();
        const after = (e.clientY - rect.top) > rect.height / 2;
        item.classList.add("drag-over");
        container.insertBefore(dragging, after ? item.nextSibling : item);
      });
      item.addEventListener("dragleave", () => item.classList.remove("drag-over"));
    });
  }

  // ============ 数据加载与操作 ============

  async function refreshStatsInBackground(force = false) {
    try {
      const res = await api(`/api/stats?force=${force}`);
      if (!state.data || !res?.stats) return;
      let totalCpu = 0;
      let totalMem = 0;
      let count = 0;
      for (const c of state.data.containers) {
        const s = res.stats[c.id];
        if (c.status === "running" && s) {
          c.stats = s;
          totalCpu += s.cpu_percent;
          totalMem += s.mem_usage_mb;
          count++;
        }
      }
      state.data.summary.stats_count = count;
      state.data.summary.total_cpu = Number(totalCpu.toFixed(2));
      state.data.summary.total_mem_mb = Number(totalMem.toFixed(1));
      if (count > 0 || state.data.summary.running === 0) {
        state.cpuHistory.push(state.data.summary.total_cpu);
        state.memHistory.push(state.data.summary.total_mem_mb);
        if (state.cpuHistory.length > 18) state.cpuHistory.shift();
        if (state.memHistory.length > 18) state.memHistory.shift();
      }
      // 避免用户正在配置页编辑输入框时打断输入焦点
      if (state.view !== "settings") {
        renderMain();
      }
    } catch {}
  }

  async function loadContainers(forceStats = false, showSpin = false) {
    const btn = $("#refreshBtn");
    if (showSpin) btn.classList.add("spinning");
    try {
      const firstLoad = !state.data;
      const payload = await api(
        firstLoad
          ? "/api/containers?include_stats=false"
          : `/api/containers?include_stats=true&force_stats=${forceStats}`
      );
      state.data = payload;
      state.dockerOk = true;
      const now = new Date();
      state.lastUpdatedText = `${now.toTimeString().slice(0, 8)} 更新`;
      if (payload.summary.stats_count > 0 || payload.summary.running === 0) {
        state.cpuHistory.push(payload.summary.total_cpu);
        state.memHistory.push(payload.summary.total_mem_mb);
        if (state.cpuHistory.length > 18) state.cpuHistory.shift();
        if (state.memHistory.length > 18) state.memHistory.shift();
      }
      renderMain();
      if (state.drawer.open && state.drawer.id) {
        const updated = payload.containers.find((c) => c.id === state.drawer.id);
        if (updated) renderDrawerHeader(updated);
      }
      if (firstLoad && payload.summary.running > 0) {
        refreshStatsInBackground(false);
      }
    } catch (e) {
      state.dockerOk = false;
      updateHeader();
      if (!state.data) {
        $("#mainContent").innerHTML = `<div class="empty-state"><h3>无法连接到 Docker</h3><p>${esc(e.message)}</p><button class="btn btn-primary" onclick="location.reload()">重试</button></div>`;
      } else {
        toast(e.message, "error");
      }
    } finally {
      if (showSpin) setTimeout(() => btn.classList.remove("spinning"), 250);
    }
  }

  async function loadHealth() {
    try {
      const h = await api("/api/health");
      state.dockerOk = !!h.docker_connected;
      state.dockerVersion = h.docker_version || "";
      state.backendTag = h.backend === "rust-axum" ? "RUST" : "";
      updateHeader();
    } catch {}
  }

  async function loadNavOrder() {
    try {
      const res = await api("/api/nav/order");
      if (res?.order?.length) state.navOrder = res.order;
    } catch {}
  }

  async function runContainerAction(action, id, shiftKey = false) {
    const c = (state.data?.containers || []).find((x) => x.id === id);
    if (!c) return;

    if (action === "pin") {
      try {
        await api(`/api/containers/${id}/config`, {
          method: "PATCH",
          body: JSON.stringify({ pinned: !c.pinned }),
        });
        c.pinned = !c.pinned;
        toast(c.pinned ? `已置顶 ${c.display_name}` : `已取消置顶 ${c.display_name}`, "info");
        renderMain();
        if (state.drawer.open && state.drawer.id === id) renderDrawerHeader(c);
      } catch (e) {
        toast(e.message, "error");
      }
      return;
    }

    const execute = async () => {
      state.busyIds.add(id);
      renderMain();
      try {
        await api(`/api/containers/${id}/${action}`, { method: "POST" });
        const label = action === "start" ? "已启动" : action === "stop" ? "已停止" : "已重启";
        toast(`${label} ${c.display_name}`);
        await loadContainers(false);
        if (state.drawer.open && state.drawer.id === id) {
          await loadDrawerDetail(id);
        }
      } catch (e) {
        toast(e.message, "error");
      } finally {
        state.busyIds.delete(id);
        renderMain();
      }
    };

    if (action === "stop" && !shiftKey) {
      openConfirm({
        title: `停止容器「${c.display_name}」？`,
        desc: "停止后该容器提供的端口与服务将暂时不可访问。提示：按住 Shift 点击停止可跳过确认。",
        okText: "确认停止",
        danger: true,
        onConfirm: execute,
      });
    } else {
      await execute();
    }
  }

  // ============ 侧滑详情抽屉 ============

  function renderDrawerHeader(c) {
    $("#drawerStatusDot").className = `status-dot ${statusClass(c.status)}`;
    $("#drawerTitle").textContent = c.display_name;
    $("#drawerSubtitle").textContent = `${c.name} · ${c.short_id}`;
    const pinBtn = $("#drawerPinBtn");
    pinBtn.className = `icon-btn ${c.pinned ? "active" : ""}`;
    pinBtn.innerHTML = c.pinned ? ICONS.pin : ICONS.pinOutline;
    pinBtn.onclick = () => runContainerAction("pin", c.id);

    const bar = $("#drawerActionBar");
    const busy = state.busyIds.has(c.id);
    const ctrl = c.status === "running" || c.status === "restarting"
      ? `<button class="btn btn-secondary btn-sm" data-action="restart" data-id="${c.id}" ${busy ? "disabled" : ""}>${ICONS.restart} 重启</button>
         <button class="btn btn-danger-soft btn-sm" data-action="stop" data-id="${c.id}" ${busy ? "disabled" : ""}>${ICONS.stop} 停止</button>`
      : `<button class="btn btn-primary btn-sm" data-action="start" data-id="${c.id}" ${busy ? "disabled" : ""}>${ICONS.play} 启动</button>`;
    bar.innerHTML = `${ctrl}<span class="status-pill ${statusClass(c.status)}">${statusLabel(c.status)}</span><div style="margin-left:auto">${renderPortsHtml(c, 4)}</div>`;
  }

  async function openDrawer(id, tab = "overview") {
    const c = (state.data?.containers || []).find((x) => x.id === id);
    if (!c) return;
    stopDrawerLogAuto();
    state.drawer.open = true;
    state.drawer.id = id;
    state.drawer.tab = tab;
    state.drawer.detail = null;
    state.drawer.logs = "";
    state.drawer.diagnosis = null;

    document.querySelectorAll(".drawer-tab").forEach((el) => {
      el.classList.toggle("active", el.dataset.tab === tab);
    });
    renderDrawerHeader(c);
    $("#drawerBackdrop").classList.add("open");
    $("#detailDrawer").classList.add("open");
    $("#detailDrawer").setAttribute("aria-hidden", "false");

    await loadDrawerTabContent();
  }

  function closeDrawer() {
    stopDrawerLogAuto();
    state.drawer.open = false;
    state.drawer.id = null;
    $("#drawerBackdrop").classList.remove("open");
    $("#detailDrawer").classList.remove("open");
    $("#detailDrawer").setAttribute("aria-hidden", "true");
  }

  function stopDrawerLogAuto() {
    if (state.drawer.logAutoTimer) {
      clearInterval(state.drawer.logAutoTimer);
      state.drawer.logAutoTimer = null;
    }
  }

  async function loadDrawerDetail(id) {
    try {
      const detail = await api(`/api/containers/${id}`);
      state.drawer.detail = detail;
      if (state.drawer.open && state.drawer.id === id && state.drawer.tab === "overview") {
        renderDrawerBody();
      }
    } catch (e) {
      $("#drawerBody").innerHTML = `<div class="alert-item danger">${esc(e.message)}</div>`;
    }
  }

  async function loadDrawerLogs(id, silent = false) {
    if (!silent) $("#drawerBody").innerHTML = `<div style="color:var(--text-muted);font-size:13px">正在读取日志…</div>`;
    try {
      const res = await api(`/api/containers/${id}/logs?tail=${state.drawer.logTail}`);
      state.drawer.logs = res.logs || "";
      if (state.drawer.open && state.drawer.id === id && state.drawer.tab === "logs") {
        renderDrawerBody();
        const box = $("#drawerTerminal");
        if (box) box.scrollTop = box.scrollHeight;
      }
    } catch (e) {
      $("#drawerBody").innerHTML = `<div class="alert-item danger">${esc(e.message)}</div>`;
    }
  }

  async function loadDrawerDiagnosis(id) {
    $("#drawerBody").innerHTML = `<div style="color:var(--text-muted);font-size:13px">正在诊断端口与访问状态…</div>`;
    try {
      state.drawer.diagnosis = await api(`/api/containers/${id}/diagnose`, { method: "POST" });
      if (state.drawer.open && state.drawer.id === id && state.drawer.tab === "diagnose") {
        renderDrawerBody();
      }
    } catch (e) {
      $("#drawerBody").innerHTML = `<div class="alert-item danger">${esc(e.message)}</div>`;
    }
  }

  async function loadDrawerTabContent() {
    const id = state.drawer.id;
    const tab = state.drawer.tab;
    stopDrawerLogAuto();
    if (!id) return;
    if (tab === "overview") {
      $("#drawerBody").innerHTML = `<div style="color:var(--text-muted);font-size:13px">正在加载详情…</div>`;
      await loadDrawerDetail(id);
    } else if (tab === "logs") {
      await loadDrawerLogs(id);
    } else if (tab === "diagnose") {
      if (state.drawer.diagnosis) renderDrawerBody();
      else await loadDrawerDiagnosis(id);
    } else if (tab === "config") {
      renderDrawerBody();
    }
  }

  function renderDrawerBody() {
    const body = $("#drawerBody");
    const tab = state.drawer.tab;
    const id = state.drawer.id;
    const c = state.drawer.detail || (state.data?.containers || []).find((x) => x.id === id);
    if (!c) return;

    if (tab === "overview") {
      const mounts = c.mounts || [];
      const mappings = c.port_mappings || [];
      body.innerHTML = `
        <div class="kv-grid">
          <div class="kv-item"><div class="kv-label">镜像</div><div class="kv-val">${esc(c.image)}</div></div>
          <div class="kv-item"><div class="kv-label">重启策略</div><div class="kv-val">${esc(c.restart_policy || "no")}</div></div>
          <div class="kv-item"><div class="kv-label">容器 ID</div><div class="kv-val" style="display:flex;align-items:center;justify-content:space-between;gap:6px"><span>${c.short_id}</span><button class="pin-btn" id="copyIdBtn" title="复制完整 ID">${ICONS.copy}</button></div></div>
          <div class="kv-item"><div class="kv-label">分类</div><div class="kv-val" style="font-family:var(--font-sans)">${esc(c.category)}</div></div>
          ${c.stats ? `<div class="kv-item"><div class="kv-label">实时 CPU</div><div class="kv-val">${c.stats.cpu_percent.toFixed(2)}%</div></div>
          <div class="kv-item"><div class="kv-label">实时内存</div><div class="kv-val">${fmtMem(c.stats.mem_usage_mb)} / ${fmtMem(c.stats.mem_limit_mb)}</div></div>` : ""}
        </div>

        <div class="section-heading">端口映射 (${mappings.length})</div>
        ${mappings.length
          ? `<div class="table-wrap" style="box-shadow:none"><table class="data-table"><thead><tr><th>宿主机端口</th><th>容器端口</th></tr></thead><tbody>
              ${mappings.map((m) => `<tr><td style="font-family:var(--font-mono)">${m.host_port ? `<a class="port-pill" href="http://localhost:${m.host_port}" target="_blank" rel="noopener">${esc(m.host_port)} ${ICONS.ext}</a>` : `<span style="color:var(--text-muted)">未映射</span>`}</td><td style="font-family:var(--font-mono)">${esc(m.container_port)}</td></tr>`).join("")}
            </tbody></table></div>`
          : `<div style="font-size:12.5px;color:var(--text-muted)">内部服务 · 无端口映射</div>`}

        <div class="section-heading">数据挂载 (${mounts.length})</div>
        ${mounts.length
          ? mounts.map((m) => `<div class="alert-item"><div class="alert-head"><span style="font-size:12px">${esc(m.type || "mount")} · ${m.rw ? "读写" : "只读"}</span></div><div class="alert-body" style="font-family:var(--font-mono);font-size:11.5px;word-break:break-all">${esc(m.source)} → ${esc(m.destination)}</div></div>`).join("")
          : `<div style="font-size:12.5px;color:var(--text-muted)">无数据卷挂载</div>`}

        ${c.networks?.length ? `<div class="section-heading">网络</div><div class="ports-row">${c.networks.map((n) => `<span class="cat-chip">${esc(n)}</span>`).join("")}</div>` : ""}`;
      $("#copyIdBtn")?.addEventListener("click", () => copyText(c.id, "已复制完整容器 ID"));
    } else if (tab === "logs") {
      const filter = state.drawer.logFilter.trim().toLowerCase();
      const lines = (state.drawer.logs || "").split("\n");
      const filtered = filter ? lines.filter((l) => l.toLowerCase().includes(filter)).join("\n") : (state.drawer.logs || "（暂无日志输出）");
      body.innerHTML = `
        <div class="log-controls">
          <select class="ghost-select" id="logTailSelect" style="height:30px">
            ${[100, 200, 500, 1000].map((n) => `<option value="${n}" ${state.drawer.logTail === n ? "selected" : ""}>最近 ${n} 行</option>`).join("")}
          </select>
          <input class="inline-input" id="logFilterInput" style="flex:1;min-width:120px" placeholder="过滤日志关键字…" value="${esc(state.drawer.logFilter)}" />
          <button class="btn btn-secondary btn-sm" id="logRefreshBtn">${ICONS.restart} 刷新</button>
          <button class="btn btn-secondary btn-sm" id="logCopyBtn">${ICONS.copy} 复制</button>
        </div>
        <div class="terminal-box" id="drawerTerminal">${esc(filtered || "（无匹配日志行）")}</div>`;
      $("#logTailSelect").addEventListener("change", (e) => {
        state.drawer.logTail = Number(e.target.value);
        loadDrawerLogs(id);
      });
      $("#logFilterInput").addEventListener("input", (e) => {
        state.drawer.logFilter = e.target.value;
        const pos = e.target.selectionStart;
        renderDrawerBody();
        const inp = $("#logFilterInput");
        if (inp) { inp.focus(); inp.setSelectionRange(pos, pos); }
      });
      $("#logRefreshBtn").addEventListener("click", () => loadDrawerLogs(id));
      $("#logCopyBtn").addEventListener("click", () => copyText(state.drawer.logs, "已复制日志"));
    } else if (tab === "diagnose") {
      const d = state.drawer.diagnosis;
      if (!d) return;
      const sevCls = d.severity === "critical" ? "danger" : d.severity === "warning" ? "warn" : "success";
      const sevText = d.severity === "critical" ? "严重问题" : d.severity === "warning" ? "需要注意" : "运行正常";
      body.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">
          <span class="status-pill ${d.severity === "critical" ? "stopped" : d.severity === "warning" ? "restarting" : "running"}">${sevText}</span>
          <button class="btn btn-secondary btn-sm" id="rerunDiagBtn">${ICONS.restart} 重新诊断</button>
        </div>
        ${(d.issues || []).map((i) => `<div class="alert-item danger"><div class="alert-body">• ${esc(i.message)}</div></div>`).join("")}
        ${(d.warnings || []).map((w) => `<div class="alert-item warn"><div class="alert-body">• ${esc(w.message)}</div></div>`).join("")}
        <div class="alert-item ${sevCls}">
          <div class="alert-head"><span>智能建议</span></div>
          <div class="alert-body" style="white-space:pre-line">${esc(d.ai_suggestion || "")}</div>
        </div>
        ${d.ports?.length ? `<div class="section-heading">端口快捷访问</div><div class="ports-row">${d.ports.map((p) => `<a class="port-pill" href="http://localhost:${p}" target="_blank" rel="noopener">localhost:${p} ${ICONS.ext}</a>`).join("")}</div>` : ""}
        <div class="section-heading">快捷修复</div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn btn-primary btn-sm" data-action="start" data-id="${id}">${ICONS.play} 启动</button>
          <button class="btn btn-secondary btn-sm" data-action="restart" data-id="${id}">${ICONS.restart} 重启</button>
          <button class="btn btn-secondary btn-sm" id="diagGoLogsBtn">${ICONS.terminal} 查看日志</button>
        </div>`;
      $("#rerunDiagBtn").addEventListener("click", () => loadDrawerDiagnosis(id));
      $("#diagGoLogsBtn").addEventListener("click", () => {
        state.drawer.tab = "logs";
        document.querySelectorAll(".drawer-tab").forEach((el) => el.classList.toggle("active", el.dataset.tab === "logs"));
        loadDrawerTabContent();
      });
    } else if (tab === "config") {
      const known = state.data?.all_known_categories || [];
      body.innerHTML = `
        <div class="form-field">
          <label>显示名称</label>
          <input class="form-input" id="cfgDisplayName" value="${esc(c.display_name)}" placeholder="输入自定义显示名" />
        </div>
        <div class="form-field">
          <label>所属分类</label>
          <select class="form-select" id="cfgCategory">
            ${known.map((cat) => `<option value="${esc(cat)}" ${c.category === cat ? "selected" : ""}>${esc(cat)}</option>`).join("")}
            <option value="__custom__">＋ 自定义新分类…</option>
          </select>
        </div>
        <div class="form-field" id="customCatWrap" style="display:none">
          <label>新分类名称</label>
          <input class="form-input" id="cfgCustomCat" placeholder="例如：🎮 游戏服务" />
        </div>
        <div class="form-field">
          <label>排序权重（数字越小越靠前）</label>
          <input type="number" min="0" max="999" class="form-input" id="cfgSortOrder" value="${c.sort_order}" />
        </div>
        <label style="display:flex;align-items:center;gap:8px;font-size:13px;margin:12px 0 18px;cursor:pointer">
          <input type="checkbox" id="cfgPinned" ${c.pinned ? "checked" : ""} /> 置顶此容器到列表最前
        </label>
        <div style="display:flex;gap:8px">
          <button class="btn btn-primary" id="cfgSaveBtn">保存配置</button>
          <button class="btn btn-secondary" id="cfgResetBtn">恢复默认</button>
        </div>`;
      $("#cfgCategory").addEventListener("change", (e) => {
        $("#customCatWrap").style.display = e.target.value === "__custom__" ? "flex" : "none";
      });
      $("#cfgSaveBtn").addEventListener("click", async () => {
        const display_name = $("#cfgDisplayName").value.trim();
        let category = $("#cfgCategory").value;
        if (category === "__custom__") category = $("#cfgCustomCat").value.trim();
        const sort_order = Number($("#cfgSortOrder").value) || 999;
        const pinned = $("#cfgPinned").checked;
        if (!display_name || !category) return toast("请填写显示名称与分类", "error");
        await api(`/api/containers/${id}/config`, {
          method: "PATCH",
          body: JSON.stringify({ display_name, category, sort_order, pinned }),
        });
        toast(`已保存 ${display_name} 的配置`);
        await loadContainers(false);
        const updated = state.data.containers.find((x) => x.id === id);
        if (updated) renderDrawerHeader(updated);
      });
      $("#cfgResetBtn").addEventListener("click", async () => {
        await api(`/api/containers/${id}/config`, { method: "DELETE" });
        toast("已恢复默认配置", "info");
        await loadContainers(false);
        const updated = state.data.containers.find((x) => x.id === id);
        if (updated) {
          state.drawer.detail = null;
          renderDrawerHeader(updated);
          renderDrawerBody();
        }
      });
    }
  }

  function setupAutoRefresh(seconds) {
    if (state.autoRefreshTimer) {
      clearInterval(state.autoRefreshTimer);
      state.autoRefreshTimer = null;
    }
    if (seconds > 0) {
      state.autoRefreshTimer = setInterval(() => {
        if (!document.hidden && !state.busyIds.size && state.view !== "settings") {
          loadContainers(false, false);
        }
      }, seconds * 1000);
    }
  }

  // ============ 全局事件委托 ============

  document.addEventListener("click", async (e) => {
    const navBtn = e.target.closest("[data-nav]");
    if (navBtn) {
      state.view = navBtn.dataset.nav;
      localStorage.setItem("ld_view", state.view);
      $("#sidebar").classList.remove("mobile-open");
      renderMain();
      return;
    }

    const statusBtn = e.target.closest("[data-status-filter]");
    if (statusBtn) {
      state.statusFilter = statusBtn.dataset.statusFilter;
      renderMain();
      return;
    }

    const layoutBtn = e.target.closest("[data-layout]");
    if (layoutBtn) {
      state.layout = layoutBtn.dataset.layout;
      localStorage.setItem("ld_layout", state.layout);
      renderMain();
      return;
    }

    const catToggle = e.target.closest("[data-toggle-cat]");
    if (catToggle) {
      const cat = catToggle.dataset.toggleCat;
      if (state.collapsedCategories.has(cat)) state.collapsedCategories.delete(cat);
      else state.collapsedCategories.add(cat);
      renderMain();
      return;
    }

    const actionBtn = e.target.closest("[data-action]");
    if (actionBtn) {
      e.stopPropagation();
      await runContainerAction(actionBtn.dataset.action, actionBtn.dataset.id, e.shiftKey);
      return;
    }

    const openDrawerEl = e.target.closest("[data-open-drawer]");
    if (openDrawerEl) {
      await openDrawer(openDrawerEl.dataset.openDrawer, openDrawerEl.dataset.drawerTab || "overview");
      return;
    }

    if (e.target.id === "clearFiltersBtn" || e.target.id === "emptyClearBtn") {
      state.search = "";
      state.statusFilter = "all";
      state.categoryFilter = "__all__";
      $("#globalSearch").value = "";
      renderMain();
      return;
    }

    if (e.target.id === "forceStatsBtn") {
      await loadContainers(true, true);
      toast("已重新采集实时资源指标", "info");
      return;
    }

    const opsTabBtn = e.target.closest("[data-ops-tab]");
    if (opsTabBtn) {
      state.opsTab = opsTabBtn.dataset.opsTab;
      renderMain();
      return;
    }

    if (e.target.id === "opsQuickUpdateBtn" || e.target.id === "opsFullUpdateBtn") {
      const pull = e.target.id === "opsFullUpdateBtn";
      state.opsTab = "updates";
      state.opsLoading.updates = true;
      renderMain();
      try {
        state.opsResults.updates = await api(`/api/ops/updates?pull=${pull}`, { method: "POST" });
        toast(pull ? "完整镜像更新检查完成" : "快速更新检查完成");
      } catch (err) {
        toast(err.message, "error");
      } finally {
        state.opsLoading.updates = false;
        renderMain();
      }
      return;
    }

    if (e.target.id === "openUpdaterBtn") {
      try {
        const res = await api("/api/ops/open-updater", { method: "POST" });
        toast(res.message, res.success ? "info" : "error");
      } catch (err) {
        toast(err.message, "error");
      }
      return;
    }

    if (e.target.id === "opsBatchStartBtn") {
      openConfirm({
        title: "一键启动所有已停止容器？",
        desc: "将会逐一尝试启动所有 status 为 exited 的容器。",
        okText: "立即启动",
        danger: false,
        onConfirm: async () => {
          state.opsTab = "batch";
          state.opsLoading.batch = true;
          renderMain();
          try {
            state.opsResults.batch = await api("/api/containers/batch-start", { method: "POST" });
            toast(`已启动 ${state.opsResults.batch.succeeded.length} 个容器`);
            await loadContainers(false);
          } catch (err) {
            toast(err.message, "error");
          } finally {
            state.opsLoading.batch = false;
            renderMain();
          }
        },
      });
      return;
    }

    if (e.target.id === "opsDiagnoseBtn") {
      state.opsTab = "diagnose";
      state.opsLoading.diagnose = true;
      renderMain();
      try {
        state.opsResults.diagnose = await api("/api/ops/diagnose", { method: "POST" });
        toast("容器问题诊断完成");
      } catch (err) {
        toast(err.message, "error");
      } finally {
        state.opsLoading.diagnose = false;
        renderMain();
      }
      return;
    }

    if (e.target.id === "opsMountsBtn") {
      state.opsTab = "mounts";
      state.opsLoading.mounts = true;
      renderMain();
      try {
        state.opsResults.mounts = await api("/api/ops/mounts", { method: "POST" });
        toast("数据挂载安全检查完成");
      } catch (err) {
        toast(err.message, "error");
      } finally {
        state.opsLoading.mounts = false;
        renderMain();
      }
      return;
    }

    const fixMountBtn = e.target.closest("[data-fix-mount]");
    if (fixMountBtn) {
      const name = fixMountBtn.dataset.fixMount;
      openConfirm({
        title: `自动修复「${name}」挂载？`,
        desc: "将会停止并重建该容器，创建宿主机数据目录并挂载至 /data。若容器内此前存在未持久化数据，可能会丢失。",
        okText: "确认修复",
        danger: true,
        onConfirm: async () => {
          try {
            const res = await api(`/api/ops/mounts/${encodeURIComponent(name)}/fix`, { method: "POST" });
            toast(res.message, res.success ? "success" : "error");
            if (res.success) {
              state.opsResults.mounts = await api("/api/ops/mounts", { method: "POST" });
              await loadContainers(false);
            }
          } catch (err) {
            toast(err.message, "error");
          }
        },
      });
      return;
    }

    if (e.target.id === "resetNavOrderBtn") {
      const order = ["overview", "categories", "monitor", "ops", "settings"];
      state.navOrder = order;
      await api("/api/nav/order", { method: "PUT", body: JSON.stringify({ order }) });
      toast("已恢复默认导航顺序", "info");
      renderMain();
      return;
    }

    const saveCfgBtn = e.target.closest("[data-save-cfg]");
    if (saveCfgBtn) {
      const id = saveCfgBtn.dataset.saveCfg;
      const payload = {
        display_name: $(`[data-cfg-name="${id}"]`).value.trim(),
        category: $(`[data-cfg-cat="${id}"]`).value,
        sort_order: Number($(`[data-cfg-order="${id}"]`).value) || 999,
        pinned: $(`[data-cfg-pin="${id}"]`).checked,
      };
      await api(`/api/containers/${id}/config`, { method: "PATCH", body: JSON.stringify(payload) });
      toast(`已保存 ${payload.display_name}`);
      await loadContainers(false);
      return;
    }

    const resetCfgBtn = e.target.closest("[data-reset-cfg]");
    if (resetCfgBtn) {
      const id = resetCfgBtn.dataset.resetCfg;
      await api(`/api/containers/${id}/config`, { method: "DELETE" });
      toast("已恢复默认配置", "info");
      await loadContainers(false);
    }
  });

  document.addEventListener("change", (e) => {
    if (e.target.id === "catFilterSelect") {
      state.categoryFilter = e.target.value;
      renderMain();
    } else if (e.target.id === "sortSelect") {
      state.sortBy = e.target.value;
      renderMain();
    } else if (e.target.id === "autoRefreshSelect") {
      setupAutoRefresh(Number(e.target.value));
    }
  });

  $("#globalSearch").addEventListener("input", (e) => {
    state.search = e.target.value;
    renderMain();
  });

  $("#refreshBtn").addEventListener("click", () => loadContainers(true, true));
  $("#themeToggleBtn").addEventListener("click", () => applyTheme(state.theme === "light" ? "dark" : "light"));
  $("#mobileMenuBtn").addEventListener("click", () => $("#sidebar").classList.toggle("mobile-open"));
  $("#drawerBackdrop").addEventListener("click", closeDrawer);
  $("#drawerCloseBtn").addEventListener("click", closeDrawer);
  $("#confirmCancelBtn").addEventListener("click", closeConfirm);
  $("#confirmBackdrop").addEventListener("click", (e) => { if (e.target.id === "confirmBackdrop") closeConfirm(); });
  $("#confirmOkBtn").addEventListener("click", async () => {
    const fn = state.confirmCallback;
    closeConfirm();
    if (fn) await fn();
  });

  document.querySelectorAll(".drawer-tab").forEach((el) => {
    el.addEventListener("click", () => {
      state.drawer.tab = el.dataset.tab;
      document.querySelectorAll(".drawer-tab").forEach((t) => t.classList.toggle("active", t === el));
      loadDrawerTabContent();
    });
  });

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      $("#globalSearch").focus();
      $("#globalSearch").select();
    } else if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {
      e.preventDefault();
      $("#globalSearch").focus();
    } else if (e.key === "Escape") {
      if ($("#confirmBackdrop").classList.contains("open")) closeConfirm();
      else if (state.drawer.open) closeDrawer();
    }
  });

  // 初始化
  applyTheme(state.theme);
  loadHealth();
  loadNavOrder().then(() => loadContainers(false, false));
  setupAutoRefresh(Number($("#autoRefreshSelect").value));
})();

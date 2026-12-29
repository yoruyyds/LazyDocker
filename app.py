"""
LazyDocker Control - Docker 容器管理面板
基于 Streamlit 构建的轻量级 Docker 容器管理工具
"""

import html
import json
import os
import subprocess
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import docker
import streamlit as st
from docker.errors import DockerException
from streamlit_sortables import sort_items

from container_access_fixer import ContainerAccessDiagnostics, get_ai_suggestion


# 页面配置
st.set_page_config(
    page_title="LazyDocker 管理面板",
    page_icon="assets/icon_64.png" if Path("assets/icon_64.png").exists() else "🐳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 初始化全局界面状态
if "theme" not in st.session_state:
    st.session_state.theme = "light"
if "layout_mode" not in st.session_state:
    st.session_state.layout_mode = "网格"


def load_custom_css():
    """加载自定义 CSS 样式与浅/深色主题变量"""
    css_file = Path("assets/style.css")
    base_css = ""
    if css_file.exists():
        with open(css_file, "r", encoding="utf-8") as f:
            base_css = f.read()

    if st.session_state.theme == "dark":
        dark_overrides = """
:root {
    --ld-bg: #0F1117;
    --ld-bg-elevated: #171A23;
    --ld-bg-subtle: #1D212D;
    --ld-bg-hover: #242938;
    --ld-sidebar-bg: #13161E;
    --ld-border: rgba(255, 255, 255, 0.08);
    --ld-border-strong: rgba(255, 255, 255, 0.16);
    --ld-text: #F1F5F9;
    --ld-text-secondary: #CBD5E1;
    --ld-text-muted: #64748B;
    --ld-accent: #818CF8;
    --ld-accent-hover: #6366F1;
    --ld-accent-soft: rgba(129, 140, 248, 0.14);
    --ld-accent-soft-hover: rgba(129, 140, 248, 0.22);
    --ld-accent-border: rgba(129, 140, 248, 0.34);
    --ld-green: #34D399;
    --ld-green-soft: rgba(16, 185, 129, 0.14);
    --ld-green-text: #6EE7B7;
    --ld-green-border: rgba(52, 211, 153, 0.30);
    --ld-amber: #FBBF24;
    --ld-amber-soft: rgba(245, 158, 11, 0.14);
    --ld-amber-text: #FCD34D;
    --ld-amber-border: rgba(251, 191, 36, 0.30);
    --ld-red: #F87171;
    --ld-red-soft: rgba(239, 68, 68, 0.14);
    --ld-red-text: #FCA5A5;
    --ld-red-border: rgba(248, 113, 113, 0.30);
    --ld-gray-dot: #64748B;
    --ld-gray-soft: rgba(148, 163, 184, 0.12);
    --ld-gray-text: #94A3B8;
    --ld-gray-border: rgba(148, 163, 184, 0.24);
    --ld-shadow-xs: 0 1px 2px rgba(0, 0, 0, 0.28);
    --ld-shadow-sm: 0 6px 18px rgba(0, 0, 0, 0.36);
}

.stApp, [data-testid="stAppViewContainer"], .main {
    background: var(--ld-bg) !important;
    color: var(--ld-text) !important;
}

label, .stCaption, [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: var(--ld-text-secondary) !important;
}

[data-baseweb="popover"] > div,
[data-baseweb="menu"],
ul[role="listbox"] {
    background: #1B1F2B !important;
    border-color: rgba(255, 255, 255, 0.12) !important;
    color: #F1F5F9 !important;
}

li[role="option"] {
    color: #E2E8F0 !important;
}

li[role="option"]:hover,
li[role="option"][aria-selected="true"] {
    background: rgba(129, 140, 248, 0.18) !important;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] span,
[data-testid="stTextInput"] input::placeholder {
    color: var(--ld-text-secondary) !important;
}

[data-testid="stButtonGroup"] button {
    background: var(--ld-bg-elevated) !important;
    color: var(--ld-text-secondary) !important;
    border-color: var(--ld-border) !important;
}

[data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[aria-checked="true"] {
    background: var(--ld-accent-soft) !important;
    color: var(--ld-accent) !important;
    border-color: var(--ld-accent-border) !important;
}

[data-testid="stPopoverBody"] {
    background: #1B1F2B !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
}

[data-testid="stExpanderDetails"] {
    color: var(--ld-text-secondary) !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] p {
    color: var(--ld-text) !important;
}

[data-testid="stSidebar"] [data-testid="stExpander"] details {
    background: #171A23 !important;
    border-color: rgba(255, 255, 255, 0.08) !important;
}

[data-testid="stSidebar"] [data-testid="stExpander"] summary,
[data-testid="stSidebar"] [data-testid="stExpander"] summary p {
    color: var(--ld-text) !important;
}

[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stTextInput"] [data-baseweb="base-input"],
[data-testid="stTextInput"] input {
    background-color: #171A23 !important;
    color: #F1F5F9 !important;
}

[data-testid="stTextInput"] input::placeholder {
    color: #64748B !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: #171A23 !important;
    border-color: rgba(255, 255, 255, 0.12) !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stSelectbox"] [data-baseweb="select"] div,
[data-testid="stSelectbox"] svg {
    color: #F1F5F9 !important;
    fill: #CBD5E1 !important;
}

button[data-testid="stBaseButton-secondary"],
button[data-testid="stPopoverButton"],
[data-testid="stPopover"] > button {
    background-color: #1E2230 !important;
    color: #CBD5E1 !important;
    border: 1px solid rgba(255, 255, 255, 0.10) !important;
}

button[data-testid="stBaseButton-secondary"] p,
button[data-testid="stPopoverButton"] p,
[data-testid="stPopover"] > button p {
    color: #CBD5E1 !important;
}

button[data-testid="stBaseButton-secondary"]:hover,
button[data-testid="stPopoverButton"]:hover,
[data-testid="stPopover"] > button:hover {
    background-color: #282D3E !important;
    color: #FFFFFF !important;
    border-color: rgba(129, 140, 248, 0.35) !important;
}

button[data-testid="stBaseButton-secondary"]:hover p,
button[data-testid="stPopoverButton"]:hover p,
[data-testid="stPopover"] > button:hover p {
    color: #FFFFFF !important;
}

[data-testid="stPopoverBody"] p,
[data-testid="stPopoverBody"] span {
    color: #E2E8F0 !important;
}

[data-testid="stButtonGroup"] button {
    background-color: #171A23 !important;
    color: #CBD5E1 !important;
    border-color: rgba(255, 255, 255, 0.10) !important;
}

[data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[kind="segmented_controlActive"] {
    background-color: rgba(129, 140, 248, 0.18) !important;
    color: #A5B4FC !important;
    border-color: rgba(129, 140, 248, 0.38) !important;
}
"""
        st.markdown(f"<style>{base_css}\n{dark_overrides}</style>", unsafe_allow_html=True)
    else:
        st.markdown(f"<style>{base_css}</style>", unsafe_allow_html=True)


load_custom_css()


# ============ 常量与配置 ============

CATEGORY_MAP = {
    "🎨 AI 绘画": ["comfy", "stable", "sd", "diffusion", "webui"],
    "🤖 大模型/聊天": ["gpt", "ollama", "deepseek", "llama", "chatgpt", "openai"],
    "🗄️ 数据库": ["mysql", "redis", "postgres", "mongodb", "mariadb", "elasticsearch"],
    "⬇️ 下载工具": ["qbittorrent", "transmission", "aria2", "download"],
    "🌐 Web 服务": ["nginx", "apache", "caddy", "traefik"],
    "📊 监控工具": ["grafana", "prometheus", "portainer", "netdata"],
}

DEFAULT_CATEGORY = "📦 其他应用"

CATEGORY_ORDER_FILE = Path("category_order.json")
VIEW_MODE_ORDER_FILE = Path("view_mode_order.json")
CONFIG_FILE = Path("container_config.json")

DEFAULT_VIEW_MODES = ["导航页", "容器列表", "实时监控", "容器管理", "分类排序"]

VIEW_MODE_ICONS = {
    "导航页": "🧭",
    "容器列表": "📦",
    "实时监控": "📊",
    "容器管理": "🛠️",
    "分类排序": "📂",
}

PREFERRED_WEB_PORTS = [80, 8080, 8188, 3000, 5000, 7860, 443, 8000, 8888, 9000]
DATABASE_PORTS = [3306, 5432, 6379, 27017, 1433, 5984, 9042, 7000, 7001]


# ============ 通知反馈助手 ============

def flash_toast(message, icon="✅"):
    """保存提示消息，在 rerun 后弹出 toast 通知"""
    st.session_state["_pending_toast"] = (message, icon)


def emit_pending_toast():
    """弹出上次操作遗留的 toast"""
    pending = st.session_state.pop("_pending_toast", None)
    if pending:
        msg, icon = pending
        st.toast(msg, icon=icon)


# ============ 配置文件读写（保留原后端逻辑） ============

def load_category_order():
    """加载分类排序配置"""
    if CATEGORY_ORDER_FILE.exists():
        try:
            with open(CATEGORY_ORDER_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_category_order(order_config):
    """保存分类排序配置"""
    with open(CATEGORY_ORDER_FILE, "w", encoding="utf-8") as f:
        json.dump(order_config, f, ensure_ascii=False, indent=2)


def get_category_order(category_name):
    """获取分类的排序顺序"""
    order_config = load_category_order()
    return order_config.get(category_name, 999)


def load_view_mode_order():
    """加载视图模式排序配置"""
    if VIEW_MODE_ORDER_FILE.exists():
        try:
            with open(VIEW_MODE_ORDER_FILE, "r", encoding="utf-8") as f:
                saved_order = json.load(f)
                for mode in DEFAULT_VIEW_MODES:
                    if mode not in saved_order:
                        saved_order.append(mode)
                return saved_order
        except Exception:
            return DEFAULT_VIEW_MODES.copy()
    return DEFAULT_VIEW_MODES.copy()


def save_view_mode_order(order_list):
    """保存视图模式排序配置"""
    with open(VIEW_MODE_ORDER_FILE, "w", encoding="utf-8") as f:
        json.dump(order_list, f, ensure_ascii=False, indent=2)


def load_container_config():
    """加载容器配置（自定义名称和分类）"""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_container_config(config):
    """保存容器配置"""
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def get_container_display_name(container_id, default_name):
    """获取容器的显示名称"""
    config = load_container_config()
    return config.get(container_id, {}).get("display_name", default_name)


def get_container_category(container_id, default_category):
    """获取容器的分类"""
    config = load_container_config()
    return config.get(container_id, {}).get("category", default_category)


def get_container_pinned(container_id):
    """获取容器是否置顶"""
    config = load_container_config()
    return config.get(container_id, {}).get("pinned", False)


def get_container_sort_order(container_id):
    """获取容器的排序顺序"""
    config = load_container_config()
    return config.get(container_id, {}).get("sort_order", 999)


def toggle_container_pin(container_id, display_name, is_pinned):
    """切换容器置顶状态"""
    config = load_container_config()
    if container_id not in config:
        config[container_id] = {}
    config[container_id]["pinned"] = not is_pinned
    save_container_config(config)
    flash_toast(
        f"已{'取消置顶' if is_pinned else '置顶'} {display_name}",
        icon="📌",
    )


def clear_stats_cache():
    """清除统计缓存以便重新采集"""
    st.session_state.pop("_stats_cache", None)
    st.session_state.pop("_stats_cache_ts", None)


# ============ Docker 连接与后端功能（原样保留） ============

def connect_docker():
    """连接到本地 Docker 守护进程"""
    try:
        client = docker.from_env()
        client.ping()
        return client
    except DockerException as e:
        st.error(f"❌ 无法连接到 Docker！请确保 Docker Desktop 正在运行。\n\n错误信息: {str(e)}")
        return None


def check_data_mounts(client):
    """检查所有容器的数据挂载情况"""
    start_time = time.time()
    all_containers = client.containers.list(all=True)

    dangerous_patterns = ["~/", "~\\"]
    stateless_keywords = [
        "excalidraw",
        "it-tools",
        "nginx",
        "caddy",
        "traefik",
        "proxy",
    ]

    problems = []
    warnings = []
    safe = []
    stateless = []

    for container in all_containers:
        container_name = container.name
        container_id = container.id
        binds = container.attrs.get("HostConfig", {}).get("Binds") or []
        mounts = container.attrs.get("Mounts") or []

        if not binds and not mounts:
            is_stateless = any(keyword in container_name.lower() for keyword in stateless_keywords)
            if is_stateless:
                stateless.append({
                    "name": container_name,
                    "id": container_id,
                    "message": "无状态容器，通常不需要数据持久化",
                })
            else:
                warnings.append({
                    "name": container_name,
                    "id": container_id,
                    "issue": "no_mount",
                    "message": "没有数据挂载，如果需要保存数据请添加数据卷",
                })
            continue

        has_problem = False
        for bind in binds:
            if not bind:
                continue
            parts = bind.split(":")
            if len(parts) < 2:
                continue
            source_path = parts[0]
            if "docker.sock" in source_path:
                continue

            for pattern in dangerous_patterns:
                if source_path.startswith(pattern):
                    problems.append({
                        "name": container_name,
                        "id": container_id,
                        "issue": "dangerous_path",
                        "path": source_path,
                        "message": f"使用了不安全的路径: {source_path}",
                        "can_auto_fix": True,
                    })
                    has_problem = True
                    break

            if has_problem:
                break

            if source_path.startswith(("C:", "D:", "E:", "F:", "/", "\\")):
                try:
                    if not Path(source_path).exists():
                        problems.append({
                            "name": container_name,
                            "id": container_id,
                            "issue": "path_not_exist",
                            "path": source_path,
                            "message": f"挂载路径不存在: {source_path}",
                            "can_auto_fix": True,
                        })
                        has_problem = True
                        break
                except Exception:
                    pass

        if not has_problem:
            safe.append({
                "name": container_name,
                "id": container_id,
                "message": "数据挂载配置正常",
            })

    return {
        "problems": problems,
        "warnings": warnings,
        "safe": safe,
        "stateless": stateless,
        "total": len(all_containers),
        "elapsed_time": time.time() - start_time,
    }


def diagnose_container_issues(client):
    """诊断容器问题：端口冲突、网络问题、重启循环等"""
    all_containers = client.containers.list(all=True)

    issues = {
        "restarting": [],
        "no_ports": [],
        "port_conflicts": [],
        "network_issues": [],
    }
    port_usage = defaultdict(list)

    for container in all_containers:
        container_name = container.name
        container_status = container.status
        ports_config = container.attrs.get("NetworkSettings", {}).get("Ports", {})
        host_ports = []

        if ports_config:
            for _container_port, host_bindings in ports_config.items():
                if host_bindings:
                    for binding in host_bindings:
                        if binding and "HostPort" in binding:
                            host_port = binding["HostPort"]
                            if host_port not in host_ports:
                                host_ports.append(host_port)
                                port_usage[host_port].append(container_name)

        if container_status == "restarting":
            try:
                logs = container.logs(tail=50).decode("utf-8", errors="ignore")
                diagnosis = "未知问题"
                solution = []
                logs_lower = logs.lower()
                if "eai_again" in logs_lower or "getaddrinfo" in logs_lower:
                    diagnosis = "数据库连接失败 - 无法解析主机名"
                    solution = [
                        "检查数据库容器是否运行",
                        "确认容器在同一网络",
                        f"重启容器: docker restart {container_name}",
                    ]
                elif "econnrefused" in logs_lower:
                    diagnosis = "连接被拒绝 - 目标服务未启动"
                    solution = [
                        "检查依赖服务是否运行",
                        "验证环境变量配置",
                    ]
                elif "port" in logs_lower and ("already" in logs_lower or "in use" in logs_lower):
                    diagnosis = "端口已被占用"
                    solution = [
                        "停止占用端口的容器",
                        "修改端口映射",
                    ]
                issues["restarting"].append({
                    "name": container_name,
                    "logs": logs,
                    "diagnosis": diagnosis,
                    "solution": solution,
                })
            except Exception:
                issues["restarting"].append({
                    "name": container_name,
                    "logs": "无法获取日志",
                    "diagnosis": "无法分析",
                    "solution": [],
                })
        elif container_status == "running" and not host_ports:
            exposed_ports = container.attrs.get("Config", {}).get("ExposedPorts", {})
            if exposed_ports:
                issues["no_ports"].append({
                    "name": container_name,
                    "exposed_ports": list(exposed_ports.keys()),
                })

    for port, containers in port_usage.items():
        if len(containers) > 1:
            issues["port_conflicts"].append({
                "port": port,
                "containers": containers,
            })

    return issues


def check_container_updates(client, pull_latest=False):
    """检查容器是否有更新（显示版本信息）"""
    start_time = time.time()

    container_images = {
        "n8n-new": "n8nio/n8n:latest",
        "portainer": "portainer/portainer-ce:latest",
        "uptime-kuma": "louislam/uptime-kuma:1",
        "nocodb": "nocodb/nocodb:latest",
        "it-tools": "corentinth/it-tools:latest",
        "memos": "neosmemo/memos:stable",
        "streamcap": "ihmily/streamcap:latest",
        "trendradar": "wantcat/trendradar:latest",
        "deepwiki": "ghcr.io/asyncfuncai/deepwiki-open:latest",
        "excalidraw": "excalidraw/excalidraw:latest",
    }

    checked_containers = []
    pull_errors = []

    for container_name, image_name in container_images.items():
        try:
            container = client.containers.get(container_name)
            current_image = container.image
            current_image_id = current_image.id[:12]
            current_tag = current_image.tags[0] if current_image.tags else "unknown"

            if pull_latest:
                try:
                    client.images.pull(image_name)
                except Exception as e:
                    pull_errors.append(f"{container_name}: {str(e)}")

            try:
                latest_image = client.images.get(image_name)
                is_latest = current_image_id == latest_image.id[:12]
            except Exception:
                is_latest = None

            checked_containers.append({
                "name": container_name,
                "image": image_name,
                "status": container.status,
                "current_tag": current_tag,
                "current_id": current_image_id,
                "is_latest": is_latest,
            })
        except docker.errors.NotFound:
            pass
        except Exception:
            pass

    return {
        "checked_count": len(checked_containers),
        "containers": checked_containers,
        "pull_errors": pull_errors,
        "elapsed_time": time.time() - start_time,
    }


def categorize_container(container_name, container_id):
    """根据容器名称自动分类，或使用自定义分类"""
    config = load_container_config()
    if container_id in config and "category" in config[container_id]:
        return config[container_id]["category"]

    container_name_lower = container_name.lower()
    for category, keywords in CATEGORY_MAP.items():
        for keyword in keywords:
            if keyword in container_name_lower:
                return category
    return DEFAULT_CATEGORY


def get_all_ports(container):
    """获取容器所有映射到宿主机的端口"""
    available_ports = []

    ports_config = container.attrs.get("NetworkSettings", {}).get("Ports", {})
    if ports_config:
        for _container_port, host_bindings in ports_config.items():
            if host_bindings:
                for binding in host_bindings:
                    if binding and "HostPort" in binding:
                        try:
                            host_port = binding["HostPort"]
                            port = int(str(host_port).split("-")[0]) if "-" in str(host_port) else int(host_port)
                            available_ports.append(port)
                        except (ValueError, TypeError):
                            continue

    if not available_ports:
        port_bindings = container.attrs.get("HostConfig", {}).get("PortBindings", {})
        if port_bindings:
            for _container_port, host_bindings in port_bindings.items():
                if host_bindings:
                    for binding in host_bindings:
                        if binding and "HostPort" in binding:
                            try:
                                host_port = binding["HostPort"]
                                port = int(str(host_port).split("-")[0]) if "-" in str(host_port) else int(host_port)
                                available_ports.append(port)
                            except (ValueError, TypeError):
                                continue

    return available_ports


def get_web_ports(ports):
    """从端口列表中过滤出 Web 端口（排除数据库端口）"""
    web_ports = [p for p in ports if p not in DATABASE_PORTS]
    if not web_ports:
        return []
    priority_ports = [p for p in PREFERRED_WEB_PORTS if p in web_ports]
    other_ports = [p for p in web_ports if p not in PREFERRED_WEB_PORTS]
    return priority_ports + other_ports


def has_only_database_ports(ports):
    """检查是否只有数据库端口"""
    if not ports:
        return False
    return all(p in DATABASE_PORTS for p in ports)


def get_container_stats(container):
    """获取单个容器实时统计数据"""
    try:
        stats = container.stats(stream=False)

        cpu_delta = (
            stats["cpu_stats"]["cpu_usage"]["total_usage"]
            - stats["precpu_stats"]["cpu_usage"]["total_usage"]
        )
        system_delta = (
            stats["cpu_stats"]["system_cpu_usage"]
            - stats["precpu_stats"]["system_cpu_usage"]
        )
        cpu_count = stats["cpu_stats"].get("online_cpus", 1) or 1

        cpu_percent = (cpu_delta / system_delta) * cpu_count * 100.0 if system_delta > 0 else 0.0

        mem_usage = stats["memory_stats"].get("usage", 0)
        mem_limit = stats["memory_stats"].get("limit", 1) or 1
        mem_percent = (mem_usage / mem_limit) * 100.0
        mem_usage_mb = mem_usage / 1024 / 1024
        mem_limit_mb = mem_limit / 1024 / 1024

        return {
            "cpu_percent": max(cpu_percent, 0.0),
            "mem_usage_mb": mem_usage_mb,
            "mem_limit_mb": mem_limit_mb,
            "mem_percent": max(mem_percent, 0.0),
        }
    except Exception:
        return None


def collect_running_stats(containers, force=False, ttl=15):
    """并发采集运行中容器的资源占用并短暂缓存，避免交互卡顿"""
    running = [c for c in containers if c.status == "running"]
    if not running:
        return {}

    now = time.time()
    cached = st.session_state.get("_stats_cache")
    cached_ts = st.session_state.get("_stats_cache_ts", 0)
    running_ids = {c.id for c in running}

    if (
        not force
        and cached is not None
        and (now - cached_ts) < ttl
        and running_ids.issubset(cached.keys())
    ):
        return cached

    results = {}
    max_workers = min(8, len(running))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_map = {executor.submit(get_container_stats, c): c.id for c in running}
        for future in as_completed(future_map):
            cid = future_map[future]
            try:
                results[cid] = future.result()
            except Exception:
                results[cid] = None

    st.session_state["_stats_cache"] = results
    st.session_state["_stats_cache_ts"] = now
    return results


def fix_container_mount(client, container_name, container_info):
    """自动修复容器的数据挂载问题"""
    try:
        container = client.containers.get(container_name)
        image_name = container.image.tags[0] if container.image.tags else container.image.id
        ports_config = container.attrs.get("HostConfig", {}).get("PortBindings", {})
        env_vars = container.attrs.get("Config", {}).get("Env", [])
        restart_policy = container.attrs.get("HostConfig", {}).get("RestartPolicy", {}).get("Name", "no")

        username = os.environ.get("USERNAME", os.environ.get("USER", "user"))
        data_dir = Path(f"C:/Users/{username}/{container_name}-data")
        data_dir.mkdir(parents=True, exist_ok=True)

        container.stop(timeout=10)
        container.remove()

        ports = {}
        for container_port, host_bindings in ports_config.items():
            if host_bindings:
                ports[container_port] = host_bindings[0]["HostPort"]

        new_container = client.containers.run(
            image_name,
            name=container_name,
            detach=True,
            restart_policy={"Name": restart_policy},
            ports=ports,
            environment=env_vars,
            volumes={str(data_dir): {"bind": "/data", "mode": "rw"}},
        )

        return {
            "success": True,
            "message": f"容器 {container_name} 已成功修复",
            "data_dir": str(data_dir),
            "container_id": new_container.id,
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"修复失败: {str(e)}",
        }


# ============ HTML 渲染组件 ============

def build_status_pill_html(status):
    """返回状态胶囊 HTML"""
    if status == "running":
        return '<span class="ld-status-pill running"><span class="ld-dot running"></span>运行中</span>'
    if status == "restarting":
        return '<span class="ld-status-pill restarting"><span class="ld-dot restarting"></span>重启中</span>'
    return '<span class="ld-status-pill stopped"><span class="ld-dot stopped"></span>已停止</span>'


def build_status_dot_html(status):
    """返回纯圆点指示灯 HTML"""
    if status == "running":
        return '<span class="ld-dot running" title="运行中"></span>'
    if status == "restarting":
        return '<span class="ld-dot restarting" title="重启中"></span>'
    return '<span class="ld-dot stopped" title="已停止"></span>'


def build_port_badges_html(container, max_badges=3):
    """返回端口胶囊 HTML；无端口统一显示弱化灰字"""
    all_ports = get_all_ports(container)
    web_ports = sorted(set(get_web_ports(all_ports)))

    if web_ports:
        shown = web_ports[:max_badges]
        pills = [
            f'<a class="ld-port-pill" href="http://localhost:{port}" target="_blank" rel="noopener" '
            f'title="在新标签页打开 http://localhost:{port}">↗ {port}</a>'
            for port in shown
        ]
        if len(web_ports) > max_badges:
            extra = len(web_ports) - max_badges
            extra_ports = ", ".join(str(p) for p in web_ports[max_badges:])
            pills.append(f'<span class="ld-port-muted" title="更多端口: {extra_ports}">+{extra}</span>')
        return f'<div class="ld-ports-wrap">{"".join(pills)}</div>'

    if has_only_database_ports(all_ports):
        db_str = ", ".join(str(p) for p in sorted(set(all_ports)))
        return (
            f'<div class="ld-ports-wrap">'
            f'<span class="ld-port-muted" title="数据库内部端口: {html.escape(db_str)}">内部服务 · DB</span>'
            f'</div>'
        )

    return '<div class="ld-ports-wrap"><span class="ld-port-muted">内部服务 · 无端口</span></div>'


def format_memory_total(total_mb):
    """格式化内存总用量"""
    if total_mb >= 1024:
        return f"{total_mb / 1024:.2f} GB"
    return f"{total_mb:.0f} MB"


def render_kpi_bar(all_containers, stats_map):
    """渲染全局概览 KPI 指标栏"""
    total_count = len(all_containers)
    running_count = sum(1 for c in all_containers if c.status == "running")
    restarting_count = sum(1 for c in all_containers if c.status == "restarting")
    stopped_count = total_count - running_count - restarting_count

    run_ratio = (running_count / total_count * 100) if total_count else 0
    categories_count = len({categorize_container(c.name, c.id) for c in all_containers})

    valid_stats = [s for s in (stats_map or {}).values() if s]
    if valid_stats:
        total_cpu = sum(s["cpu_percent"] for s in valid_stats)
        total_mem_mb = sum(s["mem_usage_mb"] for s in valid_stats)
        usage_value = f"{total_cpu:.1f}% <span class='ld-kpi-sub'>/ {format_memory_total(total_mem_mb)}</span>"
        usage_sub = f"已采集 {len(valid_stats)} 个运行容器"
    elif running_count > 0:
        usage_value = "— <span class='ld-kpi-sub'>/ —</span>"
        usage_sub = "暂无实时统计数据"
    else:
        usage_value = "0.0% <span class='ld-kpi-sub'>/ 0 MB</span>"
        usage_sub = "当前无运行容器"

    stopped_sub = f"含 {restarting_count} 个重启中" if restarting_count else "已退出或未启动"
    stopped_dot = "amber" if restarting_count else "red"

    kpi_html = (
        '<div class="ld-kpi-grid">'
        '<div class="ld-kpi-card">'
        '<div class="ld-kpi-label"><span class="ld-kpi-dot green"></span>运行中容器</div>'
        f'<div class="ld-kpi-value">{running_count}<span class="ld-kpi-sub">/{total_count}</span></div>'
        f'<div class="ld-kpi-sub">在线率 {run_ratio:.0f}%</div>'
        '</div>'
        '<div class="ld-kpi-card">'
        f'<div class="ld-kpi-label"><span class="ld-kpi-dot {stopped_dot}"></span>已停止容器</div>'
        f'<div class="ld-kpi-value">{stopped_count + restarting_count}</div>'
        f'<div class="ld-kpi-sub">{stopped_sub}</div>'
        '</div>'
        '<div class="ld-kpi-card">'
        '<div class="ld-kpi-label"><span class="ld-kpi-dot indigo"></span>容器总数</div>'
        f'<div class="ld-kpi-value">{total_count}</div>'
        f'<div class="ld-kpi-sub">覆盖 {categories_count} 个分类</div>'
        '</div>'
        '<div class="ld-kpi-card">'
        '<div class="ld-kpi-label"><span class="ld-kpi-dot amber"></span>总 CPU / 内存占用</div>'
        f'<div class="ld-kpi-value">{usage_value}</div>'
        f'<div class="ld-kpi-sub">{usage_sub}</div>'
        '</div>'
        '</div>'
    )
    st.markdown(kpi_html, unsafe_allow_html=True)


# ============ 容器操作组件 ============

def render_container_actions(container, display_name, is_pinned, key_prefix):
    """渲染清晰的容器操作按钮组（含停止二次确认防误触）"""
    cid = container.id
    status = container.status

    if status in ("running", "restarting"):
        c1, c2, c3, c4 = st.columns([1, 1.18, 1, 1], gap="small")
        with c1:
            if st.button("重启", key=f"{key_prefix}_restart_{cid}", use_container_width=True, help="重启该容器"):
                try:
                    with st.spinner(""):
                        container.restart(timeout=10)
                    clear_stats_cache()
                    flash_toast(f"已重启 {display_name}", icon="🔄")
                    st.rerun()
                except Exception as e:
                    st.error(f"重启失败: {e}")
        with c2:
            with st.popover("停止", use_container_width=True, help="停止该容器（点击确认）"):
                st.caption(f"确定要停止 **{display_name}** 吗？")
                if st.button(
                    "确认停止",
                    key=f"{key_prefix}_stop_confirm_{cid}",
                    type="primary",
                    use_container_width=True,
                ):
                    try:
                        container.stop(timeout=10)
                        clear_stats_cache()
                        flash_toast(f"已停止 {display_name}", icon="⏹️")
                        st.rerun()
                    except Exception as e:
                        st.error(f"停止失败: {e}")
        with c3:
            pin_label = "取消" if is_pinned else "置顶"
            pin_help = "取消置顶" if is_pinned else "置顶到列表最前"
            if st.button(pin_label, key=f"{key_prefix}_pin_{cid}", use_container_width=True, help=pin_help):
                toggle_container_pin(cid, display_name, is_pinned)
                st.rerun()
        with c4:
            if st.button("诊断", key=f"{key_prefix}_diag_{cid}", use_container_width=True, help="诊断访问状态与端口"):
                st.session_state[f"diagnose_{cid}"] = True
                st.rerun()
    else:
        c1, c2, c3 = st.columns([1.2, 1, 1], gap="small")
        with c1:
            if st.button(
                "启动",
                key=f"{key_prefix}_start_{cid}",
                type="primary",
                use_container_width=True,
                help="启动该容器",
            ):
                try:
                    container.start()
                    clear_stats_cache()
                    flash_toast(f"已启动 {display_name}", icon="🚀")
                    st.rerun()
                except Exception as e:
                    st.error(f"启动失败: {e}")
        with c2:
            pin_label = "取消" if is_pinned else "置顶"
            pin_help = "取消置顶" if is_pinned else "置顶到列表最前"
            if st.button(pin_label, key=f"{key_prefix}_pin_{cid}", use_container_width=True, help=pin_help):
                toggle_container_pin(cid, display_name, is_pinned)
                st.rerun()
        with c3:
            if st.button("诊断", key=f"{key_prefix}_diag_{cid}", use_container_width=True, help="诊断配置与日志"):
                st.session_state[f"diagnose_{cid}"] = True
                st.rerun()


def get_container_image_name(container):
    """安全获取容器镜像名（优先读取 attrs，避免镜像已被删除时触发 ImageNotFound）"""
    config_image = (container.attrs or {}).get("Config", {}).get("Image")
    if config_image:
        return str(config_image)
    try:
        tags = container.image.tags
        if tags:
            return tags[0]
        return container.image.short_id
    except Exception:
        raw_id = (container.attrs or {}).get("Image", "")
        if raw_id.startswith("sha256:"):
            return raw_id[:19]
        return raw_id or "unknown"


def render_container_card(container, stats_map=None, key_prefix="card"):
    """渲染紧凑型容器卡片"""
    cid = container.id
    cname = container.name
    status = container.status
    image_name = get_container_image_name(container)
    display_name = get_container_display_name(cid, cname)
    is_pinned = get_container_pinned(cid)
    category = get_container_category(cid, categorize_container(cname, cid))

    safe_name = html.escape(display_name)
    safe_real = html.escape(cname)
    safe_cat = html.escape(category)
    safe_img = html.escape(image_name)
    pin_html = '<span class="ld-pin-badge" title="已置顶">📌</span>' if is_pinned else ""
    status_pill = build_status_pill_html(status)
    ports_html = build_port_badges_html(container, max_badges=4)

    stats = (stats_map or {}).get(cid) if status == "running" else None
    if stats:
        stats_html = (
            f'<div class="ld-card-stats">'
            f'<span>CPU {stats["cpu_percent"]:.1f}%</span>'
            f'<span>内存 {stats["mem_usage_mb"]:.0f} MB</span>'
            f'</div>'
        )
    else:
        sub_label = f"名称: {safe_real}" if display_name != cname else ("运行中" if status == "running" else "等待启动")
        stats_html = f'<div class="ld-card-stats"><span>{sub_label}</span></div>'

    with st.container(key=f"ldcard_{key_prefix}_{cid[:12]}", border=False):
        st.markdown(
            f'<div class="ld-card-head">'
            f'<div class="ld-card-title-group">{build_status_dot_html(status)}{pin_html}'
            f'<span class="ld-card-title" title="{safe_name} ({safe_real})">{safe_name}</span></div>'
            f'{status_pill}</div>'
            f'<div class="ld-card-meta">'
            f'<span class="ld-cat-tag">{safe_cat}</span>'
            f'<span class="ld-image-text" title="{safe_img}">{safe_img}</span>'
            f'</div>'
            f'{ports_html}'
            f'{stats_html}',
            unsafe_allow_html=True,
        )
        render_container_actions(container, display_name, is_pinned, key_prefix=key_prefix)


def render_compact_list(containers, key_prefix="list", stats_map=None):
    """渲染高密度容器列表"""
    st.markdown(
        '<div class="ld-list-header">'
        '<div>状态 / 容器名称</div>'
        '<div>分类</div>'
        '<div>访问端口</div>'
        '<div>操作</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    for container in containers:
        cid = container.id
        cname = container.name
        status = container.status
        image_name = get_container_image_name(container)
        display_name = get_container_display_name(cid, cname)
        is_pinned = get_container_pinned(cid)
        category = get_container_category(cid, categorize_container(cname, cid))

        safe_name = html.escape(display_name)
        safe_real = html.escape(cname)
        safe_cat = html.escape(category)
        safe_img = html.escape(image_name)
        pin_html = '<span class="ld-pin-badge" title="已置顶">📌</span>' if is_pinned else ""
        ports_html = build_port_badges_html(container, max_badges=3)

        stats = (stats_map or {}).get(cid) if status == "running" else None
        meta_prefix = (
            f'CPU {stats["cpu_percent"]:.1f}% · {stats["mem_usage_mb"]:.0f} MB  ·  '
            if stats
            else ""
        )

        col1, col2, col3, col4 = st.columns([3.0, 1.5, 2.2, 3.3], vertical_alignment="center")
        with col1:
            st.markdown(
                f'<div class="ld-row-name">{build_status_dot_html(status)}{pin_html}'
                f'<div style="min-width:0;">'
                f'<div class="ld-row-title" title="{safe_name} ({safe_real})">{safe_name}</div>'
                f'<div class="ld-row-sub" title="{safe_img}">{meta_prefix}{safe_img}</div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown(f'<span class="ld-cat-tag">{safe_cat}</span>', unsafe_allow_html=True)
        with col3:
            st.markdown(ports_html, unsafe_allow_html=True)
        with col4:
            render_container_actions(container, display_name, is_pinned, key_prefix=key_prefix)

        st.markdown(
            '<div style="border-bottom:1px solid var(--ld-border); margin:0.18rem 0 0.28rem 0;"></div>',
            unsafe_allow_html=True,
        )


def render_card_grid(containers, stats_map=None, cols_per_row=3, key_prefix="grid"):
    """按 3 列紧凑网格渲染容器卡片"""
    for i in range(0, len(containers), cols_per_row):
        row_items = containers[i : i + cols_per_row]
        cols = st.columns(cols_per_row, gap="small")
        for col, container in zip(cols, row_items):
            with col:
                render_container_card(container, stats_map=stats_map, key_prefix=key_prefix)


def sort_containers(containers):
    """统一排序规则：置顶优先 -> 自定义排序号 -> 名称"""
    return sorted(
        containers,
        key=lambda c: (
            not get_container_pinned(c.id),
            get_container_sort_order(c.id),
            c.name.lower(),
        ),
    )


# ============ 各主视图 ============

def render_navigation_view(containers, layout_mode, stats_map=None):
    """导航页视图 - 支持紧凑卡片网格与高密度列表"""
    sorted_containers = sort_containers(containers)
    if layout_mode == "列表":
        render_compact_list(sorted_containers, key_prefix="nav", stats_map=stats_map)
    else:
        render_card_grid(sorted_containers, stats_map=stats_map, cols_per_row=3, key_prefix="nav_card")


def render_container_list_view(containers, layout_mode, stats_map=None):
    """容器列表视图 - 按分类分组，支持网格/列表切换"""
    categorized_containers = defaultdict(list)
    for container in containers:
        category = categorize_container(container.name, container.id)
        categorized_containers[category].append(container)

    sorted_categories = sorted(
        categorized_containers.keys(),
        key=lambda cat: (get_category_order(cat), cat),
    )

    for idx, category in enumerate(sorted_categories):
        group = sort_containers(categorized_containers[category])
        run_in_cat = sum(1 for c in group if c.status == "running")
        with st.expander(f"{category}  ·  {run_in_cat}/{len(group)} 运行中", expanded=True):
            if layout_mode == "列表":
                render_compact_list(group, key_prefix=f"cat_{idx}", stats_map=stats_map)
            else:
                render_card_grid(group, stats_map=stats_map, cols_per_row=3, key_prefix=f"catg_{idx}")


def render_container_management(containers):
    """容器管理界面（折叠收纳，避免超长页面）"""
    st.markdown("### 🛠️ 容器配置管理")
    st.caption("自定义容器的显示名称、分类、置顶与排序号")

    mgmt_query = st.text_input(
        "筛选要编辑的容器",
        placeholder="输入名称筛选...",
        label_visibility="collapsed",
        key="mgmt_search",
    )

    config = load_container_config()
    base_categories = list(CATEGORY_MAP.keys()) + [DEFAULT_CATEGORY]
    filtered = [
        c for c in containers
        if not mgmt_query
        or mgmt_query.lower() in c.name.lower()
        or mgmt_query.lower() in get_container_display_name(c.id, c.name).lower()
    ]

    for container in sort_containers(filtered):
        cid = container.id
        cname = container.name
        current_display_name = get_container_display_name(cid, cname)
        current_category = get_container_category(cid, categorize_container(cname, cid))
        current_pinned = get_container_pinned(cid)
        current_sort_order = get_container_sort_order(cid)

        pin_mark = "📌 " if current_pinned else ""
        header = f"{pin_mark}{current_display_name}  ·  {current_category}  ({cname})"

        with st.expander(header, expanded=False):
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                new_display_name = st.text_input(
                    "显示名称",
                    value=current_display_name,
                    key=f"name_{cid}",
                    placeholder="输入自定义名称",
                )
            with col2:
                all_categories = list(base_categories)
                if current_category not in all_categories:
                    all_categories.append(current_category)
                category_options = all_categories + ["➕ 自定义分类..."]
                current_index = all_categories.index(current_category)
                new_category = st.selectbox(
                    "分类",
                    options=category_options,
                    index=current_index,
                    key=f"cat_{cid}",
                )
            with col3:
                new_sort_order = st.number_input(
                    "排序号",
                    min_value=0,
                    max_value=999,
                    value=current_sort_order,
                    key=f"sort_{cid}",
                    help="数字越小越靠前",
                )

            if new_category == "➕ 自定义分类...":
                new_category = st.text_input(
                    "输入自定义分类",
                    key=f"custom_cat_{cid}",
                    placeholder="例如: 🎮 游戏服务",
                )

            c_pin, c_save, c_reset = st.columns([2, 1, 1], vertical_alignment="center")
            with c_pin:
                new_pinned = st.checkbox(
                    "📌 置顶此容器",
                    value=current_pinned,
                    key=f"pin_{cid}",
                    help="置顶的容器会显示在最前面",
                )
            with c_save:
                if st.button("保存", key=f"save_{cid}", type="primary", use_container_width=True):
                    if new_display_name and new_category:
                        if cid not in config:
                            config[cid] = {}
                        config[cid]["display_name"] = new_display_name
                        config[cid]["category"] = new_category
                        config[cid]["pinned"] = new_pinned
                        config[cid]["sort_order"] = new_sort_order
                        save_container_config(config)
                        flash_toast(f"已保存 {new_display_name} 的配置")
                        st.rerun()
                    else:
                        st.warning("请填写完整信息")
            with c_reset:
                if st.button("重置", key=f"reset_{cid}", use_container_width=True):
                    if cid in config:
                        del config[cid]
                        save_container_config(config)
                        flash_toast(f"已重置 {cname} 的配置", icon="🔄")
                        st.rerun()


def render_category_management(categorized_containers):
    """分类排序界面"""
    st.markdown("### 📂 分类排序")
    st.caption("调整分类在「容器列表」中的显示顺序，数字越小越靠前")

    order_config = load_category_order()
    all_categories = sorted(categorized_containers.keys(), key=lambda cat: (get_category_order(cat), cat))

    for idx, category in enumerate(all_categories):
        current_order = get_category_order(category)
        count = len(categorized_containers[category])
        with st.container(key=f"ldpanel_cat_{idx}", border=False):
            col1, col2, col3 = st.columns([3, 1.5, 1], vertical_alignment="center")
            with col1:
                st.markdown(f"**{category}**")
                st.caption(f"{count} 个容器")
            with col2:
                new_order = st.number_input(
                    "排序号",
                    min_value=0,
                    max_value=999,
                    value=current_order,
                    key=f"order_{category}",
                    label_visibility="collapsed",
                    help="数字越小越靠前",
                )
            with col3:
                if st.button("保存", key=f"save_cat_{category}", type="primary", use_container_width=True):
                    order_config[category] = new_order
                    save_category_order(order_config)
                    flash_toast(f"已保存「{category}」顺序")
                    st.rerun()


def render_monitoring_view(containers, stats_map=None):
    """实时监控视图（复用并发统计缓存）"""
    running_containers = [c for c in containers if c.status == "running"]
    if not running_containers:
        st.info("当前没有运行中的容器")
        return

    header_col, btn_col = st.columns([5, 1], vertical_alignment="center")
    with header_col:
        st.markdown(f"### 📊 实时资源监控")
        st.caption(f"正在监控 {len(running_containers)} 个运行中的容器")
    with btn_col:
        if st.button("刷新指标", key="refresh_mon_stats", use_container_width=True):
            clear_stats_cache()
            st.rerun()

    if stats_map is None:
        stats_map = collect_running_stats(running_containers)

    container_stats_list = []
    for container in running_containers:
        stats = stats_map.get(container.id)
        if stats:
            container_stats_list.append({
                "container": container,
                "stats": stats,
                "display_name": get_container_display_name(container.id, container.name),
            })

    if not container_stats_list:
        st.warning("无法获取统计数据，请稍后刷新重试")
        return

    st.markdown("#### 资源占用 TOP 5")
    cpu_sorted = sorted(container_stats_list, key=lambda x: x["stats"]["cpu_percent"], reverse=True)[:5]
    mem_sorted = sorted(container_stats_list, key=lambda x: x["stats"]["mem_percent"], reverse=True)[:5]

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        with st.container(key="ldpanel_top_cpu", border=False):
            st.markdown("**💻 CPU 使用率**")
            for i, item in enumerate(cpu_sorted, 1):
                val = item["stats"]["cpu_percent"]
                st.caption(f"{i}. {item['display_name']}  —  {val:.1f}%")
                st.progress(min(val / 100, 1.0))

    with col2:
        with st.container(key="ldpanel_top_mem", border=False):
            st.markdown("**🧠 内存使用率**")
            for i, item in enumerate(mem_sorted, 1):
                val = item["stats"]["mem_percent"]
                mb = item["stats"]["mem_usage_mb"]
                st.caption(f"{i}. {item['display_name']}  —  {val:.1f}% ({mb:.0f} MB)")
                st.progress(min(val / 100, 1.0))

    st.markdown("#### 详细监控")
    sorted_list = sorted(
        container_stats_list,
        key=lambda x: x["stats"]["cpu_percent"] + x["stats"]["mem_percent"],
        reverse=True,
    )

    for i in range(0, len(sorted_list), 2):
        pair = sorted_list[i : i + 2]
        cols = st.columns(2, gap="small")
        for col, item in zip(cols, pair):
            with col:
                c = item["container"]
                s = item["stats"]
                pin_mark = "📌 " if get_container_pinned(c.id) else ""
                with st.container(key=f"ldcard_mon_{c.id[:12]}", border=False):
                    st.markdown(
                        f'<div class="ld-card-head">'
                        f'<div class="ld-card-title-group">{build_status_dot_html("running")}'
                        f'<span class="ld-card-title">{pin_mark}{html.escape(item["display_name"])}</span></div>'
                        f'{build_status_pill_html("running")}</div>',
                        unsafe_allow_html=True,
                    )
                    m1, m2, m3 = st.columns(3)
                    m1.metric("CPU", f"{s['cpu_percent']:.1f}%")
                    m2.metric("内存", f"{s['mem_usage_mb']:.0f} MB")
                    m3.metric("占用率", f"{s['mem_percent']:.1f}%")
                    st.progress(min(s["cpu_percent"] / 100, 1.0), text=f"CPU {s['cpu_percent']:.1f}%")
                    st.progress(
                        min(s["mem_percent"] / 100, 1.0),
                        text=f"内存 {s['mem_usage_mb']:.0f} / {s['mem_limit_mb']:.0f} MB",
                    )


# ============ 诊断与修复面板 ============

def handle_diagnose_panel(client):
    """处理单个容器访问诊断请求"""
    diagnose_requests = [
        k for k in list(st.session_state.keys())
        if k.startswith("diagnose_") and st.session_state.get(k)
    ]
    if not diagnose_requests:
        return

    key = diagnose_requests[0]
    container_id = key.replace("diagnose_", "")

    try:
        container = client.containers.get(container_id)
        display_name = get_container_display_name(container.id, container.name)

        with st.container(key="ldpanel_diagnose", border=False):
            h1, h2 = st.columns([5, 1], vertical_alignment="center")
            with h1:
                st.markdown(f"### 🔍 访问诊断：{display_name}")
                st.caption(f"容器名: `{container.name}` · 状态: `{container.status}`")
            with h2:
                if st.button("关闭", key=f"close_diag_top_{container_id}", use_container_width=True):
                    st.session_state[key] = False
                    st.rerun()

            all_ports = get_all_ports(container)
            web_ports = sorted(set(get_web_ports(all_ports)))

            if not web_ports:
                st.warning("该容器没有可访问的 Web 端口映射（内部服务或仅数据库端口）。")
                if st.button("查看最近日志", key=f"diag_logs_noport_{container_id}"):
                    try:
                        st.code(container.logs(tail=80).decode("utf-8", errors="ignore"), language="text")
                    except Exception as e:
                        st.error(f"获取日志失败: {e}")
                return

            with st.spinner("正在诊断容器访问问题..."):
                diagnostics = ContainerAccessDiagnostics(client)
                diagnosis = diagnostics.diagnose_container_access(container, web_ports)

            if diagnosis["severity"] == "critical":
                st.error("🚨 发现严重问题")
            elif diagnosis["severity"] == "warning":
                st.warning("⚠️ 存在需要注意的提示")
            else:
                st.success("✅ 访问状态正常")

            col_l, col_r = st.columns([1.4, 1])
            with col_l:
                for issue in diagnosis.get("issues", []):
                    st.error(f"• {issue['message']}")
                for warning in diagnosis.get("warnings", []):
                    st.warning(f"• {warning['message']}")
                st.info(get_ai_suggestion(diagnosis))

            with col_r:
                st.markdown("**快捷操作**")
                for idx, action in enumerate(diagnosis.get("fix_actions", [])):
                    action_type = action.get("action", "") if isinstance(action, dict) else str(action)
                    if action_type == "start_container":
                        if st.button("启动容器", key=f"fix_start_{container_id}_{idx}", type="primary", use_container_width=True):
                            container.start()
                            clear_stats_cache()
                            flash_toast(f"已启动 {display_name}", icon="🚀")
                            st.rerun()
                    elif action_type == "restart_container":
                        if st.button("重启容器", key=f"fix_restart_{container_id}_{idx}", use_container_width=True):
                            container.restart()
                            clear_stats_cache()
                            flash_toast(f"已重启 {display_name}", icon="🔄")
                            st.rerun()
                    elif action_type == "view_logs":
                        if st.button("查看日志", key=f"fix_logs_{container_id}_{idx}", use_container_width=True):
                            logs = container.logs(tail=100).decode("utf-8", errors="ignore")
                            st.code(logs, language="text")

                st.markdown("**端口测试**")
                st.markdown(build_port_badges_html(container, max_badges=6), unsafe_allow_html=True)

    except docker.errors.NotFound:
        st.error("容器不存在")
        st.session_state[key] = False
    except Exception as e:
        st.error(f"诊断失败: {e}")
        st.session_state[key] = False


def handle_fix_container_requests(client):
    """处理数据挂载修复确认请求"""
    fix_requests = [k for k in list(st.session_state.keys()) if k.startswith("fix_container_")]
    if not fix_requests:
        return

    key = fix_requests[0]
    container_info = st.session_state[key]
    container_name = container_info["name"]

    st.warning(f"⚠️ 即将修复容器: **{container_name}**")
    st.info(
        "**修复操作将会**:\n"
        "1. 停止并删除当前容器\n"
        "2. 创建新的数据目录\n"
        "3. 重建容器并正确挂载数据\n\n"
        "注意: 容器内现有未挂载数据可能会丢失。"
    )
    col_confirm, col_cancel = st.columns(2)
    with col_confirm:
        if st.button("确认修复", key=f"confirm_{container_name}", type="primary", use_container_width=True):
            with st.spinner(f"正在修复 {container_name}..."):
                result = fix_container_mount(client, container_name, container_info)
            if result["success"]:
                flash_toast(result["message"], icon="✅")
                del st.session_state[key]
                st.session_state.pop("mount_info", None)
                clear_stats_cache()
                st.rerun()
            else:
                st.error(f"❌ {result['message']}")
    with col_cancel:
        if st.button("取消", key=f"cancel_{container_name}", use_container_width=True):
            del st.session_state[key]
            st.rerun()
    st.stop()


# ============ 侧边栏（去重精简） ============

def render_sidebar(client, all_containers):
    """渲染精简清晰的侧边栏：单一导航 + 折叠排序 + 工具箱"""
    with st.sidebar:
        st.markdown(
            '<div class="ld-sidebar-title">🐳 LazyDocker</div>'
            '<div style="font-size:0.74rem; color:var(--ld-text-muted); margin-bottom:0.55rem;">本地容器控制面板</div>',
            unsafe_allow_html=True,
        )

        # ---- 单一主导航（彻底去除重复的蓝色拖拽框 + 单选框） ----
        st.markdown('<div class="ld-sidebar-section">导航</div>', unsafe_allow_html=True)

        view_modes = load_view_mode_order()
        if "selected_view_mode" not in st.session_state or st.session_state.selected_view_mode not in view_modes:
            st.session_state.selected_view_mode = view_modes[0]

        for mode in view_modes:
            is_selected = mode == st.session_state.selected_view_mode
            icon = VIEW_MODE_ICONS.get(mode, "•")
            if st.button(
                f"{icon}  {mode}",
                key=f"nav_btn_{mode}",
                use_container_width=True,
                type="primary" if is_selected else "secondary",
            ):
                if not is_selected:
                    st.session_state.selected_view_mode = mode
                    st.rerun()

        view_mode = st.session_state.selected_view_mode

        st.markdown("---")

        # ---- 将导航排序独立收纳进折叠面板，避免与主导航挤在一起 ----
        with st.expander("↕️ 调整导航顺序", expanded=False):
            st.caption("拖动下方条目以调整菜单顺序")
            sorted_items = sort_items(
                view_modes,
                multi_containers=False,
                direction="vertical",
                key="view_mode_sorter",
            )
            if sorted_items != view_modes:
                save_view_mode_order(sorted_items)
                st.rerun()

            if st.button("恢复默认顺序", key="reset_nav_order", use_container_width=True):
                save_view_mode_order(DEFAULT_VIEW_MODES.copy())
                flash_toast("已恢复默认导航顺序", icon="🔄")
                st.rerun()

        # ---- 运维工具箱（全部保留，折叠保持清爽） ----
        st.markdown('<div class="ld-sidebar-section">运维工具</div>', unsafe_allow_html=True)

        # 1. 容器更新
        with st.expander("🔄 容器更新检查", expanded="update_info" in st.session_state):
            col_b1, col_b2 = st.columns(2)
            with col_b1:
                quick_check = st.button("快速检查", use_container_width=True, help="只比较本地镜像，速度快")
            with col_b2:
                full_check = st.button("完整检查", use_container_width=True, type="primary", help="拉取官方最新镜像检查")

            if quick_check:
                with st.spinner("快速检查中..."):
                    st.session_state["update_info"] = check_container_updates(client, pull_latest=False)
                    st.session_state["check_type"] = "quick"
            if full_check:
                with st.spinner("正在拉取最新镜像..."):
                    st.session_state["update_info"] = check_container_updates(client, pull_latest=True)
                    st.session_state["check_type"] = "full"

            if "update_info" in st.session_state:
                info = st.session_state["update_info"]
                check_type = st.session_state.get("check_type", "quick")
                if info["checked_count"] > 0:
                    elapsed = info.get("elapsed_time", 0)
                    label = "本地比对" if check_type == "quick" else "已拉取官方镜像"
                    st.caption(f"{label} · 耗时 {elapsed:.1f}s")
                    latest_n = sum(1 for c in info["containers"] if c["is_latest"] is True)
                    outdated_n = sum(1 for c in info["containers"] if c["is_latest"] is False)
                    unknown_n = sum(1 for c in info["containers"] if c["is_latest"] is None)
                    c1, c2, c3 = st.columns(3)
                    c1.metric("最新", latest_n)
                    c2.metric("可更新", outdated_n)
                    c3.metric("未知", unknown_n)
                    if check_type == "full" and info.get("pull_errors"):
                        for err in info["pull_errors"]:
                            st.warning(err)
                    for item in info["containers"]:
                        badge = "✅" if item["is_latest"] is True else ("🆕" if item["is_latest"] is False else "❓")
                        st.caption(f"{badge} **{item['name']}** (`{item['current_id']}`)")

                    script_path = os.path.join(os.getcwd(), "🔄容器更新工具.bat")
                    if os.path.exists(script_path):
                        if st.button("打开更新工具", use_container_width=True):
                            subprocess.Popen(["cmd", "/c", "start", "", script_path], shell=True)
                            st.info("已在外部窗口打开更新工具")

        # 2. 快速修复停止容器
        stopped_exited = [c for c in all_containers if c.status == "exited"]
        fix_title = f"🚀 批量启动 ({len(stopped_exited)})" if stopped_exited else "🚀 批量启动"
        with st.expander(fix_title, expanded=False):
            if stopped_exited:
                st.caption(f"发现 {len(stopped_exited)} 个已退出的容器")
                if st.button("一键启动全部", use_container_width=True, type="primary"):
                    ok, fail = 0, 0
                    with st.spinner("启动中..."):
                        for c in stopped_exited:
                            try:
                                c.start()
                                ok += 1
                            except Exception:
                                fail += 1
                    clear_stats_cache()
                    flash_toast(f"启动完成：成功 {ok}，失败 {fail}", icon="🚀")
                    st.rerun()
            else:
                st.caption("所有容器均在运行")

        # 3. 容器问题诊断
        with st.expander("🩺 容器问题诊断", expanded="diagnose_info" in st.session_state):
            if st.button("开始诊断", use_container_width=True, help="检查端口冲突、重启循环与无端口服务"):
                with st.spinner("诊断中..."):
                    st.session_state["diagnose_info"] = diagnose_container_issues(client)

            if "diagnose_info" in st.session_state:
                di = st.session_state["diagnose_info"]
                r_n = len(di.get("restarting", []))
                np_n = len(di.get("no_ports", []))
                pc_n = len(di.get("port_conflicts", []))
                c1, c2, c3 = st.columns(3)
                c1.metric("重启", r_n)
                c2.metric("无端口", np_n)
                c3.metric("冲突", pc_n)
                for item in di.get("restarting", []):
                    st.error(f"**{item['name']}**: {item.get('diagnosis', '')}")
                    if st.button("查看日志", key=f"logs_{item['name']}", use_container_width=True):
                        st.code(item.get("logs", "无日志"), language="text")
                for item in di.get("port_conflicts", []):
                    st.error(f"端口 {item['port']} 冲突: {', '.join(item['containers'])}")
                for item in di.get("no_ports", []):
                    st.caption(f"⚠️ {item['name']} ({', '.join(item.get('exposed_ports', []))})")

        # 4. 数据安全检查
        with st.expander("💾 数据挂载检查", expanded="mount_info" in st.session_state):
            if st.button("检查挂载", use_container_width=True, help="检查数据持久化配置"):
                with st.spinner("检查中..."):
                    st.session_state["mount_info"] = check_data_mounts(client)

            if "mount_info" in st.session_state:
                mi = st.session_state["mount_info"]
                p_n = len(mi["problems"])
                w_n = len(mi["warnings"])
                s_n = len(mi["safe"])
                st.caption(f"耗时 {mi.get('elapsed_time', 0):.1f}s")
                c1, c2, c3 = st.columns(3)
                c1.metric("问题", p_n)
                c2.metric("警告", w_n)
                c3.metric("正常", s_n)
                for idx, item in enumerate(mi["problems"]):
                    st.error(f"**{item['name']}**: {item['message']}")
                    if st.button("自动修复", key=f"fix_{item['name']}_{idx}", use_container_width=True):
                        st.session_state[f"fix_container_{item['name']}"] = item
                        st.rerun()
                for idx, item in enumerate(mi["warnings"]):
                    st.warning(f"**{item['name']}**: {item['message']}")
                    if st.button("添加数据卷", key=f"fix_warn_{item['name']}_{idx}", use_container_width=True):
                        st.session_state[f"fix_container_{item['name']}"] = item
                        st.rerun()

    return view_mode


# ============ 主入口 ============

def main():
    emit_pending_toast()

    client = connect_docker()
    if client is None:
        st.stop()

    # 处理挂载修复确认流程
    handle_fix_container_requests(client)

    # 获取所有容器
    try:
        all_containers = client.containers.list(all=True)
    except Exception as e:
        st.error(f"❌ 获取容器列表失败: {str(e)}")
        return

    # 侧边栏（单一导航 + 折叠排序 + 工具箱）
    view_mode = render_sidebar(client, all_containers)

    # 顶部简洁 Header
    col_brand, col_refresh, col_theme = st.columns([6.0, 1.15, 1.15], vertical_alignment="center")
    with col_brand:
        st.markdown(
            '<div class="ld-header">'
            '<div class="ld-brand-mark">🐳</div>'
            '<div>'
            '<div class="ld-brand-title">LazyDocker Control</div>'
            '<div class="ld-brand-sub">容器运行状态总览与快捷控制</div>'
            '</div></div>',
            unsafe_allow_html=True,
        )
    with col_refresh:
        if st.button("🔄 刷新", key="top_refresh", use_container_width=True, help="刷新容器状态与资源占用"):
            clear_stats_cache()
            st.rerun()
    with col_theme:
        theme_label = "🌙 深色" if st.session_state.theme == "light" else "☀️ 浅色"
        if st.button(theme_label, key="theme_toggle", use_container_width=True, help="切换浅色 / 深色主题"):
            st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
            st.rerun()

    if not all_containers:
        st.info("当前没有任何容器")
        return

    # 并发采集运行中容器统计（15 秒缓存，交互零卡顿）
    stats_map = collect_running_stats(all_containers)

    # 全局概览 KPI 指标栏
    render_kpi_bar(all_containers, stats_map)

    # 若有活跃的容器访问诊断请求，在顶部醒目展示
    handle_diagnose_panel(client)

    # 根据视图渲染内容
    if view_mode == "容器管理":
        render_container_management(all_containers)
        return

    if view_mode == "分类排序":
        temp_categorized = defaultdict(list)
        for c in all_containers:
            temp_categorized[categorize_container(c.name, c.id)].append(c)
        render_category_management(temp_categorized)
        return

    # ---- 主区域顶部筛选与搜索栏（导航页 / 容器列表 / 实时监控通用） ----
    all_categories = sorted({categorize_container(c.name, c.id) for c in all_containers})

    if view_mode in ("导航页", "容器列表"):
        f_search, f_status, f_cat, f_layout = st.columns([2.5, 2.45, 1.75, 1.35], vertical_alignment="center")
    else:
        f_search, f_status, f_cat = st.columns([3.0, 2.4, 2.0], vertical_alignment="center")
        f_layout = None

    with f_search:
        search_query = st.text_input(
            "搜索",
            placeholder="🔍 搜索容器名称、镜像或端口...",
            label_visibility="collapsed",
            key="main_search_query",
        )

    with f_status:
        status_choice = st.segmented_control(
            "状态筛选",
            options=["全部", "运行中", "已停止"],
            default="全部",
            selection_mode="single",
            label_visibility="collapsed",
            key="main_status_filter",
        )
        status_filter = status_choice or "全部"

    with f_cat:
        category_filter = st.selectbox(
            "分类筛选",
            options=["全部分类"] + all_categories,
            label_visibility="collapsed",
            key="main_category_filter",
        )

    if f_layout is not None:
        with f_layout:
            layout_choice = st.segmented_control(
                "视图布局",
                options=["网格", "列表"],
                default=st.session_state.layout_mode,
                selection_mode="single",
                label_visibility="collapsed",
                key="main_layout_mode",
            )
            if layout_choice:
                st.session_state.layout_mode = layout_choice

    # 应用筛选
    containers = all_containers
    if search_query:
        q = search_query.strip().lower()
        filtered_list = []
        for c in containers:
            dname = get_container_display_name(c.id, c.name).lower()
            img = get_container_image_name(c).lower()
            ports_str = " ".join(str(p) for p in get_all_ports(c))
            if q in c.name.lower() or q in dname or q in img or q in ports_str:
                filtered_list.append(c)
        containers = filtered_list

    if status_filter == "运行中":
        containers = [c for c in containers if c.status == "running"]
    elif status_filter == "已停止":
        containers = [c for c in containers if c.status != "running"]

    if category_filter != "全部分类":
        containers = [c for c in containers if categorize_container(c.name, c.id) == category_filter]

    # 结果提示栏
    is_filtered = bool(search_query or status_filter != "全部" or category_filter != "全部分类")
    if is_filtered:
        st.caption(f"匹配结果：**{len(containers)}** / {len(all_containers)} 个容器")

    if not containers:
        st.info("没有找到符合条件的容器，请调整搜索关键词或筛选条件。")
        return

    st.markdown('<div style="height:0.35rem;"></div>', unsafe_allow_html=True)

    if view_mode == "实时监控":
        render_monitoring_view(containers, stats_map=stats_map)
    elif view_mode == "容器列表":
        render_container_list_view(containers, st.session_state.layout_mode, stats_map=stats_map)
    else:
        render_navigation_view(containers, st.session_state.layout_mode, stats_map=stats_map)


if __name__ == "__main__":
    main()
